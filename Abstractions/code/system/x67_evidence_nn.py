"""Loop 5 X41: combine the evidence labels. For each kept group on the real panel: island (one-hump), island (dip),
replicated. Print real/false counts for each label and for combinations.   x41_combo.py <seed> <set...>"""
import sys, numpy as np, warnings, levels_v1 as L, panel, x39_dip
from collections import Counter
warnings.filterwarnings('ignore'); seed = int(sys.argv[1]); C = Counter()
for n in sys.argv[2:]:
    X, y = panel.load(n, seed); T = [set(np.flatnonzero(y == g).tolist()) for g in np.unique(y)]
    R = L.find_levels(X, seed=seed, replicate=True, agree=True, scale='nn'); Z = L.standardise(X); rng = np.random.default_rng(seed)
    for g in R['groups']:
        G = set(g['items']); real = any(len(G & t) >= .8 * len(G | t) for t in T)
        # union of classes also counts as real (as union_score): covered classes mostly inside G
        inside = [t for t in T if len(G & t) >= .8 * len(t)]; U = set().union(*inside) if inside else set()
        real = real or (inside and len(G & U) >= .8 * len(G | U) and len(U) < .9 * len(y))
        kids = [c for c in R['groups'] if c['parent'] == R['groups'].index(g)]
        C[('real' if real else 'false', int(g['agrees']) + int(bool(g['island'])) + int(bool(g['replicated'])), 'agrees' if g['agrees'] else '-')] += 1
for k in sorted(C): print(k, C[k])
