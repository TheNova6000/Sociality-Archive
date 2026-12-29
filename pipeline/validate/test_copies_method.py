"""Experiment 009: find copies using facts about the article text. See prereg-009-copies-from-text.md.

    python pipeline/validate/test_copies_method.py --pool   # write pairs to label, without scores
    python pipeline/validate/test_copies_method.py          # choose on dev
    python pipeline/validate/test_copies_method.py --test   # run the chosen method on test, once
"""
import json
import random
import sqlite3
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

ROOT = Path(__file__).parents[2]
sys.path[:0] = [str(ROOT / "pipeline/process"), str(Path(__file__).parent)]
import bundles
import clean
import events
import textdata
from scores import f1

LABELS = ROOT / "pipeline/labels/copies-2026-12-20.json"
POOL = ROOT / "data/copies_pool.json"
BANDS = ((0.30, 0.50), (0.50, 0.70), (0.70, 0.85), (0.85, 1.01))
PER_BAND = 40


def load():
    db = sqlite3.connect(f"file:{(ROOT / 'data/archive.db').as_posix()}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    rows = [r for r in clean.clean([dict(r) for r in db.execute("SELECT * FROM articles")]) if not r["reason"]]
    db.close()
    features = textdata.load(r["url"] for r in rows)
    rows = [r for r in rows if r["url"] in features and r["published"]]
    return rows, [features[r["url"]] for r in rows]


def make_pool():
    if LABELS.exists():
        sys.exit("Labels exist already, so the pool was not replaced.")
    rows, features = load()
    table = textdata.cosine_table(features, "words")
    when = [datetime.fromisoformat(r["published"]) for r in rows]
    rng = random.Random(9)
    picked = []
    for low, high in BANDS:
        near = [(int(i), int(j)) for i, j in zip(*np.nonzero((table >= low) & (table < high)))
                if i < j and rows[i]["source"] != rows[j]["source"] and abs(when[i] - when[j]) <= timedelta(hours=72)]
        picked += rng.sample(near, min(PER_BAND, len(near)))
        print(f"text cosine {low:.2f} to {high:.2f}: {len(near)} pairs")
    rng.shuffle(picked)

    group = {}  # pairs sharing an article stay on one side of the split

    def root(x):
        while group.setdefault(x, x) != x:
            x = group[x]
        return x

    for i, j in picked:
        group[root(i)] = root(j)
    roots = sorted({root(i) for i, _ in picked})
    rng.shuffle(roots)
    side, count = {}, {"dev": 0, "test": 0}
    for r in roots:
        side[r] = min(count, key=count.get)
        count[side[r]] += sum(root(i) == r for i, _ in picked)
    pool = [{"a": rows[i]["url"], "b": rows[j]["url"], "split": side[root(i)],
             "texts": [[rows[k]["title"], features[k]["lead"]] for k in (i, j)]} for i, j in picked]
    POOL.write_text(json.dumps(pool, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(rows), "articles;", len(pool), "pairs;", count)


def scores(pairs):
    """Every method's score for every labelled pair."""
    rows, features = load()
    at = {r["url"]: i for i, r in enumerate(rows)}
    text = textdata.cosine_table(features, "words")
    squashed = [bundles.squash(r["title"]) for r in rows]
    title = events.similarities(squashed, squashed, "letters")
    out = {name: [] for name in ("headline (old)", "text cosine", "runs jaccard", "runs containment", "facts containment")}
    for p in pairs:
        i, j = at[p["a"]], at[p["b"]]
        conflict = bundles.numbers_conflict(rows[i]["title"], rows[j]["title"])
        out["headline (old)"].append(0.0 if conflict else float(title[i, j]))
        out["text cosine"].append(float(text[i, j]))
        out["runs jaccard"].append(textdata.jaccard(features[i]["runs"], features[j]["runs"]))
        out["runs containment"].append(textdata.containment(features[i]["runs"], features[j]["runs"]))
        out["facts containment"].append(textdata.containment(textdata.facts(features[i]), textdata.facts(features[j])))
    return out


def judge(values, truth, cut):
    found = [v >= cut for v in values]
    right = sum(f and t for f, t in zip(found, truth))
    precision = right / sum(found) if any(found) else 1.0
    recall = right / sum(truth)
    return precision, recall, f1(precision, recall)


def main():
    pairs = json.loads(LABELS.read_text("utf-8"))
    chosen = None
    for split in ("dev", "test"):
        part = [p for p in pairs if p["split"] == split]
        truth = [p["same_copy"] for p in part]
        table = scores(part)
        print(f"{split}: {len(part)} pairs, {sum(truth)} same copy")
        if split == "dev":
            best = {}
            for name, values in table.items():
                tried = [(*judge(values, truth, c), c) for c in np.arange(0.02, 0.99, 0.02)]
                allowed = [t for t in tried if t[0] >= 0.90 and t[1] > 0]
                if not allowed:
                    print(f"  {name:18} never reaches precision 0.90")
                    continue
                best[name] = max(allowed, key=lambda t: t[2])
                p, r, f, c = best[name]
                print(f"  {name:18} cut {c:.2f}  P {p:.2f}  R {r:.2f}  F1 {f:.2f}")
            chosen = max(best, key=lambda n: best[n][2])
            print("chosen:", chosen)
            if "--test" not in sys.argv:
                return
        else:
            for name, values in table.items():
                if name in best:
                    p, r, f = judge(values, truth, best[name][3])
                    print(f"  {name:18} cut {best[name][3]:.2f}  P {p:.2f}  R {r:.2f}  F1 {f:.2f}",
                          "<- the test" if name == chosen else "")
            p, r, _ = judge(table[chosen], truth, best[chosen][3])
            print("PASS" if p >= 0.90 and r >= 0.80 else "FAIL")
            for pair, v, t in zip(part, table[chosen], truth):
                if (v >= best[chosen][3]) != t:
                    print("  wrong" if not t else "  missed", round(v, 2), pair["a"][-70:], "|", pair["b"][-70:])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    make_pool() if "--pool" in sys.argv else main()
