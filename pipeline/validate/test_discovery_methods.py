"""Experiment 001: compare the discovery methods. Written on 2026-12-20, before the data was collected.

    python pipeline/validate/test_discovery_methods.py            # results
    python pipeline/validate/test_discovery_methods.py --junk     # also write 100 random finds per method to check by hand

See prereg-001-discovery.md.
"""
import csv
import random
import sqlite3
import sys
from datetime import datetime, timedelta, timezone
from itertools import combinations
from pathlib import Path
from statistics import median

ROOT = Path(__file__).parents[2]
METHODS = ("rss", "sitemap", "section", "gdelt")
HOURS = 48


def when(text):
    moment = datetime.fromisoformat(text)
    return moment if moment.tzinfo else moment.replace(tzinfo=timezone.utc)


def compare(articles, sightings, requests):
    """articles: {url: published or None}, only relevant ones. sightings: (url, method, first_seen). requests: (at, method, status)."""
    start = min(when(r[0]) for r in requests)
    end = start + timedelta(hours=HOURS)
    counted = {u for u, p in articles.items() if p and start < when(p) <= end}
    found = {m: {} for m in METHODS}
    no_date = set()
    for url, method, seen in sightings:
        if when(seen) > end:
            continue
        if url in counted:
            found[method][url] = (when(seen) - when(articles[url])).total_seconds() / 60
        elif url in articles and not articles[url]:
            no_date.add(url)
    everything = set().union(*found.values())
    asked = {m: [r[2] for r in requests if r[1] == m and when(r[0]) <= end and r[2]] for m in METHODS}
    rows = []
    for size in range(1, len(METHODS) + 1):
        for combo in combinations(METHODS, size):
            urls = set().union(*(found[m] for m in combo))
            delays = [min(found[m][u] for m in combo if u in found[m]) for u in urls]
            cost = sum(len(asked[m]) for m in combo)
            rows.append({"methods": "+".join(combo), "found": len(urls),
                         "recall": len(urls) / len(everything) if everything else 0.0,
                         "delay": median(delays) if delays else None, "requests": cost,
                         "per_article": cost / len(urls) if urls else None,
                         "refused": sum(s in (403, 429) for m in combo for s in asked[m])})
    return {"start": start, "end": end, "total": len(everything), "no_date": len(no_date), "rows": rows}


def main():
    db = sqlite3.connect(f"file:{(ROOT / 'data/archive.db').as_posix()}?mode=ro", uri=True)
    articles = dict(db.execute("SELECT url, published FROM articles WHERE relevant = 1"))
    sightings = db.execute("SELECT url, method, first_seen FROM sightings").fetchall()
    requests = db.execute("SELECT at, method, status FROM requests").fetchall()
    result = compare(articles, sightings, requests)

    rounds = sorted({when(r[0]) for r in requests if when(r[0]) <= result["end"]})
    last = rounds[-1]
    gaps = [b - a for a, b in zip(rounds, rounds[1:]) if b - a > timedelta(minutes=45)]
    print(f"start {result['start']:%Y-%m-%d %H:%M} UTC, last request {last:%Y-%m-%d %H:%M} UTC, gaps over 45 minutes: {len(gaps)}")
    if last < result["end"] - timedelta(minutes=45):
        print("*** NOT FINISHED: these numbers are not the result. ***")
    print(result["total"], "dated Telangana articles published in the window;", result["no_date"], "more without a date")
    print(f"{'methods':28}{'found':>6}{'recall':>8}{'delay min':>11}{'requests':>10}{'per article':>13}{'refused':>9}")
    for r in result["rows"]:
        delay = "-" if r["delay"] is None else f"{r['delay']:.0f}"
        each = "-" if r["per_article"] is None else f"{r['per_article']:.1f}"
        print(f"{r['methods']:28}{r['found']:6}{r['recall']:8.1%}{delay:>11}{r['requests']:10}{each:>13}{r['refused']:9}")

    if "--junk" in sys.argv:
        target = ROOT / "data/junk-check.csv"
        if target.exists():
            sys.exit(f"{target} already exists. It may hold your hand-made checks, so it was not replaced.")
        rng = random.Random(1)
        picked = []
        for m in METHODS:
            urls = sorted(s[0] for s in sightings if s[1] == m and when(s[2]) <= result["end"])
            picked += [(u, m) for u in rng.sample(urls, min(100, len(urls)))]
        rng.shuffle(picked)
        title = dict(db.execute("SELECT url, title FROM articles"))
        with target.open("w", encoding="utf-8-sig", newline="") as f:
            out = csv.writer(f)
            out.writerow(["is_news_article (yes/no)", "title", "url", "method"])
            out.writerows(["", title[u], u, m] for u, m in picked)
        print("wrote", target)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
