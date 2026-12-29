import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1] / "process"))
import events
import stream


class Stream(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(1)
        rows = rng.random((40, 6)) ** 3
        self.rows = rows / np.linalg.norm(rows, axis=1, keepdims=True)
        self.table = self.rows @ self.rows.T
        self.hours = np.sort(rng.random(40) * 200)

    def test_same_groups_as_the_old_method_when_time_is_off(self):
        start = datetime(2026, 12, 1, tzinfo=timezone.utc)
        times = [(start + timedelta(hours=float(h))).isoformat() for h in self.hours]
        for cut in (0.5, 0.8, 0.95):
            new = stream.group(stream.Events([self.table], self.hours), stream.equal_weights(1, False), cut)
            self.assertEqual(new, events.group_online(self.table, times, cut))

    def test_cosine_with_the_average_is_right(self):
        e = stream.Events([self.table], self.hours)
        for i, event in enumerate((None, 0, None, 0)):
            e.add(i, event)
        mean = self.rows[[0, 1, 3]].mean(0)
        self.assertAlmostEqual(e.clues(4)[0, 0], self.rows[4] @ mean / np.linalg.norm(mean))

    def test_time_clues(self):
        e = stream.Events([np.ones((3, 3))], np.array([0.0, 10.0, 24.0]), width=24, shape="exp")
        e.add(0)
        e.add(1, 0)
        newest, middle, oldest = e.clues(2)[0, 2:5]
        np.testing.assert_allclose([newest, middle, oldest], np.exp([-14 / 24, -19 / 24, -1]))

    def test_unknown_text_is_marked_not_counted(self):
        text = np.array([[1, np.nan], [np.nan, np.nan]])
        e = stream.Events([np.array([[1, 0.6], [0.6, 1]]), text], np.array([0.0, 1.0]))
        e.add(0)
        clues = e.clues(1)
        self.assertEqual(clues[0, 2:4].tolist(), [1, 0])
        self.assertAlmostEqual(stream.equal_weights(2, False)(1, clues)[0], 0.6)

    def test_lessons_know_the_right_event(self):
        truth = [7, 8, 7]
        pairs, starts = stream.lessons(stream.Events([np.eye(3)], np.array([0.0, 1.0, 2.0])), truth)
        self.assertEqual([(i, y) for i, _, y in pairs], [(1, 0), (2, 0), (2, 1)])
        self.assertEqual([(i, y) for i, _, y in starts], [(1, 0), (2, 1)])


if __name__ == "__main__":
    unittest.main()
