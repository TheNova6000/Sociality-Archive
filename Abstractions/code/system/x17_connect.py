"""Loop 5 X17: does graph connectivity across the cut separate real from false kept groups? For each kept group: mutual
10-nearest-neighbour graph on its parent's items (all standardised features); conductance = edges crossing the cut /
edges touching the smaller side. A clean gap gives 0, two groups touching a little give a small value, a cut through one
blob gives a large value. Same cases and scoring as x9_stability.py.   x17_connect.py <part> <seed>"""
import sys, numpy as np, warnings
from sklearn.neighbors import NearestNeighbors
from sklearn.metrics import roc_auc_score
import levels_v1 as L, x9_stability as S
warnings.filterwarnings('ignore')

def conductance(Xs, R, k=10):
    G = R['groups']; out = []
    for g in G:
        par = np.arange(len(Xs)) if g['parent'] is None else np.array(G[g['parent']]['items']); P = Xs[par]
        kk = min(k, len(P) - 1); nb = NearestNeighbors(n_neighbors=kk + 1).fit(P).kneighbors(P, return_distance=False)[:, 1:]
        A = np.zeros((len(P), len(P)), bool); A[np.repeat(np.arange(len(P)), kk), nb.ravel()] = True; A = A & A.T   # mutual kNN
        inside = np.isin(par, g['items']); cut = A[np.ix_(inside, ~inside)].sum(); vol = min(A[inside].sum(), A[~inside].sum())
        out.append(cut / max(vol, 1))
    return out

if __name__ == '__main__':
    part, seed = sys.argv[1], int(sys.argv[2]); real, false = [], []
    for X, T in S.cases(part, seed):
        R = L.find_levels(X, seed=seed, **S.CFG); c = conductance(L.standardise(X), R)
        if isinstance(T, tuple):
            T = T[1]
            for g, v in zip(R['groups'], c):
                B = set(g['items']); U = set().union(*[t for t in T if len(B & t) >= .5 * len(t)] or [set()])
                (real if U and len(U) < .9 * len(X) and len(B & U) >= .8 * len(B | U) else false).append(v)
        else:
            for g, v in zip(R['groups'], c): (real if any(len(set(g['items']) & t) >= .9 * len(set(g['items']) | t) for t in T) else false).append(v)
    q = lambda v: f'n={len(v):3d} median {np.median(v):.3f} [q90 {np.quantile(v, .9):.3f}]' if v else 'n=0'
    fr = lambda v, t: f'{sum(x <= t for x in v)}/{len(v)}'
    auc = roc_auc_score([1] * len(real) + [0] * len(false), [-x for x in real + false]) if real and false else float('nan')
    print(f'{part:8s} conductance REAL {q(real)} | FALSE {q(false)} | AUC {auc:.2f} | kept at <= 0.02/0.05/0.1: REAL {fr(real,.02)} {fr(real,.05)} {fr(real,.1)} FALSE {fr(false,.02)} {fr(false,.05)} {fr(false,.1)}', flush=True)
