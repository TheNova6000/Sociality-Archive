"""HDBSCAN 1% on its own for every set of EX11: in ex11.py it was lost whenever another method gave the same answer first.   plain.py <seed> <sets per family> <processors> <out.json>"""
import json, sys, numpy as np
from multiprocessing import Pool
from sklearn.cluster import HDBSCAN
import answers as Q, panel, worlds as W
from ex1 import EMPTY, empty
from ex11 import REAL, ar
def one(j):
    p, f, i, seed = j
    if p == 'T': X, y = W.make(f, np.random.default_rng([seed, i, W.FAMILIES.index(f)]))
    elif p == 'E': X = empty(f, np.random.default_rng([8101 + i, sum(map(ord, 'empty:' + f))])); y = np.ones(len(X), int)
    else: X, y = panel.load(f, 8101); y = np.unique(y, return_inverse=True)[1] + 1
    X = Q.scaled(X); l = Q.fill(X, HDBSCAN(min_cluster_size=max(5, int(len(X) * .01)), copy=True).fit_predict(X)); return f'{p}|{f}|{i}', ar(y[y > 0], l[y > 0])
if __name__ == '__main__':
    s, m = int(sys.argv[1]), int(sys.argv[2])
    with Pool(int(sys.argv[3])) as pool: o = dict(pool.imap_unordered(one, [('T', f, i, s) for f in W.FAMILIES for i in range(m)] + [('E', f, i, s) for f in EMPTY for i in range(5)] + [('R', f, 0, s) for f in REAL], chunksize=4))
    json.dump(o, open(sys.argv[4], 'w')); print({f: round(float(np.mean([v for k, v in o.items() if k.split('|')[1] == f and k[0] == 'T'])), 3) for f in W.FAMILIES}, '| real', {k[2:-2]: round(v, 2) for k, v in o.items() if k[0] == 'R'}, '| empty right', sum(v == 1 for k, v in o.items() if k[0] == 'E'), 'of 35')
