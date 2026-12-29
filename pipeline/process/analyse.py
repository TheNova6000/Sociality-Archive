"""Run every step: clean -> events -> bundles -> pieces -> why -> support -> change. Writes events.json for the backend.

    python pipeline/process/analyse.py              writes data/events.json
    python pipeline/process/analyse.py data/new     writes data/new/events.json, to look at before it replaces the real one
"""
import json
import sqlite3
import sys
from pathlib import Path

import bundles
import change
import clean
import events
import pieces
from support import support
from why import Why

ROOT = Path(__file__).parents[2]
WORDING_CUT = 0.85  # experiment 005; a hint only, it missed its pass marks
ENOUGH_FOR_DRIFT = 8


def read_openings(path=ROOT / "data/features.db"):
    """The first sentences of the pages we could read. Most articles have only a title and an excerpt."""
    if not Path(path).exists():
        return {}
    db = sqlite3.connect(f"file:{Path(path).as_posix()}?mode=ro", uri=True)
    return {url: lead for url, lead in db.execute("SELECT url, lead FROM pages") if lead}


def main(db_path=ROOT / "data/archive.db", out=ROOT / "data/events.json"):
    sources = {s["id"]: s for s in json.loads((ROOT / "pipeline/collect/sources.json").read_text("utf-8"))}
    db = sqlite3.connect(f"file:{Path(db_path).as_posix()}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    cleaned = clean.clean([dict(r) for r in db.execute("SELECT * FROM articles")])
    usable = [r for r in cleaned if not r["reason"]]
    # All news since 2026-12-24 (owner's scope: all India + world). Until then only articles about Telangana
    # ("relevant") were grouped; that dropped other papers' copies of a story (the Sharjah crash, 2026-12-23).
    rows = [r for r in usable if r["published"]]
    rows.sort(key=lambda r: r["published"])
    background = [r["title"] for r in usable]

    openings = read_openings()
    views = events.three_views([r["title"] for r in rows], [r["excerpt"] or "" for r in rows],
                               [openings.get(r["url"], "") for r in rows])
    labels = events.group_together(views, [r["published"] for r in rows])
    archive = pieces.Archive(rows, ROOT / "data/word-vectors.npz")
    explain = Why(rows)
    members = {}
    for i, label in enumerate(labels):
        members.setdefault(label, []).append(i)
    wording_vectors = events.vectors([bundles.squash(t) for t in background],
                                     [bundles.squash(r["title"]) for r in rows], "letters")
    word_model = events.make_vectorizer("words").fit(background)
    names = word_model.get_feature_names_out()

    result = []
    for ids in members.values():  # in order of their first article, as pieces.Archive needs it
        articles = [{"url": rows[i]["url"], "title": rows[i]["title"], "excerpt": rows[i]["excerpt"],
                     "published": rows[i]["published"], "source": rows[i]["source"],
                     "owner": sources[rows[i]["source"]].get("owner", rows[i]["source"]),
                     "type": sources[rows[i]["source"]]["type"]} for i in ids]
        wording = (wording_vectors[ids] @ wording_vectors[ids].T).toarray()
        table = [[0 if bundles.numbers_conflict(rows[i]["title"], rows[j]["title"]) else wording[a, b]
                  for b, j in enumerate(ids)] for a, i in enumerate(ids)]
        groups = bundles.group(table, WORDING_CUT)
        inside = sum((v[ids] @ v[ids].T).toarray() for v in views)
        central = max(range(len(ids)), key=lambda k: inside[k].sum())
        event = {"id": articles[0]["url"], "title": articles[central]["title"],
                 "first": articles[0]["published"], "last": articles[-1]["published"],
                 "support": support(articles, groups), "articles": articles,
                 "bundles": [{"articles": g, **bundles.describe([articles[k]["title"] for k in g])}
                             for g in groups if len(g) > 1],
                 "timeline": change.timeline(articles),
                 "about": pieces.shared_words([a["title"] for a in articles], archive) if len(ids) >= pieces.ENOUGH else None,
                 "pieces": pieces.find_pieces(articles, openings, archive),
                 "why": explain.of(ids, articles)}  # explains the story, changes nothing
        if len(ids) >= ENOUGH_FOR_DRIFT:
            vectors = word_model.transform([a["title"] for a in articles]).toarray()
            amount, p = change.drift_test(vectors)
            event["drift"] = {"amount": amount, "p": p, "rising": change.rising_words(vectors, names)}
        else:
            event["drift"] = None
        result.append(event)

    set_aside = {}
    for r in cleaned:
        if r["reason"]:
            set_aside[r["reason"]] = set_aside.get(r["reason"], 0) + 1
    Path(out).write_text(json.dumps({"collected": len(cleaned), "set_aside": set_aside,
                                     "no_date": sum(not r["published"] for r in usable),
                                     "events": result}, ensure_ascii=False, indent=1), encoding="utf-8")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data"
    folder.mkdir(parents=True, exist_ok=True)
    found = main(out=folder / "events.json")
    many = [e for e in found if len(e["articles"]) > 1]
    print(len(found), "events,", len(many), "with 2 or more articles,",
          sum(bool(e["bundles"]) for e in found), "with similar wording")
    for e in sorted(many, key=lambda e: (-e["support"]["owners"], -len(e["articles"])))[:12]:
        s = e["support"]
        print(f"{len(e['articles']):3} articles {s['owners']} owners  support {s['low']:.2f} to {s['high']:.2f}  {e['title'][:80]}")
    for e in found:
        if e["drift"]:
            print("drift", round(e["drift"]["amount"], 2), "p", round(e["drift"]["p"], 3), e["drift"]["rising"], e["title"][:60])
