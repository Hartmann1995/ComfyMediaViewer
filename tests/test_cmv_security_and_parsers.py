import concurrent.futures
import hashlib
import hmac
import http.client
import io
import json
import os
from pathlib import Path
import sqlite3
import struct
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from urllib.parse import urlencode

import lora_links
import nsfw
import root_migration
import portable_data
import server
import ws_client


class MemoryConnection:
    """Run the real HTTP handler with an in-memory connection."""
    def __init__(self, request):
        self.request = io.BytesIO(request)
        self.response = io.BytesIO()

    def makefile(self, mode, *args):
        assert mode == "rb"
        return self.request

    def sendall(self, data):
        self.response.write(data)

    def gettimeout(self):
        return 1

    def settimeout(self, timeout):
        pass


class RequestBoundaries(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        # Match startup and /api/root even when TEMP contains an 8.3 alias.
        self.root = Path(directory.name).resolve(strict=True)
        self.gallery = self.root / "gallery"
        self.data = self.gallery / "app-data"
        self.trash = self.data / "trash"
        self.solo = self.data / "solo"
        self.trash.mkdir(parents=True)
        self.solo.mkdir()
        self.settings = self.data / "settings.json"
        self.original_settings = b'{"delete_mode":"app","trash_keep_days":30}'
        self.settings.write_bytes(self.original_settings)
        self.trash_index = self.trash / "index.json"
        self.trash_index.write_text("{}", encoding="utf-8")
        self.photo = self.gallery / "example.png"
        self.photo.write_bytes(b"\x89PNG\r\n\x1a\nfixture")
        patcher = patch.multiple(
            server, DATA_DIR=self.data, TRASH_DIR=self.trash, SOLO_DIR=self.solo,
            SETTINGS_FILE=self.settings, DATA_LOCK_FILE=self.data / ".data.lock",
            FAV_FILE=self.data / "favorites.json", TAGS_FILE=self.data / "tags.json",
            MARKS_FILE=self.data / "marks.json", RECENT_FILE=self.data / "recent.json",
            NSFW_MANUAL_FILE=self.data / "nsfw_manual.json",
            STATE=dict(server.STATE, root=str(self.gallery), lan=True, token="paired"),
            SHELL_TOKEN="test-shell-key", log=lambda *args: None,
        )
        patcher.start()
        self.addCleanup(patcher.stop)

    def request(self, path, payload=None, *, remote=False, paired=True, headers=None, method=None):
        request_headers = {"Host": "192.168.1.2:8765" if remote else "127.0.0.1:8765",
                           "Connection": "close"}
        if remote and paired:
            request_headers["Cookie"] = "cmv_token=paired"
        if isinstance(payload, dict):
            request_headers["Content-Type"] = "application/json"
            payload = json.dumps(payload).encode("utf-8")
        if payload is not None:
            request_headers["Content-Length"] = str(len(payload))
        request_headers.update(headers or {})
        method = method or ("POST" if payload is not None else "GET")
        request = f"{method} {path} HTTP/1.0\r\n"
        request += "".join(f"{key}: {value}\r\n" for key, value in request_headers.items())
        conn = MemoryConnection(request.encode("ascii") + b"\r\n" + (payload or b""))
        ip = "192.168.1.3" if remote else "127.0.0.1"
        server.Handler(conn, (ip, 12345), None)
        response = http.client.HTTPResponse(
            SimpleNamespace(makefile=lambda *_: io.BytesIO(conn.response.getvalue())),
            method=method,
        )
        response.begin()
        return response.status, response.headers, response.read()

    def test_paired_lan_cannot_submit_dupes_or_preview_and_commit_migrations(self):
        for route in ("/api/dupes/delete", "/api/root/migrate", "/api/root/migrate/apply"):
            with self.subTest(route=route):
                code, _, response = self.request(route, {}, remote=True)
                self.assertEqual(code, 403)
                self.assertTrue(json.loads(response)["readonly"])
                self.assertEqual(self.request(route, b"{}", headers={"Content-Type": "text/plain"})[0], 403)
                self.assertEqual(self.request(route, {}, headers={"Sec-Fetch-Site": "cross-site",
                                                                  "Origin": "https://example.invalid"})[0], 403)

    def test_paired_lan_client_cannot_change_global_preferences(self):
        for prefs in ({"delete_mode": "system"}, {"trash_keep_days": 1},
                      {"download_dir": str(self.root)}, {"nsfw_threshold": 0.75}):
            with self.subTest(prefs=prefs):
                code, _, body = self.request("/api/prefs", prefs, remote=True)
                self.assertEqual(code, 403)
                self.assertTrue(json.loads(body)["readonly"])
                self.assertEqual(self.settings.read_bytes(), self.original_settings)
        code, _, _ = self.request("/api/prefs", {"trash_keep_days": 29}, headers={
            "Origin": "HTTP://127.0.0.1:8765", "Sec-Fetch-Site": "same-origin",
        })
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(self.settings.read_bytes())["trash_keep_days"], 29)

    def write_prompt_png(self, graph):
        from PIL.PngImagePlugin import PngInfo

        meta = PngInfo()
        meta.add_text("prompt", json.dumps(graph))
        meta.add_text("workflow", json.dumps({"seed": 2**64 - 1}))
        server.Image.new("RGB", (8, 8)).save(self.photo, pnginfo=meta)

    @unittest.skipUnless(server.HAS_PIL, "Pillow required")
    def test_metadata_response_preserves_top_level_and_stage_seeds(self):
        seed = 2**64 - 1
        graph = {
            "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "base.safetensors"}},
            "2": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "refiner.safetensors"}},
            "3": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "steps": 20, "seed": seed}},
            "4": {"class_type": "KSampler", "inputs": {"model": ["2", 0], "steps": 20, "seed": 0,
                                                        "latent_image": ["3", 0]}},
        }
        self.write_prompt_png(graph)
        code, _, body = self.request("/api/meta?" + urlencode({"p": str(self.photo)}))
        self.assertEqual(code, 200)
        response = json.loads(body)
        self.assertEqual(response["parsed"]["seed"], str(seed))
        self.assertEqual([m["seed"] for m in response["parsed"]["models"]], [str(seed), "0"])
        self.assertEqual(json.loads(response["meta"]["prompt"]), graph)
        self.assertEqual(json.loads(response["meta"]["workflow"])["seed"], seed)

    @unittest.skipUnless(server.HAS_PIL, "Pillow required")
    def test_search_reparses_unchanged_images_when_parser_cache_upgrades(self):
        graph = {
            "1": {"class_type": "Lora Loader (LoraManager)", "inputs": {
                "loras": {"__value__": [{"name": "disabled.safetensors", "strength": 0.75, "active": False}]},
                "lora_syntax": "<lora:disabled:0.75>",
            }},
            "2": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "steps": 20}},
        }
        self.write_prompt_png(graph)
        gallery = str(self.gallery)
        cache = self.data / "prompt_index.json"
        initial = dict(server.IDX, root=None, map={})
        with patch.multiple(server, IDX_FILE=cache, IDX_GEN=[1], IDX=dict(initial)):
            with patch.object(server, "PARSER_VER", server.PARSER_VER - 1), patch.object(
                    server, "parse_meta", return_value={"loras": ["disabled (0.75)"]}):
                server._index_builder(gallery, 1)
            self.assertIn("disabled (0.75)", json.loads(cache.read_text("utf-8"))["map"][str(self.photo)]["loras"])
        with patch.multiple(server, IDX_FILE=cache, IDX_GEN=[1], IDX=dict(initial)):
            server._index_builder(gallery, 1)
            self.assertEqual(server.IDX["map"][str(self.photo)]["loras"], "")
            self.assertEqual(server.search_index("disabled")["results"], [])
            self.assertEqual(json.loads(cache.read_text("utf-8"))["pver"], server.PARSER_VER)

    def test_prompt_search_routes_category_and_rejects_unknown_scope(self):
        with patch.object(server, "ensure_index"), patch.object(
                server, "search_index", return_value={"results": []}) as search:
            code, _, _ = self.request("/api/search?q=nature&scope=unknown")
            self.assertEqual(code, 400)
            search.assert_not_called()
            code, _, _ = self.request("/api/search?" + urlencode({
                "q": "nature", "scope": "fav", "cat": "其他", "base": str(self.gallery),
            }))
            self.assertEqual(code, 200)
            search.assert_called_once_with("nature", "", None, scope="fav", cat="其他", state="")

    def test_prompt_search_matches_word_start_not_inside_words(self):
        """搜 tifa 不能把负提示词里的 `jpeg artifacts` 算成命中（2026-12-11 真实报障）。"""
        hit = server._find_word_start
        # 该命中的：词首（下划线 / 括号 / 逗号 / 中文 / 行首都算词首）
        for hay in ("tifa_lockhart, 1girl", "(Tifa:1.2)", "masterpiece,Tifa",
                    "一位（Tifa Lockhart）", "Tifa", "1tifa"):
            self.assertGreaterEqual(hit(hay.lower(), "tifa"), 0, hay)
        # 不该命中的：拉丁词内部（artifacts / artifact / exotifa）
        for hay in ("worst quality, jpeg artifacts, blurry", "artifact", "exotifa"):
            self.assertEqual(hit(hay.lower(), "tifa"), -1, hay)
        # 前缀搜索不退化：lock 仍能命中 lockhart
        self.assertGreaterEqual(hit("tifa_lockhart", "lock"), 0)
        # 中文没有词边界，不做词首限制
        self.assertGreaterEqual(hit("一位蒂法·洛克哈特", "蒂法"), 0)

    def _migration_pair(self):
        old = self.root / "old"
        old.mkdir()
        src = old / self.photo.name
        src.write_bytes(self.photo.read_bytes())
        for name in root_migration.TABLES:
            entry = [{"path": str(src), "time": 1}] if name == "recent.json" else {str(src): "sfw"}
            (self.data / name).write_text(json.dumps(entry), encoding="utf-8")
        return old, src

    def test_root_preview_is_read_only_and_apply_is_local_one_shot(self):
        old, src = self._migration_pair()
        route = "/api/root/migrate"
        server.TAGS_FILE.write_text(json.dumps({str(src): ["old"], str(self.photo): ["new"]}))
        original = root_migration.snapshot(self.data)
        for suffix in ("", "/apply"):
            code, _, _ = self.request(route + suffix, {"old_root": str(old)}, remote=True)
            self.assertEqual(code, 403)
        code, _, body = self.request(route, {"old_root": str(old)})
        self.assertEqual(code, 200, body)
        preview = json.loads(body)
        self.assertTrue(preview["preview_only"])
        self.assertEqual(root_migration.snapshot(self.data), original)
        row, = preview["items"]
        self.assertEqual(row["state"], "same")
        self.assertEqual(row["conflicts"], ["tags.json"])
        req = {"plan_id": preview["plan_id"], "items": [row["item_id"]]}
        code, _, body = self.request(route + "/apply", req)
        self.assertEqual(code, 200, body)
        self.assertEqual(root_migration.snapshot(Path(json.loads(body)["backup"])), original)
        self.assertEqual(server.TAGS_FILE.read_bytes(), original["tags.json"])
        for name, contents in root_migration.snapshot(self.data).items():
            self.assertIn(str(src), root_migration._paths(json.loads(contents)), name)
            self.assertIn(str(self.photo), root_migration._paths(json.loads(contents)), name)
        self.assertEqual(self.request(route + "/apply", req)[0], 409)

    @unittest.skipUnless(os.name == "nt", "case-insensitive Windows file names")
    def test_migration_targets_actual_filename_case(self):
        old, src = self._migration_pair()
        actual = self.photo.with_name("Example.PNG")
        self.photo.rename(actual)
        server.TAGS_FILE.write_text(json.dumps({str(src): ["old"]}))
        plan = server._preview_migration(str(old))
        self.assertEqual(plan["items"][0]["target"], str(actual))
        server._apply_migration(dict(plan_id=plan["plan_id"], items=[plan["items"][0]["item_id"]]))
        self.assertEqual(server.load_tags()[str(actual)], ["old"])

    def test_root_migration_checks_content_edit_and_generation(self):
        old, src = self._migration_pair()

        def plan():
            preview = server._preview_migration(str(old))
            return dict(plan_id=preview["plan_id"], items=[preview["items"][0]["item_id"]])

        request = plan()
        src.write_bytes(b"x" * self.photo.stat().st_size)
        with self.assertRaises(root_migration.Changed):
            server._apply_migration(request)
        with self.assertRaises(ValueError):
            server._apply_migration(plan())
        src.write_bytes(self.photo.read_bytes())
        request = plan()
        with server.STATE_LOCK:
            server._set_root_locked(str(old))
            server._set_root_locked(str(self.gallery))
        with self.assertRaises(root_migration.Changed):
            server._apply_migration(request)
        request = plan()
        server.recent_add(str(self.photo), "preview")
        with self.assertRaises(root_migration.Changed):
            server._apply_migration(request)
        old.rename(self.root / "moved")
        with self.assertRaises(ValueError):
            server._apply_migration(plan())
        request = plan()
        request["confirm_unverified"] = request["items"]
        self.assertEqual(server._apply_migration(request)["copied"], 1)

    @unittest.skipUnless(os.name == "nt", "Windows read-sharing semantics")
    def test_migration_holds_verified_files_until_commit(self):
        old, src = self._migration_pair()
        plan = server._preview_migration(str(old))
        commit = server._commit_migration

        def attempt_overwrite(plan, items):
            for path in (src, self.photo):
                with self.assertRaises(PermissionError):
                    path.write_bytes(b"X" * path.stat().st_size)
            return commit(plan, items)

        with patch.object(server, "_commit_migration", attempt_overwrite):
            self.assertTrue(server._apply_migration(dict(
                plan_id=plan["plan_id"], items=[plan["items"][0]["item_id"]]))["ok"])

    def test_failed_backup_and_third_table_write_leave_all_original_bytes(self):
        old, _ = self._migration_pair()
        original = root_migration.snapshot(self.data)
        replace = root_migration._replace
        for stage in ("backup", "write", "crash", "conflict"):
            def fail(path, data):
                if ((stage == "backup" and path.parent != self.data and path.name == "tags.json")
                        or (stage != "backup" and path == self.data / "marks.json")):
                    if stage in ("crash", "conflict"):
                        raise SystemExit
                    raise OSError("injected failure")
                replace(path, data)

            plan = server._preview_migration(str(old))
            with patch.object(root_migration, "_replace", fail):
                with self.assertRaises((SystemExit, OSError)):
                    server._apply_migration(dict(plan_id=plan["plan_id"], items=[plan["items"][0]["item_id"]]))
            if stage == "conflict":
                server.TAGS_FILE.write_bytes(b'{"later": []}')
                with self.assertRaises(server.DataLockTimeout):
                    server.recent_add(str(self.photo), "preview")
                self.assertEqual(server.TAGS_FILE.read_bytes(), b'{"later": []}')
                self.assertTrue((self.data / root_migration.PENDING).is_file())
                break
            with server._data_lock() as ok:
                self.assertTrue(ok)
                self.assertEqual(root_migration.snapshot(self.data), original)
                self.assertFalse((self.data / root_migration.PENDING).exists())

    def test_portable_location_choice_never_merges_or_recreates_missing_old_root(self):
        flag = self.root / "portable.flag"
        local = self.root / "cmv-data"
        local.mkdir()
        (local / "settings.json").write_bytes(b"{}")
        old = self.root / "custom" / "cmv-data"
        original = json.dumps({"dir": str(old)}).encode()
        flag.write_bytes(original)
        with self.assertRaises(SystemExit):
            portable_data.select(flag, old, local, lambda text, available: 2)
        self.assertFalse(old.exists())
        self.assertEqual(flag.read_bytes(), original)
        old.mkdir(parents=True)
        (old / "settings.json").write_bytes(b'{"old":true}')
        self.assertEqual(portable_data.select(flag, old, local, lambda *_: 7), old)
        self.assertEqual(json.loads(flag.read_bytes())["dir"], str(old))
        self.assertEqual(portable_data.select(flag, old, local, lambda *_: self.fail()), old)
        flag.write_bytes(original)
        self.assertEqual(portable_data.select(flag, old, local, lambda *_: 6), local)
        self.assertEqual(json.loads(flag.read_bytes())["dir"], "cmv-data")
        self.assertTrue(any(f.read_bytes() == original for f in self.root.glob("portable.flag.*.bak")))
        self.assertEqual((local / "settings.json").read_bytes(), b"{}")
        self.assertEqual((old / "settings.json").read_bytes(), b'{"old":true}')

    def test_portable_critical_failures_leave_original_flag_and_files(self):
        flag = self.root / "portable.flag"
        dst = self.root / "copy"
        flag.write_bytes(b'{"dir":"previous"}')
        with patch.multiple(server, PORTABLE_FLAG=flag, _DATADIR_PENDING=False):
            for stage in ("copy", "tail", "trash", "flag"):
                self.trash_index.write_bytes(b'{"key":{"stored":"missing.png"}}' if stage == "trash" else b"{}")
                with self.subTest(stage=stage):
                    if stage == "copy":
                        with patch.object(portable_data.shutil, "copy2", side_effect=OSError("full")):
                            result = server._migrate_data(self.data, dst)
                    else:
                        result = server._migrate_data(self.data, dst)
                    failure = (patch.object(server, "_migrate_data", return_value=dict(
                        files=0, failed=1, critical_failed=1)) if stage == "tail" else
                        patch.object(portable_data, "write_flag", side_effect=OSError("readonly"))
                        if stage == "flag" else patch.object(server, "log"))
                    with failure:
                        out = server._datadir_finalize("portable", self.data, dst, result, self.data)
                    self.assertIn("error", out)
                    self.assertFalse(out["restart_required"])
                    self.assertFalse(server._DATADIR_PENDING)
                    self.assertEqual(flag.read_bytes(), b'{"dir":"previous"}')
                    self.assertEqual(self.settings.read_bytes(), self.original_settings)

    def test_portable_resync_backs_up_newly_conflicting_destination(self):
        flag = self.root / "portable.flag"
        dst = self.root / "copy"
        dst.mkdir()
        previous = b'{"other":["existing"]}'
        (dst / "tags.json").write_bytes(previous)
        first = server._migrate_data(self.data, dst)
        server.TAGS_FILE.write_bytes(b'{"source":["new"]}')
        with patch.multiple(server, PORTABLE_FLAG=flag, _DATADIR_PENDING=False, _MIGRATION_PLANS={}):
            result = server._datadir_finalize("portable", self.data, dst, first, self.data)
            self.assertTrue(result["ok"])
            backup, = dst.glob("tags.json.cmv-conflict-*")
            self.assertEqual(backup.read_bytes(), previous)
            self.assertEqual((dst / "tags.json").read_bytes(), server.TAGS_FILE.read_bytes())

    def test_portable_large_trash_same_timestamp_is_verified_by_content(self):
        target = self.root / "new-data"
        (target / "trash").mkdir(parents=True)
        item = self.trash / "key.png"
        other = target / "trash" / "key.png"
        item.write_bytes(b"A" * 1100000)
        other.write_bytes(b"B" * 1100000)
        os.utime(other, ns=(item.stat().st_atime_ns, item.stat().st_mtime_ns))
        self.trash_index.write_bytes(b'{"key":{"stored":"key.png"}}')
        result = server._migrate_data(self.data, target)
        self.assertEqual(result["failed"], 0)
        self.assertEqual(result["conflicts"], 1)
        portable_data.verify(self.data, target)
        self.assertEqual(item.read_bytes(), other.read_bytes())

    def test_data_directory_migration_preserves_manual_labels(self):
        with patch.object(server, "_NSFW_MANUAL", {"at": -1.0, "map": {}}):
            server.set_nsfw_manual(str(self.photo), "nsfw")
            expected = server.load_nsfw_manual()
            self.assertEqual(expected, {str(self.photo.resolve()): "nsfw"})
        target = self.root / "new-data"
        result = server._migrate_data(self.data, target)
        self.assertEqual(result["failed"], 0)
        with patch.multiple(server, DATA_DIR=target, NSFW_MANUAL_FILE=target / "nsfw_manual.json",
                            _NSFW_MANUAL={"at": -1.0, "map": {}}):
            self.assertEqual(server.load_nsfw_manual(), expected)

    def test_export_guards_application_data_and_cleans_failed_writes(self):
        for dest in (self.settings, self.trash_index):
            self.assertFalse(server._export_dest_allowed(str(dest))[0])
            code, _, _ = self.request("/api/export_save", {"path": str(self.photo), "dest": str(dest)})
            self.assertEqual(code, 400)
        self.assertEqual(self.settings.read_bytes(), self.original_settings)
        self.assertEqual(self.trash_index.read_bytes(), b"{}")
        self.assertTrue(server._export_dest_allowed(str(self.gallery / "allowed.json"))[0])
        self.assertTrue(server._export_dest_allowed(str(self.root / "scratch.json"))[0])
        self.assertFalse(server._export_dest_allowed(str(self.gallery / "no.txt"))[0])
        dest = self.gallery / "workflow.json"
        dest.write_bytes(b"old")
        with patch.object(server, "export_workflow", return_value={"ok": True, "json": "{}", "source": "png"}):
            with patch.object(server.os, "replace", side_effect=OSError("test write failure")):
                code, _, _ = self.request("/api/export_save", {"path": str(self.photo), "dest": str(dest)})
                self.assertEqual(code, 500)
        self.assertEqual(dest.read_bytes(), b"old")
        self.assertEqual(list(self.gallery.glob("*.part")), [])

    def test_only_local_info_returns_a_proof_for_a_valid_nonce(self):
        nonce = "0123456789abcdef" * 2
        for remote, paired, path, options in (
            (False, True, "/api/info", {}),
            (True, True, "/api/info", {}),
            (True, False, "/api/info", {}),
            (True, True, "/api/info", {"X-CMV-Probe-Nonce": nonce}),
            (False, True, "/api/info", {"X-CMV-Probe-Nonce": "invalid"}),
            (False, True, "/missing", {"X-CMV-Probe-Nonce": nonce}),
        ):
            code, headers, _ = self.request(path, remote=remote, paired=paired, headers=options)
            self.assertNotIn("X-CMV-Shell-Token", headers, code)
            self.assertNotIn("X-CMV-Shell-Proof", headers, code)
        code, headers, _ = self.request("/api/info", headers={"X-CMV-Probe-Nonce": nonce})
        self.assertEqual(code, 200)
        self.assertNotIn("X-CMV-Shell-Token", headers)
        expected = hmac.new(b"test-shell-key", nonce.encode("ascii"), hashlib.sha256).hexdigest()
        self.assertEqual(headers["X-CMV-Shell-Proof"], expected)

    def test_browser_origin_checks_also_apply_to_empty_body_posts(self):
        for headers in ({"Sec-Fetch-Site": "cross-site"},
                        {"Referer": "https://example.test/"},
                        {"User-Agent": "Mozilla/5.0"}):
            with patch.object(server, "restart_self") as restart:
                code, _, _ = self.request("/api/restart", b"", headers=headers)
                self.assertEqual(code, 403)
                restart.assert_not_called()

    def test_solo_is_readable_but_cannot_modify_gallery_state(self):
        raw = self.photo.read_bytes()
        code, _, body = self.request("/api/solo", raw, headers={"Content-Type": "image/png"})
        self.assertEqual(code, 200)
        path = Path(json.loads(body)["path"])
        for endpoint, extras in (
            ("/api/fav", {}), ("/api/tags", {"op": "add", "tag": "fixture"}),
            ("/api/tags", {"op": "add_many", "paths": [str(path)], "tags": ["fixture"]}),
            ("/api/delete", {}), ("/api/mark", {"state": "review"}),
            ("/api/recent", {}), ("/api/nsfw/label", {"label": "sfw"}),
        ):
            with self.subTest(endpoint=endpoint, extras=extras):
                self.assertEqual(self.request(endpoint, {"path": str(path), **extras})[0], 400)
        for endpoint in ("/api/file", "/api/meta"):
            self.assertEqual(self.request(endpoint + "?" + urlencode({"p": str(path)}))[0], 200)
        os.utime(path, (1, 1))
        old = self.solo / "old.png"
        old.write_bytes(raw)
        os.utime(old, (2, 2))
        with patch.object(server, "SOLO_KEEP_MAX", 1):
            self.assertEqual(self.request("/api/solo", raw, headers={"Content-Type": "image/png"})[0], 200)
        self.assertGreater(path.stat().st_mtime, 2)
        self.assertFalse(old.exists())

    def test_hash_cache_concurrent_write_and_strict_prune_prefix(self):
        folder = self.gallery / "img"
        sibling = self.gallery / "img_temp" / "absent.png"
        folder.mkdir()
        files = [folder / f"{i}.png" for i in range(30)]
        for path in files:
            path.touch()
        stat = self.photo.stat()
        first = threading.Event()
        with patch.multiple(server, _DH={"map": {}, "dirty": False, "ver": 0},
                            DUP_HASH_FILE=self.data / "dupes.json"):
            server._dh_store(str(sibling), stat, 88)
            server._dh_store(str(folder / "gone.png"), stat, 1)

            def store():
                first.set()
                for i, path in enumerate(files):
                    server._dh_store(str(path), stat, i)

            def save():
                self.assertTrue(first.wait(2))
                for _ in range(15):
                    server._dh_save(str(folder), prune=True)

            with concurrent.futures.ThreadPoolExecutor(2) as pool:
                writer, saver = pool.submit(store), pool.submit(save)
                writer.result(5)
                saver.result(5)
            server._dh_save(str(folder), prune=True)
            hashes = json.loads(server.DUP_HASH_FILE.read_bytes())["map"]
            self.assertEqual(set(hashes), {str(p) for p in [sibling, *files]})


    def test_superseded_index_and_nsfw_generations_leave_cache_intact(self):
        index = self.data / "index.json"
        index.write_bytes(b"old index")
        with patch.multiple(server, IDX_FILE=index, IDX_GEN=[2]):
            server._save_idx_cache({"sample": {}}, str(self.gallery), generation=1)
        self.assertEqual(index.read_bytes(), b"old index")
        with patch.multiple(server, NSFW_DIR=self.data, NSFW_GEN=[2]):
            cache = server._nsfw_cache_path(str(self.gallery))
            cache.write_bytes(b"old scores")
            self.assertFalse(server._save_nsfw_cache({}, str(self.gallery), "lite", generation=1))
        self.assertEqual(cache.read_bytes(), b"old scores")
        self.assertEqual(list(self.data.glob("*.tmp")), [])

    def test_nsfw_failed_publish_resumes_only_matching_progress(self):
        folder = self.root / "scores"
        gallery = str(self.gallery)
        calls = []

        def predict(path, model):
            calls.append(str(path))
            return {"sc": 0.42, "top": "neutral"}

        engine = SimpleNamespace(warm=lambda m: True, predict=predict)
        with patch.multiple(server, NSFW_ENGINE=engine, NSFW_DIR=folder,
                            NSFW_GEN=[1], NSFW_THREAD=[None], NSFW=dict(server.NSFW)):
            with patch.object(server, "_save_nsfw_cache", return_value=False):
                server._nsfw_builder(gallery, "light")
            self.assertIn("写入失败", server.NSFW["last_error"])
            self.assertEqual(server._load_nsfw_cache(gallery, "light")[0], {})
            self.assertEqual(len(calls), 1)
            self.assertEqual(server._nsfw_resume(gallery, "other", None), {})
            server._nsfw_builder(gallery, "light")
            self.assertEqual(len(calls), 1)
            self.assertEqual(len(server._load_nsfw_cache(gallery, "light")[0]), 1)
            self.assertFalse(server._nsfw_resume(gallery, "light", None))
            server.nsfw_clear_cache()
            with patch.object(server, "_save_nsfw_cache", return_value=False):
                server._nsfw_builder(gallery, "light")
                self.photo.write_bytes(b"now changed")
                server._nsfw_builder(gallery, "light")
            self.assertEqual(len(calls), 3)
            server.nsfw_clear_cache()
            self.assertFalse(server._nsfw_resume(gallery, "light", None))

    def test_partial_directory_failure_keeps_complete_cache_and_new_progress(self):
        blocked = self.gallery / "offline"
        blocked.mkdir()
        gallery = str(self.gallery)
        scan = os.scandir

        def scoped_scan(path):
            if Path(path) == blocked:
                raise PermissionError("unavailable")
            return scan(path)

        engine = SimpleNamespace(warm=lambda m: True, predict=lambda *args: {"sc": 0.2, "top": "neutral"})
        with patch.multiple(server, NSFW_ENGINE=engine, NSFW_DIR=self.root / "scores",
                            NSFW_GEN=[1], NSFW_THREAD=[None], NSFW=dict(server.NSFW)):
            scores = {str(blocked / "original.png"): {"sc": 0.95}}
            self.assertTrue(server._save_nsfw_cache(scores, gallery, "light"))
            cache = server._nsfw_cache_path(gallery)
            original = cache.read_bytes()
            with patch.object(os, "scandir", scoped_scan):
                server._nsfw_builder(gallery, "light")
            self.assertEqual(cache.read_bytes(), original)
            self.assertIn("无法读取", server.NSFW["last_error"])
            self.assertIn(str(self.photo), server._nsfw_resume(gallery, "light", None))

    def test_nsfw_model_switch_and_late_worker_cannot_publish(self):
        gallery = str(self.gallery)

        def predict(path, model):
            with patch.object(server, "valid_nsfw_model", return_value=True):
                self.assertTrue(server.save_nsfw_model("precise"))
            return {"sc": 0.42, "top": "neutral"}

        engine = SimpleNamespace(warm=lambda m: True, predict=predict)
        with patch.multiple(server, NSFW_ENGINE=engine, NSFW_DIR=self.root / "scores",
                            NSFW_GEN=[1], NSFW_THREAD=[None], NSFW=dict(server.NSFW),
                            load_nsfw_model=lambda: "light"):
            server._nsfw_builder(gallery, "light")
            self.assertFalse(server.NSFW["building"])
            self.assertEqual(server.NSFW_GEN[0], 2)
            self.assertFalse(server._load_nsfw_cache(gallery, "light")[0])
            self.assertFalse(list(server._nsfw_progress_dir(gallery).glob("*.json")))

    def test_nsfw_prime_does_not_overwrite_a_scan(self):
        with patch.multiple(server, NSFW=dict(server.NSFW, building=True, map={"new": {}}),
                            _nsfw_migrate_legacy=lambda: None):
            with patch.object(server, "_load_nsfw_cache") as load:
                server.nsfw_prime(str(self.gallery))
                load.assert_not_called()
            self.assertEqual(server.NSFW["map"], {"new": {}})

    def test_thumbnail_gc_only_removes_expired_temporary_files(self):
        thumbs = self.data / "thumbs"
        thumbs.mkdir()
        recent, expired = thumbs / "recent.tmp", thumbs / "expired.tmp"
        recent.touch()
        expired.touch()
        old_time = recent.stat().st_mtime - 301
        os.utime(expired, (old_time, old_time))
        with patch.object(server, "THUMB_DIR", thumbs):
            server.gc_thumbs()
        self.assertTrue(recent.exists())
        self.assertFalse(expired.exists())

    def test_recycle_volume_sample_expires(self):
        missing = self.gallery / "missing.png"
        with patch.multiple(server, _RB_SAMPLED={}, _RB_SAMPLED_TTL=300):
            with patch.object(server, "_rb_records", side_effect=[{}, None]) as records:
                for stamp, expected in ((1, False), (100, False), (302, True)):
                    with patch.object(server.time, "monotonic", return_value=stamp):
                        self.assertEqual(server._rb_verify_first_success(missing, 0), expected)
                self.assertEqual(records.call_count, 2)

    def test_restart_coalesces_requests_and_passes_the_actual_port(self):
        callbacks = []
        def fake_thread(*, target, daemon):
            return SimpleNamespace(start=lambda: callbacks.append(target))

        with patch.multiple(server, _SRV={"port": 8877}, _RESTART_LOCK=threading.Lock(),
                            _RestartState={"ok": None, "err": ""}):
            with patch.object(server.threading, "Thread", side_effect=fake_thread):
                server.restart_self(delay=0, in_shell=True)
                server.restart_self(delay=0, in_shell=True)
            self.assertEqual(len(callbacks), 1)
            argv = ["server.py", "--port", "8765", "--root", str(self.gallery),
                    "--port=8766", "--lan", "--port", "8767"]
            with (patch.object(server.sys, "argv", argv),
                  patch.object(server.subprocess, "Popen", side_effect=OSError("fixture")) as popen):
                callbacks[0]()
            args = popen.call_args.args[0]
            self.assertEqual([arg for arg in args if arg == "--port" or arg.startswith("--port=")],
                             ["--port"])
            self.assertEqual(args[args.index("--port") + 1], "8877")
            self.assertEqual(args[args.index("--root") + 1], str(self.gallery))
            self.assertIn("--lan", args)
            self.assertFalse(server._RestartState["ok"])
            self.assertFalse(server._RESTART_LOCK.locked())

    def test_data_lock_uses_the_current_default_timeout(self):
        import contextlib
        @contextlib.contextmanager
        def lock(path, timeout):
            self.assertEqual(timeout, 0.1)
            yield True
        with patch.multiple(server, DATA_LOCK_TIMEOUT=0.1, _file_lock=lock):
            with server._data_lock() as acquired:
                self.assertTrue(acquired)

    def test_batch_export_strips_mov_and_reports_preserved_webm_metadata(self):
        mov, m4v, webm = (self.gallery / ("sample." + ext) for ext in ("mov", "m4v", "webm"))
        def box(kind, body):
            return struct.pack(">I4s", 8 + len(body), kind) + body
        raw = box(b"ftyp", b"isom") + box(b"moov", box(b"udta", b"private"))
        mov.write_bytes(raw)
        m4v.write_bytes(raw)
        webm.write_bytes(b"webm fixture")
        dest = self.root / "export"
        with patch.object(server, "video_meta", return_value={"prompt": "{}"}):
            result = server.batch_export([str(mov), str(m4v), str(webm)], str(dest))
        self.assertEqual(result["done"], 3)
        self.assertEqual([row["name"] for row in result["unclean"]], [webm.name])
        for item in (mov, m4v):
            self.assertEqual(item.read_bytes(), raw)
            self.assertNotIn(b"private", (dest / item.name).read_bytes())
        self.assertEqual((dest / webm.name).read_bytes(), webm.read_bytes())


    def test_single_video_downloads_stream_clean_mov_and_m4v(self):
        def box(kind, body):
            return struct.pack(">I4s", 8 + len(body), kind) + body

        raw = box(b"ftyp", b"isom") + box(b"moov", box(b"udta", b"private"))
        destination = self.root / "downloads"
        self.settings.write_text(json.dumps({"download_dir": str(destination)}), encoding="utf-8")
        for ext in (".mov", ".m4v"):
            with self.subTest(ext=ext):
                source = self.gallery / ("sample" + ext)
                source.write_bytes(raw)
                query = urlencode({"p": str(source), "dl": "1", "clean": "1"})
                # The in-memory stripper must never be invoked for either download path.
                with patch.object(server, "strip_meta_checked", side_effect=AssertionError("expected streaming")):
                    status, headers, body = self.request("/api/file?" + query)
                    self.assertEqual(status, 200)
                    self.assertEqual(headers["X-Clean-Applied"], "1")
                    self.assertIn("sample_clean" + ext, headers["Content-Disposition"])
                    self.assertEqual(len(body), len(raw))
                    self.assertNotIn(b"private", body)
                    status, _, response = self.request("/api/save_download",
                                                       {"path": str(source), "clean": True})
                self.assertEqual(status, 200)
                saved = json.loads(response)
                self.assertTrue(saved["cleaned"])
                self.assertEqual(saved["name"], "sample_clean" + ext)
                self.assertEqual((destination / saved["name"]).read_bytes(), body)
                self.assertEqual(source.read_bytes(), raw)

    def test_sysinfo_reports_local_permissions(self):
        with patch.object(server, "sysinfo", return_value={"ok": True}):
            status, _, response = self.request("/api/sysinfo")
        self.assertEqual(status, 200)
        self.assertIs(json.loads(response)["readonly"], False)
        self.assertEqual(self.request("/api/sysinfo", remote=True)[0], 403)

    def test_trash_thumb_accepts_32hex_dupe_keys_and_rejects_bad_keys(self):
        key = "a1b2c3d4e5f60718293a4b5c6d7e8f90"
        stored = self.trash / (key + ".png")
        stored.write_bytes(b"\x89PNG\r\n\x1a\ntrashimg")
        thumb = self.trash / (key + ".thumb.jpg")
        thumb.write_bytes(b"\xff\xd8\xff\xe0jpgdata")
        self.trash_index.write_text(json.dumps({key: {"orig": str(self.photo), "stored": stored.name}}), encoding="utf-8")
        with patch.object(server, "thumb_for", return_value=thumb):
            code, headers, body = self.request(f"/api/trash_thumb?key={key}")
        self.assertEqual(code, 200)
        self.assertEqual(body, b"\xff\xd8\xff\xe0jpgdata")
        self.assertEqual(headers["Content-Type"], "image/jpeg")
        for bad in ("../escape", "short", "zzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzz"):
            with self.subTest(bad=bad):
                self.assertEqual(self.request(f"/api/trash_thumb?key={bad}")[0], 400)

    def test_post_rejects_auth_origin_and_ct_before_reading_body(self):
        cases = [
            ("unauth_remote", dict(remote=True, paired=False,
                                   headers={"Content-Type": "application/json", "Content-Length": "999999999"}), 401),
            ("cross_origin", dict(headers={"Content-Type": "application/json",
                                           "Origin": "https://evil.example", "Sec-Fetch-Site": "cross-site",
                                           "Content-Length": "999999999"}), 403),
            ("bad_ct", dict(headers={"Content-Type": "text/plain", "Content-Length": "999999999"}), 403),
        ]
        for label, opts, expected in cases:
            with self.subTest(case=label):
                code, _, _ = self.request("/api/fav", b'{"op":"set"}', **opts)
                self.assertEqual(code, expected)

    def test_multi_cookie_auth_scans_all_cmv_token_cookies(self):
        code, _, _ = self.request(
            "/api/fav", {"path": str(self.photo), "on": True},
            remote=True, paired=False,
            headers={"Cookie": "other=1; cmv_token=stale; cmv_token=paired"},
        )
        self.assertEqual(code, 200)
        code_bad, _, _ = self.request(
            "/api/fav", {"path": str(self.photo), "on": True},
            remote=True, paired=False,
            headers={"Cookie": "cmv_token=stale; cmv_token=wrong"},
        )
        self.assertEqual(code_bad, 401)

    def test_paired_lan_blocked_from_destructive_subops_but_allowed_single_writes(self):
        destructive = [
            ("/api/fav", {"op": "del_cat", "cat": "picked"}),
            ("/api/fav", {"op": "rename_cat", "old": "a", "new": "b"}),
            ("/api/recent", {"op": "clear"}),
            ("/api/tags", {"op": "rename", "old": "a", "new": "b"}),
            ("/api/tags", {"op": "delete", "tag": "a"}),
            ("/api/tags", {"op": "prune"}),
        ]
        for route, body in destructive:
            with self.subTest(route=route, op=body["op"]):
                code, _, resp = self.request(route, body, remote=True)
                self.assertEqual(code, 403)
                self.assertTrue(json.loads(resp)["readonly"])
        code, _, _ = self.request("/api/tags", {"op": "add", "path": str(self.photo), "tag": "ok"}, remote=True)
        self.assertEqual(code, 200)

    def test_shutdown_requires_local_direct_and_shell_token(self):
        called = threading.Event()
        fake_srv = SimpleNamespace(shutdown=called.set)
        with patch.dict(server._SRV, {"httpd": fake_srv}):
            self.assertEqual(self.request("/api/shutdown", {}, remote=True,
                                          headers={"X-CMV-Shell-Token": "test-shell-key"})[0], 403)
            self.assertEqual(self.request("/api/shutdown", {}, headers={"X-CMV-Shell-Token": "wrong"})[0], 403)
            self.assertEqual(self.request("/api/shutdown", {})[0], 403)
            self.assertFalse(called.is_set())
            code, _, resp = self.request("/api/shutdown", {}, headers={"X-CMV-Shell-Token": "test-shell-key"})
            self.assertEqual(code, 200)
            self.assertTrue(json.loads(resp)["ok"])
            self.assertTrue(called.wait(2.0))

    def test_solo_paths_blocked_in_api_list_and_save_copy(self):
        from urllib.parse import quote
        solo_img = self.solo / "temp.png"
        solo_img.write_bytes(b"\x89PNG\r\n\x1a\nsolo")
        code, _, _ = self.request("/api/list?" + urlencode({"path": str(self.solo)}))
        self.assertEqual(code, 400)
        code, _, body = self.request(
            "/api/save_copy", b"\x89PNG\r\n\x1a\nfake",
            headers={"Content-Type": "image/png", "X-CMV-Src": quote(str(solo_img)), "X-CMV-Mode": "encrypt"},
        )
        self.assertEqual(code, 400)
        self.assertEqual(json.loads(body)["error"], server._SOLO_WRITE_ERROR)

    def test_find_dupes_mih_matches_bruteforce_above_threshold(self):
        # 构造 300 张图触发多索引鸽巢分桶（len(similar) > 256），验证与暴力 O(N²) 完全等价
        sub = self.gallery / "mih"
        sub.mkdir()
        hashes = {}
        for i in range(300):
            p = sub / f"img_{i:03d}.png"
            p.write_bytes(f"unique-content-{i:03d}".encode("ascii"))
            # 基准分散哈希 + 若干刻意构造的距离 1..6 相似对
            base = ((i * 0x9E3779B97F4A7C15) ^ 0x517CC1B727220A95) & ((1 << 64) - 1)
            if i == 10:
                base = hashes[str(sub / "img_005.png")] ^ 0b101        # dist = 2
            elif i == 20:
                base = hashes[str(sub / "img_005.png")] ^ 0b100        # dist = 1 to 005, 1 to 010
            elif i == 50:
                base = hashes[str(sub / "img_040.png")] ^ 0x010101010101  # dist = 6 across bands
            elif i == 120:
                base = hashes[str(sub / "img_100.png")] ^ (1 << 63)    # dist = 1 high bit
            hashes[str(p)] = base

        for near in (3, 6):
            with self.subTest(near=near):
                with patch.object(server, "_dh_map", return_value={}), \
                        patch.object(server, "_dh_store"), \
                        patch.object(server, "_dh_save"), \
                        patch.object(server, "_dhash", side_effect=lambda p: hashes[str(p)]):
                    res = server.find_dupes(sub, recursive=False, limit=1000, near=near)
                # 暴力参考实现
                ref_groups = []
                for h in sorted(hashes.values()):
                    for g in ref_groups:
                        if max((k ^ h).bit_count() for k in g) <= near:
                            g.append(h)
                            break
                    else:
                        ref_groups.append([h])
                expected = sorted(sorted(g) for g in ref_groups if len(g) > 1)
                got = sorted(
                    sorted(hashes[item["path"]] for item in grp["items"])
                    for grp in res["groups"]
                )
                self.assertEqual(got, expected)
                self.assertTrue(expected)

    def test_exclude_rules_filter_list_index_search_dupes_and_presets(self):
        # 模拟 MiniMax H3 插件缓存树与项目成片目录，验证方案二精细过滤且绝不删盘上文件
        clip = self.gallery / "amiaomiao-h3-clips" / "Early_09d" / "clip_01"
        uploads = self.gallery / "amiaomiao-h3-video-uploads" / "S1" / "files"
        final_dir = self.gallery / "Early" / "Clips"
        for d in (clip, uploads, final_dir):
            d.mkdir(parents=True)
        files = {
            "f1": clip / "first_frame_一采.png",
            "t1": clip / "tail_frame_一采.png",
            "pv": clip / "preview.png",
            "f2": clip / "first_frame_二采.png",
            "t2": clip / "tail_frame_二采.png",
            "v2dup": clip / "video_二采.mp4",
            "upv": uploads / "vid001.mp4",
            "upc": uploads / "vid001_cover.jpg",
            "final": final_dir / "09d-second_00001-audio.mp4",
        }
        for k, fp in files.items():
            fp.write_bytes(b"\x89PNG\r\n\x1a\n" + k.encode("ascii"))

        # 远程只读不允许改忽略规则
        code_ro, _, body_ro = self.request("/api/exclude", {"op": "preset", "id": "h3_intermediates", "on": True}, remote=True)
        self.assertEqual(code_ro, 403)
        self.assertTrue(json.loads(body_ro)["readonly"])

        # 本机启用 MiniMax H3 预设
        with patch.object(server, "_hidden_reindex", return_value=True):
            code, _, body = self.request("/api/exclude", {"op": "preset", "id": "h3_intermediates", "on": True})
        self.assertEqual(code, 200)
        res = json.loads(body)
        self.assertTrue(res["ok"] and res["changed"])
        self.assertTrue(any(p["id"] == "h3_intermediates" and p["on"] for p in res["presets"]))

        # GET /api/list?rec=1 仅保留完整二采首尾帧与项目成片（以及原本的 self.photo）
        code, _, body = self.request("/api/list?rec=1")
        self.assertEqual(code, 200)
        listed = {Path(it["path"]).resolve() for it in json.loads(body)["items"]}
        self.assertIn(files["f2"].resolve(), listed)
        self.assertIn(files["t2"].resolve(), listed)
        self.assertIn(files["final"].resolve(), listed)
        for hidden_k in ("f1", "t1", "pv", "v2dup", "upv", "upc"):
            self.assertNotIn(files[hidden_k].resolve(), listed)
            self.assertTrue(files[hidden_k].is_file())  # 绝不删盘上原文件

        # 自定义通配符添加与移除，以及 media_census / _index_builder 同口径过滤
        with patch.object(server, "_hidden_reindex", return_value=True):
            code, _, _ = self.request("/api/exclude", {"op": "add", "pattern": "*_二采.png"})
        self.assertEqual(code, 200)
        code, _, body = self.request("/api/list?rec=1")
        listed2 = {Path(it["path"]).resolve() for it in json.loads(body)["items"]}
        self.assertNotIn(files["f2"].resolve(), listed2)
        self.assertIn(files["final"].resolve(), listed2)

        # 清空恢复
        with patch.object(server, "_hidden_reindex", return_value=True):
            code, _, body = self.request("/api/exclude", {"op": "clear"})
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(body)["rules"], [])
        code, _, body = self.request("/api/list?rec=1")
        listed3 = {Path(it["path"]).resolve() for it in json.loads(body)["items"]}
        self.assertIn(files["f1"].resolve(), listed3)

    def test_video_dims_parses_mp4_head_tail_rotation_and_webm(self):
        def box(kind: bytes, payload: bytes) -> bytes:
            return struct.pack(">I", 8 + len(payload)) + kind + payload

        def make_mp4(w: int, h: int, *, moov_at_tail: bool = False, rotated: bool = False) -> bytes:
            mat = struct.pack(">iiiiiiiii", 0, 0x10000, 0, -0x10000, 0, 0, 0, 0, 0x40000000) if rotated \
                else struct.pack(">iiiiiiiii", 0x10000, 0, 0, 0, 0x10000, 0, 0, 0, 0x40000000)
            tkhd = bytes(40) + mat + struct.pack(">II", w << 16, h << 16)
            moov = box(b"moov", box(b"trak", box(b"tkhd", tkhd)))
            ftyp = box(b"ftyp", b"isom\x00\x00\x02\x00")
            mdat = box(b"mdat", b"\x00" * (600 * 1024 if moov_at_tail else 64))
            return ftyp + (mdat + moov if moov_at_tail else moov + mdat)

        def ebml(eid: bytes, payload: bytes) -> bytes:
            n = len(payload)
            assert n < 127
            return eid + bytes([0x80 | n]) + payload

        v_head = self.gallery / "wide_head.mp4"
        v_tail = self.gallery / "wide_tail.mp4"
        v_rot = self.gallery / "portrait_rot.mov"
        v_webm = self.gallery / "clip.webm"
        v_head.write_bytes(make_mp4(1280, 720, moov_at_tail=False))
        v_tail.write_bytes(make_mp4(1920, 1080, moov_at_tail=True))
        v_rot.write_bytes(make_mp4(1920, 1080, rotated=True))
        vid_el = ebml(b"\xe0", ebml(b"\xb0", struct.pack(">H", 1600)) + ebml(b"\xba", struct.pack(">H", 900)))
        v_webm.write_bytes(ebml(b"\x18\x53\x80\x67", ebml(b"\x16\x54\xae\x6b", ebml(b"\xae", vid_el))))

        code, _, body = self.request("/api/dims", {
            "paths": [str(v_head), str(v_tail), str(v_rot), str(v_webm)],
        })
        self.assertEqual(code, 200)
        dims = json.loads(body)
        self.assertEqual(dims[str(v_head)], [1280, 720])
        self.assertEqual(dims[str(v_tail)], [1920, 1080])
        self.assertEqual(dims[str(v_rot)], [1080, 1920])
        self.assertEqual(dims[str(v_webm)], [1600, 900])


