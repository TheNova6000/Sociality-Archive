"""EX7: judge from the saved file, written apart from ex7.py's report.   recount7.py <ex7.json>
Rates "exact" again from the saved labels with its own Rand index; checks the joining rule; intervals and paired comparison with Ward."""
import json, sys
import numpy as np
from scipy.stats import binomtest
R = json.load(open(sys.argv[1]))['records']; print('sets', len(R), 'errors', [r['kind'] for r in R if 'error' in r]); R = [r for r in R if 'out' in r]; HOW = ('confirmed', 'plain', 'ward', 'splits', 'splits-2')
def rand(a, b):
    a, b = np.array(a), np.array(b); T = np.zeros((a.max() + 1, b.max() + 1)); np.add.at(T, (a, b), 1); c = lambda v: (v * (v - 1) / 2).sum(); x, p, q, t = c(T), c(T.sum(1)), c(T.sum(0)), len(a) * (len(a) - 1) / 2; e = p * q / t; m = (p + q) / 2; return 1. if m == e else (x - e) / (m - e)
def ci(k, n, z=1.96): p = k / n; c = (p + z * z / 2 / n) / (1 + z * z / n); h = z * (p * (1 - p) / n + z * z / 4 / n / n) ** .5 / (1 + z * z / n); return f'{k}/{n} = {p:.0%} ({max(0, c - h):.0%} to {min(1, c + h):.0%})'
odd = 0
for r in R:
    for m in HOW:
        L = r['out'][m]['levels']; r[m] = len(L) == len(r['truth']) and all(rand(a, b) >= .9 for a, b in zip(L, r['truth'])); odd += r[m] != r['out'][m]['exact']
    w = [x[0] for x in r['kept']]
    for m, f in (('splits', 1.5), ('splits-2', 2.)): odd += [r['kept'][i][1] for i in range(len(w)) if i == len(w) - 1 or w[i] > f * w[i + 1]] != [max(y) + 1 for y in r['out'][m]['levels']]
print('cases decided differently', odd); none = lambda k: k.startswith('none'); shape = lambda k: k[:4] in ('ring', 'bars'); cr = ('none:curve', 'none:ring')
G = {}
for part, n in sorted({(r['part'], r['n']) for r in R}): 
    q = [r for r in R if (r['part'], r['n']) == (part, n)]; tag = f'{part} {n} '
    for k in sorted({r['kind'] for r in q}): G[tag + k] = [r for r in q if r['kind'] == k]
    if part != 'C': G[tag + 'ROUND'] = [r for r in q if r['kind'].startswith('round')]; G[tag + 'SHAPES'] = [r for r in q if shape(r['kind'])]; G[tag + 'NONE, five kinds'] = [r for r in q if none(r['kind']) and r['kind'] not in cr]; G[tag + 'CURVE, RING'] = [r for r in q if r['kind'] in cr]
    G[tag + 'ALL'] = q
C = [r for r in R if r['part'] == 'C']; G['C WITH LEVELS, as planned (no even)'] = [r for r in C if not none(r['kind']) and 'even' not in r['kind']]; G['C even'] = [r for r in C if 'even' in r['kind']]; G['C NONE'] = [r for r in C if none(r['kind'])]; G['B ALL'] = [r for r in R if r['part'] == 'B']; G['EVERYTHING'] = R
for k, q in G.items():
    big = k.split(' ', 2)[-1].isupper() or 'planned' in k or 'even' == k[2:] or 'NONE' in k or 'CURVE' in k or k == 'EVERYTHING'
    print(f"{k:36s} " + (' | '.join(f'{m} {ci(sum(r[m] for r in q), len(q))}' for m in ('confirmed', 'ward', 'splits', 'splits-2', 'plain')) if big else ' '.join(f'{m} {sum(r[m] for r in q)}' for m in HOW) + f" of {len(q)}") + (f" | held {sum(all(r['held']) for r in q)}" if q[0]['truth'] and not big else '') + f" | Ward used {sum(r['out']['confirmed']['by'] == 'ward' for r in q)}")
for part in 'ABC':
    q = [r for r in R if r['part'] == part]
    for m in ('ward', 'splits-2', 'plain'): a, b = sum(r['confirmed'] and not r[m] for r in q), sum(r[m] and not r['confirmed'] for r in q); print(part, f'confirmed against {m}: +{a} -{b} p={binomtest(a, a + b).pvalue if a + b else 1:.2g}')
print('\nwhat confirmed says when wrong (true, said, by), first 6 per kind')
for k in sorted({(r['part'], r['n'], r['kind']) for r in R}): q = [([max(y) + 1 for y in r['truth']], [max(y) + 1 for y in r['out']['confirmed']['levels']], r['out']['confirmed']['by'][0]) for r in R if (r['part'], r['n'], r['kind']) == k and not r['confirmed']]; q and print(k, len(q), q[:6])
