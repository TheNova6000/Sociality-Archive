"""Experiment 005. One fixed method, new pairs, one run. See prereg-005-wording-again.md."""
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).parents[2]
sys.path[:0] = [str(ROOT / "pipeline/process"), str(Path(__file__).parent)]
import bundles
import clean
import events
from scores import f1

CUT = 0.85

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    pairs = json.loads((ROOT / "pipeline/labels/wording-fresh-2026-12-20.json").read_text("utf-8"))
    db = sqlite3.connect(f"file:{(ROOT / 'data/archive.db').as_posix()}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    title = {r["url"]: r["title"] for r in clean.clean([dict(r) for r in db.execute("SELECT * FROM articles")])}
    a, b = [title[p["a"]] for p in pairs], [title[p["b"]] for p in pairs]
    background = [bundles.squash(t) for t in title.values()]
    table = events.similarities(background, [bundles.squash(t) for t in a + b], "letters")
    right = wrong = missed = 0
    for i, pair in enumerate(pairs):
        said = table[i, i + len(a)] >= CUT and not bundles.numbers_conflict(a[i], b[i])
        right += said and pair["same_wording"]
        wrong += said and not pair["same_wording"]
        missed += pair["same_wording"] and not said
        if said != pair["same_wording"]:
            print("wrong " if said else "missed", f"{table[i, i + len(a)]:.2f}", a[i][:90], "||", b[i][:90])
    precision, recall = right / (right + wrong), right / (right + missed)
    print(f"right {right} wrong {wrong} missed {missed} | P {precision:.2f} R {recall:.2f} F1 {f1(precision, recall):.2f}")
