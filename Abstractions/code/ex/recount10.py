"""EX10 judged from the saved file, apart from ex10.py: labels rebuilt from the saved joins, numbers checked, pools with the answers of EX6 and EX9.   recount10.py <ex10.json>"""
import json, sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.stats import binomtest
from recount9_tools import rand, ci
R = json.load(open(sys.argv[1]))['records']; print('sets', len(R), 'errors', [r['name'] for r in R if 'error' in r]); R = [r for r in R if 'k' in r]; bad = 0; F = ('hdbscan-1pc', 'gmm-bic', 'kmeans-sil', 'own-ground')
for r in R:                                                           # hills are joined where the prominence is below the band: as a graph
    f = np.array(r['first']); m = f.max() + 1
    for w, lab, k in zip(r['width'], ('labels', 'labels2'), ('k', 'k2')):
        g = [(a, b) for p, a, b in r['merges'] if p < w]; c = connected_components(coo_matrix((np.ones(len(g)), ([a for a, _ in g], [b for _, b in g])), shape=(m, m)), directed=False)[1]; bad += rand(c[f], r[lab]) < 1 - 1e-9 or len(set(c.tolist())) != r[k]
print('differences', bad); six = {(r['name'], r['seed']): r for r in json.load(open('results/ex/kaggle-ex6.json'))['records']}; B = [r for r in R if r['part'] == 'bench' and (r['name'], r['seed']) in six]; E = [r for r in R if r['part'] == 'empty' and (r['name'], r['seed']) in six]
def test(a, b): x, y = len(a - b), len(b - a); return f'+{sorted(a - b)} -{sorted(b - a)} p={binomtest(x, max(x + y, 1)).pvalue:.2f}'
if B:
    H = {r['name'] for r in B if six[r['name'], r['seed']]['ar'][F[0]] >= .95}; S = {r['name'] for r in B if r['ar'] >= .95}; S2 = {r['name'] for r in B if r['ar2'] >= .95}; print('\nAuToMATo', ci(len(S), len(B)), 'mean AR %.2f' % np.mean([r['ar'] for r in B]), sorted(S)); print('second draw', len(S2), 'different', sorted(S ^ S2)); print('HDBSCAN 1%', len(H), '| against it', test(S, H)); print('best number of hills, with labels', sum(r['told'][0] >= .95 for r in B))
    def pick(r, pool, gate=True):
        q = six[r['name'], r['seed']]; v = {m: (q['k'][m], q['ar'][m] if q['ar'] else 0, q['dunn'].get(m)) for m in F}; v['auto'] = (r['k'], r['ar'], r['dunn']); c = [m for m in pool if v[m][0] > 1]
        return None if (gate and q['k']['own-ground'] == 1) or not c else (lambda m: (m, v[m][1]))(max(c, key=lambda m: v[m][2]))
    old = {r['name'] for r in B if (p := pick(r, F)) and p[1] >= .95}
    for tag, pool in (('EX5 pool', F), ('EX5 pool + AuToMATo', (*F, 'auto')), ('AuToMATo for HDBSCAN', ('auto', *F[1:]))): s = {r['name'] for r in B if (p := pick(r, pool)) and p[1] >= .95}; print(f'{tag:22s}', ci(len(s), len(B)), '| against EX5 pool', test(s, old), '| against HDBSCAN', test(s, H), '| empty', sum(pick(r, pool) is not None for r in E), 'of', len(E))
    g = {r['name'] for r in B if r['k'] > 1 and six[r['name'], r['seed']]['ar'][F[0]] >= .95}; print('HDBSCAN if AuToMATo finds groups', ci(len(g), len(B)), '| against HDBSCAN', test(g, H), '| empty', sum(r['k'] > 1 and six[r['name'], r['seed']]['k'][F[0]] > 1 for r in E), 'of', len(E))
    any4 = {r['name'] for r in B if max(six[r['name'], r['seed']]['ar'][m] for m in F) >= .95}; print('a perfect judge: four', len(any4), 'with AuToMATo', len(any4 | S), sorted(S - any4))
    for r in B: q = six[r['name'], r['seed']]; print(f"  {r['name']:16s} n{r['n']} true {r['k_true']} k {r['k']} {r['k2']} AR {r['ar']:.2f} best {r['told'][0]:.2f} at {r['told'][1]} loose {r['loose']} | H {q['ar'][F[0]]:.2f} | dunn {r['dunn'] if r['dunn'] is None else round(r['dunn'], 3)}")
print('\ngroups in data without groups:', sum(r['k'] > 1 for r in E), 'of', len(E), {k: sum(r['k'] > 1 for r in E if r['name'] == k) for k in sorted({r['name'] for r in E})})
T = [r for r in R if r['part'] == 'thick']
for k in dict.fromkeys(r['name'].split('|')[0] for r in T): q = [r for r in T if r['name'].split('|')[0] == k]; print(f'  {k:12s}', 'right', sum(r['ar'] >= .95 if r['ar'] is not None else r['k'] == 1 for r in q), 'of', len(q), 'groups said', sorted(r['k'] for r in q))
G = [r for r in T if r['ar'] is not None]; N = [r for r in T if r['ar'] is None]; print('thick with groups', ci(sum(r['ar'] >= .95 for r in G), len(G)), '| without', ci(sum(r['k'] == 1 for r in N), len(N)))
