import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1] / "process"))
import network


def same(a, b):
    """Are two groupings equal, whatever the group numbers?"""
    return len(set(zip(a, b))) == len(set(a)) == len(set(b))


class Network(unittest.TestCase):
    def setUp(self):  # 0-1-2 is a chain: 0 and 2 are not alike. 3 stands alone.
        self.score = np.array([[1, .8, .1, 0], [.8, 1, .7, 0], [.1, .7, 1, 0], [0, 0, 0, 1.0]])

    def test_kinds_of_linking(self):
        self.assertTrue(same(network.linked(self.score, 0.5, "single"), [0, 0, 0, 1]))
        self.assertTrue(same(network.linked(self.score, 0.5, "average"), [0, 0, 1, 2]))
        self.assertTrue(same(network.linked(self.score, 0.4, "average"), [0, 0, 0, 1]))  # (0.1 + 0.7) / 2

    def test_unknown_cosines_are_skipped_and_time_fades(self):
        one, two = np.full((2, 2), 0.6), np.full((2, 2), np.nan)
        hours = np.array([0.0, 24.0])
        self.assertAlmostEqual(network.pair_scores([one, two], hours, width=None)[0, 1], 0.6)
        self.assertAlmostEqual(network.pair_scores([one, two], hours, "exp", 24)[0, 1], 0.6 / np.e)

    def test_rejoin_mends_a_split_event(self):
        score = np.full((5, 5), 0.6)
        score[4, :] = score[:, 4] = 0.1
        np.fill_diagonal(score, 1)
        self.assertTrue(same(network.rejoin([0, 0, 1, 1, 2], score, 0.5), [0, 0, 0, 0, 1]))
        self.assertTrue(same(network.rejoin([0, 0, 1, 1, 2], score, 0.7), [0, 0, 1, 1, 2]))

    def test_rejoin_from_single_articles_is_average_linking(self):
        rows = np.random.default_rng(2).random((30, 5)) ** 3
        rows /= np.linalg.norm(rows, axis=1, keepdims=True)
        score = rows @ rows.T
        for cut in (0.6, 0.8, 0.9):
            self.assertTrue(same(network.rejoin(range(30), score, cut), network.linked(score, cut)))


if __name__ == "__main__":
    unittest.main()
