"""只在可信源码副本上执行。每例使用全新的临时数据、独立 Python 进程和本机端口。"""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import importlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import traceback

HERE = Path(__file__).resolve().parent
CASES = {
    "dupe_normal":        ("01", "dupes"),
    "dupe_changed":       ("01", "dupes"),
    "dupe_keeper_changed":("01", "dupes"),
    "viewer_target":      ("02", "search"),
    "root_migration":     ("03", "storage"),
    "batch_visibility":   ("04", "search"),
    "tag_target":         ("05", "views"),
    "clear_search":       ("06", "search"),
    "scope_fav":          ("07", "views"),
    "scope_recent":       ("07", "views"),
    "scope_marked":       ("07", "views"),
    "interrupted_cache":  ("08", "storage"),
    "portable_move":      ("09", "storage"),
    "model_switch":       ("10", "parser"),
    "integer_steps":      ("11", "parser"),
    "prompt_switch":      ("12", "parser"),
    "scale_output":       ("13", "parser"),
}
WEB = {"dupes", "search", "views"}


def make_gallery(s, root, case):
    from PIL import Image
    from PIL.PngImagePlugin import PngInfo

    def make(name, color, word):
        meta = PngInfo()
        meta.add_text("parameters", word + " nature\nNegative prompt: empty\n"
                      "Steps: 20, Sampler: Euler, CFG scale: 6, Seed: 42, Size: 96x96, Model: demo")
        Image.new("RGB", (96, 96), color).save(root / name, pnginfo=meta)

    make("A.png", "red", "apple")
    make("B.png", "blue", "cyberpunk" if case == "tag_target" else "banana")
    shutil.copy2(root / "A.png", root / "C.png")
    now = int(time.time())
    for n, name in enumerate(("A.png", "B.png", "C.png"), 1):
        os.utime(root / name, (now - 10*n,)*2)
    a = str(root / "A.png")
    if case == "tag_target":
        s.tags_add(a, "old")
    if case == "scope_fav":
        s.set_fav(a, on=True)
    if case == "scope_recent":
        s.recent_add(a, "preview")
    if case == "scope_marked":
        s.mark_set(a, "review")
    s.ensure_index()
    t = s.IDX_THREAD[0]
    if t:
        t.join(12)
    if s.IDX["building"] or len(s.IDX["map"]) != 3:
        raise RuntimeError("临时图库索引未正确建立")


@contextmanager
def open_page(s, root, case):
    from playwright.sync_api import sync_playwright
    make_gallery(s, root, case)
    http = s.QuietServer(("127.0.0.1", 0), s.Handler)
    url = "http://127.0.0.1:%d/" % http.server_port
    worker = threading.Thread(target=http.serve_forever, kwargs={"poll_interval": 0.1}, daemon=True)
    worker.start()
    blocked, errors = [], []

    def guard(route):
        req = route.request
        if not req.url.startswith(url):
            route.abort()
            return
        path = req.url[len(url):].split("?")[0]
        if req.method == "POST" and path in ("api/delete", "api/dupes/delete"):
            if not case.startswith("dupe_") or s.load_delete_mode() != "app":
                blocked.append(path)
                route.abort()
                return
            payload = req.post_data_json
            if not isinstance(payload, dict) or payload.get("mode", "app") != "app":
                blocked.append(path)
                route.abort()
                return
        route.continue_()

    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel="msedge", headless=True, timeout=20000,
                                         args=["--disable-background-networking"])
            try:
                page = browser.new_page(viewport={"width": 1450, "height": 900}, service_workers="block")
                page.set_default_timeout(6000)
                page.route("**/*", guard)
                page.on("pageerror", lambda exc: errors.append(str(exc)))
                page.goto(url, wait_until="domcontentloaded")
                page.wait_for_function("S.view.map(x=>x.name).join(',')==='A.png,B.png,C.png'")
                page.locator("#grid .card[data-p]").first.wait_for()
                page.wait_for_timeout(350)
                if Path(page.evaluate("S.root")).resolve() != root:
                    raise RuntimeError("页面根目录与临时图库不符")
                try:
                    yield page
                finally:
                    if blocked or errors:
                        raise RuntimeError(f"存在被拦截的删除或页面异常 {blocked} {errors}")
            finally:
                browser.close()
    finally:
        http.shutdown()
        worker.join(3)
        http.server_close()


def execute(repo, case, base):
    _, module = CASES[case]
    sys.path.insert(0, str(HERE))
    test = importlib.import_module("checks." + module)
    sys.path.insert(0, str(repo))
    app = base / "app"
    app.mkdir()
    if case != "portable_move":
        (app / "portable.flag").write_text("{}", encoding="utf-8")
    import server as s
    if Path(s.__file__).resolve() != (repo / "server.py").resolve():
        raise RuntimeError("导入的后端与指定仓库不符")
    for path in (s.DATA_DIR, s.TRASH_DIR, s.PORTABLE_FLAG, s.SETTINGS_FILE, s.NSFW_DIR):
        if not Path(path).resolve().is_relative_to(base):
            raise RuntimeError("临时目录隔离失败，停止测试")
    root = (app if module in WEB else base) / "gallery"
    root.mkdir()
    s.DATA_DIR.mkdir(exist_ok=True, parents=True)
    if not s.save_settings({"delete_mode": "app", "nsfw_enabled": False, "fixture": "fixture-v1"}):
        raise RuntimeError("写入临时设置失败")
    s.STATE["root"] = str(root)
    if s.load_delete_mode() != "app":
        raise RuntimeError("仅允许应用内回收站")

    def block_system(*args, **kwargs):
        raise RuntimeError("禁止调用系统回收站")
    s.recycle_bin_delete = block_system
    if module in WEB:
        with open_page(s, root, case) as page:
            test.run(page, s, root, case)
    else:
        test.run(s, root, case)


