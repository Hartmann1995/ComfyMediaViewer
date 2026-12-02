import ctypes
from ctypes import wintypes
import hashlib
import io
import json
import os
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch
import zlib

import server


def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    return (
        struct.pack(">I", len(data))
        + chunk_type
        + data
        + struct.pack(">I", zlib.crc32(chunk_type + data) & 0xFFFFFFFF)
    )


def _make_comfy_png(prompt_obj: dict, workflow_obj: dict) -> bytes:
    ihdr = struct.pack(">IIBBBBB", 2, 2, 8, 2, 0, 0, 0)
    raw_rows = b"".join(b"\x00" + bytes([255, 0, 0, 0, 255, 0]) for _ in range(2))
    idat = zlib.compress(raw_rows)
    prompt_chunk = b"prompt\x00" + json.dumps(prompt_obj, ensure_ascii=False).encode("utf-8")
    workflow_chunk = b"workflow\x00" + json.dumps(workflow_obj, ensure_ascii=False).encode("utf-8")
    return (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"tEXt", prompt_chunk)
        + _png_chunk(b"tEXt", workflow_chunk)
        + _png_chunk(b"IDAT", idat)
        + _png_chunk(b"IEND", b"")
    )


def _read_cf_hdrop_files():
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    shell32 = ctypes.WinDLL("shell32", use_last_error=True)
    user32.OpenClipboard.argtypes = [wintypes.HWND]
    user32.OpenClipboard.restype = wintypes.BOOL
    user32.CloseClipboard.restype = wintypes.BOOL
    user32.GetClipboardData.argtypes = [wintypes.UINT]
    user32.GetClipboardData.restype = wintypes.HANDLE
    shell32.DragQueryFileW.argtypes = [wintypes.HANDLE, wintypes.UINT, wintypes.LPWSTR, wintypes.UINT]
    shell32.DragQueryFileW.restype = wintypes.UINT

    if not user32.OpenClipboard(None):
        raise RuntimeError(f"OpenClipboard failed: {ctypes.get_last_error()}")
    try:
        hdrop = user32.GetClipboardData(server._CF_HDROP)
        if not hdrop:
            return []
        count = shell32.DragQueryFileW(hdrop, 0xFFFFFFFF, None, 0)
        paths = []
        for idx in range(count):
            length = shell32.DragQueryFileW(hdrop, idx, None, 0)
            buf = ctypes.create_unicode_buffer(length + 1)
            shell32.DragQueryFileW(hdrop, idx, buf, length + 1)
            paths.append(buf.value)
        return paths
    finally:
        user32.CloseClipboard()


class CopyFileEndpointTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.img = self.root / "样本_原图.png"
        self.prompt = {
            "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "sdxl_base.safetensors"}},
            "2": {"class_type": "CLIPTextEncode", "inputs": {"text": "masterpiece, scenic landscape", "clip": ["1", 1]}},
            "3": {"class_type": "CLIPTextEncode", "inputs": {"text": "blurry", "clip": ["1", 1]}},
            "4": {
                "class_type": "KSampler",
                "inputs": {
                    "model": ["1", 0],
                    "positive": ["2", 0],
                    "negative": ["3", 0],
                    "seed": 123456,
                    "steps": 24,
                    "cfg": 6.5,
                    "sampler_name": "euler",
                    "scheduler": "normal",
                    "denoise": 1.0,
                },
            },
        }
        self.workflow = {"last_node_id": 4, "nodes": [{"id": 4, "type": "KSampler"}], "links": []}
        self.img.write_bytes(_make_comfy_png(self.prompt, self.workflow))

    def _invoke_copy_file(self, body_bytes: bytes, *, local: bool = True, inside: bool = True, copy_err: str = ""):
        responses = []
        real = server.Handler.__new__(server.Handler)
        real.path = "/api/copy_file"
        real.headers = {
            "Host": "127.0.0.1:8765" if local else "192.168.1.9:8765",
            "Content-Type": "application/json",
            "Content-Length": str(len(body_bytes)),
        }
        real.client_address = ("127.0.0.1", 54321) if local else ("192.168.1.20", 54321)
        real.rfile = io.BytesIO(body_bytes)
        real.wfile = io.BytesIO()
        real._json = lambda obj, code=200: responses.append((code, obj))
        real._host_ok = lambda: True
        real._same_origin = lambda: True
        real._auth_ok = lambda: True
        real._read_body = lambda limit=None: body_bytes
        real._local_direct = lambda: local
        real._remote_readonly = lambda: not local

        with patch.object(server, "inside_root", return_value=inside), \
             patch.object(server, "copy_files_to_clipboard", return_value=copy_err) as mock_copy:
            real.do_POST()
        return responses, mock_copy

    def test_copy_file_rejects_remote_client(self):
        body = json.dumps({"path": str(self.img)}).encode("utf-8")
        responses, mock_copy = self._invoke_copy_file(body, local=False)
        self.assertEqual(len(responses), 1)
        self.assertEqual(responses[0][0], 403)
        self.assertTrue("远程只读" in responses[0][1]["error"] or "只支持" in responses[0][1]["error"])
        mock_copy.assert_not_called()

    def test_copy_file_rejects_empty_and_outside_root(self):
        responses, _ = self._invoke_copy_file(json.dumps({"path": "   "}).encode("utf-8"))
        self.assertEqual(responses[0][0], 400)

        responses, mock_copy = self._invoke_copy_file(
            json.dumps({"path": str(self.img)}).encode("utf-8"), inside=False
        )
        self.assertEqual(responses[0][0], 404)
        mock_copy.assert_not_called()

    def test_copy_file_success_and_error_propagation(self):
        body = json.dumps({"path": str(self.img)}).encode("utf-8")
        responses, mock_copy = self._invoke_copy_file(body, copy_err="")
        self.assertEqual(responses[0], (200, {"ok": True, "name": self.img.name}))
        mock_copy.assert_called_once_with([self.img])

        responses, _ = self._invoke_copy_file(body, copy_err="剪贴板正被其它程序占用，请稍后重试")
        self.assertEqual(responses[0][0], 500)
        self.assertIn("占用", responses[0][1]["error"])

    def test_copy_files_to_clipboard_validation(self):
        self.assertIn("没有要复制的文件", server.copy_files_to_clipboard([]))
        self.assertIn("文件已不存在", server.copy_files_to_clipboard([self.root / "missing.png"]))
        with patch.object(server, "_IS_WIN", False):
            self.assertIn("Windows", server.copy_files_to_clipboard([self.img]))

    @unittest.skipUnless(server._IS_WIN, "Windows CF_HDROP only")
    def test_copy_files_to_clipboard_roundtrip_preserves_sha256_and_metadata(self):
        err = server.copy_files_to_clipboard([self.img])
        self.assertEqual(err, "")
        dropped = _read_cf_hdrop_files()
        self.assertEqual(dropped, [os.path.abspath(str(self.img))])

        dest = self.root / "pasted" / Path(dropped[0]).name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(Path(dropped[0]).read_bytes())

        self.assertEqual(
            hashlib.sha256(dest.read_bytes()).hexdigest(),
            hashlib.sha256(self.img.read_bytes()).hexdigest(),
        )
        raw_meta = server.png_meta(dest)
        self.assertEqual(json.loads(raw_meta["prompt"]), self.prompt)
        self.assertEqual(json.loads(raw_meta["workflow"]), self.workflow)
        parsed = server.parse_meta(raw_meta)
        self.assertEqual(parsed["positive"], "masterpiece, scenic landscape")


if __name__ == "__main__":
    unittest.main()
