"""Experiment 004. See prereg-004-wording.md."""
import json
import sqlite3
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).parents[2]
sys.path[:0] = [str(ROOT / "pipeline/process"), str(Path(__file__).parent)]
import bundles
import clean
import events
from scores import f1


def score(truth, values, cut):
    said = values >= cut
    right = (said & truth).sum()
    precision = right / said.sum() if said.sum() else 1.0
    return precision, right / truth.sum(), f1(precision, right / truth.sum())


def main():
    pairs = json.loads((ROOT / "pipeline/labels/wording-2026-12-20.json").read_text("utf-8"))
    db = sqlite3.connect(f"file:{(ROOT / 'data/archive.db').as_posix()}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    title = {r["url"]: r["title"] for r in clean.clean([dict(r) for r in db.execute("SELECT * FROM articles")])}
    a, b = [title[p["a"]] for p in pairs], [title[p["b"]] for p in pairs]
    table = events.similarities(list(title.values()), a + b, "letters")
    values = {"letters": np.array([table[i, i + len(a)] for i in range(len(a))]),
              "jaccard": np.array([bundles.jaccard(x, y) for x, y in zip(a, b)]),
              "containment": np.array([bundles.containment(x, y) for x, y in zip(a, b)])}
    truth = np.array([p["same_wording"] for p in pairs])
    dev = np.array([p["split"] == "dev" for p in pairs])
    for method, v in values.items():
        tried = [(score(truth[dev], v[dev], c), c) for c in np.arange(0.30, 0.951, 0.05)]
        allowed = [x for x in tried if x[0][0] >= 0.90]
        if not allowed:
            print(f"{method:12} no cut-off reached 0.90 precision on dev")
            continue
        best, cut = max(allowed, key=lambda x: x[0][2])
        test = score(truth[~dev], v[~dev], cut)
        print(f"{method:12} cut {cut:.2f} | dev  " + " ".join(f"{x:.2f}" for x in best) +
              " | test " + " ".join(f"{x:.2f}" for x in test))
        for i in np.flatnonzero(~dev & ((v >= cut) != truth)):
            print("     ", "wrong " if v[i] >= cut else "missed", a[i][:80], "||", b[i][:80])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
