"""Survey of candidate RSS feeds: does each one answer, allow us (robots.txt), and list fresh articles?

    python pipeline/collect/survey_feeds.py      # one polite request per feed; writes data/feed-survey.csv

Each candidate is asked once, with the collector's own rules (robots.txt, our name, a gap between requests
to one site). Nothing is stored in the archive. The result goes into documentation (sources survey).
"""
import csv
import sys
from datetime import datetime, timezone
from pathlib import Path

import discover
import polite
import store

ROOT = Path(__file__).parents[2]

# (id, name, area, topic, feed). area: state / national / international. topic: general unless the feed is one topic.
CANDIDATES = [
    # national papers
    ("hindustantimes", "Hindustan Times", "national", "general", "https://www.hindustantimes.com/feeds/rss/india-news/rssfeed.xml"),
    ("indianexpress", "Indian Express", "national", "general", "https://indianexpress.com/section/india/feed/"),
    ("ndtv", "NDTV", "national", "general", "https://feeds.feedburner.com/ndtvnews-top-stories"),
    ("indiatoday", "India Today", "national", "general", "https://www.indiatoday.in/rss/home"),
    ("deccanherald", "Deccan Herald", "national", "general", "https://www.deccanherald.com/rss-feed/"),
    ("deccanchronicle", "Deccan Chronicle", "national", "general", "https://www.deccanchronicle.com/rss_feed/"),
    ("livemint", "Mint", "national", "business", "https://www.livemint.com/rss/news"),
    ("businessstandard", "Business Standard", "national", "business", "https://www.business-standard.com/rss/latest.rss"),
    ("economictimes", "Economic Times", "national", "business", "https://economictimes.indiatimes.com/rssfeedsdefault.cms"),
    ("theprint", "The Print", "national", "general", "https://theprint.in/feed/"),
    ("scroll", "Scroll", "national", "general", "https://scroll.in/feed"),
    ("thewire", "The Wire", "national", "general", "https://thewire.in/rss"),
    ("news18", "News18", "national", "general", "https://www.news18.com/commonfeeds/v1/eng/rss/india.xml"),
    ("firstpost", "Firstpost", "national", "general", "https://www.firstpost.com/commonfeeds/v1/mfp/rss/india.xml"),
    ("toi-top", "Times of India (top)", "national", "general", "https://timesofindia.indiatimes.com/rssfeedstopstories.cms"),
    ("thehindu-national", "The Hindu (national)", "national", "general", "https://www.thehindu.com/news/national/feeder/default.rss"),
    ("thehindu-world", "The Hindu (world)", "international", "general", "https://www.thehindu.com/news/international/feeder/default.rss"),
    ("thehindu-sport", "The Hindu (sport)", "national", "sports", "https://www.thehindu.com/sport/feeder/default.rss"),
    ("thehindu-business", "The Hindu (business)", "national", "business", "https://www.thehindu.com/business/feeder/default.rss"),
    ("thehindu-scitech", "The Hindu (sci-tech)", "national", "tech", "https://www.thehindu.com/sci-tech/feeder/default.rss"),
    ("tribune", "The Tribune", "national", "general", "https://www.tribuneindia.com/rss/feed?catId=42"),
    ("freepressjournal", "Free Press Journal", "national", "general", "https://www.freepressjournal.in/stories.rss"),
    # government
    ("pib-en", "PIB (English)", "national", "government", "https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=3"),
    ("rbi", "Reserve Bank of India", "national", "government", "https://www.rbi.org.in/pressreleases_rss.xml"),
    ("mea", "Ministry of External Affairs", "national", "government", "https://www.mea.gov.in/rss/press-releases.xml"),
    ("isro", "ISRO", "national", "government", "https://www.isro.gov.in/rss.xml"),
    ("un-news", "UN News", "international", "government", "https://news.un.org/feed/subscribe/en/news/all/rss.xml"),
    ("who", "WHO", "international", "health", "https://www.who.int/rss-feeds/news-english.xml"),
    # world
    ("bbc-world", "BBC (world)", "international", "general", "https://feeds.bbci.co.uk/news/world/rss.xml"),
    ("aljazeera", "Al Jazeera", "international", "general", "https://www.aljazeera.com/xml/rss/all.xml"),
    ("guardian-world", "The Guardian (world)", "international", "general", "https://www.theguardian.com/world/rss"),
    ("dw", "DW", "international", "general", "https://rss.dw.com/rdf/rss-en-all"),
    ("france24", "France 24", "international", "general", "https://www.france24.com/en/rss"),
    ("npr", "NPR", "international", "general", "https://feeds.npr.org/1001/rss.xml"),
    ("nyt-world", "New York Times (world)", "international", "general", "https://rss.nytimes.com/services/xml/rss/nyt/World.xml"),
    ("abc-au", "ABC News Australia", "international", "general", "https://www.abc.net.au/news/feed/51120/rss.xml"),
    # tech
    ("hackernews", "Hacker News", "international", "tech", "https://news.ycombinator.com/rss"),
    ("techcrunch", "TechCrunch", "international", "tech", "https://techcrunch.com/feed/"),
    ("theverge", "The Verge", "international", "tech", "https://www.theverge.com/rss/index.xml"),
    ("arstechnica", "Ars Technica", "international", "tech", "https://feeds.arstechnica.com/arstechnica/index"),
    ("wired", "Wired", "international", "tech", "https://www.wired.com/feed/rss"),
    ("medianama", "MediaNama", "national", "tech", "https://www.medianama.com/feed/"),
    # sports
    ("bbc-sport", "BBC Sport", "international", "sports", "https://feeds.bbci.co.uk/sport/rss.xml"),
    ("espncricinfo", "ESPNcricinfo", "international", "sports", "https://www.espncricinfo.com/rss/content/story/feeds/0.xml"),
    ("sportstar", "Sportstar", "national", "sports", "https://sportstar.thehindu.com/feeder/default.rss"),
    # state / Telugu
    ("deccanchronicle-tg", "Deccan Chronicle (Telangana)", "state", "general", "https://www.deccanchronicle.com/rss_feed/?sec=Telangana"),
    ("ntvtelugu", "NTV Telugu", "state", "general", "https://ntvtelugu.com/feed"),
    ("tv9telugu", "TV9 Telugu", "state", "general", "https://tv9telugu.com/feed"),
    ("sakshi", "Sakshi", "state", "general", "https://www.sakshi.com/rss.xml"),
    ("eenadu", "Eenadu", "state", "general", "https://www.eenadu.net/rss/telangana-news.xml"),
]


