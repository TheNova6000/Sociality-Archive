"""Run: python -m unittest discover -s pipeline/tests     (no internet needed)"""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "collect"))
import collect
import discover
from polite import HOST_GAP, PoliteFetcher, pause_seconds
from store import Store

LOCAL, NATIONAL = {"id": "a", "local": True}, {"id": "b", "local": False}


class CleanUrl(unittest.TestCase):
    def test_same_article_same_url(self):
        for url in ("http://www.Example.com/story-1/", "https://example.com/story-1?utm_source=rss#top",
                    "https://example.com/story-1"):
            self.assertEqual(discover.clean_url(url), "https://example.com/story-1")

    def test_keeps_pib_id(self):
        a = discover.clean_url("https://pib.gov.in/PressReleasePage.aspx?PRID=11&reg=3")
        b = discover.clean_url("https://pib.gov.in/PressReleasePage.aspx?PRID=12&reg=3")
        self.assertNotEqual(a, b)
        self.assertTrue(a.endswith("PRID=11"))


class Dates(unittest.TestCase):
    def test_both_styles_become_utc(self):
        self.assertEqual(discover.to_utc("Sun, 20 Dec 2026 18:30:00 +0530"), "2026-12-20T13:00:00+00:00")
        self.assertEqual(discover.to_utc("2026-12-20T18:30:00+05:30"), "2026-12-20T13:00:00+00:00")

    def test_unknown_is_none_not_a_guess(self):
        for text in (None, "", "yesterday", "2026-12-20", "Fri, 18 Dec 2026 19:05:00"):
            self.assertIsNone(discover.to_utc(text))


class Parsers(unittest.TestCase):
    def test_rss(self):
        xml = ("<rss><channel><title>Site</title><item><title><![CDATA[Fire in <b>Hyderabad</b>]]></title>"
               "<link>https://x.com/a</link><pubDate>Sun, 20 Dec 2026 18:30:00 +0530</pubDate>"
               "<description>&lt;p&gt;" + "word " * 200 + "&lt;/p&gt;</description></item></channel></rss>")
        (item,) = discover.parse_rss(xml)
        self.assertEqual(item["title"], "Fire in Hyderabad")
        self.assertEqual(item["published"], "2026-12-20T13:00:00+00:00")
        self.assertLessEqual(len(item["excerpt"]), 300)
        self.assertNotIn("<", item["excerpt"])

    def test_atom(self):
        xml = """<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>T</title>
          <link rel="self" href="https://x.com/self"/><link rel="alternate" href="https://x.com/real"/>
          <updated>2026-12-20T13:00:00Z</updated></entry></feed>"""
        self.assertEqual(discover.parse_rss(xml)[0]["url"], "https://x.com/real")

    def test_news_sitemap(self):
        xml = """<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
          xmlns:news="http://www.google.com/schemas/sitemap-news/0.9"><url><loc>https://x.com/a</loc>
          <news:news><news:publication><news:name>X</news:name></news:publication>
          <news:publication_date>2026-12-20T18:30:00+05:30</news:publication_date>
          <news:title>Hello</news:title></news:news></url></urlset>"""
        (item,) = discover.parse_sitemap(xml)
        self.assertEqual((item["title"], item["published"]), ("Hello", "2026-12-20T13:00:00+00:00"))

    def test_sitemap_index_is_an_error_not_empty(self):
        with self.assertRaises(ValueError):
            discover.parse_sitemap("<sitemapindex><sitemap><loc>https://x.com/1.xml</loc></sitemap></sitemapindex>")

    def test_section_keeps_only_this_sites_articles(self):
        html = """<a href="/big-fire-123456/"><img></a><a href="/big-fire-123456/">Big fire</a>
          <a href="/contact">Contact</a><a href="https://other.com/story-999999">Other</a>"""
        items = discover.parse_section(html, "https://www.x.com/news/", r"-\d{6,}$")
        self.assertEqual([(i["url"], i["title"]) for i in items], [("https://x.com/big-fire-123456", "Big fire")])

    def test_gdelt(self):
        self.assertEqual(discover.parse_gdelt("{}"), [])
        (item,) = discover.parse_gdelt('{"articles":[{"url":"https://x.com/a","title":"T","seendate":"20261220T130000Z"}]}')
        self.assertIsNone(item["published"])


class Sources(unittest.TestCase):
    sources = json.loads((Path(collect.__file__).parent / "sources.json").read_text(encoding="utf-8"))

    def test_telangana_today_clock_is_corrected(self):
        paper = next(s for s in self.sources if s["id"] == "telanganatoday")
        xml = ("<rss><item><link>https://telanganatoday.com/a</link>"
               "<pubDate>Sun, 20 Dec 2026 13:03:50 +0530</pubDate></item></rss>")
        (item,) = collect.read("rss", xml, "", paper)
        self.assertEqual(item["published"], "2026-12-20T13:03:50+00:00")

    def test_gdelt_links_go_to_the_right_paper(self):
        self.assertEqual(collect.owner({"url": "https://epaper.thehindu.com/a"}, self.sources)["id"], "thehindu")
        self.assertIsNone(collect.owner({"url": "https://notthehindu.com/a"}, self.sources))

    def test_state_portal_links_match(self):
        portal = next(s for s in self.sources if s["id"] == "telanganagov")
        html = '<a href="/news/press-releases/2026/12/cm-visits/">CM visits</a><a href="/news/2/">2</a>'
        self.assertEqual(len(collect.read("section", html, "https://www.telangana.gov.in/news/", portal)), 1)


