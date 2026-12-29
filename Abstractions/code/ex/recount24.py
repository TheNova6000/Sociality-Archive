"""EX24 read by rules fixed before the run (log, EX24).   recount24.py <ex24-0.json> ... <ex24-3.json>
The 960 new sets decide. The development and real sets are reported, never part of the verdict. Real sets: plain accuracy on classes of 10 or more members, AR and "one group" beside it."""
import json, sys, numpy as np, ex18
from accuracy import acc
from sklearn.metrics import adjusted_rand_score
J = [json.load(open(f)) for f in sys.argv[1:5]]; R = [r for j in J for r in j['records']]; H = ('DW', 'SL', 'CL'); g = np.random.default_rng(0); D = J[0]['draws']
for r in R: r.update({h + '_all': r[h] for h in H}); r.update({h: float(np.mean(r[h])) for h in H})
N = [r for r in R if r['part'] == 'T']; want = sorted((f, i) for f in (*ex18.SHAPES, *ex18.TAB, 'drops') for i in range(60)); count = {p: sum(r['part'] == p for r in R) for p in 'BRE'}; wrong = [q for j in J for q, c in j['chosen'].items() if set(c['kinds']) != set((*ex18.SHAPES, *ex18.TAB)) - set(q.split('+')) or c['practice'] != 150 * len(c['kinds'])]
why = [t for t, ok in (('not finished', all(j['finished'] for j in J)), ('not at scale 1', all(j['scale'] >= 1 and j['trees'] == 100 and j['draws'] == 4 for j in J)), ('quarters', sorted(j['quarter'] for j in J) == [0, 1, 2, 3]), (f'new sets {len(N)}', sorted((r['name'], r['i']) for r in N) == want), (f'other sets {count}', count == dict(B=32, R=9, E=35)), (f'practice {wrong}', not wrong), ('draws', all(len(r[h + '_all']) == D for r in R for h in H))) if not ok]
def d(a, b, S): v = np.array([r[a] - r[b] for r in S]); q = v[g.integers(0, len(v), (10000, len(v)))].mean(1); return v.mean(), *np.quantile(q, [.025, .975])
say = lambda c: '%+.3f (%+.3f to %+.3f)' % tuple(c); m = lambda S, h: float(np.mean([r[h] for r in S])); of = lambda *w: [r for r in N if r['name'] in w]
G = {'all': N, 'shapes': of(*ex18.SHAPES), 'rings + curves': of('rings', 'curves'), 'tables': of(*ex18.TAB), 'drops': of('drops'), 'one group': [r for r in N if r['k'][0] == 1], 'several groups': [r for r in N if r['k'][0] > 1]}; print('960 NEW sets, every kind unseen in practice, mean of', D, 'draws')
for t, S in G.items():
    if S: print(f'  {t:15s} {len(S):4d}', *(f'{h} {m(S, h):.3f}' for h in (*H, 'best')), '| SL-DW', say(d('SL', 'DW', S)), '| CL-DW', say(d('CL', 'DW', S)), '| SL-CL', say(d('SL', 'CL', S)))
for f in dict.fromkeys(r['name'] for r in N): S = of(f); print(f'    {f:8s}', *(f'{h} {m(S, h):.2f}' for h in (*H, 'best')))
each = {h: [round(float(np.mean([r[h + '_all'][s] for r in N])), 4) for s in range(D)] for h in H}; gain = [round(a - b, 4) for a, b in zip(each['SL'], each['DW'])]; print('draw by draw', each, '| SL-DW', gain)
K = sorted({r['name'] for r in N}); V = {f: np.array([r['SL'] - r['DW'] for r in of(f)]) for f in K}; b = [np.mean([V[f][g.integers(0, len(V[f]), len(V[f]))].mean() for f in g.choice(K, len(K))]) for _ in range(4000)] if N else [0]; print('SL-DW drawing kinds as well: %+.3f to %+.3f' % tuple(np.quantile(b, [.025, .975]))); print('strengths and practice gains', {q: c['strength'] for j in J for q, c in j['chosen'].items()})
print('ladder names the right number on %.2f, judge DW on %.2f' % (np.mean([r['ladder'] in r['k'] for r in N]), np.mean([[k in r['k'] for k in r['DW_groups']] for r in N])))
for h in H:
    c = dict(many=0., few=0., cut=0.)
    for r in N:
        for v, k in zip(r[h + '_all'], r[h + '_groups']): c['many' if k > max(r['k']) else 'few' if k < min(r['k']) else 'cut'] += (r['best'] - v) / len(N) / D
    print('  loss by cause', h, {k: round(v, 3) for k, v in c.items()})
B = [r for r in R if r['part'] == 'B']; E = [r for r in R if r['part'] == 'E']; S = [r for r in R if r['part'] == 'R']
if B: print('32 DEVELOPMENT sets, AR (used many times)', *(f"{h} {m(B, h):.3f} solved {np.mean([[v >= .95 for v in r[h + '_all']] for r in B]) * len(B):.1f}" for h in H), f"| best possible {m(B, 'best'):.3f} | SL-DW", say(d('SL', 'DW', B)))
if E: print('35 empty sets, false groups:', {h: round(sum(np.mean([k > 1 for k in r[h + '_groups']]) for r in E), 1) for h in H})
if S:
    print('NINE REAL sets, plain accuracy (AR beside it)')
    for r in S:
        y = np.array(r['truth']); n = {v: (y == v).sum() for v in set(y)}; ok = np.array([n[v] >= 10 for v in y]); r['one'] = float(np.bincount(np.unique(y[ok], return_inverse=True)[1]).max() / ok.sum())
        for h in H: L = [np.array(l)[ok] for l in r[h + '_labels']]; r[h + '_acc'] = float(np.mean([acc(y[ok], l) for l in L])); r[h + '_ar10'] = float(np.mean([adjusted_rand_score(y[ok], l) for l in L]))
        print(f"  {r['name']:10s}", *(f"{h} {r[h + '_acc']:.3f} ({r[h + '_ar10']:.3f})" for h in H), f"one group {r['one']:.3f}, ladder says {r['ladder']}")
    print('  MEAN      ', *(f"{h} plain accuracy {m(S, h + '_acc'):.3f}, AR {m(S, h + '_ar10'):.3f} |" for h in H), f"one group {m(S, 'one'):.3f} | k-means + silhouette .703, AR .536 (accuracy.py, 2026-12-23)")
if why: print('\nNOT VALID, no verdict:', '; '.join(why))
else:
    a = d('SL', 'DW', N); part = {t: d('SL', 'DW', G[t]) for t in ('shapes', 'tables', 'drops', 'one group', 'several groups')}; harm = [t for t, v in part.items() if v[2] < 0] + [t for t in ('one group', 'several groups') if part[t][0] < -.01]; f = d('SL', 'CL', N)
    print('\nY1 SL-DW +.004 to +.014', bool(.004 <= a[0] <= .014), '| Y2 above 0 in all four draws', bool(min(gain) > 0), '| Y3 one-group sets at least +.010', bool(part['one group'][0] >= .010), '| Y4 several-group sets not below -.003', bool(part['several groups'][0] >= -.003), '| Y5 SL not below CL', bool(f[0] >= 0)); print('harmed parts:', harm or 'none', '\nTHE LADDER AS A SUGGESTION:', 'PASS' if a[1] > 0 and sum(x > 0 for x in gain) >= 3 and not harm else 'FAIL', '| SUGGEST AGAINST COLUMNS:', 'suggest is better' if f[1] > 0 else 'columns are better' if f[2] < 0 else 'not decided')
