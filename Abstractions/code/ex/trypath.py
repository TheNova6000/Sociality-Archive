"""Practice look (seed 8699, made-up data, sets with 2 or more true groups): which score finds the right cut of ONE tree (Lumbermark, f .25)? Card C27 section 5.   trypath.py [sets per family]
path = silhouette with DISCO's distance (Beer et al. 2025: largest jump on the way through the tree of mutual reachability, core distance to the 5th neighbour), own code from the formula; straight = the usual silhouette."""
import json, sys, time, warnings, numpy as np
from multiprocessing import Pool
from scipy.cluster.hierarchy import cophenet, linkage
from scipy.spatial.distance import squareform
from sklearn.metrics import adjusted_rand_score, silhouette_score
import answers as Q, lumber as U, worlds as W
warnings.filterwarnings('ignore')
def pathdist(D, m=5):
    c = np.partition(D, m, 1)[:, m]; M = np.maximum(D, np.maximum(c[:, None], c[None])); np.fill_diagonal(M, 0); return squareform(cophenet(linkage(squareform(M, checks=False), 'single')))
def sil(D, y):
    """Mean silhouette from a distance matrix; a point alone counts 0."""
    k = y.max() + 1; c = np.bincount(y, minlength=k); O = np.stack([D[:, y == g].sum(1) for g in range(k)], 1); i = np.arange(len(y)); own = O[i, y] / np.maximum(c[y] - 1, 1); O = O / c; O[i, y] = np.inf; o = O.min(1); return float(np.where(c[y] > 1, (o - own) / np.maximum(np.maximum(o, own), 1e-12), 0).mean())
def one(j):
    f, i = j; X, y = W.make(f, np.random.default_rng([8699, i, W.FAMILIES.index(f)])); true = len(set(y[y > 0]))
    if true < 2 or len(X) > 2000: return None
    X = Q.scaled(X); D = Q.dist(X).astype(float); np.fill_diagonal(D, 0); E = U.tree(D); ks = [k for k in Q.grid(len(X)) if k > 1]; cut, par, o = U.cuts(E, kmax=ks[-1] + 1, f=.25); P = [np.unique(U.groups(cut, par, o, k), return_inverse=True)[1] for k in ks if k <= len(cut) + 1]
    a = np.array([adjusted_rand_score(y[y > 0], p[y > 0]) for p in P]); T = pathdist(D); s1 = np.array([sil(T, p) for p in P]); s2 = np.array([sil(D, p) for p in P]); q, r = int(s1.argmax()), int(s2.argmax()); g = int(a.argmax()); n = [p.max() + 1 for p in P]
    return f, float(a[g]), float(a[q]), float(a[r]), int(n[g]), int(n[q]), int(n[r])
if __name__ == '__main__':
    r = np.random.default_rng(0); D = Q.dist(r.normal(size=(200, 2))).astype(float); np.fill_diagonal(D, 0); y = r.integers(0, 3, 200); assert abs(sil(D, y) - silhouette_score(D, y, metric='precomputed')) < 1e-9
    t = np.linspace(0, 6.28, 150, endpoint=False); R = np.r_[np.c_[np.cos(t), np.sin(t)], 3 * np.c_[np.cos(t), np.sin(t)]]; y = np.repeat([0, 1], 150); D = Q.dist(R).astype(float); np.fill_diagonal(D, 0); T = pathdist(D); assert sil(T, y) > .5 > sil(D, y) and sil(T, y) > sil(T, y * 2 + (np.arange(300) % 150 > 75)); print('self-check passes')
    m = int(sys.argv[1]) if len(sys.argv) > 1 else 16; t0 = time.time()
    with Pool(2) as p: R = [v for v in p.imap_unordered(one, [(f, i) for i in range(m) for f in W.FAMILIES], chunksize=2) if v]
    print(f'{len(R)} sets, {time.time() - t0:.0f} s\nfamily   sets  best cut  path  straight | too fine: path, straight | too coarse: path, straight')
    for f in (*W.FAMILIES, 'all'):
        V = np.array([v[1:] for v in R if f in (v[0], 'all')])
        if len(V): bad = lambda c, k, s: int(((V[:, 0] - V[:, c] > .1) & (s * (V[:, k] - V[:, 3]) > 0)).sum()); print(f'{f:8s} {len(V):4d}  {V[:, 0].mean():.3f}    {V[:, 1].mean():.3f}  {V[:, 2].mean():.3f}   | {bad(1, 4, 1):3d} {bad(2, 5, 1):3d}  | {bad(1, 4, -1):3d} {bad(2, 5, -1):3d}')
    json.dump(R, open('results/ex/trypath.json', 'w'))
