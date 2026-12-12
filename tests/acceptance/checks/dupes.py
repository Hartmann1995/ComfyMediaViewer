"""P1-01：查重后保留项或待删项变化时，验证磁盘实况与删除响应。"""

import json
import re
import time
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image


_REPLACE = {"dupe_changed": "C.png", "dupe_keeper_changed": "A.png", "dupe_normal": None}
_DELETE = {"/api/delete", "/api/dupes/delete"}
_STALE = re.compile(r"changed|stale|mismatch|modified|已变|发生变化|不再重复|重新扫描|已失效", re.I)


def _submit(page, changed):
    """只承认有明确原因的拦截。无响应、超时、服务故障均不得作为通过。"""
    responses = []
    requests = []

    def deleting(req):
        return req.method == "POST" and urlsplit(req.url).path in _DELETE

    def sent(req):
        if deleting(req):
            requests.append(req)

    def received(res):
        if deleting(res.request):
            responses.append(res)

    page.on("request", sent)
    page.on("response", received)
    try:
        button = page.locator("#dDelAll")
        confirm = page.locator("#catInputBox .ok")
        if button.is_enabled():
            button.click()
        confirmed = False
        deadline = time.monotonic() + 8
        while not responses and time.monotonic() < deadline:
            if not confirmed and confirm.is_visible() and confirm.is_enabled():
                confirm.click()
                confirmed = True
            elif changed and not requests and _STALE.search(page.locator("body").inner_text()):
                # 仅接受已明确提示且没有可继续提交的确认按钮。
                if not confirm.is_visible() or not confirm.is_enabled():
                    return None, {}
            page.wait_for_timeout(50)
        if not responses:
            raise RuntimeError("未收到查重删除响应，也没有明确的文件变更拦截提示")
        response = responses[0]
        result = response.json()
        if not isinstance(result, dict) or response.status not in (200, 409, 412):
            raise RuntimeError(f"查重删除响应异常 HTTP {response.status} {result}")
        if len(requests) != 1 or (not confirmed and not changed):
            raise RuntimeError("删除提交次数或确认流程异常")
        return response.status, result
    finally:
        page.remove_listener("request", sent)
        page.remove_listener("response", received)


def run(page, server, root, case):
    replace = _REPLACE[case]
    root = root.resolve()
    files = {name: root / name for name in ("A.png", "B.png", "C.png")}
    if (urlsplit(page.url).hostname not in ("127.0.0.1", "localhost")
            or Path(server.STATE["root"]).resolve() != root
            or server.DATA_DIR.resolve().parent != root.parent
            or server.TRASH_DIR.resolve() != server.DATA_DIR.resolve() / "trash"
            or server.load_delete_mode() != "app" or server.load_trash(strict=True)
            or set(root.iterdir()) != set(files.values())
            or any(p.resolve() != p or p.stat().st_nlink != 1 for p in files.values())):
        raise RuntimeError("需要独立的三图临时图库和空的应用内回收站")

    if files["A.png"].read_bytes() != files["C.png"].read_bytes() or (
            files["A.png"].read_bytes() == files["B.png"].read_bytes()):
        raise RuntimeError("测试前 A 与 C 必须完全相同，B 必须为不同内容")
    for selector in ("#btnSettings", "#tabData", "#setDupes", "#dGo"):
        page.click(selector)
    page.locator(".dupGroup").first.wait_for()
    pending = page.locator(".dupItem:not(.keep) .dn").all_text_contents()
    if pending != ["C.png"] or not page.locator("#dDelAll").is_enabled():
        raise RuntimeError(f"扫描必须只选中 C.png 待删，实际为 {pending}")
    if replace:
        Image.new("RGB", (96, 96), "green").save(files[replace])
    expected = {name: path.read_bytes() for name, path in files.items()}
    original = expected["C.png"]
    if not replace:
        del expected["C.png"]

    status, result = _submit(page, bool(replace))
    actual = {p.name: p.read_bytes() for p in root.iterdir() if p.is_file()}
    trash = server.load_trash(strict=True)
    if replace:
        if actual != expected or trash or any(server.TRASH_DIR.glob("*.png")):
            raise AssertionError(f"覆盖 {replace} 后仍改动了图库，现存 {sorted(actual)}，回收站 {len(trash)} 项")
        if status is not None:
            reason = json.dumps([result.get(k) for k in ("skipped", "reason", "code", "error", "message")],
                                ensure_ascii=False)
            if (result.get("deleted", 0) != 0 or result.get("deleted_paths")
                    or not _STALE.search(reason)
                    or (status == 200 and not result.get("skipped"))):
                raise RuntimeError(f"未确认后端因文件变更跳过整组，响应为 {result}")
        return f"覆盖 {replace} 后三张图内容均保留，回收站为空"

    if status != 200 or result.get("ok") is False or result.get("failed") or result.get("error"):
        raise RuntimeError(f"正常删除请求失败 {result}")
    if actual != expected or len(trash) != 1:
        raise AssertionError(f"正常删除必须只移走 C.png，现存 {sorted(actual)}，回收站 {len(trash)} 项")
    paths = [Path(p) for p in result.get("deleted_paths", [])]
    if ("deleted_paths" in result and paths != [files["C.png"]]) or result.get("deleted", len(paths)) != 1:
        raise AssertionError(f"删除回执与 C.png 不一致 {result}")
    key, entry = next(iter(trash.items()))
    stored = server._trash_stored_path(key, entry)
    if Path(entry["orig"]) != files["C.png"] or not stored or stored.read_bytes() != original:
        raise AssertionError("回收站中的原始路径或文件内容与 C.png 不符")
    return "仅 C.png 移入应用内回收站，A.png 和 B.png 内容不变"
