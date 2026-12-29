"""EX9 judged from the saved labels, apart from ex9.py: own Rand index, levels rebuilt from the saved lengths, intervals, paired comparison; and the 32 sets from the EX5 file.   recount9.py <ex9.json>"""
import json, sys
import numpy as np
from scipy.stats import binomtest
A = json.load(open(sys.argv[1]))['records']; print('sets', len(A), 'errors', [r['kind'] for r in A if 'error' in r]); R = [r for r in A if 'k' in r]; M = list(R[0]['k']); GOOD = ('spirals', 'waves', 'frames', 'bands')
def rand(a, b):
    a, b = np.unique(a, return_inverse=True)[1], np.unique(b, return_inverse=True)[1]; T = np.zeros((a.max() + 1, b.max() + 1)); np.add.at(T, (a, b), 1); c = lambda v: (v * (v - 1) / 2).sum(); x, p, q, t = c(T), c(T.sum(1)), c(T.sum(0)), len(a) * (len(a) - 1) / 2; e = p * q / t; m = (p + q) / 2; return 1. if m == e else (x - e) / (m - e)
def ci(k, n, z=1.96): p = k / n; c = (p + z * z / 2 / n) / (1 + z * z / n); h = z * (p * (1 - p) / n + z * z / 4 / n / n) ** .5 / (1 + z * z / n); return f'{k}/{n} = {p:.0%} ({max(0, c - h):.0%} to {min(1, c + h):.0%})'
bad = 0
for r in R:
    r['ok'] = {}; w = r['length']
    for m in M:
        y = r['labels'][m]; bad += len(set(y)) != r['k'][m]
        if r['y']: v = rand(y, r['y']); bad += abs(v - r['ar'][m]) > 1e-6; r['ok'][m] = v >= .95
        else: r['ok'][m] = len(set(y)) == 1
    for f in (1.5, 2., 3.):
        first = next((i + 2 for i in range(len(w)) if i == len(w) - 1 or w[i] > f * w[i + 1]), 1); bad += first != r['k'][f'own-top{f:g}']
print('differences from the run', bad)
T = [r for r in R if r['part'] == 'T']; kinds = list(dict.fromkeys(r['kind'] for r in sorted(T, key=lambda r: ('none' in r['kind'], r['kind'])))); print('\nright, per kind and size (no groups: right = one group)')
for k in kinds:
    for n in (1000, 3000):
        q = [r for r in T if r['kind'] == k and (r['n'] > 2000) == (n == 3000)]
        if q: print(f'{k:12s} {n}', len(q), ' '.join(f"{m} {sum(r['ok'][m] for r in q)}" for m in M))
for name, q in (('P1 long and thick', [r for r in T if r['kind'] in GOOD]), ('P2 far', [r for r in T if r['kind'] == 'far']), ('P3 none', [r for r in T if 'none' in r['kind']]), ('all with groups', [r for r in T if 'none' not in r['kind']])):
    if q:
        print('\n' + name); [print(f'  {m:12s}', ci(sum(r['ok'][m] for r in q), len(q))) for m in M]
        for o in ('own-strict', 'hdbscan-1pc'): a, b = sum(r['ok']['own-top2'] and not r['ok'][o] for r in q), sum(r['ok'][o] and not r['ok']['own-top2'] for r in q); print(f'  own-top2 against {o}: +{a} -{b} p={binomtest(a, max(a + b, 1)).pvalue:.2g}')
        has = [m for m in ('hdbscan-1pc', 'gmm-bic', 'kmeans-sil', 'own-top2', 'own-strict')]
        if q[0]['y']:
            for tag, c in (('H G K strict', has[:3] + has[4:]), ('H G K top', has[:4]), ('H G K top strict', has)): print(f'  pool by dunn, {tag}:', sum(r['ok'][max((m for m in c if r['k'][m] > 1), key=lambda m: r['dunn'][m])] for r in q if r['k']['own-strict'] > 1), 'of', len(q))
print('\nreal sets (AR)'); q = [r for r in R if r['part'] == 'R']; [print(' ', r['kind'], r['n'], r['d'], 'true', len(set(r['y'])), {m: (r['k'][m], round(r['ar'][m], 2)) for m in M if m not in ('own-top1.5', 'own-top3')}, r['levels']['2.0']) for r in q]
if q: print('  mean', {m: round(float(np.mean([r['ar'][m] for r in q])), 3) for m in M})
B = [r for r in json.load(open('results/ex/kaggle-ex5.json'))['records'] if r['part'] == 1 and r['has_labels']]; six = {r['name']: r for r in json.load(open('results/ex/kaggle-ex6.json'))['records'] if r['has_labels']}; win = {}; two = []
for r in B:
    o = r['out']['own-strict']; y = np.array(o['labels'])
    if len(o['levels']) > 1:                                          # rebuild the first level: keep only the longest kept edges as cuts, join the pieces across the others
        t = np.array(r['tree']); cut = [e for e in range(len(t)) if y[int(t[e, 0])] != y[int(t[e, 1])]]; cut.sort(key=lambda e: -t[e, 2]); y = y.copy()
        for e in cut[o['levels'][0] - 1:]: y[y == y[int(t[e, 1])]] = y[int(t[e, 0])]
        two.append((r['name'], o['levels'], len(set(y.tolist())), 'agrees with HDBSCAN 1%%: %.3f' % rand(y, six[r['name']]['labels']['hdbscan-1pc']), 'AR of HDBSCAN %.3f' % six[r['name']]['ar']['hdbscan-1pc'])); win[r['name']] = rand(y, six[r['name']]['labels']['hdbscan-1pc']) > .999 and six[r['name']]['ar']['hdbscan-1pc'] >= .95
    else: win[r['name']] = o['ar'] >= .95
print('\n32 sets, FITTED: own-strict', sum(r['out']['own-strict']['ar'] >= .95 for r in B), '| own-top', sum(win.values()), two)
