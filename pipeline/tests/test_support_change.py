import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1] / "process"))
import change
from support import support


def paper(owner):
    return {"owner": owner, "type": "newspaper"}


class Support(unittest.TestCase):
    def test_worked_example(self):
        out = support([paper("a"), paper("b")], [[0], [1]])
        self.assertAlmostEqual(out["high"], 1 - 0.4 * 0.4)
        self.assertAlmostEqual(out["low"], out["high"])

    def test_same_wording_lowers_only_the_low_end(self):
        out = support([paper("a"), paper("b")], [[0, 1]])
        self.assertAlmostEqual(out["low"], 0.6)
        self.assertAlmostEqual(out["high"], 0.84)

    def test_chain_of_bundles_becomes_one_group(self):
        out = support([paper("a"), paper("b"), paper("b"), paper("c")], [[0, 1], [2, 3]])
        self.assertEqual(out["separate_wordings"], 1)


class Change(unittest.TestCase):
    def test_timeline(self):
        rows = [{"published": f"2026-12-20T{h}:00:00+00:00", "owner": o} for h, o in (("01", "a"), ("02", "a"), ("14", "b"))]
        self.assertEqual([b["articles"] for b in change.timeline(rows)], [2, 0, 1])

    def test_drift_is_zero_without_change_and_high_with_it(self):
        a, b = np.array([1.0, 0]), np.array([0, 1.0])
        self.assertAlmostEqual(change.drift(np.array([a, a, a, a])), 0)
        self.assertAlmostEqual(change.drift(np.array([a, a, b, b])), 1)
        self.assertLess(change.drift_test(np.array([a] * 6 + [b] * 6))[1], 0.05)
        self.assertEqual(change.drift_test(np.array([a] * 12))[1], 1.0)


if __name__ == "__main__":
    unittest.main()
