"""X97: evidence labels on the extra groups found by gmm + unicopula but not by v1.3.   x97_extra_evidence.py <set> <seed>"""
import sys, warnings, numpy as np, levels_v1 as L, panel
from collections import Counter
warnings.filterwarnings('ignore'); name, seed = sys.argv[1], int(sys.argv[2]); X, y = panel.load(name, seed); y = np.asarray(y)
T = [set(np.flatnonzero(y == g).tolist()) for g in np.unique(y)]
def real(G):
    if any(len(G & t) >= .8 * len(G | t) for t in T): return True
    inside = [t for t in T if len(G & t) >= .8 * len(t)]; U = set().union(*inside) if inside else set()
    return bool(inside) and len(G & U) >= .8 * len(G | U) and len(U) < .9 * len(y)
base = [set(g['items']) for g in L.find_levels(X, seed=seed, replicate=True, agree=True)['groups']]
C = Counter()
for g in L.find_levels(X, seed=seed, replicate=True, agree=True, stat='gmm', null='unicopula')['groups']:
    G = set(g['items']); extra = not any(len(G & b) >= .9 * len(G | b) for b in base)
    C[('extra' if extra else 'shared', 'real' if real(G) else 'false', g['evidence'])] += 1
print(name, dict(sorted(C.items())), flush=True)