def run_child(repo, case):
    with tempfile.TemporaryDirectory(prefix="cmv-check-") as tmp:
        base = Path(tmp).resolve()
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("CMV_", "PYTHONPATH"))}
        for key in ("LOCALAPPDATA", "APPDATA", "TEMP", "TMP", "LORA_MANAGER_SETTINGS_DIR"):
            p = base / key
            p.mkdir()
            env[key] = str(p)
        env["CMV_EXE_DIR"] = str(base / "app")
        cmd = [sys.executable, "-B", "-X", "utf8", str(HERE / "verify.py"),
               "--repo", str(repo), "--worker", case]
        try:
            r = subprocess.run(cmd, cwd=base, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               timeout=70, text=True, encoding="utf-8", errors="replace")
        except subprocess.TimeoutExpired:
            return "ERROR", "子进程超时。检查本机端口、Edge 和进程启动权限"
        markers = [line for line in r.stdout.splitlines() if line.startswith("CMV_CHECK ")]
        if r.returncode == 0 and markers == ["CMV_CHECK PASS"]:
            return "PASS", ""
        if r.returncode == 1 and markers and markers[-1].startswith("CMV_CHECK FAIL "):
            return "FAIL", markers[-1][len("CMV_CHECK FAIL "):]
        return "ERROR", r.stdout.strip()[-1200:] or f"退出码 {r.returncode}"


def git_info(repo, *params):
    try:
        r = subprocess.run(["git", "-C", str(repo), *params], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=10)
        return r.stdout.strip() if not r.returncode else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", type=Path, required=True, help="含 server.py 的可信源码目录")
    ap.add_argument("--only", nargs="+", default=["all"], help="all / p1 / 01 至 13 / 用例名，可多选")
    ap.add_argument("--json", type=Path, help="可选，写入一个不存在的 JSON 结果文件")
    ap.add_argument("--worker", choices=CASES, help=argparse.SUPPRESS)
    args = ap.parse_args()
    repo = args.repo.resolve()
    if not all((repo / f).is_file() for f in ("server.py", "frontend/index.html", "nsfw.py")):
        ap.error("请用 --repo 指定含 server.py 和 frontend/index.html 的 ComfyMediaViewer 源码根目录")
    if args.worker:
        # worker 仅接受本脚本生成的空白临时目录，禁止直接复用既有用户设置。
        base = Path.cwd().resolve()
        if (not base.name.startswith("cmv-check-") or os.getenv("CMV_EXE_DIR") != str(base / "app")
                or os.getenv("LOCALAPPDATA") != str(base / "LOCALAPPDATA")):
            ap.error("请使用 --only 启动检查")
        try:
            execute(repo, args.worker, base)
        except AssertionError as e:
            print("CMV_CHECK FAIL " + " ".join(str(e).split()))
            return 1
        except Exception:
            traceback.print_exc()
            return 2
        print("CMV_CHECK PASS")
        return 0

    if args.json and args.json.exists():
        ap.error("结果文件已存在，请使用新文件名")
    chosen = {x.lower() for x in args.only}
    if chosen - {"all", "p1", *CASES, *(v[0] for v in CASES.values())}:
        ap.error("未知用例。可用 01 至 13，或 " + ", ".join(CASES))
    sha = git_info(repo, "rev-parse", "HEAD")
    dirty = git_info(repo, "status", "--porcelain")
    data = dict(time_utc=datetime.now(timezone.utc).isoformat(), sha=sha,
                dirty=None if dirty is None else bool(dirty), python=sys.version.split()[0], results=[])
    print(f"源码 {repo}   HEAD {sha or '未知'}   有修改 {data['dirty']}", flush=True)
    for name, (issue, _) in CASES.items():
        if not ({"all", name, issue} & chosen or ("p1" in chosen and int(issue) <= 4)):
            continue
        try:
            status, reason = run_child(repo, name)
        except Exception as e:
            status, reason = "ERROR", repr(e)
        data["results"].append(dict(issue=issue, case=name, status=status, detail=reason))
        print(f"{status:5} {issue} {name}  {reason}", flush=True)
    counts = {k: sum(t["status"] == k for t in data["results"]) for k in ("PASS", "FAIL", "ERROR")}
    print(counts)
    if args.json:
        with args.json.open("x", encoding="utf-8") as out:
            json.dump(data, out, ensure_ascii=False, indent=2)
    return 2 if counts["ERROR"] else 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())
