"""Does the branch rule invent boxes in empty data, and find planted ones? Made-up data from A09, seeds 6000+. Development.   check_boxes.py <part 0 or 1> <repeats>"""
import sys, json, numpy as np
sys.path[:0] = [str(__import__('pathlib').Path(__file__).resolve().parents[1] / 'a09')]
import data
from dev import EMPTY
from boxes import branches, luck
part, reps, B = int(sys.argv[1]), int(sys.argv[2]), 99; E = {}; P = {}
def kept(rng, X):
    n = len(X); Z, s, v = branches(X); lo, hi = max(3, round(.02 * n)), n // 2; W = {}
    for q in ('gauss', 'flat'): W[q] = np.sort([luck((int(rng.integers(1 << 31)), X, q, lo, hi))[1] for _ in range(B)])[94]
    return Z, s, np.flatnonzero((s >= lo) & (s <= hi) & (v > max(W.values()))), lo, hi
for r in range(part, reps, 2):
    for d in (2, 10):
        for i, e in enumerate(EMPTY):
            rng = np.random.default_rng([6000, r, d, i]); E.setdefault(e, []).append(len(kept(rng, data.empty(rng, e, d=d))[2]))
        for name, kw in (('easy', {}), ('unequal', dict(unequal=True)), ('gap 4', dict(sep=4.))):
            for L in (1, 2, 3):
                rng = np.random.default_rng([6000, r, d, 20 + L, len(name)]); X, labs = data.planted(rng, d=d, levels=L, **kw); Z, s, k, lo, hi = kept(rng, X)
                from boxes import counts
                truth = {(l, g): np.flatnonzero(y == g) for l, y in enumerate(labs) for g in range(y.max() + 1)}; hit = set(); good = set()
                for l, y in enumerate(labs):
                    C = counts(Z, y); J = C / (s[:, None] + np.bincount(y) - C)
                    for b in k:
                        for g in np.flatnonzero(J[b] >= .9): hit.add((l, g)); good.add(int(b))
                can = [t for t, m in truth.items() if lo <= len(m) <= hi]; P.setdefault(name, []).append((sum(t in hit for t in can), len(can), len(good), len(k)))
json.dump(dict(empty=E, planted=P), open(f'boxes-check-{part}.json', 'w'))
