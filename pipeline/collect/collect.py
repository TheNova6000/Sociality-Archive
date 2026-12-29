"""Run the collector.

  python pipeline/collect/collect.py              one round
  python pipeline/collect/collect.py --every 30   a round every 30 minutes (Ctrl+C stops it)
  python pipeline/collect/collect.py --report     what we have so far
"""
import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode, urlsplit

sys.path.insert(0, str(Path(__file__).parent))
import discover
from polite import PoliteFetcher
from store import Store

HERE = Path(__file__).parent
DATABASE = HERE.parents[1] / "data" / "archive.db"
METHODS = ("rss", "sitemap", "section")
GDELT = {"id": "gdelt"}


def gdelt_url(sources):
    """One question about all our sources, because GDELT limits how often we may ask. 250 is its maximum."""
    any_source = " OR ".join(f"domainis:{s['host']}" for s in sources)
    return "https://api.gdeltproject.org/api/v2/doc/doc?" + urlencode(
        {"query": f"({any_source})", "mode": "artlist", "format": "json",
         "maxrecords": 250, "sort": "datedesc", "timespan": "3h"})


def owner(item, sources):
    """Which of our sources published this link?"""
    host = urlsplit(item["url"]).hostname or ""
    return next((s for s in sources if host == s["host"] or host.endswith("." + s["host"])), None)


def read(method, content, url, source):
    if method == "rss":
        return discover.shift(discover.parse_rss(content), source.get("rss_minutes_behind", 0))
    if method == "sitemap":
        return discover.parse_sitemap(content)
    if method == "section":
        return discover.parse_section(content, url, source["article_pattern"])
    return discover.parse_gdelt(content)


def collect_page(source, method, url, fetcher, store, sources=()):
    first_round = not store.seen_before(source, method)
    response = fetcher.fetch(url)
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    found, new, note = 0, 0, response.note
    if response.status == 200:
        try:
            items = read(method, response.content, url, source)
            for item in items:
                publisher = owner(item, sources) if source is GDELT else source
                if publisher:
                    relevant = discover.is_relevant(item, publisher)
                    new += store.add(item, publisher, method, now, relevant, first_round)
            found = len(items)
            fetcher.accept(url, response)
        except Exception as error:  # one broken page must not stop the other sources
            note = f"could not read: {type(error).__name__}: {error}"[:200]
    store.log(now, source, method, url, response.status, found, new, note)
    store.commit()
    print(f"{source['id']:17} {method:8} {response.status:4} found {found:5} new {new:5} {note}", flush=True)


def one_round(sources, fetcher, store):
    for method in METHODS:  # method on the outside, so one site isn't asked several times in a row
        for source in sources:
            for url in source[method]:
                collect_page(source, method, url, fetcher, store)
    asked = [s for s in sources if s.get("gdelt", True)]  # one GDELT question has room for our first 8 sites only
    collect_page(GDELT, "gdelt", gdelt_url(asked), fetcher, store, asked)


def report(store):
    count = lambda where: store.db.execute(f"SELECT COUNT(*) FROM articles {where}").fetchone()[0]
    print("Articles:", count(""), "| about Telangana:", count("WHERE relevant"))
    for row in store.db.execute("""SELECT a.source, s.method, COUNT(*) n, SUM(a.relevant) r FROM sightings s
                                   JOIN articles a USING (url) GROUP BY 1, 2 ORDER BY 1, 2"""):
        print(f"  {row['source']:17} {row['method']:8} {row['n']:5}  about Telangana {row['r']:5}")


def main():
    options = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    options.add_argument("--every", type=int, metavar="MINUTES", help="repeat; 30 is recommended, 15 is the minimum")
    options.add_argument("--report", action="store_true")
    options.add_argument("--db", default=DATABASE, type=Path)
    chosen = options.parse_args()
    if chosen.every is not None and chosen.every < 15:
        options.error("--every must be 15 or more, to be fair to the websites")
    sys.stdout.reconfigure(encoding="utf-8")
    chosen.db.parent.mkdir(parents=True, exist_ok=True)
    store = Store(chosen.db)
    if chosen.report:
        return report(store)
    sources = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
    fetcher = PoliteFetcher(store)
    while True:
        started = time.time()
        print(f"--- round at {datetime.now():%Y-%m-%d %H:%M}", flush=True)
        one_round(sources, fetcher, store)
        if not chosen.every:
            return report(store)
        time.sleep(max(0, chosen.every * 60 - (time.time() - started)))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Stopped. Everything found so far is saved.")
