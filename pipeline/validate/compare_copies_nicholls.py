"""Nicholls branches B, D and E on the 139 pairs already seen. For CHOOSING, not proof. See deep-dive-nicholls.md."""
import json
import sqlite3
import sys
from collections import Counter

import numpy as np

from test_copies_method import LABELS, ROOT, judge
import textdata


def main():
    pairs = json.loads(LABELS.read_text("utf-8"))
    truth = [p["same_copy"] for p in pairs]
    db = sqlite3.connect(f"file:{(ROOT / 'data/features.db').as_posix()}?mode=ro", uri=True)
    pages = textdata.load([u for u, in db.execute("SELECT url FROM pages WHERE runs IS NOT NULL")])
    db.close()
    used = Counter(r for f in pages.values() for r in f["runs"])
    print(len(pairs), "pairs,", sum(truth), "same copy;", len(pages), "pages")
    print("\nB and D: best F1 with precision of at least 0.90")
    for most in (None, 20, 10, 5, 3):
        kept = {u: f["runs"] if most is None else {r for r in f["runs"] if used[r] < most} for u, f in pages.items()}
        for name, measure in (("of both together", textdata.jaccard), ("of the shorter", textdata.containment)):
            values = [measure(kept[p["a"]], kept[p["b"]]) for p in pairs]
            tried = [(*judge(values, truth, c), c) for c in np.arange(0.02, 0.99, 0.02)]
            good = [t for t in tried if t[0] >= 0.90 and t[1] > 0]
            label = f"{name}, " + ("all runs" if most is None else f"runs in under {most} pages")
            if good:
                p, r, f, c = max(good, key=lambda t: t[2])
                print(f"  {label:44} cut {c:.2f}  P {p:.2f}  R {r:.2f}  F1 {f:.2f}")
            else:
                print(f"  {label:44} never reaches precision 0.90")

    share = np.array([textdata.containment(pages[p["a"]]["runs"], pages[p["b"]]["runs"]) for p in pairs])
    same = np.array(truth)
    print("\nShare of the shorter article, against our labels")
    for low, high in ((0, .05), (.05, .20), (.20, .50), (.50, .80), (.80, 1.01)):
        here = (share >= low) & (share < high)
        print(f"  {low:.0%} to {min(high, 1):.0%}: {here.sum():3} pairs, {same[here].sum():3} labelled same copy")

    print("\nE: agency credit")
    kind = []
    for p in pairs:
        a, b = (set(pages[p[k]]["agency"]) for k in "ab")
        kind.append("same agency" if a & b else "different agencies" if a and b else "one credits" if a or b else "no credit")
    for name in ("same agency", "different agencies", "one credits", "no credit"):
        here = np.array([k == name for k in kind])
        if here.any():
            print(f"  {name:20} {here.sum():3} pairs, {same[here].sum():3} same copy, middle share {np.median(share[here]):.0%}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
