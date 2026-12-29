"""EX6: judge from the saved files, written apart from ex6.py's report.   recount6.py <ex1.json> <ex5.json> <ex6.json>
Checks that H, G, K and own-ground are the answers of EX1 and EX5, works out agreement again, then the picks, gains and losses, and where errors sit."""
import json, sys
import numpy as np
from collections import Counter
from scipy.stats import binomtest
A, B, C = (json.load(open(p))['records'] for p in sys.argv[1:4]); print('errors', [r['name'] for r in C if 'error' in r]); key = lambda r: (r['name'], r['seed'])
one = {key(r): r for r in A}; five = {key(r): r for r in B if r.get('part') == 1}; R = {key(r): r for r in C if 'k' in r}; print('missing', sorted(set(one) - set(R)))
def rand(a, b):                                                       # adjusted Rand index from its formula
    T = np.zeros((max(a) + 1, max(b) + 1)); np.add.at(T, (a, b), 1); c = lambda v: (v * (v - 1) / 2).sum(); x, p, q, t = c(T), c(T.sum(1)), c(T.sum(0)), len(a) * (len(a) - 1) / 2; e = p * q / t; m = (p + q) / 2; return 1. if m == e else (x - e) / (m - e)
def ci(k, n, z=1.96): p = k / n; c = (p + z * z / 2 / n) / (1 + z * z / n); h = z * (p * (1 - p) / n + z * z / 4 / n / n) ** .5 / (1 + z * z / n); return f'{k}/{n} ({max(0, c - h):.0%} to {min(1, c + h):.0%})'
H, G, K = 'hdbscan-1pc', 'gmm-bic', 'kmeans-sil'; FIVE = (H, G, K, 'own-ground', 'eac'); same = Counter()
for q, r in R.items():
    L = {m: np.array(v) for m, v in r['labels'].items()}
    for m in (H, G, K): same[m] += rand(L[m], np.unique(one[q]['labels'][m], return_inverse=True)[1]) == 1 or (L[m].max() == 0 == max(one[q]['labels'][m]))
    same['own-ground'] += rand(L['own-ground'], np.array(five[q]['out']['own-ground']['labels'])) == 1 or r['k']['own-ground'] == 1 == five[q]['out']['own-ground']['k']
    g = {m: np.mean([rand(L[m], L[o]) for o in FIVE if o != m]) for m in FIVE}; assert max(abs(g[m] - r['agree'][m]) for m in FIVE) < 1e-6; r['mine'] = g
print('same answer as in the earlier files, of', len(R), dict(same)); real = sorted(q for q in R if R[q]['has_labels']); none = sorted(q for q in R if not R[q]['has_labels'])
def pick(r, how):
    k, gate = r['k'], r['k']['own-ground'] == 1
    if how == 'always-H': m = H
    elif how in k and how != 'merge': m = how
    elif gate: return None
    elif how == 'merge': m = how
    else: S = r['mine'] if how == 'middle' else r['dunn']; m = max((m for m in FIVE if k[m] > 1 and not (how == 'pool-4' and m == 'eac')), key=S.get)
    return m if k[m] > 1 else None
val = lambda q, h: R[q]['ar'][m] if (m := pick(R[q], h)) else 0.; base = {q for q in real if val(q, 'always-H') >= .95}; won = {}
for h in ('always-H', 'own-ground', 'eac', 'eac|2', 'eac-pub', 'pool-4', 'pool-5', 'merge', 'middle'):
    won[h] = w = {q for q in real if val(q, h) >= .95}; g, l = sorted(x[0] for x in w - base), sorted(x[0] for x in base - w); p = binomtest(len(g), len(g) + len(l)).pvalue if g or l else 1
    print(f"{h:10s} {ci(len(w), len(real))} mean {np.mean([val(q, h) for q in real]):.2f} +{g} -{l} p={p:.2f} | empty {sum(pick(R[q], h) is not None for q in none)}/{len(none)} {dict(Counter(q[0][6:] for q in none if pick(R[q], h)))} | picks {dict(Counter(pick(R[q], h) for q in real)) if h in ('pool-4', 'pool-5', 'middle') else ''}")
right = {q: [m for m in FIVE if R[q]['ar'][m] >= .95] for q in real}; print('one of the five right:', sum(map(bool, right.values())), '| only eac right:', [q[0] for q in real if right[q] == ['eac']], '| seeds agree on solved', sum((R[q]['ar']['eac'] >= .95) == (R[q]['ar']['eac|2'] >= .95) for q in real))
print('best cut of the vote tree (ceiling): single', sum(R[q]['told']['single'] >= .95 for q in real), 'average', sum(R[q]['told']['average'] >= .95 for q in real))
print('\nset, n, true k | H, G, K, own, eac, eac seed 2, merge as k:AR | pool-5, middle | right | best cut single, average')
for q in real: r = R[q]; print(f"{q[0]:16s} {r['n']:5d} {str(r['k_true']):8s} | " + ' '.join(f"{r['k'][m]}:{r['ar'][m]:.2f}" for m in (*FIVE, 'eac|2', 'merge')) + f" | {pick(r, 'pool-5')}, {pick(r, 'middle')} | {[m[:4] for m in right[q]]} | {r['told']['single']:.2f} {r['told']['average']:.2f}")
