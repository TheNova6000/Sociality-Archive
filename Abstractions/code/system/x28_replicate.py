"""Loop 5 X28: split-half replication (the cross-validation in the core question). Split items in two random halves A and B,
run the system on each, carry every A group to B by nearest neighbour (each B item takes the group of its nearest A item),
and call the A group replicated if some B group matches it at Jaccard >= 0.7. Compare real (class or union) vs false groups.
   x28_replicate.py <seed> <repeats> <dataset...>"""
import sys, numpy as np, warnings
from sklearn.neighbors import NearestNeighbors
import levels_v1 as L, panel
warnings.filterwarnings('ignore'); seed, reps = int(sys.argv[1]), int(sys.argv[2])
for n in sys.argv[3:]:
    X, y = panel.load(n, seed); Xs = L.standardise(X); out = {'real': [0, 0], 'false': [0, 0]}
    for r in range(reps):
        rng = np.random.default_rng([seed, r]); perm = rng.permutation(len(X)); A, B = perm[: len(X) // 2], perm[len(X) // 2:]
        RA, RB = L.find_levels(X[A], seed=seed + r), L.find_levels(X[B], seed=seed + r)
        nn = NearestNeighbors(n_neighbors=1).fit(Xs[A]).kneighbors(Xs[B], return_distance=False)[:, 0]   # B item -> nearest A item
        GB = [set(g['items']) for g in RB['groups']]; yA = y[A]; T = [set(np.flatnonzero(yA == c).tolist()) for c in np.unique(yA)]
        for g in RA['groups']:
            S = set(np.flatnonzero(np.isin(nn, g['items'])).tolist()); rep = any(len(S & h) >= .7 * len(S | h) for h in GB)
            Bset = set(g['items']); U = set().union(*[t for t in T if len(Bset & t) >= .5 * len(t)] or [set()])
            k = 'real' if U and len(U) < .9 * len(A) and len(Bset & U) >= .8 * len(Bset | U) else 'false'; out[k][0] += rep; out[k][1] += 1
    print(f'{n:8s} replicated: REAL groups {out["real"][0]}/{out["real"][1]} | FALSE groups {out["false"][0]}/{out["false"][1]}', flush=True)
