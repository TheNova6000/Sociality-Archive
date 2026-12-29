import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "process"))
import clean


def row(title, published="2026-12-20T10:00:00+00:00", source="a", url="u", excerpt=""):
    return {"url": url, "source": source, "title": title, "excerpt": excerpt,
            "published": published, "first_seen": "2026-12-20T13:00:00+00:00"}


class Clean(unittest.TestCase):
    def reason(self, title):
        return clean.clean([row(title)])[0]["reason"]

    def test_labels_and_quotes(self):
        self.assertEqual(clean.clean_title("Watch: KTR’s  wife named | Explained"), "KTR's wife named")

    def test_keeps_numbers_and_ordinary_dashes(self):
        self.assertEqual(clean.clean_title("Rs 75 crore fraud – 654 duped"), "Rs 75 crore fraud - 654 duped")

    def test_routine_pages(self):
        for title in ("Leeds weather today: Sunny", "Virgo Horoscope Today, December 19",
                      "Gold and Silver rates today, 20 Dec, 2026 in Hyderabad"):
            self.assertEqual(self.reason(title), "routine", title)

    def test_real_news_is_not_routine(self):
        for title in ("Two booked for stealing gold ring", "Goutham wins 100m butterfly gold",
                      "Bay of Bengal weather system likely to intensify"):
            self.assertIsNone(self.reason(title), title)

    def test_other_scripts(self):
        self.assertEqual(self.reason("ముఖ్యమంత్రి రేవంత్ రెడ్డి"), "not English")
        self.assertEqual(self.reason("प्रधानमंत्री ने कहा"), "not English")

    def test_repeat_keeps_the_earliest_and_only_in_one_paper(self):
        rows = [row("Same", "2026-12-20T11:00:00+00:00", url="late"), row("Same", url="early"),
                row("Same", source="b", url="other paper"), row("Same", "2026-12-25T10:00:00+00:00", url="days later")]
        kept = {r["url"] for r in clean.clean(rows) if not r["reason"]}
        self.assertEqual(kept, {"early", "other paper", "days later"})

    def test_missing_date_and_feed_footer(self):
        (out,) = clean.clean([row("News", None, excerpt="Text here. The post News appeared first on X.")])
        self.assertEqual((out["reason"], out["excerpt"]), (None, "Text here."))


if __name__ == "__main__":
    unittest.main()
