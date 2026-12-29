"""Loop 5 X31: do the levels of one branch hold in another (the core question)? Run the system inside each branch; carry each
branch's groups to every other branch by nearest neighbour; a group 'transfers' if some group of the other branch matches it
(Jaccard >= 0.7). Scaling: pooled (branch differences kept) or per branch (each branch standardised on its own).
   x31_branches.py <data prefix> <truth column> <branch column> <seed>"""
import os, sys, numpy as np, warnings
from sklearn.neighbors import NearestNeighbors
import levels_v1 as L
warnings.filterwarnings('ignore')
here = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(here, '..', '..', 'results', 'loop5', 'panel-data')
pre, tcol, bcol, seed = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
ld = lambda c: np.load(os.path.join(D, f'kaggle-{pre}_{c}.npy'), allow_pickle=False)
X, y, b = ld('X'), ld(tcol), ld(bcol); B = np.unique(b)
for mode in ('pooled', 'per-branch'):
    Z = L.standardise(X) if mode == 'pooled' else np.vstack([L.standardise(X)] * 1)
    if mode == 'per-branch':
        Z = np.zeros_like(X, dtype=float)
        for v in B: Z[b == v] = L.standardise(X[b == v])
    res = {v: L.find_levels(X[b == v], seed=seed)['groups'] for v in B}; idx = {v: np.flatnonzero(b == v) for v in B}
    print(f'--- {mode} scaling', flush=True)
    for v in B:
        desc = [f'{g["size"]}:{"/".join(f"{k}{c}" for k, c in zip(*np.unique(y[idx[v]][g["items"]], return_counts=True)))}' for g in res[v]]
        print(f'  branch {v}: {len(res[v])} groups  ' + '  '.join(desc), flush=True)
    for a in B:
        for w in B:
            if a == w: continue
            nn = NearestNeighbors(n_neighbors=1).fit(Z[idx[a]]).kneighbors(Z[idx[w]], return_distance=False)[:, 0]
            mm = NearestNeighbors(n_neighbors=1).fit(Z[idx[w]]).kneighbors(Z[idx[a]], return_distance=False)[:, 0]
            GW = [set(g['items']) for g in res[w]]; ok = mu = 0
            for g in res[a]:
                S = set(np.flatnonzero(np.isin(nn, g['items'])).tolist()); j = [len(S & h) / max(len(S | h), 1) for h in GW]
                if j and max(j) >= .7:
                    ok += 1; h = res[w][int(np.argmax(j))]; Sb = set(np.flatnonzero(np.isin(mm, h['items'])).tolist()); A_ = set(g['items'])
                    mu += len(Sb & A_) >= .7 * len(Sb | A_)                 # X33: mutual match
            print(f'  {a} -> {w}: {ok}/{len(res[a])} groups transfer, {mu}/{len(res[a])} mutually', flush=True)
