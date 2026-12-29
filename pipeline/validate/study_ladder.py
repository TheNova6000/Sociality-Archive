"""Is there a ladder in our data? Copy -> event -> story -> kind of event, on one tree. Seen articles only."""
import json
import sys

import numpy as np
from scipy.cluster.hierarchy import cophenet, fcluster, linkage
from scipy.spatial.distance import squareform
from sklearn.metrics import roc_auc_score

from compare_miranda import ROOT, Lab
import facts
import network

lab = Lab()
n = len(lab.rows)
truth = np.unique(lab.truth, return_inverse=True)[1]
story = np.unique([str(g) for g in lab.groups], return_inverse=True)[1]
I, J = np.triu_indices(n, 1)
FULL = ("headline", "title words", "text", "names")
plain = network.pair_scores([lab.tables[c] for c in FULL], lab.hours, width=None)
tree = linkage(squareform(np.clip(1 - plain, 0, 1), checks=False), "average")
height = 1 - cophenet(tree)            # the similarity at which two articles first share a group

at = {r["url"]: i for i, r in enumerate(lab.rows)}
copy = np.zeros(len(I), bool)
pos = {(min(a, b), max(a, b)): k for k, (a, b) in enumerate(zip(I, J))}
copies = json.loads((ROOT / "pipeline/labels/copies-2026-12-20.json").read_text("utf-8"))
for p in copies:
    if p["same_copy"] and p["a"] in at and p["b"] in at:
        copy[pos[tuple(sorted((at[p["a"]], at[p["b"]])))]] = True
kind = [frozenset(facts.kinds(r["title"])) for r in lab.rows]
same_event = truth[I] == truth[J]
same_story = (story[I] == story[J]) & ~same_event
same_kind = np.array([bool(kind[a] & kind[b]) for a, b in zip(I, J)]) & ~same_event & ~same_story
levels = [("copy (labelled)", copy), ("same event, not copy", same_event & ~copy), ("same story, other event", same_story),
          ("other story, same kind", same_kind), ("unrelated", ~same_event & ~same_story & ~same_kind)]
print(f"{'rung':26}{'pairs':>8}{'joined at, middle':>19}{'middle 80%':>16}")
for name, m in levels:
    v = height[m]
    print(f"{name:26}{m.sum():8}{np.median(v):19.2f}   {np.percentile(v, 10):.2f} to {np.percentile(v, 90):.2f}")
print("\nCan the rung above be told from the rung below? (AUC; 1 = always, 0.5 = coin toss)")
for (a, ma), (b, mb) in zip(levels, levels[1:]):
    m = ma | mb
    print(f"  {a:26} vs {b:26} {roc_auc_score(ma[m], height[m]):.2f}")
print("\nNesting: cut the tree at a lower level; do whole events sit inside one group?")
for cut in (0.10, 0.15, 0.20, 0.30):
    g = fcluster(tree, 1 - cut, "distance")
    whole = np.mean([len(set(g[truth == e])) == 1 for e in np.unique(truth) if (truth == e).sum() > 1])
    print(f"  cut {cut:.2f}: {len(set(g)):3} groups; events kept whole {whole:.0%}")
