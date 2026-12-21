"""Portable data location selection and verified file copying."""
import ctypes
import hashlib
import json
import os
from pathlib import Path
import secrets
import shutil
import stat
import sys
import tempfile
import time

from root_migration import TABLES

CRITICAL = ("settings.json", *TABLES)
CANCELED_EXIT_CODE = 42


def _digest(path):
    result = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            result.update(chunk)
    return result.digest()


def _summary(path):
    count, size, last = 0, 0, 0
    try:
        for folder in (path, path / "trash"):
            if not folder.is_dir():
                continue
            for file in folder.iterdir():
                if (folder == path and file.name not in CRITICAL) or not file.is_file():
                    continue
                st = file.stat()
                count += 1
                size += st.st_size
                last = max(last, st.st_mtime)
    except OSError:
        return True, f"{path}\n无法完整读取"
    modified = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(last)) if last else "无记录"
    return bool(count), f"{path}\n用户数据及回收站共 {count} 个文件，{size:,} 字节，最近修改 {modified}"


def _ask(text, can_keep):
    if os.name != "nt":
        raise RuntimeError(text)
    # 命名事件只存在于对话框打开期间，桌面壳据此暂停后端启动倒计时。
    marker = os.environ.get("CMV_PORTABLE_PROMPT")
    event = None
    if marker:
        create = ctypes.windll.kernel32.CreateEventW
        create.restype = ctypes.c_void_p
        event = create(None, True, True, marker)
    try:
        # IDYES = use the copy alongside the program, IDNO = keep the configured path.
        return ctypes.windll.user32.MessageBoxW(None, text, "选择便携数据目录",
                                                0x30 | (0x103 if can_keep else 0x101))
    finally:
        if event:
            ctypes.windll.kernel32.CloseHandle(ctypes.c_void_p(event))


def write_flag(flag, config):
    """Preserve original bytes even when switching back to the per-user directory."""
    if flag.is_file():
        backup = flag.with_name(f"{flag.name}.{time.time_ns()}.bak")
        shutil.copy2(flag, backup)
        if backup.read_bytes() != flag.read_bytes():
            raise OSError("旧便携标记备份校验失败")
    if config is None:
        flag.unlink(missing_ok=True)
        return
    tmp = flag.with_name(flag.name + "." + secrets.token_hex(8) + ".tmp")
    try:
        with tmp.open("x", encoding="utf-8") as out:
            json.dump(config, out, ensure_ascii=False)
            out.flush()
            os.fsync(out.fileno())
        tmp.replace(flag)
    finally:
        tmp.unlink(missing_ok=True)


def select(flag, configured, default, ask=_ask):
    """Never infer a moved default from the last component of an absolute path."""
    if configured == default:
        return default
    cfg = json.loads(flag.read_text("utf-8"))
    available = configured.is_dir()
    if available and (not default.is_dir() or cfg.get("selected_for") == str(flag.parent)):
        return configured
    new_data, new_info = _summary(default)
    if available and not new_data:
        return configured
    _, old_info = _summary(configured)
    text = (f"标记中的位置{'（不可用）' if not available else ''}\n{old_info}\n\n"
            f"程序旁的位置\n{new_info}\n\n两处数据不会自动合并。")
    text += ("\n选「是」使用程序旁的数据，选「否」沿用标记中的位置，选「取消」退出。"
             if available else "\n选「确定」使用程序旁的位置，选「取消」退出并检查原位置。")
    answer = ask(text, available)
    if answer == (6 if available else 1):
        write_flag(flag, dict(cfg, dir=default.name))
        return default
    if answer == 7 and available:
        write_flag(flag, dict(cfg, selected_for=str(flag.parent)))
        return configured
    try:
        sys.stderr.write("已取消便携目录选择，原数据未改动\n")
    except Exception:
        pass
    raise SystemExit(CANCELED_EXIT_CODE)


def _regular(path):
    try:
        st = path.lstat()
    except FileNotFoundError:
        return False
    if not stat.S_ISREG(st.st_mode):
        raise OSError(f"数据项不是普通文件：{path}")
    return True


def _files(root, name):
    folder = root / name
    try:
        st = folder.lstat()
    except FileNotFoundError:
        return []
    if not stat.S_ISDIR(st.st_mode) or folder.resolve() != root.resolve() / name:
        raise OSError(f"无法确认目录位置：{folder}")
    return [f for f in folder.iterdir() if not f.is_dir() and _regular(f)]


def _copy_file(src, dst, important, result):
    size = src.stat().st_size
    exists = _regular(dst)
    if exists and size == dst.stat().st_size:
        if (_digest(src) == _digest(dst) if important else src.stat().st_mtime_ns == dst.stat().st_mtime_ns):
            result["skipped"] += 1
            return
    dst.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dst.parent, delete=False, suffix=".tmp") as f:
        tmp = Path(f.name)
    try:
        shutil.copy2(src, tmp)
        if important and _digest(src) != _digest(tmp):
            raise OSError(f"目标校验失败：{src.name}")
        if exists:
            bak = dst.with_name(f"{dst.name}.cmv-conflict-{time.time_ns()}")
            shutil.copy2(dst, bak)
            if important and _digest(dst) != _digest(bak):
                raise OSError(f"同名文件备份校验失败：{dst.name}")
            result["conflicts"] += 1
        tmp.replace(dst)
        result["files"] += 1
        result["bytes"] += size
    finally:
        tmp.unlink(missing_ok=True)


def copy_data(src, dst, files, subdirs):
    result = dict(files=0, skipped=0, bytes=0, conflicts=0, failed=0, critical_failed=0,
                  failed_items=[], dirs=0)

    def failure(name, ex, critical):
        result["failed"] += 1
        result["critical_failed"] += int(critical)
        if len(result["failed_items"]) < 20:
            result["failed_items"].append(dict(name=name, error=str(ex), critical=critical))

    def one(p, important):
        try:
            if _regular(p):
                _copy_file(p, dst / p.relative_to(src), important, result)
        except OSError as ex:
            failure(p.name, ex, important)

    for name in files:
        one(src / name, name in CRITICAL)
    for name in subdirs:
        try:
            if (dst / name).resolve() != dst.resolve() / name:
                raise OSError("目标子目录为链接")
            for p in _files(src, name):
                one(p, name == "trash")
            result["dirs"] += int((dst / name).is_dir())
        except OSError as ex:
            failure(name, ex, name == "trash")
    return result


def verify(src, dst):
    """Check every critical source byte and each file referenced by the trash index."""
    files = [src / name for name in CRITICAL if _regular(src / name)]
    trash = _files(src, "trash")
    files.extend(trash)
    for p in files:
        target = dst / p.relative_to(src)
        if not _regular(target) or _digest(p) != _digest(target):
            raise OSError(f"复制结果不一致：{p.name}")
    index = src / "trash" / "index.json"
    if index in trash:
        entries = json.loads(index.read_bytes())
        if not isinstance(entries, dict):
            raise ValueError("回收站索引格式异常")
        names = {p.name for p in trash if p != index}
        for key, entry in entries.items():
            if not isinstance(entry, dict):
                raise ValueError("回收站条目格式异常")
            stored = entry.get("stored")
            if not stored:
                found = key in names or any(name.startswith(key + ".") for name in names)
            else:
                found = isinstance(stored, str) and stored in names
            if not found:
                raise OSError(f"回收站条目缺少文件：{key}")
