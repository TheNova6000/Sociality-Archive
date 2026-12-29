"""Loop 5 X9: does subsample stability separate real from false kept groups? For each kept group: 20 subsamples of 80% of its
parent's items, Ward top split (same view as the system: both-views variant uses the view that won, here approximated by
all features), stability = mean best Jaccard of the group (restricted to the subsample) with either child.
   x9_stability.py <part: shapes | gauss | planted | real> <seed>"""
import os, sys, warnings
here = os.path.dirname(os.path.abspath(__file__))
for f in ('a09', 'a10', 'a13', 'a14'): sys.path.insert(1, os.path.join(here, '..', f))
import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from sklearn.metrics import roc_auc_score
import levels_v1 as L
warnings.filterwarnings('ignore'); CFG = {'dirs': 'both'}

def stability(X, R, rng, B=20):
    Xs = L.standardise(X); G = R['groups']; out = []
    for g in G:
        par = np.arange(len(Xs)) if g['parent'] is None else np.array(G[g['parent']]['items']); mine = set(g['items']); js = []
        for _ in range(B):
            sub = rng.choice(par, int(.8 * len(par)), replace=False); lab = fcluster(linkage(Xs[sub], 'ward'), 2, 'maxclust')
            m = mine & set(sub.tolist())
            js.append(max(len(m & set(sub[lab == c].tolist())) / max(len(m | set(sub[lab == c].tolist())), 1) for c in (1, 2)))
        out.append(float(np.mean(js)))
    return out

def cases(part, seed):
    import data, splits, validate_v1 as V
    if part == 'shapes':
        for kind in ('ring', 'flat', 'flatlong', 'curve', 'spiral', 'cross'):
            for d in (2, 10):
                for r in range(4):
                    rng = np.random.default_rng([seed, r, d, sum(map(ord, kind))])
                    yield (data.empty(rng, kind, 240, d) if kind in splits.EMPTY else splits.new_shape(rng, kind, 240, d)), []
    if part == 'gauss':
        for d in (2, 10):
            for dist in (4., 5., 6.):
                for r in range(4): yield V.two(np.random.default_rng([seed, r, d, int(dist)]), d, dist)
    if part == 'planted':
        for d in (2, 10):
            for lv in (2, 3):
                for r in range(3):
                    X, labs = data.planted(np.random.default_rng([seed, r, d, lv]), 240, d, lv, ratio=2.)
                    yield X, [set(np.flatnonzero(l == g).tolist()) for l in labs for g in np.unique(l)]
    if part == 'real':
        import panel
        for n in ('iris', 'wine', 'cancer', 'digits', 'seeds', 'ecoli', 'yeast', 'penguins'):
            X, y = panel.load(n, 8100); T = [set(np.flatnonzero(y == g).tolist()) for g in np.unique(y)]
            U = []                                              # unions of classes also count as real (coarser levels)
            yield X, ('real', T)

if __name__ == '__main__':
    part, seed = sys.argv[1], int(sys.argv[2]); rng = np.random.default_rng(seed); real, false = [], []
    for X, T in cases(part, seed):
        R = L.find_levels(X, seed=seed, **CFG); st = stability(X, R, rng)
        if isinstance(T, tuple):
            T = T[1]; y = np.full(len(X), -1)
            for i, t in enumerate(T): y[list(t)] = i
            for g, s in zip(R['groups'], st):
                B = set(g['items']); U = set().union(*[t for t in T if len(B & t) >= .5 * len(t)] or [set()])
                (real if U and len(U) < .9 * len(X) and len(B & U) >= .8 * len(B | U) else false).append(s)
        else:
            for g, s in zip(R['groups'], st): (real if any(len(set(g['items']) & t) >= .9 * len(set(g['items']) | t) for t in T) else false).append(s)
    q = lambda v: f'n={len(v):3d} median {np.median(v):.2f} [q10 {np.quantile(v, .1):.2f}]' if v else 'n=0'
    auc = roc_auc_score([1] * len(real) + [0] * len(false), real + false) if real and false else float('nan')
    fr = lambda v, t: f'{sum(x >= t for x in v)}/{len(v)}'
    print(f'{part:8s} kept at >= 0.85 / 0.90 / 0.95: REAL {fr(real,.85)} {fr(real,.9)} {fr(real,.95)} | FALSE {fr(false,.85)} {fr(false,.9)} {fr(false,.95)}')
    print(f'{part:8s} stability REAL {q(real)} | FALSE {q(false)} | AUC {auc:.2f}', flush=True)
