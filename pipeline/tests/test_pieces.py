import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1] / "process"))
import pieces


def article(n, title, excerpt=""):
    return {"url": f"u{n}", "title": title, "excerpt": excerpt, "published": f"2026-12-{10 + n:02}T08:00:00+00:00"}


class Pieces(unittest.TestCase):
    def setUp(self):
        names = ["fire", "blaze", "river", "money", "loan", "bank", "water"]
        vectors = np.eye(8)[[0, 0, 1, 2, 2, 3, 1]] + 0.2 * np.eye(8)[[4, 5, 4, 4, 5, 6, 5]]
        self.folder = tempfile.TemporaryDirectory()
        self.file = Path(self.folder.name) / "v.npz"
        np.savez(self.file, words=np.array(names), vectors=vectors)
        self.articles = [article(0, "Warehouse fire in Warangal kills 3"), article(1, "Three killed in Warangal warehouse fire"),
                         article(2, "Owner of Warangal warehouse arrested by police"), article(3, "Warangal warehouse fire: 3 killed"),
                         article(4, "Owner arrested by police in Warangal")]
        self.archive = pieces.Archive(self.articles, self.file)

    def tearDown(self):
        self.folder.cleanup()

    def test_cut(self):
        self.assertEqual(pieces.cut("Hasina's return"), ["hasina", "return"])
        self.assertEqual(pieces.cut("Russia-Ukraine truce, US-China deal"), ["russia", "ukraine", "truce", "us", "china", "deal"])
        self.assertEqual(pieces.cut("a by-election"), ["byelection"])
        self.assertEqual(pieces.cut("Three by-elections, 3.5 crore, Dec 25-27"), ["3", "byelections", "3.5", "crore", "dec", "25", "27"])

    def test_forms_of_a_word_share_their_stem(self):
        self.assertEqual(len({pieces.stem(w) for w in ("extend", "extends", "extended", "extension")}), 1)
        self.assertEqual(len({pieces.stem(w) for w in ("cancel", "cancelled", "cancellation", "cancels")}), 1)
        self.assertNotEqual(pieces.stem("2026"), pieces.stem("2027"))

    def test_torn_last_sentence_is_dropped(self):
        self.assertEqual(pieces.sentences("The U.S. President spoke. He was then"), ["The U.S. President spoke."])

    def test_the_same_news_is_one_piece(self):
        found = pieces.find_pieces(self.articles, {}, self.archive)
        self.assertEqual([p["articles"] for p in found], [[0, 1, 3], [2, 4]])  # the fire, the arrest
        self.assertIn("arrested", found[1]["fresh"])
        self.assertEqual([p["since"] for p in found], sorted(p["since"] for p in found))

    def test_a_small_extra_does_not_open_a_new_piece(self):
        titles = ["US, China extend trade truce for six months", "US and China agree to extend trade truce by 6 months",
                  "US, China extend trade truce by six months amid tensions", "Asian shares rise, led by banks in Tokyo",
                  "Trade truce extension: US and China agree on 6 months", "Tokyo banks lead as Asian shares rise"]
        rows = [article(k, t) for k, t in enumerate(titles)]
        found = pieces.find_pieces(rows, {}, pieces.Archive(rows + self.articles, self.file))
        self.assertEqual([p["articles"] for p in found], [[0, 1, 2, 4], [3, 5]])

    def test_every_article_stands_in_exactly_one_piece(self):
        found = pieces.find_pieces(self.articles, {}, self.archive)
        self.assertEqual(sorted(k for p in found for k in p["articles"]), list(range(5)))
        self.assertTrue(all(p["title"] in p["articles"] for p in found))

    def test_parts_divide_their_bundle(self):
        for p in pieces.find_pieces(self.articles, {}, self.archive):
            self.assertEqual(sorted(k for part in p["parts"] for k in part["articles"]), p["articles"])
            self.assertEqual(p["parts"][0]["title"], p["title"])
            sizes = [len(part["articles"]) for part in p["parts"]]
            self.assertEqual(sizes, sorted(sizes, reverse=True))

    def test_small_events_get_none(self):
        self.assertIsNone(pieces.find_pieces(self.articles[:4], {}, self.archive))

    def test_shared_words(self):
        self.assertEqual(pieces.shared_words(["One thing here", "Another matter there", "Boats on lakes"], self.archive), [])
        fill = [article(k % 9, f"Other news {k}", "police said that Eisenkot spoke of immediate plans") for k in range(3)]
        archive = pieces.Archive(fill + [article(k % 9, f"Plain report number {k}") for k in range(400)], self.file)
        self.assertEqual(pieces.shared_words(["At least six immediate plans, Eisenkot says"] * 3, archive)[:1], ["immediate"])
        self.assertIn("Eisenkot", pieces.shared_words(["At least six immediate plans, Eisenkot says"] * 3, archive))
        self.assertNotIn("least", pieces.shared_words(["At least six immediate plans, Eisenkot says"] * 3, archive))


if __name__ == "__main__":
    unittest.main()
