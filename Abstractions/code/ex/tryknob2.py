"""Development look (made-up, seed 8699 only): overlaps along the strongest tree of pieces. Inside a group or across?   tryknob2.py"""
import warnings, numpy as np; from sklearn.cluster import KMeans; from scipy.sparse.csgraph import minimum_spanning_tree; import knob as B, worlds as W
warnings.filterwarnings('ignore'); IN, OUT = {}, {}; one = []
for f in W.FAMILIES:
    for i in range(24):
        X, y = W.make(f, np.random.default_rng([8699, i, W.FAMILIES.index(f)])); Z = B.prepared(X); n = len(Z)
        for K in (15, 40):
            if n < 10 * K: continue
            m = KMeans(K, n_init=3, random_state=0).fit(Z); z, C = m.labels_, m.cluster_centers_; D = np.sqrt(((Z[:, None] - C) ** 2).sum(2)); H = B.smooth(D[np.arange(n), z]); O = B.overlap(D, z, [[j] for j in range(K)], H)
            top = np.array([np.bincount(y[z == j]).argmax() for j in range(K)]); T = minimum_spanning_tree(2.5 - O).tocoo(); T = [(a, b, O[a, b]) for a, b in zip(T.row, T.col) if top[a] and top[b]]
            for a, b, o in T: (IN if top[a] == top[b] else OUT).setdefault((f, K), []).append(o)
q = lambda v: ' '.join('%.3f' % x for x in np.quantile(v, (.05, .25, .5, .75, .95)))
for f in W.FAMILIES:
    for K in (15, 40):
        a, b = IN.get((f, K), []), OUT.get((f, K), [])
        if a and b: a, b = np.array(a), np.array(b); print(f'{f:8s} K {K} inside {len(a):4d}: {q(a)} | across {len(b):4d}: {q(b)} | chance inside > across {np.mean(a[:, None] > b):.2f}')
