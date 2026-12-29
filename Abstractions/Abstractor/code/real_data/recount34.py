"""Reader of EX34: bars and table of card C77.   recount34.py <folder>"""
import sys, json, numpy as np
from pair_scores import *
Z = np.load(sys.argv[1] + '/kaggle-ex34.npz'); I = json.load(open(sys.argv[1] + '/kaggle-ex34.json')); print({k: I[k] for k in ('scale', 'learning', 'test', 'left_out', 'fading', 'cut', 'live_open', 'live_cut')})
y = Z['y'].astype(int); n = y.max() + 1; one = np.ones(n); big = one.copy(); big[np.bincount(y).argmax()] = 0; names = [k for k in Z.files if k not in ('y', 'day', 'row') and not k.startswith('cut')]; P = {a: parts(y, Z[a].astype(int)) for a in names}
print(f'{len(y)} articles, {n} stories, {int(two(np.bincount(y)).sum())} true pairs, largest {np.bincount(y).max()}\narm            F1      P      R   no largest  B-cubed  clean cards  stories whole  cards')
for a in names: r, t, W = P[a]; k = r.sum(); g = Z[a].astype(int); c = cards(y, g); print(f'{a:12}{f1(P[a], one):.3f}  {k / max(k + W[:, 2].sum(), 1):.3f}  {k / t.sum():.3f}  {f1(P[a], big):.3f}       {b3(y, g):.3f}    {c[0]:.2f}         {c[1]:.2f}          {c[2]}')
c = {k[4:]: f1(parts(y, Z[k].astype(int)), one) for k in Z.files if k.startswith('cut')}; b = max(c, key=c.get); print(f'best cut seen with the labels: {b}, F1 {c[b]:.3f}'); g0 = np.random.default_rng(34); D = [np.bincount(g0.integers(0, n, n), minlength=n).astype(float) for _ in range(1000)]
for bar, p, q in (('A', 'FROZEN', 'LIVE'), ('B', 'TUNED', 'LIVE TUNED')):
    ok = []
    for name, m in (('all', one), ('without the largest', big)): d = [f1(P[p], w * m) - f1(P[q], w * m) for w in D]; lo, hi = np.quantile(d, [.0125, .9875]); ok.append(lo > 0); print(f'{bar}: {p} minus {q}, {name}: {f1(P[p], m) - f1(P[q], m):+.3f} ({lo:+.3f} to {hi:+.3f})')
    print('BAR', bar, 'PASSED' if all(ok) else 'NOT PASSED')
