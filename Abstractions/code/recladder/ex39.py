"""EX39: the recursive ladder. Card C90.   ex39.py <seed> <scale> <processors>   (Kaggle, internet; scale below 1: made-up data, few sets)"""
import json, multiprocessing as mp, sys, time
import numpy as np
import abstractor as A, ex37 as H, ladder as L, machine as M
t0 = time.time()
def some(a, i):  # the raw items i of one of the five kinds
    return tuple([x[i] if isinstance(x, np.ndarray) and len(x) == len(a[0]) else [x[j] for j in i] if isinstance(x, list) and len(x) == len(a[0]) else x for x in a])
def safe(f):
    def g(i):
        try: return f(i)
        except ValueError: return [], None
    return g
def both(make, n, y, seed):
    V, luck = make(np.arange(n)); r = {}
    for name, t in (('once', None), ('anew', safe(make))): R = M.find_levels(V, luck, seed, translate=t); q = [a for a, _ in R.nodes]; r[name] = dict(groups=len(q), finest=int(R.finest.max()) + 1, fit=[L.fit(q, a) for a in y], pieces=L.pieces(q, y[-1]) if y else 0, rand=float(H.adjusted_rand_score(y[-1], R.finest)) if y else 0)
    return r
def one(job):
    what, name, k, seed, real = job
    if what in ('numbers', 'words'):
        X, y = (L.numbers if what == 'numbers' else L.words)(name, np.random.default_rng([seed, name, k, len(what)])); f = A.translate_numbers if what == 'numbers' else A.translate_texts; make = lambda i: f(X[i] if what == 'numbers' else [X[j] for j in i]); n = len(X)
    else:
        a, y = H.raw(name, real, 35); y = list(y.values())
        if what == 'nothing': a, y = H.nothing(name, a, np.random.default_rng([seed, k, len(name)])), []
        n = len(a[0]); make = lambda i: H.new(name, some(a, i))
    return dict(what=what, name=name, set=k, n=n, **both(make, n, y, seed + k))
if __name__ == '__main__':
    seed, real, cpu = int(sys.argv[1]), float(sys.argv[2]) >= 1, int(sys.argv[3]); K = list(H.O.KINDS); [H.raw(k, real, 35) for k in K]; a, b = (20, 40) if real else (1, 1)
    jobs = [('kind', k, 0, seed, real) for k in K] + [('nothing', k, i, seed, real) for k in K for i in range(a)] + [(w, s, i, seed, real) for w in ('numbers', 'words') for s in range(5) for i in range(b)]
    if cpu > 1:
        with mp.get_context('fork').Pool(cpu) as p: R = list(p.imap_unordered(one, jobs))
    else: R = [one(j) for j in jobs]
    json.dump(R, open('ex39.json', 'w')); print('done', len(R), f'{time.time() - t0:.0f} s')
