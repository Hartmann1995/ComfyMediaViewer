"""查重专用的文件事务。只在能锁定同一文件对象的 Windows 卷上执行移动。"""

import contextlib
import ctypes
import hashlib
import json
import os
import secrets
import shutil
import time


class Changed(OSError):
    """文件已变化、被写入占用，或无法证明仍是扫描时的对象。"""


def signature(st):
    # Windows 上 fstat 的 ctime 在改名后会变化，stat 却可能返回创建时间。
    return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, getattr(st, "st_birthtime_ns", 0)


if os.name == "nt":
    import msvcrt
    from ctypes.wintypes import BOOL, DWORD, HANDLE, LPCWSTR, LPVOID, WCHAR

    _kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    _create = _kernel.CreateFileW
    _create.argtypes = [LPCWSTR, DWORD, DWORD, LPVOID, DWORD, DWORD, HANDLE]
    _create.restype = HANDLE
    _set = _kernel.SetFileInformationByHandle
    _set.argtypes = [HANDLE, DWORD, LPVOID, DWORD]
    _set.restype = BOOL
    _close = _kernel.CloseHandle
    _close.argtypes = [HANDLE]
    _close.restype = BOOL

    class _RenameInfo(ctypes.Structure):
        _fields_ = [("ReplaceIfExists", DWORD), ("RootDirectory", HANDLE),
                    ("FileNameLength", DWORD), ("FileName", WCHAR * 1)]


