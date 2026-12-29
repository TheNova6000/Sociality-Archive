"""EX22 read by the rule fixed before the run (log, EX22).   recount22.py <ex22-0.json> <ex22-1.json>"""
import json, sys, numpy as np, ex18
J = [json.load(open(p)) for p in sys.argv[1:3]]; R = [r for j in J for r in j['records']]; H = ('DW', 'DWM', 'DWMs'); g = np.random.default_rng(0)
for r in R: r.update({h: r[h + ' vote'][0] for h in H}, **{h + '1': float(np.mean(r[h + ' one'])) for h in H})
want = sorted((f, i) for f in (*ex18.SHAPES, *ex18.TAB, 'drops') for i in range(60)); wrong = [q for j in J for q, (n, L) in j['used'].items() if set(L) != set((*ex18.SHAPES, *ex18.TAB)) - set(q.split('+'))]; few = sum(len(r['DW one']) != 3 for r in R)
why = [t for t, ok in (('not finished', all(j['finished'] for j in J)), ('not at scale 1', all(j['scale'] >= 1 and j['trees'] == 100 for j in J)), ('halves', [j['half'] for j in J] == [0, 1]), (f'{len(R)} sets of {len(want)}', sorted((r['name'], r['i']) for r in R) == want), (f'practice {wrong}', not wrong), ('forests', not few)) if not ok]
def d(a, b, S): v = np.array([r[a] - r[b] for r in S]); q = v[g.integers(0, len(v), (4000, len(v)))].mean(1); return v.mean(), *np.quantile(q, [.025, .975])
say = lambda c: '%+.3f (%+.3f to %+.3f)' % tuple(c); m = lambda S, h: float(np.mean([r[h] for r in S])); of = lambda *w: [r for r in R if r['name'] in w]
G = {'all': R, 'shapes': of(*ex18.SHAPES), 'rings + curves': of('rings', 'curves'), 'tables': of(*ex18.TAB), 'drops': of('drops'), 'one group': [r for r in R if r['k'][0] == 1], 'several groups': [r for r in R if r['k'][0] > 1]}
print('answers whose number of groups moved:', [j['moved'] for j in J])
for t, S in G.items():
    if S: print(f'{t:15s} {len(S):4d}', *(f'{h} {m(S, h):.3f}' for h in (*H, 'best')), '| DWM-DW', say(d('DWM', 'DW', S)), '| DWM-shuffled', say(d('DWM', 'DWMs', S)), '| vote-one forest (DW)', say(d('DW', 'DW1', S)))
for f in dict.fromkeys(r['name'] for r in R): S = of(f); print(f'   {f:8s}', *(f'{h} {m(S, h):.2f}' for h in (*H, 'best')))
for h in ('DW', 'DWM'):
    c = dict(many=0., few=0., cut=0.)
    for r in R: k = r[h + ' vote_groups'][0]; c['many' if k > max(r['k']) else 'few' if k < min(r['k']) else 'cut'] += (r['best'] - r[h]) / len(R)
    print('loss by cause', h, {k: round(v, 3) for k, v in c.items()})
if why: print('\nNOT VALID, no decision:', '; '.join(why))
else:
    a = d('DWM', 'DW', R); v = d('DW', 'DW1', R); print('\nV1 vote-one between +.003 and +.015', bool(.003 <= v[0] <= .015), '| V2 rings + curves at least +.05', bool(d('DWM', 'DW', G['rings + curves'])[0] >= .05), '| V3 one-group sets not below -.01', bool(d('DWM', 'DW', G['one group'])[0] >= -.01), '| V4 all +.005 to +.020', bool(.005 <= a[0] <= .020), '| V5 tables within .01', bool(abs(d('DWM', 'DW', G['tables'])[0]) <= .01))
    go = a[1] > 0 and d('DWM', 'DWMs', R)[1] > 0 and all(d('DWM', 'DW', G[t])[0] >= -.01 for t in ('shapes', 'drops', 'one group', 'tables')); print('MAGNETS', 'GO ON' if go else 'STAY OUT', '| FORESTS VOTE TOGETHER', 'ADOPTED' if v[1] > 0 else 'NOT SHOWN TO HELP', '| never a pass')
