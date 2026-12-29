import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "process"))
import bundles


class Bundles(unittest.TestCase):
    def test_measures(self):
        short, long = "Israeli strike kills 2 in Gaza", "Israeli strike kills 2 in Gaza, other Mideast news"
        self.assertEqual(bundles.containment(short, long), 1.0)
        self.assertLess(bundles.jaccard(short, long), 1.0)
        self.assertEqual(bundles.jaccard("Gold price", "Boxing final"), 0.0)

    def test_spelling_and_numbers(self):
        self.assertEqual(bundles.squash("U.S. by-election"), "us. byelection")
        self.assertTrue(bundles.numbers_conflict("424 booked for drunk driving", "304 booked for drunk driving"))
        self.assertFalse(bundles.numbers_conflict("9,200 measles cases", "9,200 measles cases in 2026"))

    def test_everyone_must_match_everyone(self):
        table = [[1, 0.9, 0.1], [0.9, 1, 0.9], [0.1, 0.9, 1]]
        self.assertEqual(bundles.group(table, 0.8), [[0, 1], [2]])

    def test_keeps_the_differences(self):
        out = bundles.describe(["Court clears poll", "High Court clears poll, 3 file appeal"])
        self.assertEqual(out["core"], ["court", "clears", "poll"])
        self.assertEqual(out["added"], [[], ["high", "3", "file", "appeal"]])
        self.assertTrue(out["numbers_differ"])


if __name__ == "__main__":
    unittest.main()
