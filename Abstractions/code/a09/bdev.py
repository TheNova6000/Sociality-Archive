import sys, time, numpy as np
from data import *; from baselines import *; from dev import right, EMPTY
reps = int(sys.argv[1]); d = int(sys.argv[2]); R = {}; t = time.time()
for r in range(reps):
    for c in ('L1', 'L2', 'L3', *EMPTY):
        i = int(c[1]) if c[0] == 'L' else 10 + EMPTY.index(c)
        rng = np.random.default_rng([1000, r, d, i]); X, labs = planted(rng, d=d, levels=i) if i < 10 else (empty(rng, c, d=d), None)
        a, b, cut = gap(rng, X); bv, cut2 = bertoni_valentini(rng, X)
        for n, f, q in (('gap one', a, cut), ('gap many', b, cut), ('B&V', bv, cut2)):
            R.setdefault(n, {}).setdefault(c, []).append(right(f, labs, q) if labs else not f)
for n, v in R.items(): print(f'd{d} {n:9s}', ' '.join(f'{c}={np.mean(x):.2f}' for c, x in v.items()))
print(f'{time.time()-t:.0f}s')
