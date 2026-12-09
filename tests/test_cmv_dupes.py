from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

import server


@unittest.skipUnless(server.HAS_PIL, "Pillow required")
class DuplicateScan(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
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