@contextlib.contextmanager
def hold_read(path):
    """Hold a Win32 read share through a metadata commit without consuming a CRT fd."""
    if os.name != "nt":
        raise OSError("当前平台无法锁定迁移中的文件")
    handle = _create(str(path), 0x80000000, 1, None, 3, 0x80, None)
    if handle == HANDLE(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        yield
    finally:
        _close(handle)


def _open(path, *, remove=False, create=False):
    if os.name != "nt":
        raise OSError("此平台无法锁定文件身份，查重仅支持预览")
    # GENERIC_READ，移动需 DELETE，新建跨卷副本另需 GENERIC_WRITE。
    # 只共享读取，直到登记或回滚完毕都不允许其它句柄写入、改名或删除。
    access = 0x80000000 | (0x10000 if remove or create else 0) | (0x40000000 if create else 0)
    handle = _create(str(path), access, 1, None, 1 if create else 3, 0x80, None)
    if handle == HANDLE(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        fd = msvcrt.open_osfhandle(handle, os.O_BINARY | (os.O_RDWR if create else os.O_RDONLY))
    except BaseException:
        _close(handle)
        raise
    return os.fdopen(fd, "r+b" if create else "rb", buffering=0)


def _rename(file, dest):
    # FileRenameInfo，ReplaceIfExists 保持 0。长度按 UTF-16 字节计，包括非 BMP 文件名。
    name = str(dest).encode("utf-16-le")
    buf = ctypes.create_string_buffer(ctypes.sizeof(_RenameInfo) + len(name))
    info = _RenameInfo.from_buffer(buf)
    info.FileNameLength = len(name)
    ctypes.memmove(ctypes.addressof(buf) + _RenameInfo.FileName.offset, name, len(name))
    if not _set(msvcrt.get_osfhandle(file.fileno()), 3, buf, len(buf)):
        raise ctypes.WinError(ctypes.get_last_error())


def _discard(file):
    # FileDispositionInfo，仅清理本事务已核实的跨卷冗余副本。
    on_close = ctypes.c_ubyte(1)
    if not _set(msvcrt.get_osfhandle(file.fileno()), 4, ctypes.byref(on_close), 1):
        raise ctypes.WinError(ctypes.get_last_error())


def _same_volume(sig, volume):
    return sig[0] == volume


def _verify(file, path, expected, digest):
    st = os.fstat(file.fileno())
    if (not st.st_ino or st.st_nlink != 1 or signature(st) != expected
            or path.resolve(strict=True) != path or not os.path.samestat(st, path.stat())):
        raise Changed("文件身份已变化")
    file.seek(0)
    actual = hashlib.sha256()
    for chunk in iter(lambda: file.read(1024 * 1024), b""):
        actual.update(chunk)
    if actual.digest() != digest or signature(os.fstat(file.fileno())) != expected:
        raise Changed("文件内容已变化")


@contextlib.contextmanager
def stage(members, remove_ids, trash, rollback_move, recovery):
    """以整组为单位暂存。调用方只在成功写入索引后才可正常退出 with。"""
    if os.name != "nt":
        raise OSError("此平台无法锁定文件身份，查重仅支持预览")
    removal = set(remove_ids)
    with contextlib.ExitStack() as stack:
        opened = {}
        try:
            for iid, (path, sig, digest) in members.items():
                file = stack.enter_context(_open(path, remove=iid in removal))
                _verify(file, path, sig, digest)
                opened[iid] = file
        except (OSError, RuntimeError) as ex:
            raise Changed("文件已变化或被占用，请重新扫描") from ex

        trash.mkdir(parents=True, exist_ok=True)
        if trash.resolve(strict=True) != trash:
            raise OSError("回收站目录含重定向，已取消移动")
        volume = trash.stat().st_dev
        journal = trash / ("dupe-" + secrets.token_hex(12) + ".json")
        entries = {}
        moves = {}
        for iid in remove_ids:
            path, sig, digest = members[iid]
            key = secrets.token_hex(16)
            dest = trash / (key + path.suffix)
            # 跨卷时先复制并校验，原件只在原卷按句柄改名。索引提交前保留两份。
            tmp = dest if _same_volume(sig, volume) else path.with_name(".cmv-" + key + ".part")
            entries[key] = {"name": path.name, "orig": str(path), "t": int(time.time()),
                            "size": sig[2], "stored": dest.name, "sha256": digest.hex()}
            moves[iid] = tmp, dest
        with journal.open("x", encoding="utf-8") as out:
            json.dump({"entries": entries, "staging": {str(members[i][0]): str(t)
                       for i, (t, _) in moves.items()}}, out, ensure_ascii=False)
            out.flush()
            os.fsync(out.fileno())

        def report(path, ex):
            recovery.append({"path": str(path), "journal": str(journal), "error": str(ex)})

        staged, copies = [], {}
        try:
            for iid, (tmp, dest) in moves.items():
                path, sig, digest = members[iid]
                file = opened[iid]
                if tmp != dest:
                    copy = stack.enter_context(_open(dest, create=True))
                    copies[iid] = copy
                    file.seek(0)
                    shutil.copyfileobj(file, copy)
                    os.fsync(copy.fileno())
                    _verify(copy, dest, signature(os.fstat(copy.fileno())), digest)
                    _verify(file, path, sig, digest)
                _rename(file, tmp)
                staged.append(iid)
            # 登记前重读幸存副本和实际落点，不能让暂存替代最后的内容核对。
            for iid, (path, sig, digest) in members.items():
                _verify(opened[iid], moves[iid][0] if iid in moves else path, sig, digest)
                if iid in moves and os.path.lexists(path):
                    raise Changed("原路径已被新文件占用")
                if iid in copies:
                    copy = copies[iid]
                    _verify(copy, moves[iid][1], signature(os.fstat(copy.fileno())), digest)
            yield entries
        except BaseException:
            for iid in reversed(staged):
                orig, tmp = members[iid][0], moves[iid][0]
                try:
                    restored = rollback_move(tmp, orig, move=lambda _, dst: _rename(opened[iid], dst))
                    if restored != orig:
                        report(restored, "原名已占用，已另名恢复")
                except OSError as ex:
                    report(tmp, ex)
                    # 在原卷回滚失败时保留跨卷副本。
                    copies.pop(iid, None)
            for iid, copy in copies.items():
                try:
                    _discard(copy)
                except OSError as ex:
                    report(moves[iid][1], ex)
            raise
        else:
            for iid in copies:
                try:
                    _discard(opened[iid])
                except OSError as ex:
                    report(moves[iid][0], ex)
        finally:
            if not recovery:
                try:
                    journal.unlink()
                except OSError as ex:
                    report(journal, ex)
