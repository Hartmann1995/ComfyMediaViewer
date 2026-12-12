import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import server


class PromptSearchScopes(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        gallery = Path(tmp.name).resolve() / "gallery"
        self.base = gallery / "current"
        self.chosen = gallery / "other" / "match.png"
        self.also = self.base / "match.png"
        hidden = gallery / "hidden" / "match.png"
        historical = gallery.parent / "gallery-old" / "match.png"
        missing = gallery / "missing.png"
        paths = [self.chosen, self.also, hidden, historical, missing]
        for path in paths[:-1]:
            path.parent.mkdir(exist_ok=True, parents=True)
            path.touch()
        entry = dict(pos="nature", neg="", model="", loras="", size=1, mtime=1)
        index = {str(p): entry for p in paths}
        # The target is older than the first 2,000 hits for this keyword.
        index.update({str(self.base / f"{i}.png"): dict(entry, mtime=i+2)
                      for i in range(2001)})
        cats = {str(p): {"cat": "picked" if p != self.also else "other"} for p in paths}
        marks = {str(p): {"state": "review" if p != self.also else "publish"} for p in paths}
        mock = patch.multiple(
            server, STATE=dict(server.STATE, root=str(gallery)),
            IDX=dict(server.IDX, root=str(gallery), map=index),
            dims_of=lambda *_a, **_k: (1, 1),
            load_favs=lambda: cats, load_marks=lambda: marks,
            load_recent=lambda: [{"path": str(p)} for p in paths if p != self.also],
            hidden_snapshot=lambda *_: {os.path.normcase(str(hidden.parent))},
            load_tags=lambda: {}, nsfw_ctx=lambda: None, nsfw_fields=lambda *_: ("unknown", -1),
            log=lambda *_: None,
        )
        mock.start()
        self.addCleanup(mock.stop)

    def test_cross_directory_scopes_intersect_live_index_before_limiting(self):
        for filters in (dict(scope="fav", cat="picked"), dict(scope="recent"),
                        dict(scope="marked", state="review")):
            with self.subTest(**filters):
                result = server.search_index("nature", str(self.base), limit=2000, **filters)
                self.assertEqual(result["matched"], 1)
                self.assertFalse(result["truncated"])
                self.assertEqual([r["path"] for r in result["results"]], [str(self.chosen)])
                if filters["scope"] == "marked":
                    self.assertEqual(result["results"][0]["mark"], "review")
        result = server.search_index("nature", str(self.base), limit=2000)
        self.assertTrue(result["truncated"])
        self.assertEqual(result["matched"], 2002)
        self.assertEqual(server.search_index("nature", scope="fav", cat="*")["matched"], 2)
        self.assertEqual(server.search_index("nature", scope="marked", state="*")["matched"], 2)
        with patch.dict(server.IDX, root="previous"):
            self.assertEqual(server.search_index("nature", scope="fav")["matched"], 0)
