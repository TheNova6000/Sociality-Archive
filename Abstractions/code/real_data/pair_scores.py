"""Scores of groups against events, shared by the readers of EX33 and EX34 (own code, no scikit-learn)."""
import numpy as np
from collections import Counter
two = lambda n: n * (n - 1) / 2
def parts(y, g):          # per event: right pairs, true pairs; wrong pairs are shared by events, so draws weigh them by both
    M = Counter(zip(y.tolist(), g.tolist())); r = np.zeros(y.max() + 1); by = {}
    for (a, b), c in M.items(): r[a] += two(c); by.setdefault(b, []).append((a, c))
    W = [(a, b, p * q) for v in by.values() for x, (a, p) in enumerate(v) for b, q in v[x + 1:]]; return r, two(np.bincount(y)), np.array(W or [(0, 0, 0)], float)
def f1(P, w): r, t, W = P; a, b = W[:, 0].astype(int), W[:, 1].astype(int); k = w @ r; return 2 * k / max(2 * k + (w[a] * w[b] * W[:, 2]).sum() + w @ t - k, 1e-9)
def b3(y, g): M = Counter(zip(y.tolist(), g.tolist())); a, b = np.bincount(y), np.bincount(g); p = sum(c * c / b[k] for (_, k), c in M.items()) / len(y); r = sum(c * c / a[k] for (k, _), c in M.items()) / len(y); return 2 * p * r / (p + r)
def cards(y, g): q = [y[g == k] for k in np.flatnonzero(np.bincount(g) > 1)]; e = [g[y == k] for k in np.flatnonzero(np.bincount(y) > 1)]; return np.mean([len(set(x.tolist())) == 1 for x in q]) if q else 0, np.mean([len(set(x.tolist())) == 1 for x in e]), len(q)