# Second round, 2026-12-24: the owner asked for 50 feeds or more (state, national, international and more).
MORE = [
    # national, more sections and papers
    ("ht-world", "Hindustan Times (world)", "international", "general", "https://www.hindustantimes.com/feeds/rss/world-news/rssfeed.xml"),
    ("ht-cricket", "Hindustan Times (cricket)", "national", "sports", "https://www.hindustantimes.com/feeds/rss/cricket/rssfeed.xml"),
    ("ht-business", "Hindustan Times (business)", "national", "business", "https://www.hindustantimes.com/feeds/rss/business/rssfeed.xml"),
    ("ndtv-india", "NDTV (India)", "national", "general", "https://feeds.feedburner.com/ndtvnews-india-news"),
    ("ndtv-world", "NDTV (world)", "international", "general", "https://feeds.feedburner.com/ndtvnews-world-news"),
    ("ndtv-sports", "NDTV Sports", "national", "sports", "https://feeds.feedburner.com/ndtvsports-latest"),
    ("indiatoday-india", "India Today (India)", "national", "general", "https://www.indiatoday.in/rss/1206514"),
    ("indiatoday-world", "India Today (world)", "international", "general", "https://www.indiatoday.in/rss/1206577"),
    ("toi-india", "Times of India (India)", "national", "general", "https://timesofindia.indiatimes.com/rssfeeds/-2128936835.cms"),
    ("toi-world", "Times of India (world)", "international", "general", "https://timesofindia.indiatimes.com/rssfeeds/296589292.cms"),
    ("toi-business", "Times of India (business)", "national", "business", "https://timesofindia.indiatimes.com/rssfeeds/1898055.cms"),
    ("toi-sports", "Times of India (sports)", "national", "sports", "https://timesofindia.indiatimes.com/rssfeeds/4719148.cms"),
    ("toi-tech", "Times of India (tech)", "national", "tech", "https://timesofindia.indiatimes.com/rssfeeds/66949542.cms"),
    ("et-tech", "Economic Times (tech)", "national", "tech", "https://economictimes.indiatimes.com/tech/rssfeeds/13357270.cms"),
    ("mint-markets", "Mint (markets)", "national", "business", "https://www.livemint.com/rss/markets"),
    ("businessline", "BusinessLine", "national", "business", "https://www.thehindubusinessline.com/feeder/default.rss"),
    ("moneycontrol", "Moneycontrol", "national", "business", "https://www.moneycontrol.com/rss/latestnews.xml"),
    ("outlook", "Outlook", "national", "general", "https://www.outlookindia.com/rss/main"),
    ("thequint", "The Quint", "national", "general", "https://www.thequint.com/stories.rss"),
    ("zeenews", "Zee News (India)", "national", "general", "https://zeenews.india.com/rss/india-national-news.xml"),
    ("dnaindia", "DNA India", "national", "general", "https://www.dnaindia.com/feeds/india.xml"),
    ("thefederal", "The Federal", "national", "general", "https://thefederal.com/feed/"),
    ("downtoearth", "Down To Earth", "national", "weather", "https://www.downtoearth.org.in/feed"),
    ("livelaw", "LiveLaw", "national", "government", "https://www.livelaw.in/feed/"),
    ("barandbench", "Bar & Bench", "national", "government", "https://www.barandbench.com/feed"),
    ("indianexpress-all", "Indian Express (all)", "national", "general", "https://indianexpress.com/feed/"),
    ("scroll-fb", "Scroll (feedburner)", "national", "general", "https://feeds.feedburner.com/ScrollinArticles.rss"),
    ("gadgets360", "Gadgets 360", "national", "tech", "https://feeds.feedburner.com/gadgets360-latest"),
    ("inc42", "Inc42", "national", "business", "https://inc42.com/feed/"),
    ("yourstory", "YourStory", "national", "business", "https://yourstory.com/feed"),
    ("bollywoodhungama", "Bollywood Hungama", "national", "entertainment", "https://www.bollywoodhungama.com/feed/"),
    # state / Telugu / south
    ("telugu360", "Telugu360", "state", "general", "https://www.telugu360.com/feed/"),
    ("10tv", "10TV Telugu", "state", "general", "https://10tv.in/feed"),
    ("ntnews", "Namasthe Telangana", "state", "general", "https://www.ntnews.com/feed"),
    ("v6velugu", "V6 Velugu", "state", "general", "https://www.v6velugu.com/feed"),
    ("southfirst", "The South First", "state", "general", "https://thesouthfirst.com/feed/"),
    ("greatandhra", "Great Andhra", "state", "entertainment", "https://www.greatandhra.com/rss.xml"),
    ("thehindu-ap", "The Hindu (Andhra Pradesh)", "state", "general", "https://www.thehindu.com/news/national/andhra-pradesh/feeder/default.rss"),
    # world
    ("cnn-world", "CNN (world)", "international", "general", "http://rss.cnn.com/rss/edition_world.rss"),
    ("sky-world", "Sky News (world)", "international", "general", "https://feeds.skynews.com/feeds/rss/world.xml"),
    ("cbc-world", "CBC (world)", "international", "general", "https://www.cbc.ca/webfeed/rss/rss-world"),
    ("wapo-world", "Washington Post (world)", "international", "general", "https://feeds.washingtonpost.com/rss/world"),
    ("independent-world", "The Independent (world)", "international", "general", "https://www.independent.co.uk/news/world/rss"),
    ("dawn", "Dawn (Pakistan)", "international", "general", "https://www.dawn.com/feeds/home"),
    ("dailystar-bd", "The Daily Star (Bangladesh)", "international", "general", "https://www.thedailystar.net/frontpage/rss.xml"),
    ("scmp", "South China Morning Post", "international", "general", "https://www.scmp.com/rss/91/feed"),
    ("japantimes", "The Japan Times", "international", "general", "https://www.japantimes.co.jp/feed/"),
    ("straitstimes", "The Straits Times (world)", "international", "general", "https://www.straitstimes.com/news/world/rss.xml"),
    ("gulfnews", "Gulf News", "international", "general", "https://gulfnews.com/feed"),
    ("khaleejtimes", "Khaleej Times", "international", "general", "https://www.khaleejtimes.com/stories.rss"),
    ("bbc-india", "BBC (India)", "international", "general", "https://feeds.bbci.co.uk/news/world/asia/india/rss.xml"),
    ("bbc-business", "BBC (business)", "international", "business", "https://feeds.bbci.co.uk/news/business/rss.xml"),
    ("bbc-science", "BBC (science)", "international", "health", "https://feeds.bbci.co.uk/news/science_and_environment/rss.xml"),
    ("nyt-tech", "New York Times (tech)", "international", "tech", "https://rss.nytimes.com/services/xml/rss/nyt/Technology.xml"),
    ("guardian-tech", "The Guardian (tech)", "international", "tech", "https://www.theguardian.com/uk/technology/rss"),
    # government and international bodies
    ("nasa", "NASA", "international", "government", "https://www.nasa.gov/news-release/feed/"),
    ("who-alt", "WHO (media centre)", "international", "health", "https://www.who.int/feeds/entity/mediacentre/news/en/rss.xml"),
    ("un-asia", "UN News (Asia Pacific)", "international", "government", "https://news.un.org/feed/subscribe/en/news/region/asia-pacific/feed/rss.xml"),
    # tech
    ("hnrss", "Hacker News (hnrss front page)", "international", "tech", "https://hnrss.org/frontpage"),
    ("theregister", "The Register", "international", "tech", "https://www.theregister.com/headlines.atom"),
    ("engadget", "Engadget", "international", "tech", "https://www.engadget.com/rss.xml"),
    ("techreview", "MIT Technology Review", "international", "tech", "https://www.technologyreview.com/feed/"),
    # sports, science, entertainment
    ("espn", "ESPN", "international", "sports", "https://www.espn.com/espn/rss/news"),
    ("skysports-football", "Sky Sports (football)", "international", "sports", "https://www.skysports.com/rss/12040"),
    ("sciencedaily", "ScienceDaily", "international", "health", "https://www.sciencedaily.com/rss/top/science.xml"),
    ("variety", "Variety", "international", "entertainment", "https://variety.com/feed/"),
]


