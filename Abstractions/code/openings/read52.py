"""Reads EX52 by the fixed marks of card C108.   read52.py <folder with ex52.npz and ex52.json>"""
import json, sys
from pathlib import Path
import numpy as np
F = Path(sys.argv[1]); find = lambda e: next(F.glob(f'*ex52.{e}')); d = json.load(open(find('json'))); Z = np.load(find('npz')); two = lambda x: x * (x - 1) / 2; SOME = [f'SOME{k}' for k in range(5)]; SHOW = ('HEAD', 'OPEN', *SOME, 'DEALT', 'SAME', 'ALSO', 'FULL')


class Set:
    def __init__(self, name):
        self.y = Z[name + '|y']; self.n = self.y.max() + 1; self.size = np.bincount(self.y); self.v = {a: Z[f'{name}|{a}'] for a in SHOW}; self.K = {a: self.cells(v) for a, v in self.v.items()}; self.one = np.ones(self.n); g = np.random.default_rng(0); self.draws = [np.bincount(g.integers(self.n, size=self.n), minlength=self.n).astype(float) for _ in range(1000)]
    def cells(self, v): C = np.zeros((v.max() + 1, self.n)); np.add.at(C, (v, self.y), 1); return C
    def pairs(self, a, w): C = self.K[a]; same = (two(C) @ w).sum(); true = two(C.sum(0)) @ w; said = same + (((C @ w) ** 2 - C ** 2 @ w ** 2) / 2).sum(); return same / max(said, 1), same / max(true, 1), 2 * same / max(said + true, 1)
    def f1(self, a, w): return self.pairs(a, w)[2]
    def cubed(self, a, w): C = self.K[a]; s = self.size @ w; p = (C ** 2 / np.maximum(C.sum(1), 1)[:, None]).sum(0) @ w / s; r = (C ** 2 / self.size).sum(0) @ w / s; return 2 * p * r / (p + r)
    def torn(self, a, lo=2, hi=5): v = self.v[a]; e = [k for k in range(self.n) if lo <= self.size[k] <= hi]; return float(np.mean([len(set(v[self.y == k])) > 1 for k in e])) if e else float('nan')
    def mixed(self, a): v = self.v[a]; b = np.bincount(v); return float(np.mean([len(set(self.y[v == s])) > 1 for s in np.flatnonzero(b > 1)])) if (b > 1).any() else 0.
    def minus(self, f, a, b):
        """a and b: one arm or several, whose mean counts"""
        m = lambda q, w: np.mean([f(x, w) for x in ([q] if isinstance(q, str) else q)]); x = [m(a, w) - m(b, w) for w in self.draws]; return float(m(a, self.one) - m(b, self.one)), *map(float, np.percentile(x, [2.5, 97.5]))


S = {k: Set(k) for k in ('GUN', 'STREAM')}; line = lambda t: '%+.3f (%+.3f to %+.3f)' % t
for k, s in S.items():
    print(f"\n{k}: {len(s.y)} articles, {s.n} events, {'REAL' if d['real'] else 'MADE UP'}, cut of SAME {d[k]['cut']:.3f}\n{'':8}{'P':>7}{'R':>7}{'F1':>7}{'B3':>7} | torn 2 to 5, 6 to 19, 20+ | mixed | stories, alone")
    for a in SHOW: b = np.bincount(s.v[a]); print(f'{a:8}' + '%7.3f%7.3f%7.3f' % s.pairs(a, s.one) + f'{s.cubed(a, s.one):7.3f} | {s.torn(a):10.1%} {s.torn(a, 6, 19):8.0%} {s.torn(a, 20, 10 ** 6):6.0%}  | {s.mixed(a):5.1%} | {len(b)}, {(b == 1).sum()}')
    for a, b in (('OPEN', 'HEAD'), ('OPEN', 'SAME'), ('DEALT', 'HEAD'), ('ALSO', 'OPEN'), ('FULL', 'OPEN')): print(f'  {a} minus {b}: F1 {line(s.minus(s.f1, a, b))}, B-cubed {line(s.minus(s.cubed, a, b))}')
    print(f'  SOME (mean of five) minus HEAD: F1 {line(s.minus(s.f1, SOME, "HEAD"))}, B-cubed {line(s.minus(s.cubed, SOME, "HEAD"))}')
if not d['real']: print('\nTRIAL on made-up articles: no verdict')
else:
    say = lambda ok: 'PASSED' if ok else 'NOT PASSED'; G, T = S['GUN'], S['STREAM']; a, b = G.minus(G.f1, 'OPEN', 'HEAD')[1], G.minus(G.f1, 'OPEN', 'SAME')[1]; print('\nR1 gun news, F1 above HEAD and SAME', f'{a:+.3f}, {b:+.3f}', say(a > 0 and b > 0))
    t = G.torn('OPEN') / G.torn('HEAD') if G.torn('HEAD') else 1.; print('R2 torn events, share of HEAD', f'{t:.2f}', say(t <= .8)); p = [s.pairs('OPEN', s.one)[0] - s.pairs('HEAD', s.one)[0] for s in (G, T)]; print('R3 precision against HEAD, both sets', ' '.join(f'{x:+.3f}' for x in p), say(min(p) >= -.05))
    c = T.minus(T.cubed, 'OPEN', 'HEAD')[1]; print('R4 stream, B-cubed above HEAD', f'{c:+.3f}', say(c > 0)); m = [s.minus(f, SOME, 'HEAD')[1] for s in (G, T) for f in (s.f1, s.cubed)]; print('R5 SOME against HEAD, lower ends', ' '.join(f'{x:+.3f}' for x in m), say(min(m) > -.02))
