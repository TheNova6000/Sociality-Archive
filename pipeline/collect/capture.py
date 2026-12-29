"""Read an article page once and keep only facts about its text, never the text itself.

Kept: unordered word counts, names, fingerprints of 5-word runs, agency credit, and a 300-character lead.
The article can't be rebuilt from these.

    python pipeline/collect/capture.py            # every Telangana article not read yet
    python pipeline/collect/capture.py --similar  # also articles whose headline resembles another paper's
"""
import argparse
import hashlib
import json
import re
import sqlite3
import sys
import threading
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from bs4 import BeautifulSoup

ROOT = Path(__file__).parents[2]
sys.path[:0] = [str(Path(__file__).parent), str(ROOT / "pipeline/process")]
import clean
import events
from polite import PoliteFetcher
from store import Store

REFUSES = {"timesofindia", "thehansindia"}  # answered 403 to article pages on 2026-12-20. We don't ask again.
MAX_REFUSALS = 3  # in one run, in total: a site that keeps saying no is left alone
LEAD = 300
RUN = 5
WORD = re.compile(r"[^\W_]+(?:['.,-][^\W_]+)*")
QUOTE = re.compile(r'“([^“”]+)”|"([^"]+)"')
FURNITURE_TAGS = {"footer", "nav", "aside", "form", "dialog"}
FURNITURE = re.compile(r"(?<![a-z])(subscription-card|consent|adblock|menu|modal|popup|comments|loader)(?![a-z])|(?<![a-z])giftarticle", re.I)
AGENCY = re.compile(r"\b(PTI|ANI|IANS|UNI|Reuters|AFP|Associated Press)\b")

SCHEMA = """
CREATE TABLE IF NOT EXISTS pages (
  url TEXT PRIMARY KEY, source TEXT, read_at TEXT, status INTEGER, note TEXT,
  length INTEGER, lead TEXT, words TEXT, names TEXT, runs TEXT, agency TEXT, quoted TEXT);
"""


def find_body(data):
    """Look through a page's JSON-LD for articleBody."""
    if isinstance(data, dict):
        if isinstance(data.get("articleBody"), str) and data["articleBody"].strip():
            return data["articleBody"]
        data = list(data.values())
    if isinstance(data, list):
        for item in data:
            if isinstance(item, (dict, list)):
                found = find_body(item)
                if found:
                    return found
    return None


def is_furniture(paragraph, headline):
    """Is it inside a menu, login box, video notice or comment box? A box around the headline is the article itself."""
    for box in paragraph.parents:
        if box.name in ("body", "article") or (headline and headline in box.descendants):
            return False
        if box.name in FURNITURE_TAGS or FURNITURE.search(" ".join(box.get("class", []) + [box.get("id") or ""])):
            return True
    return False


def article_text(html):
    """The longer of: articleBody given for machines, or the page's own paragraphs."""
    page = BeautifulSoup(html, "html.parser")
    body = ""
    for tag in page.find_all("script", type="application/ld+json"):
        try:
            body = max(body, find_body(json.loads(tag.string or "", strict=False)) or "", key=len)
        except ValueError:
            continue
    body = BeautifulSoup(body, "html.parser").get_text(" ")
    if len(body) < 200:  # no usable JSON-LD: fall back to paragraphs inside the article
        place = page.find("article") or page
        body = " ".join(p.get_text(" ") for p in place.find_all("p")
                        if len(p.get_text()) > 60 and not is_furniture(p, page.find("h1")))
    return clean.clean_text(body)


def names_in(text):
    """Capitalised words that don't start a sentence: a simple stand-in for people, places and groups."""
    found = Counter()
    for sentence in re.split(r"(?<=[.!?:])\s+", text):
        for word in WORD.findall(sentence)[1:]:
            if word[0].isupper() and len(word) > 1:
                found[word.lower().removesuffix("'s")] += 1
    return found


