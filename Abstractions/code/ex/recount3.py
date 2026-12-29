"""EX3: judge from the saved files, written apart from ex3.py's report.   recount3.py <ex1.json> <ex3.json>
Works the z score and the groups out again from the saved tree, then the pool H, G, K, z-cuts chosen by dunn."""
import json, sys
import numpy as np
from collections import Counter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.stats import binomtest
A, B = (json.load(open(p))['records'] for p in sys.argv[1:3]); print('errors', [r['name'] for r in A + B if 'error' in r]); one = {(r['name'], r['seed']): r for r in A}; R = {(r['name'], r['seed']): r for r in B}; assert set(one) == set(R)
real = sorted(q for q in R if R[q]['has_labels']); none = sorted(q for q in R if not R[q]['has_labels']); H, G, K = 'hdbscan-1pc', 'gmm-bic', 'kmeans-sil'; F = lambda x: float('inf') if x is None else x; HOW = ('z-cuts', 'z-all', 'em-cuts', 'em-all')
for q, r in R.items():
    T, S = np.array(r['tree']), np.array(r['sides']); L = r['luck']['1']; z = np.minimum(np.sqrt(S[:, 0]) * (L['r0'] - S[:, 1]), np.sqrt(S[:, 2]) * (L['r0'] - S[:, 3])); cut = set(r['cut_at'])
    keep = np.array([z[i] > L['z'] and int(T[i, 1]) in cut for i in range(len(T))]); M = T[~keep]; k, lab = connected_components(coo_matrix((np.ones(len(M)), (M[:, 0].astype(int), M[:, 1].astype(int))), shape=(r['n'], r['n'])), directed=False)
    g = r['out']['z-cuts|1']; assert abs(k - g['k']) <= 1, (q, k, g['k'])
    if k != g['k'] or len(set(zip(lab, g['labels']))) != k: print('rounding difference', q, k, g['k'])
base = {q for q in real if one[q]['ar'][H] >= .95}
def show(name, v, e=''):
    won = {q for q in real if v[q] >= .95}; g, l = sorted(x[0] for x in won - base), sorted(x[0] for x in base - won); p = binomtest(len(g), len(g) + len(l)).pvalue if g or l else 1; print(f'{name:12s} {len(won):2d}/{len(real)} mean {np.mean(list(v.values())):.2f} +{g} -{l} p={p:.2f} | empty {e}'); return won
show('always-H', {q: one[q]['ar'][H] for q in real}); W = {}
for h in HOW:
    for s in (1, 2): W[h, s] = show(f'{h}|{s}', {q: R[q]['out'][f'{h}|{s}']['ar'] for q in real}, dict(Counter(q[0][6:] for q in none if R[q]['out'][f'{h}|{s}']['k'] > 1)))
print('same groups count for both luck seeds, z-cuts:', sum(R[q]['out']['z-cuts|1']['k'] == R[q]['out']['z-cuts|2']['k'] for q in real), 'of', len(real))
def pool(q):
    a, g = one[q], R[q]['out']['z-cuts|1']
    if g['k'] == 1: return None, 0.
    c = {m: (F(a['scores'][m]['dunn']), a['ar'][m] if a.get('ar') else 0) for m in (H, G, K) if a['k'][m] > 1}; c['Z'] = (F(g['dunn']), g.get('ar', 0)); m = max(c, key=lambda m: c[m][0]); return m, c[m][1]
P = {q: pool(q) for q in real}; show('pool', {q: P[q][1] for q in real}, dict(Counter(q[0][6:] for q in none if pool(q)[0]))); print('pool takes', Counter(v[0] for v in P.values()))
trio = {q for q in real if max(one[q]['ar'][m] for m in (H, G, K)) >= .95}; print('ceilings: HGK', len(trio), '| + z-cuts', len(trio | W['z-cuts', 1]), '| + em-cuts too', len(trio | W['z-cuts', 1] | W['em-cuts', 1]))
print('\nset, true k, then k:AR per rule (luck seed 1), H, pool')
for q in real: r = R[q]; print(f"{q[0]:16s} {str(r['k_true']):9s} " + '  '.join(f"{h} {r['out'][h + '|1']['k']}:{r['out'][h + '|1']['ar']:.2f}" for h in HOW) + f"  H {one[q]['k'][H]}:{one[q]['ar'][H]:.2f}  pool {P[q][0]}  biggest {r['out']['z-cuts|1']['sizes'][:7]}")
