"""Reads EX51 by the fixed marks of card C107.   read51.py <folder with ex51.npz and ex51.json>"""
import json, sys
from pathlib import Path
import numpy as np
F = Path(sys.argv[1]); find = lambda e: next(F.glob(f'*ex51.{e}')); d = json.load(open(find('json'))); Z = np.load(find('npz')); y = Z['y']; n = y.max() + 1; size = np.bincount(y); g = np.random.default_rng(0); two = lambda x: x * (x - 1) / 2; ARMS = ('LIVE', 'PULL', 'ALONE', 'LOOSE', 'PERFECT')
def cells(v): C = np.zeros((v.max() + 1, n)); np.add.at(C, (v, y), 1); return C
def f1(C, w): same = (two(C) @ w).sum(); true = two(C.sum(0)) @ w; said = same + (((C @ w) ** 2 - C ** 2 @ w ** 2) / 2).sum(); return same / max(said, 1), same / max(true, 1), 2 * same / max(said + true, 1)
def cubed(C, w):
    """every article keeps its precision and recall in the full archive; drawing events again only changes how often it counts"""
    p = (C ** 2 / np.maximum(C.sum(1), 1)[:, None]).sum(0) @ w / (size @ w); r = (C ** 2 / size).sum(0) @ w / (size @ w); return 2 * p * r / (p + r)
torn = lambda v, lo, hi: float(np.mean([len(set(v[y == e])) > 1 for e in range(n) if lo <= size[e] <= hi])) if ((size >= lo) & (size <= hi)).any() else float('nan')
def mixed(v): b = np.bincount(v); return float(np.mean([len(set(y[v == s])) > 1 for s in np.flatnonzero(b > 1)]))
K = {a: cells(Z[a]) for a in ARMS}; one = np.ones(n); print(len(y), 'articles', n, 'events', 'REAL' if d['real'] else 'MADE UP', {k: d[k] for k in ('L', 'moved', 'alone', 'cut')})
print(f"{'':9}{'P':>6}{'R':>7}{'F1':>7}{'B3':>7} | torn: 2 to 5 |   2    3   4-5  6-9 10-19  20+ | mixed | stories, alone")
for a in ARMS: v = Z[a]; b = np.bincount(v); print(f'{a:9}' + '%6.3f%7.3f%7.3f' % f1(K[a], one) + f'{cubed(K[a], one):7.3f} | {torn(v, 2, 5):12.1%} | ' + ' '.join(f'{torn(v, *q):4.0%}' for q in ((2, 2), (3, 3), (4, 5), (6, 9), (10, 19), (20, 10 ** 6))) + f' | {mixed(v):5.1%} | {len(b)}, {(b == 1).sum()}')
draws = [np.bincount(g.integers(n, size=n), minlength=n).astype(float) for _ in range(1000)]
def minus(f, a, b): x = [f(K[a], w) - f(K[b], w) for w in draws]; return f(K[a], one) - f(K[b], one), *np.percentile(x, [2.5, 97.5])
last = lambda C, w: f1(C, w)[2]; q2, q3 = minus(last, 'PULL', 'LIVE'), minus(cubed, 'PULL', 'LOOSE'); print('PULL minus LIVE, F1 %+.3f (%+.3f to %+.3f)' % q2, '| PULL minus LOOSE, B-cubed %+.3f (%+.3f to %+.3f)' % q3, '| described: PULL minus LOOSE, F1 %+.3f (%+.3f to %+.3f)' % minus(last, 'PULL', 'LOOSE'), '| PULL minus LIVE, B-cubed %+.3f (%+.3f to %+.3f)' % minus(cubed, 'PULL', 'LIVE'))
moves = max((e['joined'] + e['changed']) / e['n'] for e in d['dealt']); print('words dealt out:', d['dealt'])
if not d['real']: print('\nTRIAL on made-up titles: no verdict')
else:
    say = lambda ok: 'PASSED' if ok else 'NOT PASSED'; t, m = torn(Z['PULL'], 2, 5), mixed(Z['PULL']); print('\nQ1 torn, 2 to 5 articles', f'{t:.1%}', say(t <= .20)); print('Q2 F1 above LIVE', f'{q2[1]:+.3f}', say(q2[1] > 0)); print('Q3 B-cubed above LOOSE', f'{q3[1]:+.3f}', say(q3[1] > 0)); print('Q4 stories that mix events', f'{m:.1%}', say(m <= .25)); print('Q5 moved into a story by luck', f'{moves:.1%}', say(moves <= .05))
