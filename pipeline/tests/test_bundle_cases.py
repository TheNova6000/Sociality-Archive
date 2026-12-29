"""Typical situations of a news story, with bundles known by construction (bundle_cases.json), and the owner's examples.
A case in NOT_YET is wrong today. It is listed so that nobody forgets it; when it starts to work, the test says so."""
import json
import sys
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "process"))
import pieces

ROOT = HERE.parents[1]
CASES = json.loads((HERE / "bundle_cases.json").read_text("utf-8"))
NOT_YET = {"accident, arrest, order", "court case", "earthquake", "policy", "same name, other matter", "space mission", "long story"}


def same_groups(a, b):
    a, b = np.array(a), np.array(b)
    return ((a[:, None] == a) == (b[:, None] == b)).all()


def score(found, true):
    """B-cubed: for every headline, how pure is its bundle and how complete; 1 is perfect."""
    found, true = np.array(found), np.array(true)
    f, t = found[:, None] == found, true[:, None] == true
    return (f & t).sum(1) / f.sum(1), (f & t).sum(1) / t.sum(1)


@unittest.skipUnless((ROOT / "data/word-vectors.npz").exists() and (ROOT / "data/events.json").exists(), "needs the archive")
class BundleCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        events = json.loads((ROOT / "data/events.json").read_text("utf-8"))["events"]
        cls.archive = pieces.Archive([a for e in events for a in e["articles"]], ROOT / "data/word-vectors.npz")
        cls.found = {c["name"]: pieces.group_bundles(c["headlines"], cls.archive) for c in CASES}

    def test_cases(self):
        for case in CASES:
            with self.subTest(case["name"], why=case["why"]):
                right = same_groups(self.found[case["name"]], case["bundles"])
                if case["name"] in NOT_YET:
                    self.assertFalse(right, "works now: take it out of NOT_YET")
                else:
                    self.assertTrue(right, list(zip(self.found[case["name"]], case["headlines"])))

    def test_all_cases_together(self):
        pure, whole = (np.concatenate(x).mean() for x in zip(*(score(self.found[c["name"]], c["bundles"]) for c in CASES)))
        self.assertGreater(2 * pure * whole / (pure + whole), 0.88)

    def test_order_of_equal_reports_does_not_matter(self):
        case = next(c for c in CASES if c["name"] == "one message, many wordings")
        self.assertTrue(same_groups(pieces.group_bundles(case["headlines"][::-1], self.archive), case["bundles"][::-1]))

    def test_the_newest_kind_counts(self):
        kinds = pieces.newest_kinds(["Student found dead", "CBI takes over probe into death", "Warden arrested over death", "Lake cleaned"])
        self.assertEqual(kinds, [{"harm"}, {"probe"}, {"arrest"}, set()])

    def test_strange_headlines_do_not_break_it(self):
        self.assertEqual(len(pieces.group_bundles(["Zzyx qwrt"], self.archive)), 1)
        self.assertEqual(len(pieces.group_bundles(["Zzyx", "12", "The and of", "\u0c24\u0c46\u0c32\u0c41\u0c17\u0c41"], self.archive)), 4)

    def test_eighty_reports_of_one_message(self):
        case = next(c for c in CASES if c["name"] == "one message, many wordings")
        self.assertEqual(len(set(pieces.group_bundles((case["headlines"] * 12)[:80], self.archive))), 1)


if __name__ == "__main__":
    unittest.main()
