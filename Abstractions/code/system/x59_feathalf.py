"""X59: does a group survive losing half the FEATURES? Two random feature halves; a full-data group 'survives' if a group
found on either half matches it (Jaccard >= .8). Real panel sets with >= 6 features.   x59_feathalf.py <seed> <set...>"""
import sys, warnings, numpy as np, levels_v1 as L, panel
from collections import Counter
warnings.filterwarnings('ignore'); seed = int(sys.argv[1]); C = Counter()
J = lambda a, b: len(a & b) / max(len(a | b), 1)
for n in sys.argv[2:]:
    X, y = panel.load(n, seed)[:2]; T = [set(np.flatnonzero(y == g).tolist()) for g in np.unique(y)]
    full = [set(g['items']) for g in L.find_levels(X, seed=seed)['groups']]
    p = np.random.default_rng(seed).permutation(X.shape[1]); halves = [p[: len(p) // 2], p[len(p) // 2:]]
    found = [[set(g['items']) for g in L.find_levels(X[:, h], seed=seed)['groups']] for h in halves]
    for G in full:
        inside = [t for t in T if len(G & t) >= .8 * len(t)]; U = set().union(*inside) if inside else set()
        real = any(J(G, t) >= .8 for t in T) or (bool(inside) and J(G, U) >= .8 and len(U) < .9 * len(y))
        surv = sum(any(J(G, H) >= .8 for H in F) for F in found)
        C[('real' if real else 'false', f'survives in {surv} of 2 halves')] += 1
for k in sorted(C): print(k, C[k])
