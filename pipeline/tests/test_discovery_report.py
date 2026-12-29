import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "validate"))
from test_discovery_methods import compare


def at(day, hour, minute=0):
    return f"2026-12-{day}T{hour:02}:{minute:02}:00+00:00"


class DiscoveryReport(unittest.TestCase):
    def test_worked_example(self):
        requests = [(at(20, 10), "rss", 200), (at(20, 10), "sitemap", 200), (at(20, 11), "rss", 200),
                    (at(20, 11), "sitemap", 429), (at(20, 11), "gdelt", 0), (at(25, 10), "rss", 200)]
        articles = {"old": at(20, 9), "a": at(20, 10, 30), "b": at(20, 10, 40), "late": at(23, 10), "undated": None}
        sightings = [("old", "rss", at(20, 10)), ("a", "rss", at(20, 11)), ("a", "sitemap", at(20, 10, 50)),
                     ("b", "sitemap", at(20, 11)), ("late", "rss", at(25, 10)), ("undated", "rss", at(20, 10)),
                     ("not about Telangana", "rss", at(20, 11))]
        result = compare(articles, sightings, requests)
        rows = {r["methods"]: r for r in result["rows"]}
        self.assertEqual((result["total"], result["no_date"]), (2, 1))  # only a and b were published in the window
        self.assertEqual(rows["rss"]["recall"], 0.5)
        self.assertEqual(rows["rss"]["requests"], 2)  # the one after 48 hours isn't counted
        self.assertEqual(rows["sitemap"]["refused"], 1)
        self.assertEqual(rows["gdelt"]["requests"], 0)  # status 0 means paused: nothing was sent
        self.assertEqual(rows["rss+sitemap"]["recall"], 1.0)
        self.assertEqual(rows["rss+sitemap"]["delay"], 20)  # each article's earliest find: 20 and 20 minutes


if __name__ == "__main__":
    unittest.main()
