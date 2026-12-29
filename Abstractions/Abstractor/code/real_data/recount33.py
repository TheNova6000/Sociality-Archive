"""Reader of EX33: bar and tables of card C76, from the saved groups.   recount33.py <folder>"""
import sys, numpy as np
from collections import Counter
Z = np.load(sys.argv[1] + '/kaggle-ex33.npz'); two = lambda n: n * (n - 1) / 2; g0 = np.random.default_rng(33)
def parts(y, g):          # per event: right pairs, true pairs; wrong pairs are shared by events, so draws weigh them by both
    M = Counter(zip(y.tolist(), g.tolist())); r = np.zeros(y.max() + 1); by = {}
    for (a, b), c in M.items(): r[a] += two(c); by.setdefault(b, []).append((a, c))
    W = [(a, b, p * q) for v in by.values() for x, (a, p) in enumerate(v) for b, q in v[x + 1:]]; return r, two(np.bincount(y)), np.array(W or [(0, 0, 0)], float)
def f1(P, w): r, t, W = P; a, b = W[:, 0].astype(int), W[:, 1].astype(int); k = w @ r; return 2 * k / max(2 * k + (w[a] * w[b] * W[:, 2]).sum() + w @ t - k, 1e-9)
def b3(y, g): M = Counter(zip(y.tolist(), g.tolist())); a, b = np.bincount(y), np.bincount(g); p = sum(c * c / b[k] for (_, k), c in M.items()) / len(y); r = sum(c * c / a[k] for (k, _), c in M.items()) / len(y); return 2 * p * r / (p + r)
def cards(y, g): q = [y[g == k] for k in np.flatnonzero(np.bincount(g) > 1)]; e = [g[y == k] for k in np.flatnonzero(np.bincount(y) > 1)]; return np.mean([len(set(x.tolist())) == 1 for x in q]) if q else 0, np.mean([len(set(x.tolist())) == 1 for x in e]), len(q)
for s in ('ENGLISH', 'ALL'):
    y = Z[f'{s}|y'].astype(int); n = y.max() + 1; one = np.ones(n); big = one.copy(); big[np.bincount(y).argmax()] = 0; names = [k.split('|')[1] for k in Z.files if k.startswith(s + '|') and 'cut ' not in k and k.split('|')[1] not in ('y', 'hours')]; P = {a: parts(y, Z[f'{s}|{a}'].astype(int)) for a in names}
    print(f'\n{s}: {len(y)} articles, {n} events, {int(two(np.bincount(y)).sum())} true pairs, largest event {np.bincount(y).max()}\narm            F1      P      R   no largest  B-cubed  clean cards  events whole  cards')
    for a in names: r, t, W = P[a]; k = r.sum(); g = Z[f'{s}|{a}'].astype(int); c = cards(y, g); print(f'{a:12}{f1(P[a], one):.3f}  {k / max(k + W[:, 2].sum(), 1):.3f}  {k / t.sum():.3f}  {f1(P[a], big):.3f}       {b3(y, g):.3f}    {c[0]:.2f}         {c[1]:.2f}          {c[2]}')
    c = {k.split('cut ')[1]: f1(parts(y, Z[k].astype(int)), one) for k in Z.files if k.startswith(s + '|cut')}; b = max(c, key=c.get); print(f'best cut seen with the labels: {b}, F1 {c[b]:.3f}')
    if s == 'ENGLISH':
        D = [np.bincount(g0.integers(0, n, n), minlength=n).astype(float) for _ in range(1000)]; ok = []
        for name, m in (('all events', one), ('without the largest', big)): d = [f1(P['EQUAL'], w * m) - f1(P['LIVE'], w * m) for w in D]; lo, hi = np.quantile(d, [.025, .975]); ok.append(lo > 0); print(f"EQUAL minus LIVE, {name}: {f1(P['EQUAL'], m) - f1(P['LIVE'], m):+.3f} ({lo:+.3f} to {hi:+.3f})")
        print('BAR', 'PASSED' if all(ok) else 'NOT PASSED')
    else: print('published on this task (titles and body, network, settings chosen on this data): .340 and .156; B-cubed .587 and .511')
