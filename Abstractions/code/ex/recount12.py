"""EX12, counted again from the saved labels (not from the scores in the file) and set beside EX11's judge and HDBSCAN on the same sets.   recount12.py
TabK's three partners were not saved as labels: their scores are taken from the run and marked so."""
import json, numpy as np, panel, worlds as W
from sklearn.metrics import adjusted_rand_score as AR
D = json.load(open('results/ex/kaggle-ex12.json'))['records']; J = {(r['part'], r['name'], r['i']): r for r in json.load(open('results/ex/kaggle-ex11.json'))['records']}; H = json.load(open('results/ex/plain11.json')); g = np.random.default_rng(0)
bad = seen = 0; rows = []; short = []
for r in D:
    if 'error' in r and 'tabclust' not in r.get('ar', {}): rows.append((r, None)); continue
    a = r['ar'].get('tabclust'); l = np.array(r.get('labels', [])); y = None
    if r['part'] == 'T': y = W.make(r['name'], np.random.default_rng([8601, r['i'], W.FAMILIES.index(r['name'])]))[1]
    elif r['part'] == 'R': y = np.unique(panel.load(r['name'], 8101)[1], return_inverse=True)[1] + 1
    if y is not None and len(y) == len(l): seen += 1; bad += abs(AR(y[y > 0], l[y > 0]) - a) > 1e-3
    elif y is not None: short.append(r['name'])
    rows.append((r, a))
print(len(D), 'sets; errors', sum('error' in r for r in D), '| counted again from labels', seen, 'different', bad, '| not possible here (32 sets are not on the laptop; laptop copy lacks small classes):', sorted(set(short)))
ci = lambda d: '%.3f (%.3f to %.3f)' % (np.mean(d), *np.quantile(np.array(d)[g.integers(0, len(d), (9999, len(d)))].mean(1), [.025, .975]))
M = ('tabclust', 'tabclust told k', 'tabk+kmeans', 'tabk+mixture', 'tabk+ward')
for part, name in (('B', '32 sets'), ('R', '9 real sets'), ('T', 'made-up, 200')):
    for two in (False, True):
        V = [r for r, a in rows if r['part'] == part and 'ar' in r and (not two or 2 <= max(r['k']) <= 10)]
        if not V: continue
        print(f'\n{name}{", only 2 to 10 true groups" if two else ""}: {len(V)} sets'); print('  EX11 judge        ', ci([J[part, r['name'], r['i']]['ar'] for r in V]))
        for m in M: v = [(r['ar'][m], J[part, r['name'], r['i']]['ar']) for r in V if r['ar'].get(m) is not None]; v and print(f'  {m:18s}', ci([a for a, _ in v]), '| minus judge', ci([a - b for a, b in v]), '| sets', len(v), '| solved', sum(a >= .95 for a, _ in v))
        print('  right number: tabclust', sum(r['said'].get('tabclust') in r['k'] for r in V), 'tabk', sum(r['said'].get('tabk') in r['k'] for r in V), 'judge', sum(J[part, r['name'], r['i']]['groups'] in r['k'] for r in V))
print('\nby family (all sets; then 2 to 10 groups only): tabclust, tabk best partner, judge')
for f in W.FAMILIES:
    V = [r for r, a in rows if r['part'] == 'T' and r['name'] == f and 'ar' in r]; S = [r for r in V if 2 <= max(r['k']) <= 10]; q = lambda V: ' '.join('%.2f' % np.mean(x) for x in ([r['ar'].get('tabclust', 0) for r in V], [max(v for m, v in r['ar'].items() if m.startswith('tabk')) for r in V], [J['T', f, r['i']]['ar'] for r in V])); print(f'{f:8s} {len(V):3d}  {q(V)}   | {len(S):3d}  {q(S)}')
for p in 'RB': print('\n' + '\n'.join(f"{r['name']:16s} n {r['n']:5d} true {r['k']} said {r['said']} | " + ' '.join(f'{m} {v:.2f}' for m, v in r['ar'].items() if v is not None) + f" | judge {J[p, r['name'], 0]['ar']:.2f}" for r, a in rows if r['part'] == p and 'ar' in r))
