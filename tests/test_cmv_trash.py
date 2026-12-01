import contextlib
import errno
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch

import server


class TrashOperations(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        patcher = patch.multiple(server, TRASH_DIR=self.root / "trash",
                                 DATA_LOCK_FILE=self.root / ".data.lock",
                                 TRASH_BATCH_CHUNK=1, inside_root=lambda p: p.parent == self.root)
        patcher.start()
        self.addCleanup(patcher.stop)

    def media(self, name):
        path = self.root / name
        path.write_bytes(name.encode("ascii"))
        return path

    def test_real_lock_timeout_restores_original(self):
        image = self.media("first.png")
        started, release = threading.Event(), threading.Event()

        def hold_lock():
            with server._data_lock() as ok:
                if ok:
                    started.set()
                    release.wait(10)

        holder = threading.Thread(target=hold_lock)
        holder.start()
        try:
            self.assertTrue(started.wait(2))
            error, key = server.trash_move_many([image])[str(image)]
            self.assertIsNone(key)
            self.assertIn("数据目录正忙", error)
            self.assertEqual(image.read_bytes(), b"first.png")
            self.assertEqual(server.trash_orphans(), [])
        finally:
            release.set()
            holder.join()

    def test_slow_move_allows_settings_write(self):
        image = self.media("first.png")
        started, release = threading.Event(), threading.Event()
        result = []
        move = server._move_trash_file

        def slow_move(src, dest):
            started.set()
            if not release.wait(10):
                raise RuntimeError("test synchronization timed out")
            return move(src, dest)

        with patch.object(server, "_move_trash_file", side_effect=slow_move):
            deletion = threading.Thread(target=lambda: result.append(server.trash_move_many([image])))
            deletion.start()
            try:
                self.assertTrue(started.wait(2))
                with server._store_lock(server.SETTINGS_LOCK, "设置"):
                    (self.root / "settings.json").write_text("{}", encoding="utf-8")
            finally:
                release.set()
                deletion.join()
        self.assertIsNone(result[0][str(image)][0])
        self.assertEqual(len(server.load_trash()), 1)

    def test_timeout_on_second_chunk_keeps_first_registered(self):
        first, second, third = [self.media(name + ".png") for name in ("first", "second", "third")]
        calls = 0

        @contextlib.contextmanager
        def locking():
            nonlocal calls
            calls += 1
            yield calls == 1

        with patch.object(server, "_data_lock", locking):
            results = server.trash_move_many([first, second, third])
        self.assertIsNone(results[str(first)][0])
        self.assertIn("已退回", results[str(second)][0])
        self.assertIn("数据目录正忙", results[str(third)][0])
        self.assertEqual(second.read_bytes(), b"second.png")
        self.assertEqual(third.read_bytes(), b"third.png")
        self.assertFalse(first.exists())
        self.assertEqual(server.trash_orphans(), [])
        self.assertTrue(server.trash_restore(results[str(first)][1])["ok"])
        self.assertEqual(first.read_bytes(), b"first.png")

    def test_failed_index_write_rolls_back_current_chunk_only(self):
        first, second = self.media("first.png"), self.media("second.png")
        save = server.save_trash
        with patch.object(server, "save_trash",
                          side_effect=lambda index: save(index) if len(index) == 1 else False):
            results = server.trash_move_many([first, second])
        self.assertIsNone(results[str(first)][0])
        self.assertIn("已退回", results[str(second)][0])
        self.assertEqual(second.read_bytes(), b"second.png")
        self.assertEqual(server.trash_orphans(), [])
        self.assertEqual(len(server.load_trash()), 1)

    def test_rollback_keeps_a_new_file_with_the_original_name(self):
        image = self.media("first.png")

        @contextlib.contextmanager
        def locking():
            self.assertFalse(image.exists())
            image.write_bytes(b"new file")
            yield False

        with patch.object(server, "_data_lock", locking):
            error, key = server.trash_move_many([image])[str(image)]
        self.assertIsNone(key)
        restored = image.with_name("first (恢复).png")
        self.assertIn(restored.name, error)
        self.assertEqual(restored.read_bytes(), b"first.png")
        self.assertEqual(image.read_bytes(), b"new file")
        self.assertEqual(server.trash_orphans(), [])

    def test_rollback_error_reports_saved_copy(self):
        image = self.media("first.png")
        with patch.object(server, "_rollback_move", side_effect=OSError("fixture")), \
                patch.object(server, "save_trash", return_value=False):
            error, key = server.trash_move_many([image])[str(image)]
        self.assertIsNone(key)
        copies = list(server.TRASH_DIR.glob("*.png"))
        self.assertEqual(len(copies), 1)
        self.assertEqual(copies[0].read_bytes(), b"first.png")
        self.assertIn(str(copies[0]), error)

    def test_cross_volume_copy_cannot_overwrite_and_cleans_partial_copy(self):
        image, target = self.media("first.png"), self.media("second.png")
        with patch.multiple(server.os, rename=lambda *a, **k: self.cross_device(),
                            link=lambda *a, **k: self.cross_device()):
            with self.assertRaises(FileExistsError):
                server._move_trash_file(image, target)
            self.assertEqual(target.read_bytes(), b"second.png")
            target.unlink()
            def interrupted(source, dest):
                dest.write(source.read(1))
                raise OSError("test copy interrupted")
            with patch.object(server.shutil, "copyfileobj", side_effect=interrupted):
                with self.assertRaisesRegex(OSError, "test copy interrupted"):
                    server._move_trash_file(image, target)
            self.assertFalse(target.exists())
            self.assertEqual(image.read_bytes(), b"first.png")
            server._move_trash_file(image, target)
        self.assertFalse(image.exists())
        self.assertEqual(target.read_bytes(), b"first.png")

    @staticmethod
    def cross_device():
        raise OSError(errno.EXDEV, "cross-volume move")
