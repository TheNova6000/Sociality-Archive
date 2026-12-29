"""Experiments 010 and 012: the final event test, on articles published after the methods were locked.

    python pipeline/validate/test_events_final.py --pool    # write the articles to label; no method runs
    python pipeline/validate/test_events_final.py           # score every locked method, once
    python pipeline/validate/test_events_final.py --check   # rerun on the OLD labels, to check this script
"""
import json
import sys
from datetime import datetime, timezone

import numpy as np

import compare_events
import compare_miranda
import events
import network
from compare_network import FULL
from scores import bcubed, pairwise

ROOT = compare_miranda.ROOT
START, END, MOST = "2026-12-21T00:00", "2026-12-22T12:00", 600
OLD, NEW = ROOT / "pipeline/labels/events-2026-12-20.json", ROOT / "pipeline/labels/events-2026-12-22.json"
POOL = ROOT / "data/events_pool.json"


def make_pool():
    import sqlite3

    import clean
    import textdata
    if datetime.now(timezone.utc).isoformat() < END:
        sys.exit(f"Too early: the test covers articles published up to {END} UTC.")
    if NEW.exists():
        sys.exit("Labels exist already, so the pool was not replaced.")
    db = sqlite3.connect(f"file:{(ROOT / 'data/archive.db').as_posix()}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    rows = [r for r in clean.clean([dict(r) for r in db.execute("SELECT * FROM articles")])
            if not r["reason"] and r["relevant"] and r["published"] and START <= r["published"] < END][:MOST]
    features = textdata.load(r["url"] for r in rows)
    POOL.write_text(json.dumps([{"url": r["url"], "published": r["published"], "title": r["title"],
                                 "opening": features[r["url"]]["lead"] if r["url"] in features else r["excerpt"]}
                                for r in rows], ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(rows), "articles to label,", len(features), "with text")


def main():
    key = OLD if "--check" in sys.argv else NEW
    labels = {r["url"]: r["event"] for r in json.loads(key.read_text("utf-8"))}
    rows, tables, _, hours = compare_miranda.prepare(labels)
    truth, times = [labels[r["url"]] for r in rows], [r["published"] for r in rows]
    _, pair = compare_events.prepare(labels)
    apart = np.abs(hours[:, None] - hours[None, :])
    found = {
        "alone (every article its own event)": list(range(len(rows))),
        "old: headline, one by one, cut 0.38": events.group_online(tables["headline"], times, 0.38),
        "010: headline+text, fading, one by one": events.group_online(
            (compare_events.mix(pair, (1, 1, 0)) * np.exp(-apart / 24)).astype(np.float32), times, 0.32),
        "012: four clues, fading, whole window": network.linked(
            network.pair_scores([tables[c] for c in FULL], hours, "exp", 48), 0.30),
        "side experiment: headline+text, window": network.linked(  # reported only, never judged
            network.pair_scores([tables[c] for c in ("headline", "text")], hours, "exp", 48), 0.24),
    }
    print(len(rows), "articles,", len(set(truth)), "events")
    for name, groups in found.items():
        p, r, f = pairwise(truth, groups)
        print(f"{name:42} P {p:.3f}  R {r:.3f}  F1 {f:.3f}  B-Cubed {bcubed(truth, groups)[2]:.3f}")
    if key == NEW:
        old = pairwise(truth, found["old: headline, one by one, cut 0.38"])[2]
        for name in list(found)[2:4]:
            p, r, f = pairwise(truth, found[name])
            print(name[:3], "PASS" if p >= 0.80 and r >= 0.50 and f > old else "FAIL")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    make_pool() if "--pool" in sys.argv else main()
