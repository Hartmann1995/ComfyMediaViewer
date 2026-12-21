# -*- coding: utf-8 -*-
"""极简 WebSocket 客户端(仅用于 CDP Runtime.evaluate),纯 stdlib,零依赖。"""
import base64
import hashlib
import json
import os
import re
import socket
import struct
import threading
import time

MAX_WS_FRAME_BYTES = 64 * 1024 * 1024
_WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"


def _xor_mask(data: bytes, mask: bytes) -> bytes:
    """用 4 字节掩码高速异或（纯 stdlib，比逐字节生成器快 30–50×）。"""
    n = len(data)
    if not n:
        return b""
    full = (mask * ((n + 3) // 4))[:n]
    return (int.from_bytes(data, "little") ^ int.from_bytes(full, "little")).to_bytes(n, "little")


class _Connection:
    def __init__(self, sock, pending: bytes):
        self.sock = sock
        self.pending = pending

    def recv(self, size):
        if self.pending:
            chunk, self.pending = self.pending[:size], self.pending[size:]
            return chunk
        return self.sock.recv(size)

    def sendall(self, data):
        self.sock.sendall(data)

    def settimeout(self, timeout):
        self.sock.settimeout(timeout)

    def close(self):
        self.sock.close()


def _set_remaining(sock, deadline):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError("WebSocket request timed out")
    sock.settimeout(remaining)


def ws_connect(url: str, timeout: float = 10):
    """完成握手，同时保留和响应头一起到达的帧。"""
    m = re.match(r"ws://(?:\[([^\]]+)\]|([^:/]+)):(\d+)(/.*)", url)
    if not m:
        raise RuntimeError("bad ws url: " + url)
    host = m.group(1) or m.group(2)
    port, path = int(m.group(3)), m.group(4)
    host_hdr = f"[{host}]:{port}" if ":" in host else f"{host}:{port}"
    deadline = time.monotonic() + timeout
    s = socket.create_connection((host, port), timeout=timeout)
    key = base64.b64encode(os.urandom(16)).decode()
    req = (f"GET {path} HTTP/1.1\r\nHost: {host_hdr}\r\n"
           "Upgrade: websocket\r\nConnection: Upgrade\r\n"
           f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n")
    try:
        _set_remaining(s, deadline)
        s.sendall(req.encode("ascii"))
        buf = bytearray()
        header_limit = 65536
        while True:
            _set_remaining(s, deadline)
            chunk = s.recv(4096)
            if not chunk:
                raise RuntimeError("ws handshake closed")
            buf.extend(chunk)
            end = buf.find(b"\r\n\r\n")
            if end >= 0 and end + 4 <= header_limit:
                break
            if len(buf) >= header_limit:
                raise RuntimeError("ws handshake headers too large")
        head_lines = bytes(buf[:end]).split(b"\r\n")
        status = head_lines[0].split()
        if len(status) < 2 or status[:2] != [b"HTTP/1.1", b"101"]:
            raise RuntimeError("ws handshake refused")
        # 服务端返回 Sec-WebSocket-Accept 时校验签名（兼容极简测试桩不带该头）
        expected_accept = base64.b64encode(
            hashlib.sha1((key + _WS_GUID).encode("ascii")).digest()
        ).decode("ascii")
        for raw_line in head_lines[1:]:
            k, sep, v = raw_line.partition(b":")
            if sep and k.strip().lower() == b"sec-websocket-accept":
                if v.strip().decode("ascii", "replace") != expected_accept:
                    raise RuntimeError("ws handshake invalid accept")
                break
        s.settimeout(30)
        return _Connection(s, bytes(buf[end + 4:]))
    except BaseException:
        s.close()
        raise


def _send_frame(sock, opcode: int, payload: bytes = b""):
    """底层发送（客户端帧必须带掩码）。"""
    mask = os.urandom(4)
    hdr = bytearray([0x80 | opcode])  # FIN + opcode
    n = len(payload)
    if n < 126:
        hdr.append(0x80 | n)
    elif n < 65536:
        hdr.append(0x80 | 126)
        hdr += struct.pack(">H", n)
    else:
        hdr.append(0x80 | 127)
        hdr += struct.pack(">Q", n)
    hdr += mask
    sock.sendall(bytes(hdr) + _xor_mask(payload, mask))


def ws_send(sock, payload: str):
    _send_frame(sock, 0x1, payload.encode("utf-8"))


def ws_close(sock):
    """礼貌关闭：发 close 帧再关 socket，错误一律吞掉。"""
    try:
        _send_frame(sock, 0x8)
    except OSError:
        pass
    try:
        sock.close()
    except OSError:
        pass


def _recv_exact(sock, n, deadline=None):
    buf = b""
    while len(buf) < n:
        if deadline is not None:
            _set_remaining(sock, deadline)
        c = sock.recv(n - len(buf))
        if not c:
            raise RuntimeError("ws closed")
        buf += c
    return buf


def ws_recv(sock, deadline=None) -> bytes:
    """读一条完整消息：自动回 ping 的 pong、拼接分帧续帧、对端 close 抛异常。"""
    msg = bytearray()
    while True:
        h1, h2 = _recv_exact(sock, 2, deadline)
        fin = h1 & 0x80
        op = h1 & 0x0F
        ln = h2 & 0x7F
        if ln == 126:
            ln = struct.unpack(">H", _recv_exact(sock, 2, deadline))[0]
        elif ln == 127:
            ln = struct.unpack(">Q", _recv_exact(sock, 8, deadline))[0]
        if ln > MAX_WS_FRAME_BYTES or len(msg) + ln > MAX_WS_FRAME_BYTES:
            raise RuntimeError("ws frame too large")
        key = _recv_exact(sock, 4, deadline) if (h2 & 0x80) else b""
        data = _recv_exact(sock, ln, deadline)
        if key:
            data = _xor_mask(data, key)
        if op == 0x8:                      # close：对端主动断开
            raise RuntimeError("ws closed by peer")
        if op == 0x9:                      # ping → 回 pong 后等下一条
            _send_frame(sock, 0xA, data)
            continue
        if op == 0xA:                      # pong → 忽略
            continue
        if op in (0x0, 0x1, 0x2):          # 续帧 / 文本 / 二进制
            msg += data
            if fin:
                return bytes(msg)
            continue
        # 保留 opcode：协议不允许，丢弃这段继续等


_REQ_ID = [0]
_REQ_LOCK = threading.Lock()


def cdp_call(sock, method: str, params: dict = None, timeout: float = 60) -> dict:
    """通用 CDP 调用：发送任意方法并等待对应 id 的响应。"""
    deadline = time.monotonic() + timeout
    with _REQ_LOCK:
        _REQ_ID[0] += 1
        rid = _REQ_ID[0]
    _set_remaining(sock, deadline)
    ws_send(sock, json.dumps({"id": rid, "method": method,
                              "params": params or {}}))
    while True:
        raw = ws_recv(sock, deadline)
        try:
            msg = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            continue
        if isinstance(msg, dict) and msg.get("id") == rid:
            return msg


def cdp_eval(sock, expression: str, timeout: float = 60) -> dict:
    """发送 Runtime.evaluate(awaitPromise) 并返回该 id 的结果。"""
    return cdp_call(sock, "Runtime.evaluate",
                    {"expression": expression, "awaitPromise": True,
                     "returnByValue": True}, timeout=timeout)
