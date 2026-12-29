import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "collect"))
import capture

TEXT = ("Police in Warangal arrested two men on Saturday. The court in Hyderabad will hear Mr Rao's plea on Monday, "
        "officials told PTI. ") * 3


class Capture(unittest.TestCase):
    def test_reads_json_ld_even_when_nested(self):
        data = json.dumps({"@graph": [{"@type": "WebPage"}, {"@type": "NewsArticle", "articleBody": TEXT}]})
        html = f'<script type="application/ld+json">{{broken</script><script type="application/ld+json">{data}</script>'
        self.assertEqual(capture.article_text(html), TEXT.strip())

    def test_falls_back_to_paragraphs(self):
        html = f"<p>{'Menu advert outside the article. ' * 4}</p><article><p>{TEXT}</p><p>Short</p></article>"
        self.assertEqual(capture.article_text(html), TEXT.strip())

    def test_page_furniture_is_not_the_article(self):
        notice = "Subscribe today to read all premium stories, editorials and newsletters without any limit."
        for box in ('<div class="subscription-card">{}</div>', '<div class="o-em-consent__content">{}</div>',
                    '<a class="menu-element">{}</a>', '<div id="bookmark-modal-6">{}</div>', '<footer>{}</footer>',
                    '<div class="giftArticle_leftText">{}</div>', '<div class="show-comments">{}</div>'):
            html = "<body>" + box.format(f"<p>{notice}</p>") + f"<div><p>{TEXT}</p></div></body>"
            self.assertEqual(capture.article_text(html), TEXT.strip(), box)
            self.assertEqual(capture.article_text("<body>" + box.format(f"<p>{notice}</p>") + "</body>"), "", box)

    def test_a_box_around_the_headline_is_the_article(self):
        html = f'<body class="menu"><div class="page with-comments"><h1>Two held</h1><p>{TEXT}</p></div></body>'
        self.assertEqual(capture.article_text(html), TEXT.strip())

    def test_a_story_for_subscribers_is_kept(self):  # Mint names its story box "subscription"
        html = f'<body><h1>Two held</h1><div class="premium-article-body subscription"><p>{TEXT}</p></div></body>'
        self.assertEqual(capture.article_text(html), TEXT.strip())

    def test_a_popup_with_its_own_headline_is_dropped(self):  # the Independent's bookmark box
        notice = "Want to bookmark your favourite articles and stories to read or reference later?"
        html = f'<h1>Two held</h1><article><div class="modal"><h1>Join</h1><p>{notice}</p></div><p>{TEXT}</p></article>'
        self.assertEqual(capture.article_text(html), TEXT.strip())

    def test_names_skip_the_first_word_of_a_sentence(self):
        names = capture.names_in("Police met Mr Rao's family. They left Warangal.")
        self.assertEqual(set(names), {"mr", "rao", "warangal"})

    def test_fingerprints_match_shared_runs_only(self):
        a = set(capture.fingerprints("the court will hear the plea on Monday"))
        b = set(capture.fingerprints("Officials said the court will hear the plea"))
        self.assertEqual((len(a), len(b), len(a & b)), (4, 4, 2))
        self.assertEqual(capture.fingerprints("too short"), [])

    def test_quotes_are_told_apart(self):
        said = "we will not allow even a single brick"
        inside = set(capture.fingerprints(said))
        for text in (f"The minister said “{said}” on Sunday.", f'The minister said "{said}" on Sunday.'):
            self.assertEqual(set(capture.quoted_runs(text)), inside)
            self.assertLess(inside, set(capture.fingerprints(text)))
        self.assertEqual(capture.quoted_runs("He said: “short quote” and left the room at once."), [])

    def test_the_full_text_is_not_kept(self):
        kept = capture.features(TEXT)
        self.assertEqual(len(kept["lead"]), 300)
        self.assertEqual(kept["agency"], ["PTI"])
        self.assertNotIn(TEXT[:301], json.dumps(kept))


if __name__ == "__main__":
    unittest.main()
