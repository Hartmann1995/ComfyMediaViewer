"""真实搜索和增量索引，只控制返回顺序。删除对话框只点取消。"""

import os
import re
import threading
import time
from unittest.mock import patch
from urllib.parse import urlsplit


def _arrived(page, event):
    end = time.monotonic() + 5
    while not event.is_set():
        if time.monotonic() > end:
            raise RuntimeError("未进入预期的后台等待点，无法验收")
        page.wait_for_timeout(25)


def _dialog(page, button):
    if not page.locator(button).is_enabled():
        return ""
    page.click(button)
    text = page.inner_text("#catInputBox")
    page.click("#catInputBox .cancel")
    return " ".join(text.split())


def _delayed(page, server, clear):
    ready, release, finished = (threading.Event() for _ in range(3))
    search = server.search_index
    names = []
    settled = threading.Event()
    failures = []

    def on_done(req):
        if urlsplit(req.url).path == "/api/search" and "q=banana" in req.url:
            if req.failure:
                if "ABORTED" not in req.failure:
                    failures.append(req.failure)
            elif not req.response() or not req.response().ok:
                failures.append("搜索未成功返回")
            settled.set()

    page.on("requestfinished", on_done)
    page.on("requestfailed", on_done)

    def hold(*args, **kwargs):
        result = search(*args, **kwargs)
        if (args[0] if args else kwargs.get("q")) == "banana":
            names[:] = [item["name"] for item in result["results"]]
            ready.set()
            if not release.wait(20):
                raise RuntimeError("延迟搜索响应超时")
            finished.set()
        return result

    with patch.object(server, "search_index", hold):
        try:
            page.fill("#q", "banana")
            _arrived(page, ready)
            if names != ["B.png"]:
                raise RuntimeError(f"预期搜索只命中 B，收到 {names}")
            if clear:
                page.fill("#q", "")
                page.wait_for_timeout(400)  # 等过输入防抖
            else:
                page.locator('#grid .card[data-p$="A.png"]').click()
                page.wait_for_selector("#lb.on")
                if page.inner_text("#lbName") != "A.png":
                    raise RuntimeError("等待搜索期间未能打开 A")
        finally:
            release.set()
        _arrived(page, finished)
        _arrived(page, settled)
        if failures:
            raise RuntimeError(str(failures))
        page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => r(true))))")
        if clear:
            page.wait_for_timeout(350)
            visible = page.eval_on_selector_all(
                "#grid .card[data-p]:visible", "els => els.map(e => e.dataset.p)")
            actual = sorted(os.path.basename(p) for p in visible)
            state = page.evaluate("S.view.map(x=>x.name).sort()")
            if page.input_value("#q") or actual != ["A.png", "B.png", "C.png"] or state != actual:
                raise AssertionError(f"清空关键词后旧搜索覆盖网格，实际显示 {actual}")
            return "清空后仍显示 A、B、C"

        page.wait_for_function("S.view.length === 1 && S.view[0].name === 'B.png'")
        if not page.locator("#lb.on").count():
            if not page.evaluate("S.idx === -1 && !curItem()"):
                raise AssertionError("大图已关，但操作对象仍未清除")
            return "A 已被筛出，旧大图已关闭"
        title = page.inner_text("#lbName")
        target = page.evaluate("curItem()?.name || ''")
        dialog = _dialog(page, "#btnDel")
        if title != target or (dialog and (title not in dialog or "B.png" in dialog)):
            raise AssertionError(f"大图 {title}，操作对象 {target}，确认框「{dialog}」")
        if title != "A.png":
            raise AssertionError(f"搜索返回时未经操作将大图 A 替换为 {title}")
        return "大图和操作对象均为 A"


def _batch(page, server, root):
    ready, release = threading.Event(), threading.Event()
    entry = server._index_entry

    def hold(*args, **kwargs):
        ready.set()
        if not release.wait(20):
            raise RuntimeError("增量索引等待超时")
        return entry(*args, **kwargs)

    page.click("#btnBatch")
    with patch.object(server, "_index_entry", hold):
        try:
            image = root / "B.png"
            st = image.stat()
            os.utime(image, ns=(st.st_atime_ns, st.st_mtime_ns - 2_000_000_000))
            with server.IDX_LOCK:
                server.IDX["built_at"] = 0
            server.ensure_index()
            _arrived(page, ready)
            with page.expect_response(lambda r: urlsplit(r.url).path == "/api/search") as response:
                page.fill("#q", "nature")
            data = response.value.json()
            if not data["building"] or len(data["results"]) != 3:
                raise RuntimeError("未得到增量索引中的 3 条已有结果")
            page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => r(true))))")
            page.wait_for_function("document.querySelector('#count').textContent.includes('索引')"
                                   " || document.querySelector('#grid').textContent.includes('索引')"
                                   " || document.querySelector('[aria-busy=true]')")
            cards = set(page.eval_on_selector_all(
                "#grid .card[data-p]:visible", "els => els.map(e => e.dataset.p)"))
            if page.locator("#bAll").is_visible() and page.locator("#bAll").is_enabled():
                page.click("#bAll")
            selected, hidden = page.evaluate("[[...batchSel], batchHiddenCount()]")
            extra = set(selected) - cards
            if extra:
                dialog = _dialog(page, "#bDel") if page.locator("#bDel").is_visible() else ""
                raise AssertionError(f"可见 {len(cards)} 张，全选 {len(selected)} 张，"
                                     f"隐藏计数 {hidden}，确认框「{dialog}」")
            if cards != {r["path"] for r in data["results"]} or set(selected) != cards or hidden:
                raise AssertionError(f"增量索引应显示并选中 3 张，实际可见 {len(cards)}，选中 {len(selected)}，隐藏 {hidden}")
            return "已有 3 张全部可见并能全选"
        finally:
            release.set()
            worker = server.IDX_THREAD[0]
            if worker:
                worker.join(5)


def run(page, server, root, case):
    """每例在独立临时图库运行。拦截意外删除，避免异常行为实际落盘。"""
    if str(root) != server.STATE["root"] or page.input_value("#q"):
        raise RuntimeError("测试图库或搜索框未就绪")
    blocked = []

    def block(route):
        blocked.append(route.request.url)
        route.abort()

    pattern = re.compile(r"/api/(?:dupes/)?delete(?:\?|$)")
    page.route(pattern, block)
    try:
        if case == "batch_visibility":
            return _batch(page, server, root)
        if case in ("viewer_target", "clear_search"):
            return _delayed(page, server, case == "clear_search")
        raise ValueError(case)
    finally:
        page.unroute(pattern, block)
        if blocked:
            raise AssertionError("没有确认操作却发出了删除请求，已拦截")
