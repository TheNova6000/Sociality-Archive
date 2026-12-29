import time, numpy as np
from data import *; from levels import *; from trees import *
for name in ['average', 'ward', 'single', 'complete', 'anneal']:
    rng = np.random.default_rng(1); print('==', name)
    for L in (1, 2, 3):
        X, labs = planted(rng, levels=L); t = time.time(); v, cut = build(X, name); dt = time.time() - t
        top = np.argsort(-v)[:4]; print(L, 'truth', [l.max() + 1 for l in labs], 'top k', [(int(k), round(float(v[k]), 2)) for k in top], f'{dt*1000:.0f}ms')
    for e in ('round', 'flat'):
        v, _ = build(empty(rng, e), name); top = np.argsort(-v)[:3]; print(e, [(int(k), round(float(v[k]), 2)) for k in top])
