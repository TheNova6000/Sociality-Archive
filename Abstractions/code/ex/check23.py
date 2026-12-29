"""EX23, looked at after the result: is the ladder's gain solid?   check23.py   (saved picks only)"""
import json, numpy as np
R = [r for h in (0, 1) for r in json.load(open(f'results/ex23/kaggle-ex23-{h}.json'))['records']]; A = {(r['name'], r['i']): r for h in (0, 1) for r in json.load(open(f'results/ex22/kaggle-ex22-{h}.json'))['records']}; B = {(r['name'], r['i']): r for h in range(4) for r in json.load(open(f'results/ex21/kaggle-ex21-{h}.json'))['records'] if r['part'] == 'T'}; g = np.random.default_rng(0)
for r in R: q = r['name'], r['i']; r['DW22'] = A[q]['DW vote'][0]; r['DW21'] = float(np.mean(B[q]['DW']))
def ci(v): v = np.asarray(v, float); b = v[g.integers(0, len(v), (10000, len(v)))].mean(1); return '%+.3f (%+.3f to %+.3f)' % (v.mean(), *np.quantile(b, [.025, .975]))
m = lambda h, S=R: float(np.mean([r[h] for r in S])); print('DW three times on the same 960 sets: EX21 (150 practice sets a kind) %.3f, EX22 %.3f, EX23 %.3f | SL %.3f' % (m('DW21'), m('DW22'), m('DW'), m('SL')))
for h in ('DW', 'DW22', 'DW21'): print(f'ladder suggested minus {h}: all', ci([r['SL'] - r[h] for r in R]), '| without drops', ci([r['SL'] - r[h] for r in R if r['name'] != 'drops']), '| several groups', ci([r['SL'] - r[h] for r in R if r['k'][0] > 1]))
K = sorted({r['name'] for r in R}); D = {f: np.array([r['SL'] - r['DW'] for r in R if r['name'] == f]) for f in K}; b = [np.mean([D[f][g.integers(0, 60, 60)].mean() for f in g.choice(K, len(K))]) for _ in range(10000)]; print('drawing kinds as well as sets: %+.3f (%+.3f to %+.3f) | kinds better %d, worse %d of %d' % (np.mean(b), *np.quantile(b, [.025, .975]), sum(D[f].mean() > .002 for f in K), sum(D[f].mean() < -.002 for f in K), len(K))); print('99%% interval for four arms looked at: %+.4f to %+.4f' % tuple(np.quantile([np.mean(np.concatenate(list(D.values()))[g.integers(0, 960, 960)]) for _ in range(10000)], [.00625, .99375])))
print('ladder minus the combined choice', ci([r['SL'] - r['SA'] for r in R])); t = [r for r in R if r['SL_chosen'] != r['DW_chosen']]; print('ladder turned', len(t), 'better', sum(r['SL'] > r['DW'] + .01 for r in t), 'worse', sum(r['SL'] < r['DW'] - .01 for r in t), '| of the gain, from one-group sets', round(sum(r['SL'] - r['DW'] for r in R if r['k'][0] == 1) / sum(r['SL'] - r['DW'] for r in R), 2))
def cause(h):
    c = dict(many=0., few=0., cut=0.)
    for r in R: k = r[h + '_groups']; c['many' if k > max(r['k']) else 'few' if k < min(r['k']) else 'cut'] += (r['best'] - r[h]) / 960
    return {k: round(v, 3) for k, v in c.items()}
print('loss by cause DW', cause('DW'), 'ladder', cause('SL'))
