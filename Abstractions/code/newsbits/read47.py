"""Reads EX47 by the fixed marks of card C102.   read47.py <folder with ex47.npz and ex47.json>"""
import json, sys
from pathlib import Path
import numpy as np
F = Path(sys.argv[1]); find = lambda e: next(F.glob(f'*ex47.{e}')); d = json.load(open(find('json'))); Z = np.load(find('npz')); y = Z['y']; g = np.random.default_rng(0); two = lambda x: x * (x - 1) / 2; ARMS = [a for a in Z.files if a != 'y']
def cells(v, k): C = np.zeros((v.max() + 1, y.max() + 1)); np.add.at(C, (v[k], y[k]), 1); return C
def score(C, w=None):
    """pairs; every event e counts w[e] times"""
    w = np.ones(C.shape[1]) if w is None else w; same = (two(C) @ w).sum(); true = two(C.sum(0)) @ w; said = same + (((C @ w) ** 2 - C ** 2 @ w ** 2) / 2).sum(); p, r = same / max(said, 1), same / max(true, 1); return p, r, 2 * p * r / max(p + r, 1e-12)
every, no_largest = np.ones(len(y), bool), y != np.bincount(y).argmax(); print(len(y), 'articles', y.max() + 1, 'events', 'REAL' if d['real'] else 'MADE UP', d['how'])
print(f"{'':8}{'P':>7}{'R':>7}{'F1':>7}{'F1 without largest':>20}{'boxes':>8}{'alone':>8}{'largest box':>13}")
for a in ARMS: s = score(cells(Z[a], every)); b = np.bincount(Z[a]); print(f'{a:8}{s[0]:7.3f}{s[1]:7.3f}{s[2]:7.3f}{score(cells(Z[a], no_largest))[2]:20.3f}{len(b):8}{(b == 1).sum():8}{b.max():13}')
def minus(a, b, k):
    A, C = cells(Z[a], k), cells(Z[b], k); n = A.shape[1]; draws = []
    for _ in range(1000): w = np.bincount(g.integers(n, size=n), minlength=n).astype(float); draws.append(score(A, w)[2] - score(C, w)[2])
    return score(A)[2] - score(C)[2], *np.percentile(draws, [2.5, 97.5])
x, z = minus('BITS', 'LIVE', every), minus('BITS', 'LIVE', no_largest); print('BITS minus LIVE %+.3f (%+.3f to %+.3f)' % x, '| without the largest event %+.3f (%+.3f to %+.3f)' % z)
print('words dealt out, no events left:', d['empty']); bad = max(e['BITS']['in_events'] if e['BITS']['boxes'] > 1 else 0. for e in d['empty'])
if not d['real']: print('\nTRIAL on made-up titles: no verdict')
else:
    say = lambda ok: 'PASSED' if ok else 'NOT PASSED'; p = score(cells(Z['BITS'], every))[0]
    print('\nN1', f'{x[1]:+.3f}', say(x[1] > 0)); print('N2', f'{z[1]:+.3f}', say(z[1] > 0)); print('N3 precision', f'{p:.3f}', say(p >= .8)); print('N4 invented', f'{bad:.1%}', say(bad <= .05))
