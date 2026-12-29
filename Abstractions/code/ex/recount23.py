"""EX23 read by the rule fixed before the run (log, EX23).   recount23.py <ex23-0.json> <ex23-1.json>"""
import json, sys, numpy as np, ex18
J = [json.load(open(p)) for p in sys.argv[1:3]]; R = [r for j in J for r in j['records']]; g = np.random.default_rng(0); H = ('DW', 'SM', 'SL', 'SV', 'SA', 'SAz', 'CM', 'CV', 'CA')
want = sorted((f, i) for f in (*ex18.SHAPES, *ex18.TAB, 'drops') for i in range(60)); wrong = [q for j in J for q, c in j['chosen'].items() if set(c['kinds']) != set((*ex18.SHAPES, *ex18.TAB)) - set(q.split('+'))]
why = [t for t, ok in (('not finished', all(j['finished'] for j in J)), ('not at scale 1', all(j['scale'] >= 1 and j['trees'] == 100 for j in J)), ('halves', [j['half'] for j in J] == [0, 1]), (f'{len(R)} sets of {len(want)}', sorted((r['name'], r['i']) for r in R) == want), (f'practice {wrong}', not wrong)) if not ok]
def d(a, b, S): v = np.array([r[a] - r[b] for r in S]); q = v[g.integers(0, len(v), (4000, len(v)))].mean(1); return v.mean(), *np.quantile(q, [.025, .975])
say = lambda c: '%+.3f (%+.3f to %+.3f)' % tuple(c); m = lambda S, h: float(np.mean([r[h] for r in S])); of = lambda *w: [r for r in R if r['name'] in w]
G = {'all': R, 'shapes': of(*ex18.SHAPES), 'rings + curves': of('rings', 'curves'), 'tables': of(*ex18.TAB), 'drops': of('drops'), 'one group': [r for r in R if r['k'][0] == 1], 'several groups': [r for r in R if r['k'][0] > 1]}
for t, S in G.items():
    if S: print(f'{t:15s} {len(S):4d}', *(f'{h} {m(S, h):.3f}' for h in (*H, 'best')), '\n      suggest-DW', say(d('SA', 'DW', S)), '| suggest-force', say(d('SA', 'CA', S)), '| suggest-other set\'s signals', say(d('SA', 'SAz', S)), '| magnets: suggest-DW', say(d('SM', 'DW', S)), 'suggest-force', say(d('SM', 'CM', S)), '| ladder: suggest-DW', say(d('SL', 'DW', S)), '| votes: suggest-DW', say(d('SV', 'DW', S)), 'suggest-force', say(d('SV', 'CV', S)))
for f in dict.fromkeys(r['name'] for r in R): S = of(f); print(f'   {f:8s}', *(f'{h} {m(S, h):.2f}' for h in ('DW', 'SM', 'SL', 'SV', 'SA', 'CA', 'best')))
for j, h in enumerate(('eigengap', 'hdbscan', 'bic', 'ladder')): e = np.array([r['said'][j] in r['k'] for r in R]); q = np.array([r['k'][0] == 1 for r in R]); print(f'   vote of {h:9s} right number: all {e.mean():.2f}, one group {e[q].mean():.2f}, several {e[~q].mean():.2f}')
print('   judge DW right number: %.2f' % np.mean([r['DW_groups'] in r['k'] for r in R]))
t = [r for r in R if r['SA_chosen'] != r['DW_chosen']]; print('choices turned:', len(t), 'of', len(R), '| better', sum(r['SA'] > r['DW'] + .01 for r in t), 'worse', sum(r['SA'] < r['DW'] - .01 for r in t), '| judge\'s lead where turned %.3f, all %.3f; doubt where turned %.3f, all %.3f (medians)' % (*(np.median([r[h] for r in t]) if t else 0 for h in ('lead',)), np.median([r['lead'] for r in R]), np.median([r['doubt'] for r in t]) if t else 0, np.median([r['doubt'] for r in R])))
print('chosen on practice:'); [print('  ', q, {h: c[h] for h in 'MLVA'}, 'right side (AUC)', c['side'], 'lead', c['lead'], 'doubt', c['doubt']) for j in J for q, c in j['chosen'].items()]
for h in ('DW', 'SA', 'CA'):
    c = dict(many=0., few=0., cut=0.)
    for r in R: k = r[h + '_groups']; c['many' if k > max(r['k']) else 'few' if k < min(r['k']) else 'cut'] += (r['best'] - r[h]) / len(R)
    print('loss by cause', h, {k: round(v, 3) for k, v in c.items()})
if why: print('\nNOT VALID, no decision:', '; '.join(why))
else:
    a = d('SA', 'DW', R); part = {t_: d('SA', 'DW', G[t_]) for t_ in ('shapes', 'tables', 'drops', 'one group', 'several groups')}; harm = [t_ for t_, v in part.items() if v[2] < 0] + [t_ for t_ in ('one group', 'several groups') if part[t_][0] < -.01]
    print('\nX1 suggest-DW +.002 to +.015', bool(.002 <= a[0] <= .015), '| X2 suggest-force above 0', bool(d('SA', 'CA', R)[0] > 0), '| X3 magnets suggested, rings + curves at least +.02', bool(d('SM', 'DW', G['rings + curves'])[0] >= .02), '| X4 one-group and several-group sets not below -.005', bool(min(part['one group'][0], part['several groups'][0]) >= -.005), '| X5 under 15% of choices turned', bool(len(t) < .15 * len(R)), '| X6 votes suggested at least as good as magnets and as the ladder', bool(d('SV', 'SM', R)[0] >= 0 and d('SV', 'SL', R)[0] >= 0))
    print('harmed parts:', harm or 'none', '\nTHE GUIDED JUDGE', 'GOES ON' if a[1] > 0 and d('SA', 'SAz', R)[1] > 0 and not harm else 'IS NOT SHOWN TO HELP', '| SUGGEST AGAINST FORCE:', (lambda v: 'suggest is better' if v[1] > 0 else 'force is better' if v[2] < 0 else 'not decided')(d('SA', 'CA', R)), '| never a pass')
