"""只使用临时数据目录。扫描用确定性的虚拟评分，不需要下载模型。"""
from http.client import HTTPConnection
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import time
from types import SimpleNamespace
from unittest.mock import patch

from PIL import Image


def _entry(path, model, score):
    st = path.stat()
    return {"m": int(st.st_mtime), "s": st.st_size, "md": model, "sc": score, "tp": "neutral"}


def migration(s, root):
    other = root.parent / "other"
    other.mkdir()
    a, b = root / "img.bmp", other / "img.bmp"
    for image, color in ((a, "green"), (b, "blue")):
        Image.new("RGB", (32, 32), color).save(image)
    if a.stat().st_size != b.stat().st_size or a.read_bytes() == b.read_bytes():
        raise RuntimeError("缺少同名等长异图")
    s.set_fav(str(a), on=True)
    s.tags_add(str(a), "audit")
    s.mark_set(str(a), "review")
    s.recent_add(str(a), "preview")
    s.set_nsfw_manual(str(a), "sfw")
    tables = [s.FAV_FILE, s.TAGS_FILE, s.MARKS_FILE, s.RECENT_FILE, s.NSFW_MANUAL_FILE]
    original = {p: json.loads(p.read_text("utf-8")) for p in tables}
    if not all(original.values()):
        raise RuntimeError("未成功预置五份用户数据")
    model = s.load_nsfw_model()
    if not s._save_nsfw_cache({str(a): _entry(a, model, .18)}, str(root), model):
        raise RuntimeError("写入临时评分失败")

    # 走真实的统计请求。将该请求新建的后台任务等到收尾再读盘。
    s.STATE["root"] = str(other)
    initial = set(threading.enumerate())
    with s.QuietServer(("127.0.0.1", 0), s.Handler) as http:
        worker = threading.Thread(target=http.handle_request, daemon=True)
        http.timeout = 6
        worker.start()
        conn = HTTPConnection("127.0.0.1", http.server_port, timeout=10)
        try:
            conn.request("GET", "/api/stats", headers={"Sec-Fetch-Site": "same-origin", "Connection": "close"})
            resp = conn.getresponse()
            if resp.status != 200 or not isinstance(json.loads(resp.read()), dict):
                raise RuntimeError(f"统计接口异常 HTTP {resp.status}")
        finally:
            conn.close()
            worker.join(7)
    deadline = time.monotonic() + 8
    while True:
        pending = set(threading.enumerate()) - initial
        if not pending:
            break
        if time.monotonic() >= deadline:
            raise RuntimeError("统计任务未结束，无法断言迁移结果")
        for task in pending:
            task.join(.05)
    changed = [p.name for p in tables if not p.is_file() or json.loads(p.read_text("utf-8")) != original[p]]
    copied = str(b) in s._load_nsfw_cache(str(other), model)[0]
    if changed or copied or not a.exists() or not b.exists():
        raise AssertionError(f"查看另一图库后改写 {changed}，异图继承旧评分={copied}")


def interrupted(s, root):
    for i in range(1, 5):
        Image.new("RGB", (32, 32), "orange").save(root / f"{i}.bmp")
    with os.scandir(root) as files:
        order = [Path(f.path) for f in files]
    model = s.load_nsfw_model()
    old = {str(f): _entry(f, model, .99) for f in order[1:]}
    if not s._save_nsfw_cache(old, str(root), model):
        raise RuntimeError("无法预置历史评分")
    other = root.parent / "switched"
    other.mkdir()
    calls = []

    def predict(path, *args, **kwargs):
        calls.append(Path(path))
        if len(calls) == 1:
            s.STATE["root"] = str(other)
            s.NSFW_GEN[0] += 1
        return {"sc": .18, "top": "neutral"}

    with patch.object(s, "NSFW_ENGINE", SimpleNamespace(warm=lambda m: True, predict=predict)):
        s._nsfw_builder(str(root), model)
        if calls != [order[0]]:
            raise RuntimeError("未在首张新图完成时中断检测")
        saved = s._load_nsfw_cache(str(root), model)[0]
        lost = [Path(k).name for k in old if saved.get(k, {}).get("sc") != .99]
        if lost:
            raise AssertionError(f"中断扫描丢失仍有效的评分 {lost}")
        s.STATE["root"] = str(root)
        s.NSFW_GEN[0] += 1
        s._nsfw_builder(str(root), model)
        final = s._load_nsfw_cache(str(root), model)[0]
        if set(final) != set(map(str, order)) or any(final[k].get("sc") != .99 for k in old):
            raise AssertionError("续扫后 4 张评分未全部恢复")


def portable(s, root):
    app = s.PORTABLE_FLAG.parent
    moved = root.parent / "moved"
    if app.resolve() != root.parent / "app" or moved.exists() or s.DATA_MODE != "user":
        raise RuntimeError("测试必须从临时的用户数据模式开始")
    s.datadir_switch("portable", True)
    deadline = time.monotonic() + 10
    while s.datadir_status()["state"] == "running" and time.monotonic() < deadline:
        time.sleep(.03)
    status = s.datadir_status()
    if status["state"] != "done" or status["result"]["migrated"]["failed"]:
        raise RuntimeError(f"切换便携模式未成功 {status}")
    app.rename(moved)
    dest = moved / "cmv-data"
    if json.loads((dest / "settings.json").read_text("utf-8")).get("fixture") != "fixture-v1":
        raise RuntimeError("迁移后临时设置不存在")
    code = ("import server as s,json; print(json.dumps([str(s.DATA_DIR),"
            "s.load_settings().get('fixture')]))")
    env = dict(os.environ)
    env.pop("CMV_EXE_DIR", None)
    result = subprocess.check_output(
        [sys.executable, "-B", "-X", "utf8", "-c", code, "--app-dir", str(moved)],
        cwd=Path(s.__file__).resolve().parent, env=env, timeout=15, text=True, encoding="utf-8")
    actual, marker = json.loads(result.splitlines()[-1])
    if Path(actual).resolve() != dest.resolve() or marker != "fixture-v1":
        raise AssertionError(f"便携目录移动后仍读取 {Path(actual).parent.name}/cmv-data，设置标志={marker}")


def run(server, root, case):
    {"root_migration": migration, "interrupted_cache": interrupted,
     "portable_move": portable}[case](server, root)
