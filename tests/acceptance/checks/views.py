"""P2-05、07。用真实 POST、持久化标签和实际网格作为判据。"""
import json
import threading
import time
from unittest.mock import patch
from urllib.parse import urlsplit


def _wait(page, event):
    end = time.monotonic() + 5
    while not event.is_set():
        if time.monotonic() > end:
            raise RuntimeError("未到达标签请求等待点")
        page.wait_for_timeout(25)


def tag_target(page, server, root):
    old = server.tags_remove
    ready, resume, returned = (threading.Event() for _ in range(3))

    def delay(*args, **kwargs):
        result = old(*args, **kwargs)
        ready.set()
        if not resume.wait(18):
            raise RuntimeError("标签等待超时")
        returned.set()
        return result

    with patch.object(server, "tags_remove", delay):
        try:
            page.locator('#grid .card[data-p$="A.png"]').click()
            page.wait_for_selector("#lb.on")
            page.locator('#tagPanel .tagchip[data-t="old"]').hover()
            page.click("#tagPanel .tagchip .x")
            _wait(page, ready)
            page.keyboard.press("ArrowRight")
            suggestion = page.locator('#tagSugRow .sug:text("赛博")').first
            suggestion.wait_for()
            if page.inner_text("#lbName") != "B.png":
                raise RuntimeError("第二张图未就绪")
        finally:
            resume.set()
        _wait(page, returned)
        page.wait_for_timeout(500)
        if not suggestion.is_visible():
            raise AssertionError("迟到回调导致 B 的标签建议消失")
        with page.expect_response(lambda r: r.request.method == "POST"
                                  and urlsplit(r.url).path == "/api/tags") as response:
            suggestion.click()
        reply = response.value
        if not reply.ok or reply.json().get("error"):
            raise RuntimeError("标签写入请求失败")
        req = reply.request.post_data_json
        if req.get("op") != "add" or req.get("tag") != "风格/赛博":
            raise RuntimeError("未取得预期标签操作")
        tags = json.loads(server.TAGS_FILE.read_text("utf-8"))
        if req.get("path") != str(root / "B.png") or tags != {str(root / "B.png"): ["风格/赛博"]}:
            actual = [p.name for p in root.glob("*.png") if str(p) in tags]
            raise AssertionError(f"在 B 点击建议后，实际写入 {actual}")


def run(page, server, root, case):
    if case == "tag_target":
        return tag_target(page, server, root)
    selector, check = {
        "scope_fav": ('#favNav [data-cat="*"]', "favMode"),
        "scope_recent": ('#libNav [data-k="recent"]', "libMode==='recent'"),
        "scope_marked": ('#libNav [data-k="marked"]', "libMode==='marked'"),
    }[case]
    page.click(selector)
    page.wait_for_function(f"({check}) && S.view.length===1 && S.view[0].name==='A.png'")
    with page.expect_response(lambda r: urlsplit(r.url).path == "/api/search") as response:
        page.fill("#q", "nature")
    if not response.value.ok or response.value.json().get("building"):
        raise RuntimeError("提示词搜索未稳定返回")
    page.wait_for_function("document.querySelector('#count').textContent.includes('命中')")
    names = page.evaluate("S.view.map(x=>x.name)")
    if names != ["A.png"] or not page.evaluate(check):
        raise AssertionError(f"当前视图仅有 A，搜索共有词后显示 {names}")
