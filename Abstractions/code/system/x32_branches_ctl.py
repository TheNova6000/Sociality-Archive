"""Loop 5 X32: the cross-branch tool on made-up data. Branch A: planted levels (ratio 2). Branch B 'shared': the same group
centres plus a nuisance shift of size S along a random direction applied to the WHOLE branch, with half the items in A and
half in B... (each branch 240 items). Branch B 'different': new centres. Report: true groups found pooled vs within branch,
and transfer A -> B (per-branch scaling).   x32_branches_ctl.py <seed> <repeats>"""
import os, sys, numpy as np, warnings
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(1, os.path.join(here, '..', 'a09'))
from sklearn.neighbors import NearestNeighbors
import data, levels_v1 as L
warnings.filterwarnings('ignore')
seed, reps = int(sys.argv[1]), int(sys.argv[2])
def found(R, labs, items):
    T = [set(np.flatnonzero(l[items] == g).tolist()) for l in labs for g in np.unique(l[items])]; G = [set(g['items']) for g in R['groups']]
    return sum(any(len(g & t) >= .9 * len(g | t) for g in G) for t in T), len(T)
MODE = os.environ.get('TRANSFER', '0.7')
def transfer(XA, XB, RA, RB):
    """X33: TRANSFER=0.7 / 0.9 (Jaccard bar) or 'mutual' (A->B and B->A both match at 0.7) or 'tree' (0.7 and the parent transfers too)."""
    ZA, ZB = L.standardise(XA), L.standardise(XB)
    nn = NearestNeighbors(n_neighbors=1).fit(ZA).kneighbors(ZB, return_distance=False)[:, 0]
    mm = NearestNeighbors(n_neighbors=1).fit(ZB).kneighbors(ZA, return_distance=False)[:, 0]
    GB = [set(g['items']) for g in RB['groups']]; bar = .9 if MODE == '0.9' else .7; hit = []
    for g in RA['groups']:
        S = set(np.flatnonzero(np.isin(nn, g['items'])).tolist()); j = [len(S & h) / max(len(S | h), 1) for h in GB]
        ok = bool(j) and max(j) >= bar
        if ok and MODE == 'mutual':
            h = RB['groups'][int(np.argmax(j))]; Sb = set(np.flatnonzero(np.isin(mm, h['items'])).tolist()); A_ = set(g['items'])
            ok = len(Sb & A_) >= .7 * len(Sb | A_)
        hit.append(ok)
    if MODE == 'tree': hit = [h and (g['parent'] is None or hit[g['parent']]) for h, g in zip(hit, RA['groups'])]
    return sum(hit), len(RA['groups'])
tot = {k: [0, 0] for k in ('pooled found', 'within found', 'transfer shared', 'transfer different')}
for d in (4, 10):
    for S in (3., 6.):
        for r in range(reps):
            rng = np.random.default_rng([seed, r, d, int(S)]); X, labs = data.planted(rng, 480, d, 2, ratio=2.)
            br = rng.permutation(480) % 2 == 1; u = rng.normal(size=d); u /= np.linalg.norm(u)
            Xs = X.copy(); Xs[br] += S * np.sqrt(d) * u                      # nuisance: the whole branch moves (sd 1 per feature, so S*sqrt(d) noise units... see log)
            A, B = np.flatnonzero(~br), np.flatnonzero(br)
            Rp = L.find_levels(Xs, seed=seed + r); f = found(Rp, labs, np.arange(480)); tot['pooled found'][0] += f[0]; tot['pooled found'][1] += f[1]
            Xc = Xs.copy(); Xc[A] = L.standardise(Xs[A]); Xc[B] = L.standardise(Xs[B])          # X36: centre each branch, then pool
            Rc = L.find_levels(Xc, seed=seed + r); f = found(Rc, labs, np.arange(480)); tot.setdefault('centred pooled found', [0, 0]); tot['centred pooled found'][0] += f[0]; tot['centred pooled found'][1] += f[1]
            RA, RB = L.find_levels(Xs[A], seed=seed + r), L.find_levels(Xs[B], seed=seed + r)
            for R_, it in ((RA, A), (RB, B)): f = found(R_, labs, it); tot['within found'][0] += f[0]; tot['within found'][1] += f[1]
            t = transfer(Xs[A], Xs[B], RA, RB); tot['transfer shared'][0] += t[0]; tot['transfer shared'][1] += t[1]
            X2, _ = data.planted(np.random.default_rng([seed, r, d, int(S), 7]), 240, d, 2, ratio=2.)      # a branch with different levels
            R2 = L.find_levels(X2, seed=seed + r); t = transfer(Xs[A], X2, RA, R2); tot['transfer different'][0] += t[0]; tot['transfer different'][1] += t[1]
print('  '.join(f'{k}: {v[0]}/{v[1]}' for k, v in tot.items()), flush=True)
