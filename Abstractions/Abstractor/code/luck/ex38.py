"""EX38: the less strict luck test on fresh data, old and new on the same sets. Card C81.   ex38.py <seed> <scale> <processors>   (Kaggle, internet; scale below 1: made-up data, few sets)"""
import json, multiprocessing as mp, sys, time
import numpy as np
import abstractor as A, abstractor_new as N, ex37 as H, ladder as L, practice as Q
t0 = time.time(); TABLES = ('iris', 'wine', 'breast cancer')
def both(V, luck, y, seed, more=()):
    r = {}
    for n, m in (('old', A), ('new', N)): R = m.find_levels(V, luck, seed); q = [a for a, _ in R.nodes]; r[n] = dict(groups=len(q), finest=int(R.finest.max()) + 1, fit=[L.fit(q, a) for a in y], pieces=L.pieces(q, y[-1]) if y else 0, rand=H.adjusted_rand_score(y[-1], R.finest) if y else 0)
    return r
def one(job):
    what, name, k, seed, real = job
    if what == 'shape': V, luck, y = Q.data(('empty', name, k, seed))
    elif what in ('numbers', 'words'): V, luck, y = Q.data((what, name, k, seed))
    elif what == 'nothing': V, luck = H.new(name, H.nothing(name, H.raw(name, real, 35)[0], np.random.default_rng([seed, k, len(name)]))); y = []
    elif what == 'kind': a, y = H.raw(name, real, 35); V, luck = H.new(name, a); y = list(y.values())
    else: from sklearn import datasets as d; b = [d.load_iris, d.load_wine, d.load_breast_cancer][TABLES.index(name)](); V, luck = A.translate_numbers(b.data); y = [b.target]
    return dict(what=what, name=name, set=k, **both(V, luck, y, seed + k))
if __name__ == '__main__':
    seed, real, cpu = int(sys.argv[1]), float(sys.argv[2]) >= 1, int(sys.argv[3]); a, b = (20, 40) if real else (1, 1); K = list(H.O.KINDS); [H.raw(k, real, 35) for k in K]
    jobs = [('kind', k, 0, seed, real) for k in K] + [('table', n, k, seed, real) for n in TABLES for k in range(5 if real else 1)] + [('shape', s, k, seed, real) for s in Q.SHAPES for k in range(a)] + [('nothing', n, k, seed, real) for n in K for k in range(a)] + [(f, s, k, seed, real) for f in ('numbers', 'words') for s in range(5) for k in range(b)]
    if cpu > 1:
        with mp.get_context('fork').Pool(cpu) as p: R = list(p.imap_unordered(one, jobs))
    else: R = [one(j) for j in jobs]
    json.dump(R, open('ex38.json', 'w')); print('done', len(R), f'{time.time() - t0:.0f} s')
