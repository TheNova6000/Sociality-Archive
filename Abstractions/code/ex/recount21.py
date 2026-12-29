"""EX21 read by rules fixed before the run (log, EX21).   recount21.py <ex21-0.json> ... <ex21-3.json>
Fresh sets decide. The development and real sets are reported, never part of the verdict. Real sets: plain accuracy on classes of 10 or more members, AR and "one group" always beside it."""
import json, sys, numpy as np, ex18
from accuracy import acc
from sklearn.metrics import adjusted_rand_score
J = [json.load(open(f)) for f in sys.argv[1:5]]; R = [r for j in J for r in j['records']]; H = ('A', 'D', 'DW'); g = np.random.default_rng(0)
for r in R: r.update({h + '_all': r[h] for h in H}); r.update({h: float(np.mean(r[h])) for h in H})
N = [r for r in R if r['part'] == 'T']; want = sorted((f, i) for f in (*ex18.SHAPES, *ex18.TAB, 'drops') for i in range(60)); count = {p: sum(r['part'] == p for r in R) for p in 'BRE'}
wrong = [q for j in J for q, (n, L) in j['used'].items() if set(L) != (set(ex18.SHAPES) | (set() if q.endswith(' A') else set(ex18.TAB))) - set(q.split(' ')[0].split('+'))]
why = [t for t, ok in (('not finished', all(j['finished'] for j in J)), ('not at scale 1', all(j['scale'] >= 1 and j['trees'] == 100 for j in J)), ('quarters', sorted(j['quarter'] for j in J) == [0, 1, 2, 3]), (f'fresh sets {len(N)} of {len(want)}', sorted((r['name'], r['i']) for r in N) == want), (f'development, real, empty {count}', count == dict(B=32, R=9, E=35)), (f'wrong practice {wrong}', not wrong), ('forests', all(len(r['A_all']) == 1 and len(r['D_all']) == len(r['DW_all']) == 3 for r in R))) if not ok]
def d(a, b, S): v = np.array([r[a] - r[b] for r in S]); q = v[g.integers(0, len(v), (4000, len(v)))].mean(1); return v.mean(), *np.quantile(q, [.025, .975])
say = lambda c: '%+.3f (%+.3f to %+.3f)' % tuple(c); m = lambda S, h: float(np.mean([r[h] for r in S])); G = {'all': N, 'shapes': [r for r in N if r['name'] in ex18.SHAPES], 'tables': [r for r in N if r['name'] in ex18.TAB], 'tables without steps': [r for r in N if r['name'] in ex18.TAB and r['name'] != 'steps'], 'drops': [r for r in N if r['name'] == 'drops'], 'one group': [r for r in N if r['k'][0] == 1]}
print('FRESH made-up sets, every kind unseen in practice')
for t, S in G.items():
    if S: print(f'  {t:20s} {len(S):4d}', *(f'{h} {m(S, h):.3f}' for h in (*H, 'best0', 'best1')), '| DW-D', say(d('DW', 'D', S)), '| DW-A', say(d('DW', 'A', S)))
for f in dict.fromkeys(r['name'] for r in N): S = [r for r in N if r['name'] == f]; print(f'    {f:8s}', *(f'{h} {m(S, h):.2f}' for h in (*H, 'best1')))
for h in ('D', 'DW'):
    c = dict(many=0., few=0., cut=0.)
    for r in N:
        for v, k in zip(r[h + '_all'], r[h + '_groups']): c['many' if k > max(r['k']) else 'few' if k < min(r['k']) else 'cut'] += (r['best1' if h == 'DW' else 'best0'] - v) / len(N) / 3
    print('  loss by cause', h, {k: round(v, 3) for k, v in c.items()})
B = [r for r in R if r['part'] == 'B']
if B: print(f'32 DEVELOPMENT sets, AR (used many times: a development figure)', *(f'{h} {m(B, h):.3f} solved {sum(r[h] >= .95 for r in B)}' for h in H), f"| best possible {m(B, 'best1'):.3f} | with category columns {sum(r['categories'] for r in B)} | DW-A", say(d('DW', 'A', B)))
E = [r for r in R if r['part'] == 'E']
if E: print('35 empty sets, false groups:', {h: round(sum(np.mean([k > 1 for k in r[h + '_groups']]) for r in E), 1) for h in H})
S = [r for r in R if r['part'] == 'R']
if S:
    print('NINE REAL sets, plain accuracy (AR beside it)')
    for r in S:
        y = np.array(r['truth']); n = {v: (y == v).sum() for v in set(y)}; ok = np.array([n[v] >= 10 for v in y]); r['one'] = float(np.bincount(np.unique(y[ok], return_inverse=True)[1]).max() / ok.sum())
        for h in H: L = [np.array(l)[ok] for l in r[h + '_labels']]; r[h + '_acc'] = float(np.mean([acc(y[ok], l) for l in L])); r[h + '_ar10'] = float(np.mean([adjusted_rand_score(y[ok], l) for l in L]))
        print(f"  {r['name']:10s}", *(f"{h} {r[h + '_acc']:.3f} ({r[h + '_ar10']:.3f})" for h in H), f"one group {r['one']:.3f}", 'has category columns' if r['categories'] else '')
    print('  MEAN      ', *(f"{h} plain accuracy {m(S, h + '_acc'):.3f}, AR {m(S, h + '_ar10'):.3f} |" for h in H), f"one group {m(S, 'one'):.3f} | k-means + silhouette .703, AR .536 (accuracy.py, 2026-12-23)")
if why: print('\nNOT VALID, no verdict:', '; '.join(why))
else: a = dict(all=d('DW', 'D', N)[1] > 0, shapes=d('DW', 'D', G['shapes'])[0] >= -.01, drops=d('DW', 'D', G['drops'])[0] >= -.01, one_group=d('DW', 'D', G['one group'])[0] >= -.01); b = dict(tables=d('DW', 'A', G['tables'])[0] >= .04, shapes=d('DW', 'A', G['shapes'])[0] >= -.01, drops=d('DW', 'A', G['drops'])[0] >= -.01, all=d('DW', 'A', N)[1] > 0); show = lambda q: {k: bool(v) for k, v in q.items()}; print('\nDW against D:', show(a), 'PASS' if all(a.values()) else 'FAIL', '\nDW against A (threshold of EX18\'s log):', show(b), 'PASS' if all(b.values()) else 'FAIL')
