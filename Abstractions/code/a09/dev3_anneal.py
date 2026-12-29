"""Development: does annealing rank the true levels first? No luck check, so cheap. Seeds 3500+. Not a test."""
import time, json, numpy as np
from data import planted
from trees import build
from dev import right
R = {}
for m in ('ward', 'average', 'anneal'):
    t = time.time()
    for d in (2, 10):
        for L in (1, 2, 3):
            for r in range(10):
                X, labs = planted(np.random.default_rng([3500, r, d, L]), d=d, levels=L); v, cut = build(X, m)
                R.setdefault(m, {}).setdefault(f'd{d} L{L}', []).append(int(right(np.argsort(-v)[:L].tolist(), labs, cut)))
    print(m, f'{time.time()-t:.1f}s', {k: sum(x) for k, x in R[m].items()}, 'of 10 each', flush=True)
json.dump(R, open('../../results/a09/dev3-anneal-rank.json', 'w'))
