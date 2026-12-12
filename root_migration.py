"""Preview and journal copy-only root changes. The caller owns the data and table locks."""
import hashlib
import json
import os
from pathlib import Path
import secrets
import stat
import tempfile
import time

TABLES = ("favorites.json", "tags.json", "marks.json", "recent.json", "nsfw_manual.json")
PENDING = "migration.pending.json"
BACKUPS = "migration-backups"
TTL = 900


class Changed(Exception):
    """A stale preview must never authorize a write."""


def _read(path):
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return None


def _digest(data):
    return hashlib.sha256(data).hexdigest() if data is not None else None


def _encode(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False).encode("utf-8")


def _replace(path, data):
    # Temp file and destination must be on the same volume.
    out = tempfile.NamedTemporaryFile(dir=path.parent, delete=False, suffix=".tmp")
    tmp = Path(out.name)
    try:
        with out:
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def _key(path):
    return os.path.normcase(os.path.normpath(path))


def _stamp(st):
    return (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, getattr(st, "st_birthtime_ns", 0))


def _identity(path, root, data_dir, *, hash_file):
    """Return None only for unavailable paths. Changed/unsafe paths cannot be confirmed."""
    p = Path(path)
    try:
        target = p.resolve(strict=True)
        if (not target.is_relative_to(root) or target.is_relative_to(data_dir)
                or target != p or not target.is_file()):
            raise Changed(f"路径已变化或越界，请重新预览：{p}")
        st = target.stat()
        stamp = _stamp(st)
        if not hash_file:
            return stamp
        with target.open("rb") as f:
            if stamp != _stamp(os.fstat(f.fileno())) or not stat.S_ISREG(st.st_mode):
                raise Changed(f"文件已变化：{p}")
            digest = hashlib.sha256()
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                digest.update(chunk)
            if stamp != _stamp(os.fstat(f.fileno())) or stamp != _stamp(target.stat()):
                raise Changed(f"文件已变化：{p}")
        return stamp, digest.digest()
    except (FileNotFoundError, PermissionError, NotADirectoryError):
        return None


def _tables(raw):
    result = {}
    for name, data in raw.items():
        kind = list if name == "recent.json" else dict
        table = json.loads(data) if data is not None else kind()
        if not isinstance(table, kind):
            raise ValueError(f"{name} 格式异常，已停止迁移")
        result[name] = table
    return result


def _paths(table):
    if isinstance(table, list):
        return (e["path"] for e in table if isinstance(e, dict) and isinstance(e.get("path"), str))
    return iter(table)


def snapshot(directory):
    return {name: _read(directory / name) for name in TABLES}


def _checksums(raw):
    return {k: _digest(v) for k, v in raw.items()}


def preview(directory, roots, old, raw, map_path, extensions):
    root, generation = roots
    if not old or not Path(old).is_absolute() or not root or Path(old).parent == Path(old):
        raise ValueError("请先设置当前图库并输入旧图库完整路径")
    old = os.path.normpath(old)
    if _key(old) == _key(root):
        raise ValueError("新旧路径相同，无需迁移")
    data = _tables(raw)
    # Keep the actual source keys. A path can be spelled differently in each table.
    records = {}
    occupied = {}
    for name, table in data.items():
        occupied[name] = set()
        for path in _paths(table):
            occupied[name].add(_key(path))
            new = map_path(path, old, root)
            if not new or Path(new).suffix.lower() not in extensions:
                continue
            row = records.setdefault(_key(new), {"source": path, "target": new, "keys": {}})
            row["keys"].setdefault(name, path)

    rows = {}
    counts = dict(same=0, different=0, unverified=0, unavailable=0, conflicts=0)
    for entry in records.values():
        src, dest, keys = entry["source"], entry["target"], entry["keys"]
        conflicts = [name for name in keys if _key(dest) in occupied[name]]
        before = _identity(src, old, directory, hash_file=True)
        after = _identity(dest, root, directory, hash_file=True)
        if after is not None:
            # Windows 目录项的真实大小写可能与旧路径不同。各表按显示路径精确取值。
            entry["target"] = str(Path(dest).resolve(strict=True))
        if after is None:
            state = "unavailable"
        elif before is None:
            state = "unverified"
        else:
            state = "same" if before[1] == after[1] else "different"
        counts[state] += 1
        counts["conflicts"] += len(conflicts)
        item_id = secrets.token_hex(12)
        rows[item_id] = dict(entry, item_id=item_id, state=state, conflicts=conflicts,
                             selectable=state in ("same", "unverified") and len(keys) > len(conflicts),
                             fingerprints=(before, after))
    return dict(root=root, generation=generation, old=old, digests=_checksums(raw),
                rows=rows, counts=counts, expires=time.monotonic() + TTL)


