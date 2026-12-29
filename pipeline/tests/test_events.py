import sys
import unittest
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).parents[1] / "process"), str(Path(__file__).parents[1] / "validate")]
import events
from scores import bcubed, pairwise


class Events(unittest.TestCase):
    titles = ["Khairatabad by-election cleared by High Court", "High Court clears Khairatabad by-election",
              "Nikhat Zareen wins boxing gold"]
    times = ["2026-12-20T10:00:00+00:00", "2026-12-20T11:00:00+00:00", "2026-12-20T12:00:00+00:00"]

    def test_same_story_joins_and_other_story_does_not(self):
        cosine = events.similarities(self.titles, self.titles, "letters")
        self.assertEqual(events.group_online(cosine, self.times, 0.3), [0, 0, 1])

    def test_old_event_is_closed(self):
        times = [self.times[0], "2026-12-25T10:00:00+00:00", "2026-12-25T11:00:00+00:00"]
        cosine = events.similarities(self.titles, self.titles, "letters")
        self.assertEqual(events.group_online(cosine, times, 0.3), [0, 1, 2])

    def test_shortcut_equals_cosine_with_the_average_vector(self):
        """Three near-identical articles, then a fourth that must join just below the true cosine, not just above."""
        vectors = np.array([[1, 0, 0.1], [1, 0.1, 0], [1, 0, 0], [1, 1, 0.5]], dtype=float)
        vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
        average = vectors[:3].mean(axis=0)
        true_cosine = vectors[3] @ average / np.linalg.norm(average)
        times = [f"2026-12-20T1{i}:00:00+00:00" for i in range(4)]
        for change, expected in ((-1e-9, [0, 0, 0, 0]), (1e-9, [0, 0, 0, 1])):
            self.assertEqual(events.group_online(vectors @ vectors.T, times, true_cosine + change), expected)

    def test_blocks_give_the_same_pairs_as_the_full_table(self):
        texts = self.titles * 3
        table = events.similarities(texts, texts, "letters")
        full = {(i, j) for i in range(9) for j in range(i + 1, 9) if table[i, j] >= 0.3}
        self.assertEqual(set(events.similar_pairs(texts, 0.3, block=2)), full)

    def test_scores(self):
        self.assertEqual(pairwise([1, 1, 2], [5, 5, 6]), (1, 1, 1))
        self.assertEqual(pairwise([1, 1, 2], [5, 6, 6])[:2], (0, 0))
        self.assertAlmostEqual(bcubed([1, 1, 2, 2], [1, 1, 1, 1])[0], 0.5)


if __name__ == "__main__":
    unittest.main()
