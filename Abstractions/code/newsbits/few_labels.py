"""How few labels are enough to choose the level? The owner, 2026-12-27: "takes some labels and then uses them as ground for ladder to choose".   few_labels.py   (saved groups of EX33 only; seconds; a look, no claim)
A person sorts the articles of k events (Tokyo Olympics, English). The cut of Sociality's tree that fits THESE best is taken, and judged on all the other events."""
from pathlib import Path
import numpy as np
Z = np.load(Path(__file__).resolve().parents[2] / 'results/ex33/kaggle-ex33.npz'); y = Z['ENGLISH|y']; cuts = {float(k[-4:]): Z[k] for k in Z.files if k.startswith('ENGLISH|cut')}; two = lambda x: (x * (x - 1) / 2).sum(); n = y.max() + 1; g = np.random.default_rng(0)
cell = {}
for c, v in cuts.items(): u, where = np.unique(v.astype(np.int64) * n + y, return_inverse=True); cell[c] = u // n, u % n, np.bincount(where)
def f1(c, events):
    """pairs, among the articles of these events only"""
    b, e, m = cell[c]; k = events[e]; b, e, m = b[k], e[k], m[k]; s = two(m); said, true = two(np.bincount(b, m)), two(np.bincount(e, m)); p, r = s / max(said, 1), s / max(true, 1); return 2 * p * r / max(p + r, 1e-9)
every = np.ones(n, bool); print('all events: live cut .22', round(f1(.22, every), 3), '| best cut seen with all labels', max((round(f1(c, every), 3), c) for c in cuts))
size = np.bincount(y); print('events sorted by a person | articles read (middle) | cut chosen (middle, 10% to 90%) | F1 on all other events | live .22 on the same | chosen is better in')
for k in (3, 5, 10, 20, 40, 80, 160):
    rows = []
    for _ in range(400): some = np.zeros(n, bool); some[g.choice(n, k, replace=False)] = True; c = max(cuts, key=lambda c: (round(f1(c, some), 6), -abs(c - .22))); rows.append((size[some].sum(), c, f1(c, ~some), f1(.22, ~some)))
    r = np.array(rows); print(f"{k:4} {np.median(r[:, 0]):8.0f}     {np.median(r[:, 1]):.2f} ({np.quantile(r[:, 1], .1):.2f} to {np.quantile(r[:, 1], .9):.2f})    {r[:, 2].mean():.3f}   {r[:, 3].mean():.3f}   {np.mean(r[:, 2] > r[:, 3]):.0%}")
print('\nwhat a cut costs, all events: precision, recall, F1, F1 without the largest event')
def parts(c, events): b, e, m = cell[c]; k = events[e]; b, e, m = b[k], e[k], m[k]; s = two(m); return s / two(np.bincount(b, m)), s / two(np.bincount(e, m))
small = every.copy(); small[size.argmax()] = False
for c in (.08, .10, .12, .16, .22, .28): p, r = parts(c, every); print(f'{c:.2f}  {p:.3f}  {r:.3f}  {f1(c, every):.3f}  {f1(c, small):.3f}')
print('\nthe same choice, but only among cuts that keep precision .80 among the sorted articles AND their nearest neighbours (whole boxes sorted, not whole events)')
for k in (10, 20, 40, 80):
    rows = []
    for _ in range(300):
        c0 = .08; b, e, m = cell[c0]; pick = g.choice(np.unique(b), k, replace=False); inside = np.isin(b, pick); some = np.zeros(len(y), bool); some = np.isin(cuts[c0], pick); s = lambda c: (lambda v, t: (lambda q: (two(np.unique(v.astype(np.int64) * n + t, return_counts=True)[1]) / max(two(np.bincount(v)), 1), two(np.unique(v.astype(np.int64) * n + t, return_counts=True)[1]) / max(two(np.bincount(t)), 1)))(0))(np.unique(cuts[c][some], return_inverse=True)[1], y[some]); q = {c: s(c) for c in cuts}; ok = [c for c in q if q[c][0] >= .8] or [.22]; c = max(ok, key=lambda c: (q[c][1], -c)); p, r = parts(c, every); rows.append((some.sum(), c, p, 2 * p * r / (p + r)))
    r = np.array(rows); print(f'{k:4} boxes, {np.median(r[:, 0]):.0f} articles: cut {np.median(r[:, 1]):.2f} ({np.quantile(r[:, 1], .1):.2f} to {np.quantile(r[:, 1], .9):.2f}), precision {r[:, 2].mean():.3f}, F1 {r[:, 3].mean():.3f} (live .448)')
