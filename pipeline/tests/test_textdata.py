import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).parents[1] / "process"), str(Path(__file__).parents[1] / "collect")]
import textdata


class TextData(unittest.TestCase):
    def test_page_furniture_is_removed(self):
        import capture
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "f.db"
            db = sqlite3.connect(path)
            db.executescript(capture.SCHEMA)
            for i in range(5):  # run 1 is on every page of this paper; run 10 + i is on one page
                db.execute("INSERT INTO pages VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                           (f"u{i}", "a", "", 200, "", 9, "lead", "{}", "{}", f"[1,{10 + i}]", "[]", "[10]" if i == 0 else None))
            db.commit()
            db.close()
            found = textdata.load(["u0", "missing"], path)
        self.assertEqual(set(found), {"u0"})
        self.assertEqual(found["u0"]["runs"], {10})
        self.assertEqual(found["u0"]["quoted"], {10})

    def test_set_measures(self):
        self.assertEqual(textdata.containment({1, 2}, {1, 2, 3, 4}), 1.0)
        self.assertEqual(textdata.jaccard({1, 2}, {1, 2, 3, 4}), 0.5)
        self.assertEqual(textdata.containment(set(), {1}), 0.0)

    def test_facts(self):
        self.assertEqual(textdata.facts({"names": {"rao": 1}, "words": {"rao": 1, "75": 1, "crore": 1}}), {"rao", "75"})

    def test_missing_text_falls_back_to_the_headline(self):
        a = {"words": {"flood": 2, "river": 1}, "names": {}}
        b = {"words": {"flood": 1, "bridge": 1}, "names": {}}
        text = textdata.cosine_table([a, b, None], "words")
        self.assertTrue(np.isnan(text[0, 2]) and 0 < text[0, 1] < 1)
        headline = np.full((3, 3), 0.5, dtype=np.float32)
        mixed = textdata.blend([headline, text], [1, 1])
        self.assertAlmostEqual(float(mixed[0, 2]), 0.5)
        self.assertAlmostEqual(float(mixed[0, 1]), (0.5 + float(text[0, 1])) / 2, places=5)


if __name__ == "__main__":
    unittest.main()
