"""EX25 read by rules fixed before the run (log, EX25).   recount25.py <ex25-0.json>
Deciding: AR of SL minus AR of k-means with silhouette, over the tables of half A. Everything else is reported."""
import json, sys, numpy as np, ex25names
from accuracy import acc
from sklearn.metrics import adjusted_rand_score as AR
J = json.load(open(sys.argv[1])); T = J['tables']; g = np.random.default_rng(0); A = ex25names.halves()['A']; H = ('SL', 'DW', 'km', 'hdb')
for r in T:
    y = np.array(r['truth']); r['one_acc'] = float(np.unique(y, return_counts=True)[1].max() / len(y)); r['km'] = float(AR(y, r['kmeans'])); r['km_acc'] = float(acc(y, np.array(r['kmeans'])))
    for h in ('SL', 'DW'): L = [np.array(l) for l in r[h + '_labels']]; r['off'] = max(r.get('off', 0), max(abs(AR(y, l) - a) for l, a in zip(L, r[h]))); r[h + '_groups'] = float(np.mean([len(set(l.tolist())) for l in L])); r[h + '_acc'] = float(np.mean([acc(y, l) for l in L])); r[h] = float(np.mean(r[h])); r[h + '_hoped'] = float(np.mean(r[h + '_hoped']))
bad = [q for q in J['left'] if not q[1].endswith(' columns')]; why = [t for t, ok in (('not at scale 1', J['scale'] >= 1 and J['trees'] == 100 and J['draws'] == 4), ('tables', sorted([r['name'] for r in T] + [q[0] for q in J['left']]) == sorted(A)), (f'{len(bad)} tables failed', len(bad) <= .05 * len(A)), ('labels do not fit the scores', max(r['off'] for r in T) < 1e-3)) if not ok]
def d(a, b, S): v = np.array([r[a] - r[b] for r in S]); q = v[g.integers(0, len(v), (10000, len(v)))].mean(1); return v.mean(), *np.quantile(q, [.025, .975])
say = lambda c: '%+.3f (%+.3f to %+.3f)' % tuple(c); m = lambda S, h: float(np.mean([r[h] for r in S]))
print(len(T), 'tables of half A; left out:', J['left'], '| strengths', J['strength'])
def line(t, S):
    if S: print(f'  {t:34s} {len(S):3d}', *(f'{h} {m(S, h):.3f}' for h in (*H, 'best')), '| SL-km', say(d('SL', 'km', S)), '| best-SL', '%+.3f' % (m(S, 'best') - m(S, 'SL')))
print('AR'); line('all', T); line('best listed .5 or more', [r for r in T if r['best'] >= .5]); line('best listed .2 to .5', [r for r in T if .2 <= r['best'] < .5]); line('best listed under .2', [r for r in T if r['best'] < .2]); line('2 classes', [r for r in T if r['k'][0] == 2]); line('3 or more classes', [r for r in T if r['k'][0] > 2]); line('10 columns or fewer', [r for r in T if r['d'] <= 10]); line('over 10 columns', [r for r in T if r['d'] > 10])
print('plain accuracy: SL %.3f DW %.3f k-means + silhouette %.3f everything in one group %.3f' % tuple(m(T, h) for h in ('SL_acc', 'DW_acc', 'km_acc', 'one_acc'))); print('SL-DW', say(d('SL', 'DW', T)), '| SL-hdbscan', say(d('SL', 'hdb', T)))
print('SL says one group on %d tables | too few groups %d, right number %d, too many %d (against the classes)' % (sum(r['SL_groups'] < 1.5 for r in T), *(sum(c) for c in ([r['SL_groups'] < r['k'][0] - .5 for r in T], [abs(r['SL_groups'] - r['k'][0]) <= .5 for r in T], [r['SL_groups'] > r['k'][0] + .5 for r in T])))); print('score the judge hoped for %.3f, got %.3f' % (m(T, 'SL_hoped'), m(T, 'SL')))
for r in sorted(T, key=lambda r: r['SL'] - r['best']): print(f"    {r['name'][:44]:44s} d {r['d']:3d} classes {r['k'][0]:2d} groups {r['SL_groups']:5.1f} | SL {r['SL']:.2f} DW {r['DW']:.2f} km {r['km']:.2f} hdb {r['hdb']:.2f} best {r['best']:.2f} ({r['best_name']})")
if why: print('\nNOT VALID, no verdict:', '; '.join(why))
else:
    c = d('SL', 'km', T); s, b = m(T, 'SL'), m(T, 'best'); print('\nZ1 SL-km -.03 to +.05', bool(-.03 <= c[0] <= .05), '| Z2 best listed .35 to .60', bool(.35 <= b <= .60), '| Z3 best minus SL at least .10', bool(b - s >= .10), '| Z4 hoped for at least .10 more than got', bool(m(T, 'SL_hoped') - s >= .10))
    print('OUTCOME:', 'ABOVE: our practice reaches life-like tables' if c[1] > 0 else 'BELOW k-means with silhouette' if c[2] < 0 else 'LEVEL with k-means with silhouette', '|', 'practice on half A is the next step' if c[1] <= 0 and b - s >= .10 else 'the answers are the limit' if b < .40 or b - s < .10 else 'the choice still loses %.2f' % (b - s))