class Relevance(unittest.TestCase):
    def test_filter(self):
        hit = {"url": "https://x.com/city/hyderabad/a", "title": "Man arrested"}
        miss = {"url": "https://x.com/a", "title": "Rain in Chennai"}
        self.assertTrue(discover.is_relevant(hit, NATIONAL))
        self.assertFalse(discover.is_relevant(miss, NATIONAL))
        self.assertTrue(discover.is_relevant(miss, LOCAL))


class Saving(unittest.TestCase):
    def test_one_article_seen_two_ways(self):
        store = Store(":memory:")
        bare = {"url": "https://x.com/a", "title": "", "published": None, "excerpt": ""}
        full = {"url": "https://x.com/a", "title": "T", "published": "2026-12-20T13:00:00+00:00", "excerpt": "E"}
        self.assertTrue(store.add(bare, LOCAL, "section", "t1", True, True))
        self.assertTrue(store.add(full, LOCAL, "rss", "t2", True, True))
        self.assertFalse(store.add(full, LOCAL, "rss", "t3", True, False))
        (row,) = store.db.execute("SELECT * FROM articles").fetchall()
        self.assertEqual((row["title"], row["excerpt"], row["first_seen"]), ("T", "E", "t1"))


class FakeReply:
    def __init__(self, status, body=b"", headers=None):
        self.status_code, self.body, self.headers = status, body, headers or {}

    def __enter__(self):
        return self

    def __exit__(self, *_):
        pass

    def iter_content(self, _):
        yield self.body


class FakeSession:
    def __init__(self, replies):
        self.headers, self.replies, self.sent = {}, replies, []

    def get(self, url, headers, **_):
        self.sent.append((url, headers))
        reply = self.replies[url]
        return reply.pop(0) if isinstance(reply, list) else reply


class Clock:
    now = 1_000_000.0

    def __call__(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds


class Politeness(unittest.TestCase):
    robots, page = "https://x.com/robots.txt", "https://x.com/feed"

    def make(self, robots, page):
        self.clock, self.session = Clock(), FakeSession({self.robots: robots, self.page: page})
        return PoliteFetcher(Store(":memory:"), self.session, self.clock, self.clock.sleep)

    def test_robots_rules(self):
        ok = FakeReply(200, b"hi")
        self.assertEqual(self.make(FakeReply(200, b"User-agent: *\nDisallow: /feed"), ok).fetch(self.page).status, 0)
        self.assertEqual(self.make(FakeReply(200, b"User-agent: *\nAllow: /"), ok).fetch(self.page).status, 200)
        self.assertEqual(self.make(FakeReply(404), ok).fetch(self.page).status, 200)
        self.assertEqual(self.make(FakeReply(503), ok).fetch(self.page).status, 0)

    def test_waits_between_requests(self):
        fetcher = self.make(FakeReply(404), FakeReply(200, b"hi"))
        start = self.clock.now
        fetcher.fetch(self.page)
        self.assertGreaterEqual(self.clock.now - start, HOST_GAP)

    def test_asks_for_changes_only_after_page_was_read(self):
        fetcher = self.make(FakeReply(404), [FakeReply(200, b"1", {"ETag": "v1"}),
                                             FakeReply(200, b"1", {"ETag": "v1"}), FakeReply(304)])
        fetcher.fetch(self.page)  # downloaded, but never accepted
        fetcher.accept(self.page, fetcher.fetch(self.page))
        self.assertNotIn("If-None-Match", self.session.sent[-1][1])
        self.assertEqual(fetcher.fetch(self.page).status, 304)
        self.assertEqual(self.session.sent[-1][1]["If-None-Match"], "v1")

    def test_stays_away_after_refusal(self):
        fetcher = self.make(FakeReply(404), FakeReply(429, headers={"Retry-After": "7200"}))
        fetcher.fetch(self.page)
        count = len(self.session.sent)
        self.clock.now += 7000
        self.assertEqual(fetcher.fetch(self.page).note, "paused")
        self.assertEqual(len(self.session.sent), count)
        self.clock.now += 300
        self.assertEqual(fetcher.fetch(self.page).status, 429)

    def test_429_pauses_the_whole_site_but_403_only_one_page(self):
        for status, other_page in ((429, 0), (403, 200)):
            fetcher = self.make(FakeReply(404), FakeReply(status))
            self.session.replies["https://x.com/other"] = FakeReply(200, b"hi")
            fetcher.fetch(self.page)
            self.assertEqual(fetcher.fetch("https://x.com/other").status, other_page)

    def test_odd_replies_pause_that_page(self):
        # 2026-12-24: ESPN answered 202 with an empty page to the Oracle server every round, and was asked again each time.
        for status in (202, 404):
            fetcher = self.make(FakeReply(404), FakeReply(status))
            self.session.replies["https://x.com/other"] = FakeReply(200, b"hi")
            self.assertEqual(fetcher.fetch(self.page).status, status)
            count = len(self.session.sent)
            self.assertEqual(fetcher.fetch(self.page).note, "paused")
            self.assertEqual(len(self.session.sent), count)
            self.assertEqual(fetcher.fetch("https://x.com/other").status, 200)

    def test_pause_grows(self):
        self.assertEqual([pause_seconds(None, n, 0) / 3600 for n in (1, 2, 3, 9)], [1, 2, 4, 24])


class OneBadPage(unittest.TestCase):
    def test_broken_page_is_logged_not_fatal(self):
        store, clock = Store(":memory:"), Clock()
        session = FakeSession({"https://x.com/robots.txt": FakeReply(404),
                               "https://x.com/feed": FakeReply(200, b"<broken")})
        fetcher = PoliteFetcher(store, session, clock, clock.sleep)
        collect.collect_page(LOCAL, "rss", "https://x.com/feed", fetcher, store)
        self.assertIn("could not read", store.db.execute("SELECT note FROM requests").fetchone()[0])


if __name__ == "__main__":
    unittest.main()