def main(candidates=CANDIDATES, name="feed-survey.csv"):
    fetcher = polite.PoliteFetcher(store.Store(":memory:"))
    now = datetime.now(timezone.utc)
    out = ROOT / "data" / name
    with out.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["id", "name", "area", "topic", "feed", "status", "note", "items", "newest_hours_ago", "example"])
        for cid, title, area, topic, url in candidates:
            reply = fetcher.fetch(url)
            items, newest, example = [], "", ""
            if reply.status == 200:
                try:
                    items = discover.parse_rss(reply.content)
                except Exception as error:  # a bad feed is a finding, not a crash
                    reply.note = f"not a feed ({type(error).__name__})"
                dates = [i["published"] for i in items if i.get("published")]
                if dates:
                    newest = f"{(now - datetime.fromisoformat(max(dates))).total_seconds() / 3600:.1f}"
                example = items[0]["title"][:80] if items else ""
            print(f"{cid:20} {reply.status:>4} {len(items):>4} items  newest {newest or '-':>6} h  {reply.note}  {example[:50]}")
            writer.writerow([cid, title, area, topic, url, reply.status, reply.note, len(items), newest, example])
    print("wrote", out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--more" in sys.argv:  # python survey_feeds.py --more   -> data/feed-survey-2.csv
        main(MORE, "feed-survey-2.csv")
    else:
        main()
