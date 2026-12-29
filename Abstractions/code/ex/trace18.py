"""Where does judge D still lose, and what did practice on tables change? From EX18's saved picks only.   trace18.py"""
import json, numpy as np
R = [r for h in (0, 1) for r in json.load(open(f'results/ex18/kaggle-ex18-{h}.json'))['records']]; g = np.random.default_rng(0)
def ci(v): v = np.asarray(v, float); q = v[g.integers(0, len(v), (4000, len(v)))].mean(1); return '%+.3f (%+.3f to %+.3f)' % (v.mean(), *np.quantile(q, [.025, .975]))
kind = lambda r, h: 'one group split' if r['k'][0] == 1 and r[h + '_groups'] > 1 else 'several called one' if r['k'][0] > 1 and r[h + '_groups'] == 1 else 'too many' if r[h + '_groups'] > max(r['k']) else 'too few' if r[h + '_groups'] < min(r['k']) else 'right number'
C = ('one group split', 'several called one', 'too many', 'too few', 'right number'); T = ('bent', 'overlap', 'long', 'skewed', 'steps')
for t, S in (('all', R), ('shapes', [r for r in R if r['name'] not in T + ('drops',)]), ('tables', [r for r in R if r['name'] in T])):
    print(t, len(S)); [print(f'   {h:3s}', {c: (sum(kind(r, h) == c for r in S), round(sum(r['best'] - r[h] for r in S if kind(r, h) == c) / len(S), 3)) for c in C}) for h in ('A', 'BD', 'D', 'E')]
print('D loss by kind of data (share of all loss, too-many part):'); tot = sum(r['best'] - r['D'] for r in R)
for f in sorted({r['name'] for r in R}, key=lambda f: -sum(r['best'] - r['D'] for r in R if r['name'] == f)): S = [r for r in R if r['name'] == f]; print(f"   {f:8s} loss {np.mean([r['best'] - r['D'] for r in S]):.3f} share {sum(r['best'] - r['D'] for r in S) / tot:.2f} too many {np.mean([(r['best'] - r['D']) * (kind(r, 'D') in ('too many', 'one group split')) for r in S]):.3f} | E-D {np.mean([r['E'] - r['D'] for r in S]):+.3f}")
S = [r for r in R if kind(r, 'D') == 'too many']; q = np.array([r['D_groups'] / max(r['k']) for r in S]); print('too many: groups given / true, quartiles', np.quantile(q, [.25, .5, .75]).round(2), '| off by exactly one', np.mean([r['D_groups'] - max(r['k']) == 1 for r in S]).round(2), 'AR lost there', round(float(np.mean([r['best'] - r['D'] for r in S])), 3))
print('E-D on all', ci([r['E'] - r['D'] for r in R]), '| without drops', ci([r['E'] - r['D'] for r in R if r['name'] != 'drops']))
