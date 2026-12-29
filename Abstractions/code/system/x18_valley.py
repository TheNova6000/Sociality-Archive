"""Loop 5 X18: density valley between the two halves. r_i = distance to the 10th neighbour (small = dense). Over a 10-NN graph
on the parent's items (all standardised features), find the path between the densest item of each half whose worst
(largest) r is smallest: the bottleneck. depth = bottleneck r / the larger of the two peaks' r. Two groups: a valley
(depth well above 1). A ring or one blob: a path through dense items exists (depth near 1).   x18_valley.py <part> <seed>"""
import sys, numpy as np, warnings
from sklearn.neighbors import NearestNeighbors
from sklearn.metrics import roc_auc_score
import levels_v1 as L, x9_stability as S
warnings.filterwarnings('ignore')

def depth_of(P, inside, k=10):
    kk = min(k, len(P) - 1); D, nb = NearestNeighbors(n_neighbors=kk + 1).fit(P).kneighbors(P); r = D[:, -1]
    a = np.flatnonzero(inside)[np.argmin(r[inside])]; b = np.flatnonzero(~inside)[np.argmin(r[~inside])]
    E = sorted((max(r[i], r[j]), i, j) for i in range(len(P)) for j in nb[i, 1:]); par = list(range(len(P)))
    def f(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for w, i, j in E:                                   # Kruskal on increasing cost until the two peaks connect: minimax path
        par[f(i)] = f(j)
        if f(a) == f(b): return w / max(np.quantile(r[inside], .25), np.quantile(r[~inside], .25))   # X18b: robust peak
    return 99.

def depths(Xs, R):
    G = R['groups']; out = []
    for g in G:
        par = np.arange(len(Xs)) if g['parent'] is None else np.array(G[g['parent']]['items'])
        out.append(depth_of(Xs[par], np.isin(par, g['items'])))
    return out

if __name__ == '__main__':
    part, seed = sys.argv[1], int(sys.argv[2]); real, false = [], []
    for X, T in S.cases(part, seed):
        R = L.find_levels(X, seed=seed, **S.CFG); c = depths(L.standardise(X), R)
        if isinstance(T, tuple):
            T = T[1]
            for g, v in zip(R['groups'], c):
                B = set(g['items']); U = set().union(*[t for t in T if len(B & t) >= .5 * len(t)] or [set()])
                (real if U and len(U) < .9 * len(X) and len(B & U) >= .8 * len(B | U) else false).append(v)
        else:
            for g, v in zip(R['groups'], c): (real if any(len(set(g['items']) & t) >= .9 * len(set(g['items']) | t) for t in T) else false).append(v)
    q = lambda v: f'n={len(v):3d} median {np.median(v):.2f} [q10 {np.quantile(v, .1):.2f}]' if v else 'n=0'
    fr = lambda v, t: f'{sum(x >= t for x in v)}/{len(v)}'
    auc = roc_auc_score([1] * len(real) + [0] * len(false), real + false) if real and false else float('nan')
    print(f'{part:8s} valley depth REAL {q(real)} | FALSE {q(false)} | AUC {auc:.2f} | kept at >= 1.2/1.5/2: REAL {fr(real,1.2)} {fr(real,1.5)} {fr(real,2)} FALSE {fr(false,1.2)} {fr(false,1.5)} {fr(false,2)}', flush=True)
