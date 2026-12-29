"""Development look (made-up, seed 8699, 24 per family): the second version alone, and the best cut of its tree with labels.   tryknob3.py"""
import warnings, numpy as np; from multiprocessing import Pool; from sklearn.cluster import HDBSCAN; from sklearn.metrics import adjusted_rand_score; import knob as B, worlds as W, answers as Q
warnings.filterwarnings('ignore'); BARS = (.03, .1, .2)
def one(j):
    f, i = j; X, y = W.make(f, np.random.default_rng([8699, i, W.FAMILIES.index(f)])); a = lambda l: adjusted_rand_score(y[y > 0], l[y > 0]); z, E = B.tree(X); o = np.array([e[0] for e in E]); R = [B.cut(z, E, int((o >= b * np.median(o)).sum())) for b in BARS]
    Z = Q.scaled(X); h = Q.fill(Z, HDBSCAN(min_cluster_size=max(5, int(len(X) * .01)), copy=True).fit_predict(Z)); return f, int(y.max()), a(h), *[a(l) for l in R], max(a(B.cut(z, E, k)) for k in range(len(E) + 1)), int(R[1].max()) + 1
if __name__ == '__main__':
    with Pool(2) as p: R = p.map(one, [(f, i) for f in W.FAMILIES for i in range(24)], chunksize=4)
    print('family      hdb1%  ' + ' '.join(f'bar{b:<4}' for b in BARS) + '  best cut | one group right (bar .1)')
    for f in (*W.FAMILIES, 'all'): v = [r for r in R if f in (r[0], 'all')]; u = [r for r in v if r[1] == 1]; print(f'{f:9s}', ' '.join('%6.3f' % np.mean([r[c] for r in v]) for c in range(2, 7)), '  |', sum(r[7] == 1 for r in u), 'of', len(u))