class Parsers(unittest.TestCase):
    def test_dual_output_negative_prompt(self):
        def node(kind, **inputs):
            return {"class_type": kind, "inputs": inputs}
        for negative in ("unwanted", "unwanted <lora:reject:0.5>"):
            graph = {
                "1": node("CheckpointLoaderSimple", ckpt_name="model.safetensors"),
                "2": node("TextEncodeQwenImage21", prompt="wanted", negative_prompt=negative),
                "3": node("KSampler", positive=["2", 0], negative=["2", 1], model=["1", 0],
                          steps=12, cfg=2.5, sampler_name="euler", seed=42),
            }
            parsed = server.parse_meta({"prompt": json.dumps(graph)})
            self.assertEqual((parsed["positive"], parsed["negative"]), ("wanted", "unwanted"))
            self.assertEqual((parsed["model"], parsed["steps"], parsed["cfg"], parsed["sampler"], parsed["seed"]),
                             ("model.safetensors", 12, 2.5, "euler", 42))

    @unittest.skipUnless(server.HAS_PIL, "Pillow required for EXIF fixtures")
    def test_jpeg_and_webp_nested_exif_user_comment(self):
        from PIL import Image, features
        text = "正向 sunrise\nNegative prompt: 负向 noise\nSteps: 20, Sampler: Euler, CFG scale: 6, Seed: 1234, Model: demo"
        ascii_text = text.replace("正向 ", "").replace("负向 ", "")
        values = [(b"UNICODE\x00" + text.encode(codec), text) for codec in ("utf-16-be", "utf-16-le", "utf-16")]
        values.append((b"ASCII\x00\x00\x00" + ascii_text.encode(), ascii_text))
        formats = ["jpg", "webp"] if features.check("webp") else ["jpg"]
        with tempfile.TemporaryDirectory() as folder:
            for ext in formats:
                for raw, expected in values:
                    with self.subTest(ext=ext, prefix=raw[:10]):
                        photo = Path(folder) / ("sample." + ext)
                        exif = Image.Exif()
                        exif[0x8769] = {0x9286: raw}
                        Image.new("RGB", (8, 8)).save(photo, exif=exif)
                        meta = server.parse_jpeg_meta(photo)
                        self.assertEqual(meta["parameters"], expected)
                        parsed = server.parse_meta(meta)
                        self.assertEqual(parsed["positive"], expected.splitlines()[0])
                        self.assertEqual(parsed["negative"], expected.splitlines()[1].split(": ", 1)[1])
                        self.assertEqual((parsed["steps"], parsed["sampler"], parsed["cfg"],
                                          parsed["seed"], parsed["model"]), ("20", "Euler", "6", "1234", "demo"))

    def test_direct_mp4_meta_freeform_keys_and_export(self):
        def box(kind, body):
            return struct.pack(">I4s", 8 + len(body), kind) + body

        def item(key, data):
            return box(b"----", box(b"name", bytes(4) + key) + box(b"data", bytes(8) + data))

        workflow = b'{"nodes":[],"links":[]}'
        metadata = box(b"meta", bytes(4) + box(b"ilst", item(b"prompt", b'{"1":{}}')
                                               + item(b"workflow", workflow)))
        movie = box(b"moov", metadata)
        self.assertEqual(server._moov_candidates(b"moovjunk" + movie), [8])
        self.assertEqual(server._mp4_video_meta(movie)["prompt"], '{"1":{}}')
        self.assertEqual(server._mp4_video_meta(box(b"moov", box(b"udta", metadata)))["workflow"],
                         workflow.decode())
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.mov"
            path.write_bytes(movie)
            self.assertEqual(server.export_workflow(path)["json"], workflow.decode())

    def test_multislot_lora_widgets_are_preserved(self):
        multi = {"id": 1, "type": "Power Lora Loader", "widgets_values": [{"lora": "keep"}, {}]}
        single = {"id": 2, "type": "LoraLoader", "widgets_values": ["old", 0.2, 0.3]}
        server._apply_parsed({"nodes": [multi, single]}, {"loras": ["new.safetensors (0.8)"]})
        self.assertEqual(multi["widgets_values"], [{"lora": "keep"}, {}])
        self.assertEqual(single["widgets_values"], ["new.safetensors", 0.8, 0.3])

    def test_loramanager_shared_stacker_only_counts_enabled_loras_in_both_stages(self):
        def node(kind, **inputs):
            return {"class_type": kind, "inputs": inputs}

        slots = [{"name": f"lora-{i}.safetensors", "strength": 0.75, "active": i < 5}
                 for i in range(9)]
        stack_text = " ".join(f"<lora:lora-{i}:0.75>" for i in range(9))
        graph = {
            "1": node("UNETLoader", unet_name="base.safetensors"),
            "2": node("UNETLoader", unet_name="refiner.safetensors"),
            "3": node("Lora Stacker (LoraManager)", loras={"__value__": slots}, text=stack_text),
            "4": node("Lora Loader (LoraManager)", model=["1", 0],
                      loras={"__value__": []}, lora_stack=["3", 0]),
            "5": node("Lora Loader (LoraManager)", model=["2", 0],
                      loras={"__value__": []}, lora_stack=["3", 0]),
            "6": node("KSampler", model=["4", 0], steps=40),
            "7": node("KSampler", model=["5", 0], steps=40, latent_image=["6", 0]),
        }
        expected = [f"lora-{i}.safetensors (0.75)" for i in range(5)]
        parsed = server.parse_comfy_prompt(graph)
        self.assertEqual(parsed["loras"], expected)
        self.assertEqual([stage["loras"] for stage in parsed["models"]], [expected, expected])

        # 非堆叠输入名也不能读取上游槽位节点的 text 快照。
        graph["4"]["inputs"]["lora_syntax"] = ["3", 0]
        parsed = server.parse_comfy_prompt(graph)
        self.assertEqual(parsed["loras"], expected)
        self.assertEqual([stage["loras"] for stage in parsed["models"]], [expected, expected])

        # 主模型链同时从加载器和堆叠节点收到同一文件时，只计一条。
        graph["4"]["inputs"]["loras"]["__value__"] = [slots[0]]
        parsed = server.parse_comfy_prompt(graph)
        self.assertEqual(parsed["loras"], expected)
        self.assertEqual([stage["loras"] for stage in parsed["models"]], [expected, expected])

    def test_disabled_structured_lora_slots_block_text_fallback(self):
        slot = {"name": "disabled.safetensors", "strength": 0.75, "active": False}
        encodings = (
            {"loras": {"__value__": [slot]}},
            {"lora_1": {"lora": slot["name"], "strength": 0.75, "on": "off"}},
            {"lora_name": slot["name"], "strength_model": 0.75, "lora_switch": False},
            {"lora_data": json.dumps([slot])},
        )
        for encoded in encodings:
            with self.subTest(fields=list(encoded)):
                graph = {
                    "1": {"class_type": "Lora Loader (LoraManager)", "inputs": {
                        **encoded, "lora_syntax": "<lora:disabled:0.75>",
                        "text": "<lora:disabled:0.75>",
                    }},
                    "2": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "steps": 20}},
                }
                self.assertFalse(server.parse_comfy_prompt(graph).get("loras"))

    def test_lora_syntax_link_reads_text_nodes_but_not_structured_stack_inputs(self):
        graph = {
            "1": {"class_type": "PrimitiveStringMultiline", "inputs": {"value": "<lora:demo:0.7>"}},
            "2": {"class_type": "LoRA Text Loader", "inputs": {
                "loras": {"__value__": []}, "lora_syntax": ["1", 0],
            }},
            "3": {"class_type": "KSampler", "inputs": {"model": ["2", 0], "steps": 20}},
        }
        self.assertEqual(server.parse_comfy_prompt(graph)["loras"], ["demo (0.7)"])
        for key in ("lora_stack", "loras"):
            with self.subTest(key=key):
                graph["2"]["inputs"] = {key: ["1", 0]}
                self.assertFalse(server.parse_comfy_prompt(graph).get("loras"))

    def test_lora_slot_switch_accepts_boolean_numeric_and_string_values(self):
        for value in (False, 0, 0.0, " false ", "0", "OFF", "no"):
            with self.subTest(disabled=value):
                self.assertFalse(server._entry_active({"enabled": value}))
                self.assertFalse(server._lora_slot_on({"enabled_1": value}, "_1"))
        for value in (True, 1, -1, 0.5, " TRUE ", "1", "on", "yes"):
            with self.subTest(enabled=value):
                self.assertTrue(server._entry_active({"enabled": value}))
                self.assertTrue(server._lora_slot_on({"enabled_1": value}, "_1"))
        self.assertTrue(server._entry_active({}))
        self.assertFalse(server._entry_active({"active": "unknown", "on": "no"}))
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(nonfinite=value):
                self.assertIsNone(server._lora_switch_value(value))
                self.assertFalse(server._entry_active({"active": value, "on": "no"}))

    def test_sampling_chain_follows_saved_output_and_static_switches(self):
        def node(kind, **inputs):
            return {"class_type": kind, "inputs": inputs}

        def sample(source, seed, **inputs):
            return node("KSamplerAdvanced", model=["model", 0], latent_image=[source, 0],
                        noise_seed=seed, steps=["steps", 0], **inputs)

        graph = {
            "unused": sample("first", 901),
            "preview": node("PreviewImage", images=["unused", 0]),
            "muted": {**node("SaveImage", images=["unused", 0]), "mode": 2},
            "model": node("UNETLoader", unet_name="model.safetensors"),
            "latent": node("EmptyLatentImage", width=512, height=512),
            "quality": node("PrimitiveBoolean", value=True),
            "steps": node("ComfySwitchNode", switch=["quality", 0], on_false=8, on_true=30),
            "ratio": node("PrimitiveFloat", value=0.5),
            "split": node("ComfyMathExpression", expression="max(1, round(a * (1 - b)))",
                          **{"values.a": ["steps", 0], "values.b": ["ratio", 0]}),
            "use_mix": node("ComfyMathExpression", expression="a > 0", **{"values.a": ["ratio", 0]}),
            "first": sample("latent", 101, start_at_step=0, end_at_step=["split", 1]),
            "second": sample("first", 102, start_at_step=["split", 1], end_at_step=16),
            "switch": node("ComfySwitchNode", switch=["use_mix", 2],
                           on_false=["unused", 0], on_true=["second", 0]),
            "save": node("SaveImage", images=["switch", 0]),
        }
        for nodes in (graph, dict(reversed(list(graph.items())))):
            parsed = server.parse_comfy_prompt(nodes)
            self.assertFalse(parsed.get("_sampler_order_ambiguous"))
            self.assertEqual([(s["seed"], s["steps"], s["start_at_step"], s["end_at_step"])
                              for s in parsed["models"]], [(101, 30, 0, 15), (102, 30, 15, 16)])

        graph["use_mix"]["inputs"]["expression"] = "a.real > 0"
        parsed = server.parse_comfy_prompt(graph)
        self.assertTrue(parsed["_sampler_order_ambiguous"])
        self.assertEqual({s["seed"] for s in parsed["models"]}, {101, 102, 901})

    def test_sampling_chain_marks_distinct_saves_as_candidates(self):
        def node(kind, **inputs):
            return {"class_type": kind, "inputs": inputs}

        graph = {
            "model": node("UNETLoader", unet_name="model.safetensors"),
            "latent": node("EmptyLatentImage", width=512, height=512),
            "first": node("KSampler", model=["model", 0], steps=20, latent_image=["latent", 0]),
            "second": node("KSampler", model=["model", 0], steps=20, latent_image=["first", 0]),
            "save1": node("SaveImage", images=["first", 0]),
            "save2": node("SaveImage", images=["second", 0]),
        }
        parsed = server.parse_comfy_prompt(graph)
        self.assertTrue(parsed["_sampler_order_ambiguous"])
        self.assertEqual(len(parsed["models"]), 2)

        graph["save1"]["inputs"]["images"] = ["second", 0]
        self.assertFalse(server.parse_comfy_prompt(graph).get("_sampler_order_ambiguous"))

        for kind, media_input in (("VHS_VideoCombine", "images"), ("SaveVideo", "video")):
            with self.subTest(video_output=kind):
                graph["save1"]["inputs"]["images"] = ["first", 0]
                graph["save2"] = node(kind, **{media_input: ["second", 0]})
                parsed = server.parse_comfy_prompt(graph)
                self.assertTrue(parsed["_sampler_order_ambiguous"])
                self.assertEqual(len(parsed["models"]), 2)

                graph["save1"]["inputs"]["images"] = ["missing", 0]
                parsed = server.parse_comfy_prompt(graph)
                self.assertFalse(parsed.get("_sampler_order_ambiguous"))
                self.assertEqual(len(parsed["models"]), 2)

        del graph["save1"], graph["save2"]
        graph["dynamic"] = node("RuntimeBoolean")
        graph["switch"] = node("ComfySwitchNode", switch=["dynamic", 0],
                               on_true=["first", 0], on_false=["latent", 0])
        graph["save"] = node("SaveImage", images=["switch", 0])
        parsed = server.parse_comfy_prompt(graph)
        self.assertTrue(parsed["_sampler_order_ambiguous"])
        self.assertEqual(len(parsed["models"]), 1)

    def test_advanced_sampler_windows_follow_rgthree_output_slots(self):
        def node(kind, **inputs):
            return {"class_type": kind, "inputs": inputs}

        graph = {
            "1": node("UNETLoader", unet_name="anima_baseV10.safetensors"),
            "2": node("UNETLoader", unet_name="anima-aesthetic-v1.1.safetensors"),
            "3": node("KSampler Config (rgthree)", steps_total=40, refiner_step=20, cfg=4,
                      sampler_name="er_sde", scheduler="normal"),
            "4": node("PrimitiveInt", **{"Number": 0}),
            "5": node("KSamplerAdvanced", model=["1", 0], noise_seed=2**64 - 1,
                      steps=["3", 0], cfg=["3", 2], sampler_name=["3", 3], scheduler=["3", 4],
                      start_at_step=["4", 0], end_at_step=["3", 1]),
            "6": node("KSamplerAdvanced", model=["2", 0], noise_seed=2**64 - 1,
                      steps=["3", 0], cfg=["3", 2], sampler_name=["3", 3], scheduler=["3", 4],
                      start_at_step=["3", 1], end_at_step=["3", 0], latent_image=["5", 0]),
        }
        parsed = server.parse_comfy_prompt(graph)
        stages = parsed["models"]
        self.assertEqual([stage["name"] for stage in stages],
                         ["anima_baseV10.safetensors", "anima-aesthetic-v1.1.safetensors"])
        keys = ("sampler", "scheduler", "steps", "cfg", "seed", "start_at_step", "end_at_step")
        common = ("er_sde", "normal", 40, 4, 2**64 - 1)
        self.assertEqual([tuple(stage[k] for k in keys) for stage in stages],
                         [common + (0, 20), common + (20, 40)])
        self.assertEqual(tuple(parsed[k] for k in keys), common + (0, 20))

    def test_custom_sampler_windows_follow_guiders_and_split_sigmas(self):
        def node(kind, **inputs):
            return {"class_type": kind, "inputs": inputs}

        graph = {
            "1": node("UNETLoader", unet_name="base.safetensors"),
            "2": node("UNETLoader", unet_name="refiner.safetensors"),
            "3": node("CFGGuider", model=["1", 0], cfg=4),
            "4": node("DualCFGGuider", model=["2", 0], cfg_conds=4.5, cfg_cond2_negative=2),
            "5": node("BasicScheduler", model=["1", 0], scheduler="normal", steps=40, denoise=1),
            "6": node("SplitSigmas", sigmas=["5", 0], step=20),
            "7": node("KSamplerSelect", sampler_name="er_sde"),
            "8": node("RandomNoise", noise_seed=123),
            "9": node("DisableNoise"),
            "10": node("SamplerCustomAdvanced", guider=["3", 0], sampler=["7", 0],
                       sigmas=["6", 0], noise=["8", 0]),
            "11": node("SamplerCustomAdvanced", guider=["4", 0], sampler=["7", 0],
                       sigmas=["6", 1], noise=["9", 0], latent_image=["10", 0]),
        }
        keys = ("sampler", "scheduler", "steps", "cfg", "denoise", "start_at_step", "end_at_step")
        parsed = server.parse_comfy_prompt(graph)
        first = ("er_sde", "normal", 40, 4, 1, 0, 20)
        self.assertEqual(tuple(parsed[k] for k in keys), first)
        self.assertEqual([tuple(stage[k] for k in keys) for stage in parsed["models"]],
                         [first, ("er_sde", "normal", 40, 4.5, 1, 20, 40)])
        self.assertEqual(parsed["models"][0]["seed"], 123)
        self.assertNotIn("seed", parsed["models"][1])

        # 容许 SamplerCustom 直连 model/cfg，并按上一个切分之后的步段推算。
        graph["12"] = node("SplitSigmasDenoise", sigmas=["6", 1], denoise=0.5)
        graph["13"] = node("CustomSamplerObject")
        graph["11"] = node("SamplerCustom", model=["2", 0], cfg=6, sampler=["13", 0],
                           sigmas=["12", 1], latent_image=["10", 0])
        parsed = server.parse_comfy_prompt(graph)
        self.assertEqual(tuple(parsed["models"][1][k] for k in keys),
                         ("CustomSamplerObject", "normal", 40, 6, 0.5, 30, 40))
        graph["12"]["inputs"]["sigmas"] = ["12", 0]
        stage = server.parse_comfy_prompt(graph)["models"][1]
        self.assertNotIn("start_at_step", stage)
        self.assertNotIn("end_at_step", stage)

    def test_two_stage_custom_guider_loras_are_in_stage_and_flat_lists(self):
        def node(kind, **inputs):
            return {"class_type": kind, "inputs": inputs}
        graph = {
            "1": node("CheckpointLoaderSimple", ckpt_name="base.safetensors"),
            "2": node("LoraLoader", model=["1", 0], lora_name="first.safetensors", strength_model=0.5),
            "3": node("KSampler", model=["2", 0], steps=10, sampler_name="euler"),
            "4": node("LoraLoader", model=["1", 0], lora_name="second.safetensors", strength_model=0.8),
            "5": node("BasicGuider", model=["4", 0]),
            "6": node("SamplerCustomAdvanced", guider=["5", 0], latent_image=["3", 0]),
        }
        parsed = server.parse_comfy_prompt(graph)
        stages = [model["loras"] for model in parsed["models"]]
        self.assertEqual(stages, [["first.safetensors (0.5)"], ["second.safetensors (0.8)"]])
        self.assertEqual(parsed["loras"], stages[0] + stages[1])

    def test_windows_root_migration_preserves_relative_name(self):
        import ntpath
        for old, new in (("D:\\", "E:\\gallery"), ("D:\\gallery", "E:\\"),
                         ("D:\\", "E:\\"), ("D:\\a\\b", "E:\\x\\y")):
            with self.subTest(old=old, new=new), patch.object(server, "os", SimpleNamespace(
                    path=SimpleNamespace(normpath=ntpath.normpath, normcase=ntpath.normcase,
                                         join=ntpath.join, isabs=ntpath.isabs,
                                         splitdrive=ntpath.splitdrive, isfile=lambda path: True), sep="\\")):
                source, dest = ntpath.join(old, "sub", "first.png"), ntpath.join(new, "sub", "first.png")
                self.assertEqual(server._migrate_target(source, server._dir_cmp(old), new), dest)

    def test_jpeg_header_accepts_repeated_marker_prefix(self):
        jpeg = b"\xff\xd8\xff\xff\xff\xc0\x00\x11\x08\x00\x10\x00\x20" + bytes(12)
        self.assertEqual(server._parse_head(jpeg), (32, 16))


