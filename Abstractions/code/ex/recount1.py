"""EX1 recount, written separately from ex1.py's own report.   recount1.py <ex1.json>"""
import json, sys
from collections import Counter
R = json.load(open(sys.argv[1]))['records']; T = ('hdbscan-1pc', 'gmm-bic', 'kmeans-sil'); B = {r['name']: r for r in R if r.get('ar')}; E = [r for r in R if 'k' in r and not r.get('ar')]
A = {r['name']: r for r in json.load(open('results/a12/kaggle-a12-battery.json'))['records'] if r['seed'] == 8101}
print('sets', len(B), 'empty', len(E), 'errors', sum('error' in r for r in R)); print('differs from A12:', [(n, m) for n in B for m in B[n]['ar'] if abs(B[n]['ar'][m] - A[n]['free'][m]) > 1e-9])
def choose(r, j):
    k, s = r['k'], r['scores']; c = [m for m in T if k[m] > 1]
    if k[T[0]] == 1 == k[T[1]] or not c: return None
    if j == 'vote': f = lambda m: -sum(1 for q in ('sil', 'dbcv', 'stab') for o in c if s[o][q] > s[m][q])
    else: f = lambda m: s[m][j]
    b = max(map(f, c)); return next(m for m in c if f(m) == b)
print('perfect pick', sum(max(B[n]['ar'][m] for m in T) >= .95 for n in B))
for j in ('sil', 'dbcv', 'dunn', 'a1', 'a2', 'stab', 'vote'):
    c = {n: choose(B[n], j) for n in B}; w = [n for n in B if c[n] and B[n]['ar'][c[n]] >= .95]; e = Counter(r['name'][6:] for r in E if choose(r, j)); print(j, len(w), Counter(c.values()).most_common(), 'empty', sum(e.values()), dict(e))
print('\nset: AR and k per proposer | who each judge picks (h g k)')
for n in sorted(B): r = B[n]; print(f"{n:16s}", ' '.join(f"{t}{r['ar'][m]:.2f}({r['k'][m]})" for t, m in zip('hgk', T)), '|', ' '.join(f"{j}:{'hgk'[T.index(choose(r, j))] if choose(r, j) else '-'}" for j in ('sil', 'dbcv', 'dunn', 'a1', 'a2', 'stab', 'vote')))
for q in ('a1', 'a2', 'a3', 'engytime', 'x3', 's2', 'ring', 'square'): print(q, {t: {a: round(v, 2) for a, v in B[q]['scores'][m].items() if a != 'raw'} for t, m in zip('hgk', T)})
