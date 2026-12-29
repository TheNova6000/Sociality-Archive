"""Self-check of the data maker: no hangs, right number of levels, distances as promised."""
import time, numpy as np
from data import planted, empty, _spread
from dev import EMPTY
t = time.time()
for d in (2, 5, 10, 50):
    for m in (2, 3, 4, 5):
        c = _spread(np.random.default_rng(m), m, d, 3.); D = np.linalg.norm(c[:, None] - c[None], axis=2)[np.triu_indices(m, 1)]
        assert D.min() >= 3 - 1e-9 and D.max() <= 6.6 + 1e-9
    for L in (1, 2, 3):
        for r in range(20):
            X, labs = planted(np.random.default_rng([r, d, L]), d=d, levels=L); ks = [l.max() + 1 for l in labs]
            assert X.shape == (240, d) and len(ks) == L and ks == sorted(set(ks)) and np.bincount(labs[-1]).min() >= 4
            for a, b in zip(labs, labs[1:]): assert all(len(set(a[b == j])) == 1 for j in set(b))   # nested
    for e in EMPTY: assert empty(np.random.default_rng(0), e, d=d).shape == (240, d)
print('data checks pass', round(time.time() - t, 1), 's')