class OptionalDependencies(unittest.TestCase):
    def test_lora_database_keeps_active_library_priority(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            models = root / "models" / "loras"
            models.mkdir(parents=True)
            model = models / "sample.safetensors"
            model.write_bytes(b"fixture")
            manager = root / "manager"
            (manager / "cache" / "model").mkdir(parents=True)
            (manager / "settings.json").write_text(
                json.dumps({"active_library": "active", "libraries": {"active": []}}), encoding="utf-8")
            alias_path = os.path.join(str(models), "..", "loras", model.name)
            for db, mid in ((manager / "cache" / "model" / "active.sqlite", 10),
                            (manager / "cache" / "model_cache.sqlite", 20)):
                with sqlite3.connect(db) as connection:
                    connection.execute("CREATE TABLE models (model_type, file_path, modified, size, sha256, civitai_model_id, civitai_id)")
                    connection.executemany("INSERT INTO models VALUES (?, ?, ?, ?, ?, ?, ?)", [
                        ("lora", None, 0, 0, None, 999, None),
                        ("lora", alias_path, model.stat().st_mtime, model.stat().st_size, None, mid, None),
                    ])
                connection.close()
            with patch.dict(os.environ, {"LORA_MANAGER_SETTINGS_DIR": str(manager), "LOCALAPPDATA": directory}):
                result = lora_links.Resolver()._resolve(model.name, None, root, root)
            self.assertEqual(result.get("source"), "LoRA Manager")
            self.assertIn("/models/10", result["url"])

    def test_lora_cache_discards_corrupt_entries(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "lora-links-cache.json"
            path.write_text('{"bad":42,"also-bad":{"time":"today","value":"wrong"}}', encoding="utf-8")
            resolver = lora_links.Resolver()
            self.assertIsNone(resolver._cache_get(root, "also-bad"))
            resolver._cache_set(root, "valid", "value")
            self.assertEqual(set(json.loads(path.read_bytes())), {"valid"})

    def test_lora_cache_tolerates_a_small_clock_rollback(self):
        resolver = lora_links.Resolver()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with patch.object(lora_links.time, "time", return_value=1000):
                resolver._cache_set(root, "valid", "value")
            with patch.object(lora_links.time, "time", return_value=750):
                self.assertEqual(resolver._cache_get(root, "valid"), "value")
            with patch.object(lora_links.time, "time", return_value=600):
                self.assertIsNone(resolver._cache_get(root, "valid"))

    def test_nsfw_requires_numpy(self):
        with patch.multiple(nsfw, HAS_NP=False, HAS_ORT=True, HAS_PIL=True,
                            _LOAD_ERR={}, _ensure_deps=lambda: False):
            self.assertTrue(all(not card["ready"] for card in nsfw.available_models()))
            self.assertEqual(nsfw._session("lite"), (None, None))
            self.assertIn("numpy", nsfw._LOAD_ERR["lite"])


class WebSocketTests(unittest.TestCase):
    def test_first_frame_can_share_handshake_read(self):
        import socket

        class Socket:
            def __init__(self, data):
                self.data = data
                self.closed = False

            def recv(self, size):
                chunk, self.data = self.data[:size], self.data[size:]
                return chunk

            def sendall(self, data):
                pass

            def settimeout(self, timeout):
                pass

            def close(self):
                self.closed = True

        socket_ = Socket(b"HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\n\r\n\x81\x02ok")
        with patch.object(socket, "create_connection", return_value=socket_):
            connection = ws_client.ws_connect("ws://127.0.0.1:9999/test")
            self.assertEqual(ws_client.ws_recv(connection), b"ok")
        for invalid in (b"", b"HTTP/1.1 101 Switching Protocols\r\nX-Large: " + b"a" * 65536):
            socket_ = Socket(invalid)
            with patch.object(socket, "create_connection", return_value=socket_):
                with self.assertRaises(RuntimeError):
                    ws_client.ws_connect("ws://127.0.0.1:9999/test")
            self.assertTrue(socket_.closed)

    def test_ipv6_url_accept_validation_and_frame_size_limit(self):
        import base64
        import socket

        class CapturingSocket:
            def __init__(self, accept_mode):
                self.accept_mode = accept_mode
                self.sent = b""
                self.buf = b""
                self.closed = False

            def sendall(self, data):
                self.sent += data
                if b"\r\n\r\n" in self.sent and not self.buf:
                    key = ""
                    for line in self.sent.decode("latin-1").split("\r\n"):
                        if line.lower().startswith("sec-websocket-key:"):
                            key = line.split(":", 1)[1].strip()
                    if self.accept_mode == "valid":
                        acc = base64.b64encode(hashlib.sha1(
                            (key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode("ascii")
                        ).digest()).decode("ascii")
                    else:
                        acc = "bad-accept-value"
                    self.buf = (
                        f"HTTP/1.1 101 Switching Protocols\r\n"
                        f"Upgrade: websocket\r\nSec-WebSocket-Accept: {acc}\r\n\r\n"
                    ).encode("ascii")

            def recv(self, size):
                chunk, self.buf = self.buf[:size], self.buf[size:]
                return chunk

            def settimeout(self, timeout):
                pass

            def close(self):
                self.closed = True

        seen_addr = []
        good = CapturingSocket("valid")
        with patch.object(socket, "create_connection",
                          side_effect=lambda addr, timeout=None: (seen_addr.append(addr), good)[1]):
            conn = ws_client.ws_connect("ws://[::1]:8188/ws?clientId=1")
        self.assertEqual(seen_addr[0], ("::1", 8188))
        self.assertIn(b"Host: [::1]:8188\r\n", good.sent)

        # 超限帧（64-bit length > MAX_WS_FRAME_BYTES）必须被拒绝
        good.buf = b"\x82\x7f" + struct.pack("!Q", ws_client.MAX_WS_FRAME_BYTES + 1)
        with self.assertRaises(RuntimeError):
            ws_client.ws_recv(conn)

        bad = CapturingSocket("invalid")
        with patch.object(socket, "create_connection", return_value=bad):
            with self.assertRaises(RuntimeError):
                ws_client.ws_connect("ws://127.0.0.1:8188/ws")
        self.assertTrue(bad.closed)


if __name__ == "__main__":
    unittest.main()
