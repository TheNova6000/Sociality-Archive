"""Practice data only (seed 8699, 24 per family): do finer pieces help thin shapes? Best cut with labels, at most 50 groups, for all.   tryknob5.py"""
import warnings, json, numpy as np; from multiprocessing import Pool; from scipy.cluster.hierarchy import linkage, fcluster; from sklearn.metrics import adjusted_rand_score; import knob as B, worlds as W
warnings.filterwarnings('ignore'); SIZE = ((15, 50), (15, 200), (8, 200), (5, 300))
def one(j):
    f, i = j; X, y = W.make(f, np.random.default_rng([8699, i, W.FAMILIES.index(f)])); a = lambda l: adjusted_rand_score(y[y > 0], l[y > 0]); Z = B.prepared(X); o = []
    for m, top in SIZE:
        z, E = B.tree(X, K=int(np.clip(len(X) // m, 2, top))); K = len(E) + 1; C = np.array([Z[z == q].mean(0) for q in range(K)]); L = linkage(C, 'single'); k = range(1, min(K, 50) + 1); o += [max(a(B.cut(z, E, K - q)) for q in k), max(a(fcluster(L, q, 'maxclust')[z]) for q in k)]
    L = linkage(Z, 'single'); return f, *o, max(a(fcluster(L, q, 'maxclust')) for q in range(1, 51))
if __name__ == '__main__':
    with Pool(2) as p: R = p.map(one, [(f, i) for f in W.FAMILIES for i in range(24)], chunksize=4)
    print('points per piece, most pieces: overlap tree / same pieces by distance;', SIZE, '; last: single link on all points')
    for f in (*W.FAMILIES, 'all'): v = np.array([r[1:] for r in R if f in (r[0], 'all')]).mean(0); print(f'{f:9s}', '  '.join(f'{v[c]:.3f}/{v[c + 1]:.3f}' for c in range(0, 8, 2)), ' %.3f' % v[8])
    json.dump(R, open('results/ex/tryknob5.json', 'w'))
