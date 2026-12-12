from copy import deepcopy
import os
from pathlib import Path
import shutil
import tempfile
import threading
import unittest
from unittest.mock import patch

import dupe_files
import server


@unittest.skipUnless(server.HAS_PIL, "Pillow required")
class DuplicateScan(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        # Match /api/dupes, which resolves Windows short paths before scanning.
        self.root = Path(directory.name).resolve(strict=True)
        patcher = patch.multiple(server, hidden_snapshot=lambda: set(),
                                 _dh_map=lambda: {}, _dh_store=lambda *_: None,
                                 _dh_save=lambda *_, **__: None)
        patcher.start()
        self.addCleanup(patcher.stop)

    def png(self, name, size=(32, 32), color="red", prompt="first"):
        from PIL.PngImagePlugin import PngInfo

        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        meta = PngInfo()
        meta.add_text("prompt", prompt)
        server.Image.new("RGB", size, color).save(path, pnginfo=meta)
        return path

    def test_perceptual_collision_is_similar_only(self):
        red = self.png("red.png")
        blue = self.png("blue.png", size=(48, 48), color="blue")
        self.assertEqual(server._dhash(red), server._dhash(blue))

        result = server.find_dupes(self.root, False)
        self.assertEqual(len(result["groups"]), 1)
        group = result["groups"][0]
        self.assertFalse(group["exact"])
        self.assertEqual(group["maxdist"], 0)

    def test_exact_copies_are_found_within_a_mixed_perceptual_bucket(self):
        first = self.png("first.png")
        other_prompt = self.png("other-prompt.png", prompt="other")
        copy = self.root / "copy.png"
        shutil.copy2(first, copy)
        self.assertEqual(first.stat().st_size, other_prompt.stat().st_size)
        self.assertEqual(server._dhash(first), server._dhash(other_prompt))

        groups = server.find_dupes(self.root, False)["groups"]
        exact = [{item["name"] for item in g["items"]} for g in groups if g["exact"]]
        self.assertEqual(exact, [{"first.png", "copy.png"}])
        similar = [g for g in groups if not g["exact"]]
        self.assertEqual(len(similar), 1)
        self.assertIn("other-prompt.png", {item["name"] for item in similar[0]["items"]})

    def test_failed_content_verification_cannot_confirm_a_duplicate(self):
        first = self.png("first.png")
        shutil.copy2(first, self.root / "copy.png")
        with patch.object(server, "_dupe_content_hash", side_effect=OSError):
            result = server.find_dupes(self.root, False)
        self.assertFalse(result["groups"])
        self.assertEqual(result["failed"], 2)

    def test_recursive_scan_reports_the_depth_limit(self):
        self.png("top.png")
        depth = Path(*(["nested"] * 11))
        self.png(depth / "deep.png")
        result = server.find_dupes(self.root, True, limit=0)
        self.assertEqual(result["scanned"], 1)
        self.assertTrue(result["truncated"])
        self.assertEqual(result["skipped_dirs"], 1)
        self.assertEqual(result["skipped_dir_names"], [str(depth)])

    def test_recursive_scan_reports_unreadable_directories(self):
        self.png("top.png")
        self.png("unreadable/file.png")
        scandir = server.os.scandir

        def reject_subdirectory(path):
            if Path(path).name == "unreadable":
                raise PermissionError(path)
            return scandir(path)

        with patch.object(server.os, "scandir", side_effect=reject_subdirectory):
            result = server.find_dupes(self.root, True, limit=0)
        self.assertTrue(result["truncated"])
        self.assertEqual(result["skipped_dirs"], 1)
        self.assertEqual(result["skipped_dir_names"], ["unreadable"])

    def test_hitting_limit_exactly_does_not_truncate_a_complete_scan(self):
        self.png("first.png")
        self.assertFalse(server.find_dupes(self.root, True, limit=1)["truncated"])
        self.png("subfolder/second.png")
        result = server.find_dupes(self.root, True, limit=1)
        self.assertTrue(result["truncated"])
        self.assertTrue(result["scan_limited"])


@unittest.skipUnless(os.name == "nt" and server.HAS_PIL, "Windows handle operations and Pillow")
class DuplicateDeletion(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        data = Path(directory.name).resolve() / "data"
        self.root = data.parent / "gallery"
        self.root.mkdir()
        patcher = patch.multiple(
            server, DATA_DIR=data, TRASH_DIR=data / "trash", DATA_LOCK_FILE=data / ".data.lock",
            FAV_FILE=data / "favorites.json", TAGS_FILE=data / "tags.json", MARKS_FILE=data / "marks.json",
            STATE={"root": str(self.root)}, IDX={"map": {}}, _DUPE_SCANS={}, TRASH_BATCH_CHUNK=1,
            hidden_snapshot=lambda: set(), _dh_map=lambda: {}, _dh_store=lambda *_: None,
            _dh_save=lambda *_, **__: None, census_invalidate=lambda: None)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.first = self.png("A.png")
        self.second = self.png("B.png")
        self.original = self.first.read_bytes()

    def png(self, name, color="red"):
        path = self.root / name
        server.Image.new("RGB", (32, 32), color).save(path)
        return path

    def scan(self):
        return server.find_dupes(self.root, False, snapshot=server._root_snapshot())

    def request(self, *, exact=True):
        scan = self.scan()
        groups = []
        for group in scan["groups"]:
            if group["exact"] != exact:
                continue
            items = sorted(group["items"], key=lambda item: item["path"])
            groups.append({"group_id": group["group_id"], "keep": [items[0]["item_id"]],
                           "remove": [item["item_id"] for item in items[1:]]})
        self.assertTrue(groups)
        return {"scan_id": scan["scan_id"], "request_id": "request",
                "kind": "exact" if exact else "reviewed_similar", "groups": groups}

    def submit(self, request):
        response, status = server._dupe_delete(request)
        self.assertEqual(status, 200, response)
        return response

    def assert_unchanged(self, *paths):
        for p in (self.first, self.second, *paths):
            self.assertEqual(p.read_bytes(), self.original)
        self.assertEqual(server.load_trash(strict=True), {})
        self.assertEqual(server.trash_orphans(), [])

    def test_preflight_validates_every_group_before_any_write(self):
        self.png("C.png", "blue")
        self.png("D.png", "blue")
        request = self.request()
        self.assertEqual(len(request["groups"]), 2)
        for field, value in (("keep", []), ("remove", []), ("remove", ["invalid"]),
                             ("remove", request["groups"][1]["keep"]), ("group_id", "invalid")):
            bad = deepcopy(request)
            bad["groups"][1][field] = value
            self.assertEqual(server._dupe_delete(bad)[1], 400)
        repeated = request["groups"][:1] * 2
        self.assertEqual(server._dupe_delete(dict(request, groups=repeated))[1], 400)
        with patch.object(server, "DELETE_MAX_PATHS", 1):
            self.assertEqual(server._dupe_delete(request)[1], 400)
        self.assert_unchanged()
        self.assertEqual(len(list(self.root.glob("*.png"))), 4)
        self.first.unlink()
        response = self.submit(request)
        self.assertEqual(len(response["skipped"]), 1)
        self.assertEqual(response["deleted_paths"], [str(self.root / "D.png")])
        self.assertEqual(self.second.read_bytes(), self.original)

    def test_identical_replacements_same_size_and_mtime_do_not_match_scan(self):
        request = self.request()
        new = self.original[:-1] + bytes([self.original[-1] ^ 1])
        for path in (self.first, self.second):
            st = path.stat()
            path.write_bytes(new)
            os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns))
        response = self.submit(request)
        self.assertEqual(response["skipped"][0]["reason"], "file_changed")
        self.assertEqual(response["deleted_paths"], [])
        self.assertEqual(self.first.read_bytes(), new)
        self.assertEqual(self.second.read_bytes(), new)

    def test_expiry_and_return_to_same_root_do_not_revive_old_scan(self):
        request = self.request()
        server._DUPE_SCANS[request["scan_id"]]["until"] = 0
        self.assertEqual(server._dupe_delete(request)[1], 409)
        request = self.request()
        with server.STATE_LOCK:
            server._set_root_locked(str(self.root.parent))
            server._set_root_locked(str(self.root))
        self.assertEqual(server._dupe_delete(request)[1], 409)
        self.assert_unchanged()

    def test_directory_switch_requires_restart_before_dupe_cleanup(self):
        request = self.request()
        with patch.object(server, "_DATADIR_PENDING", True):
            self.assertEqual(server._dupe_delete(request)[1], 409)
        self.assertEqual(server._dupe_delete(request)[1], 409)
        self.assert_unchanged()

    def test_hard_links_are_not_deletable(self):
        os.link(self.first, self.root / "alias.png")
        scan = self.scan()
        self.assertNotIn("group_id", scan["groups"][0])
        self.assert_unchanged()

    def test_similar_requires_separate_confirmation_and_verified_digest(self):
        self.png("B.png", "blue")
        request = self.request(exact=False)
        self.assertEqual(server._dupe_delete(dict(request, kind="exact"))[1], 400)
        self.png("B.png", "green")
        self.assertTrue(self.submit(request)["skipped"])
        self.assertEqual(self.submit(self.request(exact=False))["deleted_paths"], [str(self.second)])

    def test_handles_protect_keeper_and_remove_during_commit_and_replay_is_safe(self):
        request = self.request()
        other_window = self.request()
        rename = dupe_files._rename
        started, release = threading.Event(), threading.Event()
        responses = []

        def pause(file, path):
            started.set()
            if not release.wait(10):
                raise TimeoutError("fixture timed out")
            rename(file, path)

        with patch.object(dupe_files, "_rename", side_effect=pause):
            worker = threading.Thread(target=lambda: responses.append(server._dupe_delete(request)))
            worker.start()
            try:
                self.assertTrue(started.wait(3))
                self.assertEqual(server._dupe_delete(request)[1], 409)
                for path in (self.first, self.second):
                    with self.assertRaises(PermissionError):
                        path.write_bytes(b"replacement")
                    with self.assertRaises(PermissionError):
                        path.unlink()
            finally:
                release.set()
                worker.join(10)
        self.assertEqual(responses[0][0]["deleted_paths"], [str(self.second)])
        self.assertEqual(server._dupe_delete(request), responses[0])
        self.assertTrue(self.submit(other_window)["skipped"])
        self.assertEqual(len(server.load_trash()), 1)

    def test_failure_on_second_move_rolls_back_whole_group(self):
        third = self.png("C.png")
        rename = dupe_files._rename

        def fail_second(file, path):
            if path.parent == server.TRASH_DIR and not self.second.exists():
                raise OSError("fixture")
            rename(file, path)
        with patch.object(dupe_files, "_rename", side_effect=fail_second):
            response = self.submit(self.request())
        self.assertEqual(response["deleted_paths"], [])
        self.assertTrue(response["failed"])
        self.assert_unchanged(third)

    def test_inflight_index_does_not_republish_removed_paths(self):
        request = self.request()
        cache = server.DATA_DIR / "prompt_index.json"
        save = server._save_idx_cache
        responses = []

        def delete_during_publication(*args):
            save(*args)
            responses.append(self.submit(request))

        with patch.multiple(server, IDX_FILE=cache, IDX_GEN=[1], IDX={"map": {}, "root": None},
                            hidden_snapshot=lambda *_: set()):
            with patch.object(server, "_save_idx_cache", side_effect=delete_during_publication):
                server._index_builder(str(self.root), 1)
            self.assertEqual(responses[0]["deleted"], 1)
            self.assertEqual(set(server.IDX["map"]), {str(self.first)})
            # 旧盘上缓存中仍有该路径，下一次增量校验时不能重新发布。
            observed = []

            def check_during_scan(*_):
                observed.append(set(server.IDX["map"]))
                return set()

            with patch.object(server, "hidden_snapshot", side_effect=check_during_scan):
                server._index_builder(str(self.root), 1)
            self.assertEqual(observed, [{str(self.first)}])
            self.assertFalse(server.IDX["building"])
            self.assertEqual(set(server.IDX["map"]), {str(self.first)})

    def test_index_failure_rolls_back_cross_volume_copies_without_losing_metadata(self):
        third = self.png("C.png")
        server.tags_add(str(self.second), "preserved")
        with patch.object(dupe_files, "_same_volume", return_value=False), \
                patch.object(server, "save_trash", return_value=False):
            response = self.submit(self.request())
        self.assertTrue(response["failed"])
        self.assert_unchanged(third)
        self.assertEqual(server.load_tags(), {str(self.second): ["preserved"]})
        self.assertEqual(list(self.root.glob("*.part")), [])

    def test_rollback_never_overwrites_new_file_and_reports_recovery_location(self):
        def occupy(index):
            self.second.write_bytes(b"new image")
            return False
        with patch.object(server, "save_trash", side_effect=occupy):
            response = self.submit(self.request())
        self.assertEqual(response["deleted_paths"], [])
        self.assertEqual(self.second.read_bytes(), b"new image")
        recovery = response["recovery_required"][0]
        self.assertEqual(Path(recovery["path"]).read_bytes(), self.original)
        self.assertTrue(Path(recovery["journal"]).is_file())

    def test_cross_volume_restore_recovers_favorites_tags_and_marks(self):
        path = str(self.second)
        server.set_fav(path, cat="my category", on=True)
        server.tags_add(path, "blue")
        server.mark_set(path, "review")
        with patch.object(dupe_files, "_same_volume", return_value=False):
            response = self.submit(self.request())
        self.assertEqual(response["deleted_paths"], [path])
        self.assertEqual(response["meta_failed"], [])
        self.assertEqual((server.load_favs(), server.load_tags(), server.load_marks()), ({}, {}, {}))
        self.assertTrue(server.trash_restore(next(iter(server.load_trash())))["ok"])
        self.assert_unchanged()
        self.assertEqual(server.load_favs()[path]["cat"], "my category")
        self.assertEqual(server.load_tags()[path], ["blue"])
        self.assertEqual(server.load_marks()[path]["state"], "review")
