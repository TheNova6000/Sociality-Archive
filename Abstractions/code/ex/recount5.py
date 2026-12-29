"""EX5: judge from the saved files, written apart from ex5.py's report.   recount5.py <ex1.json> <ex5.json>
Decides every split again from the saved sides and bars, builds the groups again from the saved tree, then the pool H, G, K, own-ground chosen by dunn."""
import json, math, sys
import numpy as np
from collections import Counter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.stats import binomtest
A, B = (json.load(open(p))['records'] for p in sys.argv[1:3]); print('errors', [r.get('name', r.get('kind')) for r in A + B if 'error' in r]); B = [r for r in B if 'out' in r]
def ci(k, n, z=1.96): p = k / n; c = (p + z * z / 2 / n) / (1 + z * z / n); h = z * (p * (1 - p) / n + z * z / 4 / n / n) ** .5 / (1 + z * z / n); return f'{k}/{n} = {p:.0%} ({max(0, c - h):.0%} to {min(1, c + h):.0%})'
RULES = ('own-ground', 'own-strict'); odd = 0
def side(s, bars, strict):
    g, t, c, *p = s; q = min(max(round(1 / max(t, 1e-9)), 1), len(p))
    if q == 1: return c > bars['line'], 1
    b = bars[str(q)]; return (b['r0'] - p[q - 1]) * math.sqrt(g) > b['z'] and (not strict or c > b['c']), q
def comps(r, off): M = [t for i, t in enumerate(r['tree']) if i not in off]; n = r['n']; return connected_components(coo_matrix((np.ones(len(M)), ([t[0] for t in M], [t[1] for t in M])), shape=(n, n)), directed=False)
for r in B:
    for h in RULES:
        keep = [e for e, (a, b) in zip(r['edge'], r['sides']) if side(a, r['bars'], h == 'own-strict')[0] and side(b, r['bars'], h == 'own-strict')[0]]; w = sorted((r['tree'][e][2] for e in keep), reverse=True); lv = [i + 2 for i in range(len(w)) if i + 1 == len(w) or w[i] > 2 * w[i + 1]]
        g = r['out'][h]; k, lab = comps(r, set(keep)); same = lv == (g['levels'] if r['part'] == 1 else g['found']) and (k == g['k'] and len(set(zip(lab, g['labels']))) == k if r['part'] == 1 else len(w) == g['kept']); odd += not same
        if r['part'] == 1: g['dims'] = [sorted(side(s, r['bars'], False)[1] for s in x) for e, x in zip(r['edge'], r['sides']) if e in set(keep)]
print('cases where the recount decides differently:', odd, 'of', 2 * len(B))
one = {(r['name'], r['seed']): r for r in A}; R = {(r['name'], r['seed']): r for r in B if r['part'] == 1}; print('missing against EX1:', sorted(set(one) - set(R)))
real = sorted(q for q in R if R[q]['has_labels']); none = sorted(q for q in R if not R[q]['has_labels']); H, G, K = 'hdbscan-1pc', 'gmm-bic', 'kmeans-sil'; F = lambda x: float('inf') if x is None else x
base = {q for q in real if one[q]['ar'][H] >= .95}
def show(name, v, e=''):
    won = {q for q in real if v[q] >= .95}; g, l = sorted(x[0] for x in won - base), sorted(x[0] for x in base - won); p = binomtest(len(g), len(g) + len(l)).pvalue if g or l else 1; print(f'{name:12s} {ci(len(won), len(real))} mean {np.mean(list(v.values())):.2f} +{g} -{l} p={p:.2f} | empty {e}'); return won
def pool(q, rule='own-ground'):
    a, g = one[q], R[q]['out'][rule]
    if g['k'] == 1: return None, 0.
    c = {m: (F(a['scores'][m]['dunn']), a['ar'][m] if a.get('ar') else 0) for m in (H, G, K) if a['k'][m] > 1}; c['own'] = (F(g['dunn']), g.get('ar', 0)); m = max(c, key=lambda m: c[m][0]); return m, c[m][1]
W = {}; show('always-H', {q: one[q]['ar'][H] for q in real}, dict(Counter(q[0][6:] for q in none if one[q]['k'][H] > 1)))
for h in RULES: W[h] = show(h, {q: R[q]['out'][h]['ar'] for q in real}, dict(Counter(q[0][6:] for q in none if R[q]['out'][h]['k'] > 1)))
P = {q: pool(q) for q in real}; show('pool', {q: P[q][1] for q in real}, dict(Counter(q[0][6:] for q in none if pool(q)[0]))); print('pool takes', Counter(v[0] for v in P.values()))
trio = {q for q in real if max(one[q]['ar'][m] for m in (H, G, K)) >= .95}; print('ceilings: HGK', len(trio), '| + own-ground', len(trio | W['own-ground']))
print('P2, of the six lost by z, won back:', [q[0] for q in W['own-ground'] if q[0].split('/')[-1] in ('atom', 'chainlink', 'square', 'stripes', 'target', 'windows')])
print('\nset, n, d, true k | own-ground, own-strict, H as k:AR | pool | dimensions of the two sides of the kept splits | biggest groups')
for q in real: r = R[q]; g = r['out']; print(f"{q[0]:22s} {r['n']:5d} {r['d']:2d} {str(r['k_true']):9s} | " + ' '.join(f"{g[h]['k']}:{g[h]['ar']:.2f}" for h in RULES) + f" {one[q]['k'][H]}:{one[q]['ar'][H]:.2f} | {P[q][0]} | {dict(Counter('-'.join(map(str, d)) for d in g['own-ground']['dims']).most_common(4))} | {g['own-ground']['sizes'][:6]}")
Z = [r for r in B if r['part'] == 2]; S = lambda f: [r for r in Z if f(r['kind'])]; T = {**{k: S(lambda x, k=k: x == k) for k in sorted({r['kind'] for r in Z})}, 'ROUND': S(lambda x: x.startswith('round')), 'SHAPES': S(lambda x: x[:4] in ('ring', 'bars')), 'NONE 5 kinds': S(lambda x: x.startswith('none') and x[5:] not in ('curve', 'ring')), 'CURVE, RING': S(lambda x: x in ('none:curve', 'none:ring'))}
print('\nLEVELS: exact | every level found | levels held by the kept cuts | sets with extra levels')
for k, q in T.items():
    for h in RULES:
        o = [r['out'][h] for r in q]; lv = bool(q[0]['ks']); print(f'{k:14s} {h:10s} exact {ci(sum(x["exact"] for x in o), len(o))}' + (f" | all found {sum(all(x['level']) for x in o)} | held {sum(min(x['best']) >= .9 for x in o)} | extra {sum(bool(set(x['found']) - set(r['ks'])) for x, r in zip(o, q))}" if lv else ''))