def fingerprints(text):
    """One number per run of 5 words. Two texts sharing many runs share wording."""
    words = [w.lower() for w in WORD.findall(text)]
    runs = {" ".join(words[i:i + RUN]) for i in range(len(words) - RUN + 1)}
    return sorted(int.from_bytes(hashlib.blake2b(r.encode(), digest_size=6).digest(), "big") for r in runs)


def quoted_runs(text):
    """Fingerprints that lie fully inside a quotation. Two papers quoting one speech haven't copied each other."""
    found = set()
    for curly, straight in QUOTE.findall(text):
        found.update(fingerprints(curly or straight))
    return sorted(found)


def features(text):
    return {"length": len(text), "lead": text[:LEAD], "words": Counter(w.lower() for w in WORD.findall(text)),
            "names": names_in(text), "runs": fingerprints(text), "agency": sorted(set(AGENCY.findall(text))),
            "quoted": quoted_runs(text)}


def wanted(similar):
    """Newest articles first, so that a stopped run has still read the useful ones."""
    db = sqlite3.connect(f"file:{(ROOT / 'data/archive.db').as_posix()}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    rows = [r for r in clean.clean([dict(r) for r in db.execute("SELECT * FROM articles")])
            if not r["reason"] and r["published"] and r["published"] >= "2026-12-18T12:00"
            and r["source"] not in REFUSES]
    chosen = {r["url"] for r in rows if r["relevant"]}
    if similar:
        for i, j in events.similar_pairs([r["title"] for r in rows], 0.35):
            if rows[i]["source"] != rows[j]["source"]:
                chosen |= {rows[i]["url"], rows[j]["url"]}
    return sorted((r for r in rows if r["url"] in chosen), key=lambda r: r["published"], reverse=True)


def read_site(rows, path, lock):
    """One thread per site, so each site still sees one slow reader."""
    store = Store(path)
    store.db.execute("PRAGMA busy_timeout = 60000")
    fetcher = PoliteFetcher(store)
    refused = 0
    for number, row in enumerate(rows, 1):
        reply = fetcher.fetch(row["url"])
        data = None
        note = reply.note
        if reply.status == 200:
            text = article_text(reply.content)
            if len(text) >= 100:
                data = features(text)
            else:
                note = "no article text found"
        pack = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
        store.db.execute("INSERT OR REPLACE INTO pages VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                         (row["url"], row["source"], datetime.now(timezone.utc).isoformat(timespec="seconds"),
                          reply.status, note, *((data["length"], data["lead"], pack(data["words"]), pack(data["names"]),
                                                 pack(data["runs"]), pack(data["agency"]), pack(data["quoted"])) if data else (None,) * 7)))
        store.commit()
        refused += reply.status in (0, 403, 429) or reply.status >= 500
        if number % 25 == 0 or number == len(rows) or refused == MAX_REFUSALS:
            with lock:
                print(f"{row['source']:17} {number}/{len(rows)}", "STOPPED: refused too often" if refused == MAX_REFUSALS else "", flush=True)
        if refused == MAX_REFUSALS:
            return


def main():
    options = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    options.add_argument("--similar", action="store_true")
    options.add_argument("--plan", action="store_true", help="only count, read nothing")
    chosen = options.parse_args()
    path = ROOT / "data/features.db"
    db = sqlite3.connect(path)
    db.executescript(SCHEMA)
    if "quoted" not in {c[1] for c in db.execute("PRAGMA table_info(pages)")}:
        db.execute("ALTER TABLE pages ADD COLUMN quoted TEXT")  # pages read before 2026-12-21 stay unknown (NULL)
    db.execute("PRAGMA journal_mode = WAL")
    done = {r[0] for r in db.execute("SELECT url FROM pages WHERE status = 200")}
    db.close()
    sites = {}
    for row in wanted(chosen.similar):
        if row["url"] not in done:
            sites.setdefault(urlsplit(row["url"]).hostname, []).append(row)
    print({site: len(rows) for site, rows in sites.items()}, flush=True)
    if chosen.plan:
        return
    lock = threading.Lock()
    threads = [threading.Thread(target=read_site, args=(rows, path, lock)) for rows in sites.values()]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print("finished", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
