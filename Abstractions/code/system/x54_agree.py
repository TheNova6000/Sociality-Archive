"""X53: is a group found under BOTH scales (sd and nn, Jaccard >= .8) more often real? Real panel (union_score-style real)
and made-up controls.   x53_bothscales.py real <set...> | ctl <seed>"""
import sys, warnings, numpy as np, levels_v1 as L, panel
from collections import Counter
warnings.filterwarnings('ignore'); import os, json; OTHER = json.loads(os.environ.get('OTHER', '{"scale": "nn"}'))
J = lambda a, b: len(a & b) / max(len(a | b), 1)
def is_real(G, T, N):
    if any(J(G, t) >= .8 for t in T): return True
    inside = [t for t in T if len(G & t) >= .8 * len(t)]; U = set().union(*inside) if inside else set()
    return bool(inside) and J(G, U) >= .8 and len(U) < .9 * N
C = Counter()
def tally(X, T, seed, need=.8):
    A = [set(g['items']) for g in L.find_levels(X, seed=seed)['groups']]; B = [set(g['items']) for g in L.find_levels(X, seed=seed, **OTHER)['groups']]
    for scale, own, other in (('sd', A, B), ('nn', B, A)):
        for G in own: C[(scale, 'real' if is_real(G, T, len(X)) else 'false', 'both' if any(J(G, H) >= .8 for H in other) else 'one')] += 1
if sys.argv[1] == 'real':
    for n in sys.argv[2:]:
        SD = int(os.environ.get('SEED', 8101)); X, y = panel.load(n, SD)[:2]; tally(X, [set(np.flatnonzero(y == g).tolist()) for g in np.unique(y)], SD)
else:
    sys.path.insert(1, '../a09'); import validate_v1 as V, data
    seed = int(sys.argv[2])
    for r in range(3):
        for d in (2, 10):
            rng = np.random.default_rng([seed, r, d]); X, T = V.two(rng, d, 5.); tally(X, T, seed + r)
            tally(rng.normal(size=(240, d)), [], seed + r)
            for kind in ('ring', 'curve', 'flat'): tally(data.empty(np.random.default_rng([seed, r, d, 7]), kind, 240, d), [], seed + r)
for k in sorted(C): print(k, C[k])