def selection(plan, request):
    ids = request.get("items")
    confirmed = request.get("confirm_unverified", [])
    if (not isinstance(ids, list) or not ids or not isinstance(confirmed, list)
            or not all(isinstance(k, str) for k in ids + confirmed)
            or len(set(ids)) != len(ids) or len(set(confirmed)) != len(confirmed)
            or any(not plan["rows"].get(k, {}).get("selectable") for k in ids)):
        raise ValueError("请选择有效且不重复的条目")
    items = [plan["rows"][k] for k in ids]
    if set(confirmed) != {item["item_id"] for item in items if item["state"] == "unverified"}:
        raise ValueError("旧文件无法核实，请逐项确认复制标注")
    return items


def check(plan, items, directory, roots, *, hash_files):
    if time.monotonic() >= plan["expires"] or roots != (plan["root"], plan["generation"]):
        raise Changed("预览已过期或图库已切换，请重新预览")
    for item in items:
        for key, root, expected in zip(("source", "target"), (plan["old"], plan["root"]),
                                       item["fingerprints"]):
            actual = _identity(item[key], root, directory, hash_file=hash_files)
            if actual != (expected if hash_files or expected is None else expected[0]):
                raise Changed(f"文件已变化，请重新预览：{item[key]}")


def _updates(raw, items):
    data = _tables(raw)
    recent = {}
    for row in data["recent.json"]:
        if isinstance(row, dict) and isinstance(row.get("path"), str):
            recent.setdefault(row["path"], row)
    changed = set()
    for item in items:
        for name, source in item["keys"].items():
            if name in item["conflicts"]:
                continue
            target = item["target"]
            table = data[name]
            if name == "recent.json":
                table.append(dict(recent[source], path=target))
            else:
                table[target] = table[source]
            changed.add(name)
    return {k: _encode(data[k]) if k in changed else v for k, v in raw.items()}


def recover(directory):
    """Idempotent rollback. Stop before touching anything if a user edited any table."""
    pending = directory / PENDING
    pointer = _read(pending)
    if pointer is None:
        return False
    folder = directory / BACKUPS
    try:
        token = pointer.decode("ascii")
        if len(token) != 32 or any(c not in "0123456789abcdef" for c in token):
            raise ValueError("事务标识损坏")
        folder = folder / token
        manifest = folder / "manifest.json"
        tx = json.loads(manifest.read_bytes())
        if tx["state"] == "prepared":
            before, after = tx["before"], tx["after"]
            backups = snapshot(folder)
            current = _checksums(snapshot(directory))
            if _checksums(backups) != before:
                raise ValueError("原表备份校验失败")
            conflict = [n for n in TABLES if current[n] not in (before[n], after[n])]
            if conflict:
                raise ValueError("存在后续编辑：" + "、".join(conflict))
            for name in reversed(TABLES):
                if current[name] == before[name]:
                    continue
                if _digest(_read(directory / name)) != after[name]:
                    raise ValueError(f"{name} 已有后续编辑")
                if backups[name] is None:
                    (directory / name).unlink()
                else:
                    _replace(directory / name, backups[name])
            if _checksums(snapshot(directory)) != before:
                raise ValueError("恢复后校验失败")
            _replace(manifest, _encode(dict(tx, state="rolled_back")))
        elif tx["state"] not in ("committed", "rolled_back"):
            raise ValueError("事务状态异常")
        pending.unlink()
        return True
    except (OSError, ValueError, TypeError, KeyError) as ex:
        raise Changed(f"已暂停数据写入，请检查 {folder} 和原表：{ex}") from ex


def commit(directory, plan, items):
    raw = snapshot(directory)
    if _checksums(raw) != plan["digests"]:
        raise Changed("收藏、标签、标记、最近使用或人工纠正已变化，请重新预览")
    updated = _updates(raw, items)
    token = secrets.token_hex(16)
    folder = directory / BACKUPS / token
    folder.mkdir(parents=True)
    for name, blob in raw.items():
        if blob is not None:
            _replace(folder / name, blob)
    if _checksums(snapshot(folder)) != plan["digests"]:
        raise Changed(f"备份校验失败：{folder}")
    tx = dict(state="prepared", before=plan["digests"], after=_checksums(updated),
              root=plan["root"], old=plan["old"], operations=[
                  {k: v for k, v in i.items() if k != "fingerprints"} for i in items])
    manifest = folder / "manifest.json"
    pending = directory / PENDING
    _replace(manifest, _encode(tx))
    _replace(pending, token.encode("ascii"))
    try:
        for name in TABLES:
            if raw[name] != updated[name]:
                if _read(directory / name) != raw[name]:
                    raise Changed(f"{name} 已变化，请重新预览")
                _replace(directory / name, updated[name])
        if _checksums(snapshot(directory)) != tx["after"]:
            raise Changed("写入校验失败")
        _replace(manifest, _encode(dict(tx, state="committed")))
    except Exception:
        recover(directory)
        raise
    try:
        pending.unlink()
    except OSError:
        pass  # Committed. Next lock acquisition only needs to clear the pointer.
    return str(folder)
