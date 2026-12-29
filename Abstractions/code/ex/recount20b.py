"""EX20 read by the rule of card C42, section 5, written before the run.   recount20b.py <ex20b-0.json> <ex20b-1.json>"""
import json, sys, numpy as np, ex18
J = [json.load(open(p)) for p in sys.argv[1:3]]; R = [r for j in J for r in j['records']]; H = ('D', 'DW'); g = np.random.default_rng(0); O = {(r['name'], r['i']): r for h in (0, 1) for r in json.load(open(f'results/ex18/kaggle-ex18-{h}.json'))['records']}
for r in R: r.update({h + '_all': r[h] for h in H}); r.update({h: float(np.mean(r[h])) for h in H})
same = np.mean([r['D_chosen'][0] == O[r['name'], r['i']]['D_chosen'] for r in R if (r['name'], r['i']) in O]); plan = len(O) + 60; cats = [r for r in R if r['name'].startswith('cat-')]
wrong = [q for j in J for q, (n, L) in j['used'].items() if set(L) & set(q.split(' ')[0].split('+')) or any(k.startswith('cat-') for k in L)]
why = [t for t, ok in (('not finished', all(j['finished'] for j in J)), ('not at scale 1', all(j['scale'] >= 1 and j['trees'] == 100 for j in J)), ('halves or scaling differ', [j['half'] for j in J] == [0, 1] and J[0]['way'] == J[1]['way']), (f'{len(R)} sets, planned {plan}', len(R) == len({(r['name'], r['i']) for r in R}) == plan), (f'D picks as in EX18 on only {same:.3f}', same > .97), (f'wrong practice {wrong}', not wrong), ('not three seeds', all(len(r[h + '_all']) == 3 for r in R for h in H))) if not ok]
def d(a, b, S): v = np.array([r[a] - r[b] for r in S]); q = v[g.integers(0, len(v), (4000, len(v)))].mean(1); return v.mean(), *np.quantile(q, [.025, .975])
say = lambda c: '%+.3f (%+.3f to %+.3f)' % tuple(c); G = {'all': R, 'EX18 960': [r for r in R if r not in cats], 'shapes': [r for r in R if r['name'] in ex18.SHAPES], 'tables without steps': [r for r in R if r['name'] in ex18.TAB and r['name'] != 'steps'], 'steps': [r for r in R if r['name'] == 'steps'], 'cat': cats, 'drops': [r for r in R if r['name'] == 'drops'], 'one group': [r for r in R if r['k'][0] == 1]}
print('scaling', J[0]['way'], '| D as in EX18 on', round(float(same), 3))
for t, S in G.items():
    if S: print(f'{t:20s} {len(S):4d}', *(f'{h} {np.mean([r[h] for r in S]):.3f}' for h in H), '| best now %.3f, new scaling %.3f' % (np.mean([r['best0'] for r in S]), np.mean([r['best1'] for r in S])), '| DW-D', say(d('DW', 'D', S)))
print('luck of the forest: mean AR per seed', {h: [round(float(np.mean([r[h + '_all'][s] for r in R])), 4) for s in range(len(R[0][h + '_all']))] for h in H})
for h in H:
    c = dict(many=0., few=0., cut=0.)
    for r in R:
        for v, k in zip(r[h + '_all'], r[h + '_groups']): c['many' if k > max(r['k']) else 'few' if k < min(r['k']) else 'cut'] += (r['best0' if h == 'D' else 'best1'] - v) / len(R) / len(r[h + '_all'])
    print('loss by cause', h, {k: round(v, 3) for k, v in c.items()})
if why: print('\nNOT VALID, no decision:', '; '.join(why))
else:
    ok = {h: d(h, 'D', R)[1] > 0 and all(d(h, 'D', G[t])[0] >= -.01 for t in ('shapes', 'drops', 'one group')) for h in ('DW',)}; a, b = d('DW', 'D', R)[0], d('DW', 'D', G['steps'])[0]; small = {t: d('DW', 'D', G[t])[0] for t in ('shapes', 'tables without steps', 'drops')}
    print('\nP1 all at least +.03', bool(a >= .03), '| P2 steps at least +.30', bool(b >= .30), '| P3 shapes, other tables, drops within .01', bool(all(abs(v) <= .01 for v in small.values())), '| P4 one-group sets not worse', bool(d('DW', 'D', G['one group'])[0] >= 0)); print('beats D with the floors:', bool(ok['DW'])); print('TO THE LONG RUN:', 'DW' if ok['DW'] else 'D', '| never a pass')
