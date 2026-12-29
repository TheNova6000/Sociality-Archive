"""Is the tree of overlaps better than plain trees when all get the same help (labels choose the cut, 1 to 50 groups)? Seed 8699, 24 per family.   tryknob4.py"""
import warnings, json, numpy as np; from multiprocessing import Pool; from scipy.cluster.hierarchy import linkage, fcluster; from sklearn.cluster import KMeans; from sklearn.metrics import adjusted_rand_score; import knob as B, worlds as W
warnings.filterwarnings('ignore'); M = ('overlap tree', 'ward', 'average', 'k-means', 'pieces, single link')
def one(j):
    f, i = j; X, y = W.make(f, np.random.default_rng([8699, i, W.FAMILIES.index(f)])); a = lambda l: adjusted_rand_score(y[y > 0], l[y > 0]); Z = B.prepared(X); z, E = B.tree(X); K = len(E) + 1; k = range(1, K + 1); C = np.array([Z[z == q].mean(0) for q in range(K)])
    cuts = lambda L, at=slice(None): max(a(fcluster(L, q, 'maxclust')[at]) for q in k)
    return f, max(a(B.cut(z, E, q)) for q in range(K)), cuts(linkage(Z, 'ward')), cuts(linkage(Z, 'average')), max(a(KMeans(q, n_init=3, random_state=0).fit_predict(Z)) for q in k), cuts(linkage(C, 'single'), z)
if __name__ == '__main__':
    with Pool(2) as p: R = p.map(one, [(f, i) for f in W.FAMILIES for i in range(24)], chunksize=4)
    print('best cut with labels:', M)
    for f in (*W.FAMILIES, 'all'): print(f'{f:9s}', ' '.join('%6.3f' % np.mean([r[c] for r in R if f in (r[0], 'all')]) for c in range(1, 6)))
    d = np.array([r[1] - max(r[2:5]) for r in R]); print('overlap tree above the best of ward, average, k-means by .02 or more on', int((d > .02).sum()), 'sets, below on', int((d < -.02).sum()), 'of', len(d))
    json.dump(R, open('results/ex/tryknob4.json', 'w'))
