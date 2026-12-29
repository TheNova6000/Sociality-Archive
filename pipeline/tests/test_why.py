import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "process"))
from why import Why  # noqa: E402


def article(title, n=0, excerpt=""):
    return {"title": title, "excerpt": excerpt, "url": f"https://www.dailyplanet.example/{n}"}


OTHERS = [article(f"Minister speaks in city about plan {i} for road {i % 7}", i) for i in range(200)]
FIRE = [article(t, 900 + i) for i, t in enumerate(["Fire at Warangal godown, two hurt", "Warangal godown fire injures two workers", "Fires at Warangal godown put out after hours"])]


class WhyTogether(unittest.TestCase):
    def setUp(self):
        self.all = OTHERS + FIRE
        self.why = Why(self.all)
        self.rows = [200, 201, 202]

    def test_rare_shared_words_hold_it_together(self):
        found = self.why.of(self.rows, FIRE)
        said = " ".join(f["words"] for f in found).lower()
        for word in ("warangal", "godown", "fire"):  # fire is on the usual list of small words
            self.assertIn(word, said)
        self.assertEqual(found, sorted(found, key=lambda f: -f["bits"]))
        self.assertTrue(all(2 <= f["in"] <= 3 for f in found))

    def test_words_side_by_side_are_one_phrase(self):
        self.assertIn("Warangal godown", [f["words"] for f in self.why.of(self.rows, FIRE)])

    def test_common_words_tie_less_than_rare_ones(self):
        some = [article("Minister visits Koyyalagudem", 1), article("Minister in Koyyalagudem", 2), article("Koyyalagudem waits for minister", 3)]
        found = [f["words"] for f in Why(OTHERS + some).of([200, 201, 202], some)]
        self.assertEqual(found[0], "Koyyalagudem")

    def test_small_stories_and_paper_names(self):
        self.assertIsNone(self.why.of(self.rows[:2], FIRE[:2]))
        some = [article(f"Dailyplanet: report {w}", i) for i, w in enumerate(("alpha", "beta", "gamma"))]
        self.assertNotIn("Dailyplanet", [f["words"] for f in Why(OTHERS + some).of([200, 201, 202], some)])

    def test_nothing_shared_gives_an_empty_list(self):
        some = [article(w, i) for i, w in enumerate(("alpha beta", "gamma delta", "epsilon zeta"))]
        self.assertEqual(Why(OTHERS + some).of([200, 201, 202], some), [])

    def test_html_in_the_excerpt_is_not_a_word(self):
        some = [article("Storm Hits Coast", i, "<b>&nbsp;winds</b> <a href='x'>more</a>") for i in range(3)]
        self.assertNotIn("nbsp", " ".join(f["words"] for f in Why(OTHERS + some).of([200, 201, 202], some)))


if __name__ == "__main__":
    unittest.main()
