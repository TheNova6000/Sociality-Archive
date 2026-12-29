"""Round 2 of the judge's answers and measures. Plan: experiment log, number 14; card C27 section 5.   Self-check: answers2.py
New against answers.py: single link as answers (trees of k-means pieces taken out after EX13); how many kinds of method gave the very same answer; the silhouette on path distance."""
import numpy as np
from scipy.cluster.hierarchy import cut_tree, linkage
from scipy.spatial.distance import squareform
import answers as Q
from answers import scaled
NEW = ['path', 'rank path', 'same', 'best path', 'is single']; COLUMNS = Q.COLUMNS + NEW
TWINS = {}                                                            # names of the equal answers dropped in the last call of propose, by the name kept

def pathdist(E, s):
    """Largest jump on the way between the points s through the tree E. In the order in which Prim's method adds points, it is the largest edge added after the first of the two, up to the second."""
    o = np.r_[int(E[0, 0]), E[:, 1].astype(int)]; w = np.r_[0., E[:, 2]]; at = np.empty(len(o), int); at[o] = np.arange(len(o)); q = np.argsort(at[s]); p = at[s][q]; m = len(s)
    step = np.array([w[p[i] + 1:p[i + 1] + 1].max() for i in range(m - 1)]); T = np.zeros((m, m))
    for i in range(m - 1): T[i, i + 1:] = np.maximum.accumulate(step[i:])
    T += T.T; R = np.empty_like(T); R[np.ix_(q, q)] = T; return R

def silhouette(D, y):
    c = np.bincount(y); k = len(c)
    if (c > 0).sum() < 2: return 0.
    i = np.arange(len(y)); H = np.zeros((len(y), k)); H[i, y] = 1; O = D @ H; own = O[i, y] / np.maximum(c[y] - 1, 1); O = O / np.maximum(c, 1); O[:, c == 0] = np.inf; O[i, y] = np.inf; o = O.min(1)
    return float(np.where(c[y] > 1, (o - own) / np.maximum(np.maximum(o, own), 1e-12), 0).mean())

def propose(X, seed=0):
    P, D, E, dn, jn = Q.propose(X, seed, raw=True); n = len(X); ks = Q.grid(n); C = cut_tree(linkage(X, 'single'), ks); P.update({f'single {k}': C[:, i] for i, k in enumerate(ks)})
    seen, out = {}, {}; TWINS.clear()
    for a, p in P.items():
        p = Q.tidy(p); f = p[np.sort(np.unique(p, return_index=True)[1])]; h = np.argsort(f)[p].tobytes()
        if h in seen: TWINS[seen[h]].append(a)
        else: seen[h] = a; out[a] = p; TWINS[a] = [a]
    return out, D, E, dn, jn

def measure(X, P, D, E, dn, jn, seed=0):
    names, F = Q.measure(X, P, D, E, dn, jn, seed); n = len(X); s = np.sort(np.random.default_rng(seed).choice(n, min(n, 900), replace=False)); T = pathdist(E, s)
    v = np.array([silhouette(T, P[p][s]) for p in names]); real = np.array([P[p].max() > 0 for p in names]); b = v[real] if real.any() else v; fam = [p.split()[0] for p in names]
    new = np.c_[v, [(b < q).mean() for q in v], [len({t.split()[0] for t in TWINS[p]}) for p in names], np.full(len(v), b.max()), np.array([[g == 'single'] for g in fam], float)]
    return names, np.hstack([F, new]).astype(np.float32)

if __name__ == '__main__':
    import time, trypath, worlds as W; from sklearn.metrics import silhouette_score
    r = np.random.default_rng(0); X = scaled(r.normal(size=(300, 3))); D = Q.dist(X); E = Q.U.tree(D); D = D.astype(float); np.fill_diagonal(D, 0); s = np.sort(r.choice(300, 120, replace=False)); A = trypath.pathdist(D)[np.ix_(s, s)]; B1 = pathdist(E, s)
    assert np.abs(A - B1).max() < 1e-6, np.abs(A - B1).max(); y = r.integers(0, 4, 300); assert abs(silhouette(D, y) - silhouette_score(D, y, metric='precomputed')) < 1e-9
    for f, i in (('rings', 0), ('gauss', 1), ('highdim', 0)):
        X, y = W.make(f, np.random.default_rng([7777, i, W.FAMILIES.index(f)])); X = scaled(X); t = time.time(); P, *R = propose(X); t1 = time.time(); N, F = measure(X, P, *R); t2 = time.time(); O = Q.propose(X)[0]
        assert F.shape == (len(P), len(COLUMNS)) and np.isfinite(F).all() and set(O) <= set(P) and sum(map(len, TWINS.values())) >= len(P); print(f, len(X), 'answers', len(P), 'before', len(O), f'| propose {t1 - t:.1f} s, measure {t2 - t1:.1f} s | most kinds with one answer', int(F[:, COLUMNS.index('same')].max()))
    print('answers2: all checks pass')
