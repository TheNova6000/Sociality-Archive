import sys
import unittest
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform

sys.path.insert(0, str(Path(__file__).parents[1] / "process"))
import events


class GroupTogether(unittest.TestCase):
    def test_same_as_the_full_table(self):
        random = np.random.default_rng(1)
        words = [f"word{a}{b}" for a in "abcdefgh" for b in "abcdefgh"]
        titles = [" ".join(random.choice(words[8 * (k % 6):8 * (k % 6) + 12], 6)) for k in range(150)]
        hours = np.sort(random.random(150) * 400)
        times = [f"{np.datetime64('2026-12-01T00:00:00') + np.timedelta64(int(h * 3600), 's')}+00:00" for h in hours]
        views = events.three_views(titles, [""] * 150, [""] * 150)
        found = events.group_together(views, times, block=37)
        exact = np.array([events.datetime.fromisoformat(t).timestamp() / 3600 for t in times])
        far = np.clip(1 - events.likeness(views, exact, np.arange(150), np.arange(150)), 0, 1)
        np.fill_diagonal(far, 0)
        full = fcluster(linkage(squareform(far, checks=False), "average"), 1 - events.TOGETHER + 1e-9, "distance")
        self.assertTrue(((np.array(found)[:, None] == found) == (full[:, None] == full)).all())
        self.assertTrue(1 < len(set(found)) < 150)

    def test_time_keeps_equal_titles_apart(self):
        views = events.three_views(["Fire at market"] * 3, [""] * 3, [""] * 3)
        times = ["2026-12-01T00:00:00+00:00", "2026-12-01T05:00:00+00:00", "2026-12-09T00:00:00+00:00"]
        self.assertEqual(events.group_together(views, times), [0, 0, 1])

    def test_singular(self):
        self.assertEqual([events.one(w) for w in ("fires", "cities", "bus", "press", "gas")], ["fire", "city", "bus", "press", "gas"])


if __name__ == "__main__":
    unittest.main()
