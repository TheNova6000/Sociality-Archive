"""Why did EX52 come out so? Labels used, described only.   after52.py <folder> <GUN or STREAM>"""
import sys
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
Z = np.load(next(Path(sys.argv[1]).glob('*ex52.npz'))); k = sys.argv[2]; y, h = Z[k + '|y'], Z[k + '|hours']; n = y.max() + 1; size = np.bincount(y); ARMS = ('HEAD', 'SAME', 'OPEN', 'ALSO', 'FULL'); g = np.random.default_rng(0); W = np.c_[np.ones(n), np.array([np.bincount(g.integers(n, size=n), minlength=n) for _ in range(1000)]).T].astype(float); two = lambda x: x * (x - 1) / 2
def scores(a, W):
    v = Z[f'{k}|{a}']; C = csr_matrix((np.ones(len(y)), (v, y)), shape=(v.max() + 1, n)); Q = C.multiply(C).tocsr(); same = (np.asarray(Q.sum(0)).ravel() - size) / 2 @ W; true = two(size) @ W; said = same + (((C @ W) ** 2 - Q @ W ** 2) / 2).sum(0); s = size @ W
    p = np.asarray(Q.multiply(1 / np.maximum(np.asarray(C.sum(1)), 1)).sum(0)).ravel() @ W / s; r = np.asarray(Q.sum(0)).ravel() / size @ W / s; return 2 * same / (said + true), 2 * p * r / (p + r)
S = {a: scores(a, W) for a in ARMS}; print(k)
for a, b in (('OPEN', 'HEAD'), ('ALSO', 'HEAD'), ('ALSO', 'SAME'), ('FULL', 'ALSO')): print(f'  {a} minus {b}:', ', '.join('%s %+.3f (%+.3f to %+.3f)' % (m, x[0], *np.percentile(x[1:], [2.5, 97.5])) for m, x in (('F1', S[a][0] - S[b][0]), ('B-cubed', S[a][1] - S[b][1]))))
w = np.ones((n, 1)); w[size.argmax()] = 0; print('  without the largest event, F1:', ' '.join(f'{a} {scores(a, w)[0][0]:.3f}' for a in ARMS))
i, j = np.triu_indices(len(y), 1); t = y[i] == y[j]; i, j = i[t], j[t]; d = np.abs(h[i] - h[j]) / 24
for lo, hi in ((0, 1), (1, 2), (2, 3), (3, 1e9)):
    m = (d >= lo) & (d < hi)
    if m.any(): print(f'  true pairs {lo} to {"under %d" % hi if hi < 1e8 else "more"} days apart: {m.mean():4.0%} of all | found', ' '.join(f'{a} {(Z[f"{k}|{a}"][i[m]] == Z[f"{k}|{a}"][j[m]]).mean():.0%}' for a in ARMS))
