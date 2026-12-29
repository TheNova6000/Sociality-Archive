"""EX2: judge from the saved files, written apart from ex2.py's report.   recount2.py <ex1.json> <ex2.json>
The rules for k are worked out again from the saved cut lengths and scores; then the pool H, G, K, L-with-gap, chosen by dunn."""
import json, sys
from scipy.stats import binomtest
A, B = (json.load(open(p))['records'] for p in sys.argv[1:3]); print('errors', [r['name'] for r in A + B if 'error' in r])
one = {(r['name'], r['seed']): r for r in A}; two = {(r['name'], r['seed']): r for r in B}; assert set(one) == set(two) and all(one[q]['n'] == two[q]['n'] for q in one)
real = sorted(q for q in two if two[q].get('ar')); none = sorted(q for q in two if not two[q].get('ar')); H, G, K = 'hdbscan-1pc', 'gmm-bic', 'kmeans-sil'; F = lambda x: float('inf') if x is None else x
def gap(r):
    w = r['cuts']; best, k = -1, 1 if not w else 2
    for i in range(len(w) - 1):
        q = w[i] / max(w[i + 1], 1e-12)
        if q > best: best, k = q, i + 2
    return k
def by(r, q): v = [F(x) for x in r['scores'][q]]; return r['ks'][v.index(max(v))] if v else 1
rule = {'gap': gap, **{q: (lambda r, q=q: by(r, q)) for q in ('dbcv', 'dunn', 'sil')}}; ar = lambda r, k: dict(zip(r['ks'], r['ar'])).get(k, 0.)
for q in two: assert all(rule[h](two[q]) == two[q]['pick'][h] for h in rule), q
base = {q for q in real if one[q]['ar'][H] >= .95}; trio = {q for q in real if max(one[q]['ar'][m] for m in (H, G, K)) >= .95}
def pool(q, how='gap', judge='dunn'):
    a, b = one[q], two[q]
    if a['k'][H] == 1 == a['k'][G]: return None, 0.
    c = {m: (F(a['scores'][m][judge]), a['ar'][m] if a.get('ar') else 0) for m in (H, G, K) if a['k'][m] > 1}; k = rule[how](b)
    if k in b['ks']: c['L'] = (F(b['scores'][judge][b['ks'].index(k)]), ar(b, k) if b.get('ar') else 0)
    m = max(c, key=lambda m: c[m][0]); return m, c[m][1]
def show(name, v, e=''):
    won = {q for q in real if v[q] >= .95}; g, l = sorted(x[0] for x in won - base), sorted(x[0] for x in base - won); p = binomtest(len(g), len(g) + len(l)).pvalue if g or l else 1
    print(f'{name:12s} {len(won):2d}/{len(real)} mean {sum(v.values()) / len(v):.2f} +{g} -{l} p={p:.2f} | empty {e}'); return won
show('always-H', {q: one[q]['ar'][H] for q in real}); show('L told k', {q: two[q]['told_k'] for q in real}); top = show('L best k', {q: max(two[q]['ar']) for q in real})
for h in rule: show('L ' + h, {q: ar(two[q], rule[h](two[q])) for q in real}, sum(rule[h](two[q]) > 1 for q in none))
P = {q: pool(q) for q in real}; show('pool', {q: P[q][1] for q in real}, sum(pool(q)[0] is not None for q in none)); print('pool takes', {m: sum(v[0] == m for v in P.values()) for m in (H, G, K, 'L', None)})
Lg = {q for q in real if ar(two[q], gap(two[q])) >= .95}; print('ceilings: HGK', len(trio), '| HGK + L gap', len(trio | Lg), '| HGK + L any k', len(trio | top), '| still nobody', sorted(q[0] for q in set(real) - trio - top))
pub = [(two[q]['same_as_published'].get('Lumbermark_f0.25_M5') or {}) for q in real]; v = [(min(p.values()), q[0]) for p, q in zip(pub, real) if p]; print('same as published f.25 M5:', sum(x >= .95 for x, _ in v), 'of', len(v), 'below:', [(round(x, 2), n) for x, n in sorted(v) if x < .95])
print('\nset, true k, told k, best (at k), then k:AR per rule, pool')
for q in real: r = two[q]; print(f"{q[0]:16s} {str(r['k_true']):12s} {r['told_k']:.2f}  {max(r['ar']):.2f}({r['ks'][r['ar'].index(max(r['ar']))]})  " + ' '.join(f'{h} {rule[h](r)}:{ar(r, rule[h](r)):.2f}' for h in rule) + f'  pool {P[q][0]}:{P[q][1]:.2f}')
