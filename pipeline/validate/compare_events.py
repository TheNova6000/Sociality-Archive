"""Choosing step for experiment 009: which information groups articles into events best?

Uses the 555 articles already seen in experiment 003, so these numbers are for CHOOSING, not proof.
"""
import json
import sqlite3
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).parents[2]
sys.path[:0] = [str(ROOT / "pipeline/process"), str(Path(__file__).parent)]
import clean
import events
import textdata
from scores import bcubed, pairwise

RECIPES = {  # weights for: headline + excerpt, text, names
    "headline (old)": (1, 0, 0), "text": (0, 1, 0), "names": (0, 0, 1),
    "headline + text": (1, 1, 0), "headline + names": (1, 0, 1), "text + names": (0, 1, 1), "all three": (1, 1, 1)}


def prepare(labels):
    """Labelled articles in time order, with the three cosine tables."""
    db = sqlite3.connect(f"file:{(ROOT / 'data/archive.db').as_posix()}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    cleaned = [r for r in clean.clean([dict(r) for r in db.execute("SELECT * FROM articles")]) if not r["reason"]]
    rows = [r for r in cleaned if r["url"] in labels]
    features = textdata.load(labels)
    parts = [features.get(r["url"]) for r in rows]
    headline = events.similarities([r["title"] for r in cleaned], [f"{r['title']} {r['excerpt']}" for r in rows], "letters")
    return rows, [headline.astype(np.float32), textdata.cosine_table(parts, "words"), textdata.cosine_table(parts, "names")]


def mix(tables, weights):
    used = [(t, w) for t, w in zip(tables, weights) if w]
    if not weights[0]:  # papers that refuse article pages still need their headline
        missing = np.all([np.isnan(t) for t, _ in used], axis=0)
        return np.where(missing, tables[0], textdata.blend(*zip(*used)))
    return textdata.blend(*zip(*used))


def main():
    labels = {r["url"]: r["event"] for r in json.loads((ROOT / "pipeline/labels/events-2026-12-20.json").read_text("utf-8"))}
    rows, tables = prepare(labels)
    truth, times = [labels[r["url"]] for r in rows], [r["published"] for r in rows]
    print(len(rows), "articles,", int((~np.isnan(tables[1].diagonal())).sum()), "with text")
    print(f"{'recipe':18} {'best F1 with precision >= 0.80':>38}")
    for name, weights in RECIPES.items():
        table = mix(tables, weights)
        tried = []
        for cut in np.arange(0.06, 0.96, 0.02):
            found = events.group_online(table, times, cut)
            tried.append((*pairwise(truth, found), cut, found))
        allowed = [t for t in tried if t[0] >= 0.80]
        if not allowed:
            print(f"{name:18} never reaches precision 0.80")
            continue
        p, r, f, cut, found = max(allowed, key=lambda t: t[2])
        b = bcubed(truth, found)[2]
        print(f"{name:18} cut {cut:.2f}  P {p:.2f}  R {r:.2f}  F1 {f:.3f}  B-Cubed {b:.3f}", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
