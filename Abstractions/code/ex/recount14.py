"""EX14 against its threshold and predictions, written before any result was fetched.   recount14.py <ex14.json> <ex14-table.npz>
(1) every choice looked up again in the table; (2) threshold and predictions with 95% intervals; (3) P6: forest trained again without the path measure, small copy (a third of the training sets, 40 trees), rings and curves left out in turn."""
import json, sys, time, numpy as np
from sklearn.ensemble import ExtraTreesRegressor
J = json.load(open(sys.argv[1])); Z = dict(np.load(sys.argv[2])); at = np.r_[0, np.cumsum(Z['rows'])]; col = Z['columns'].tolist(); S = [s.split('|') for s in Z['sets']]; F, ar, names = Z['F'], Z['ar'], Z['names']; T = {(s[0], s[1], int(s[2])): i for i, s in enumerate(S)}; R = J['records']; bad = 0; g = np.random.default_rng(0)
for r in R: i = T[r['part'], r['name'], r['i']]; a = at[i]; N = names[a:at[i + 1]].tolist(); bad += abs(ar[a + N.index(r['chosen'])] - r['ar']) > 1e-4 or abs(ar[a:at[i + 1]].max() - r['best']) > 1e-4 or abs(Z['hdb'][i] - r['hdb']) > 1e-4
print('sets', len(T), 'choices', len(R), 'different', bad, 'errors', len(J['errors']))
ci = lambda v: '%.3f (%.3f to %.3f)' % (np.mean(v), *np.quantile(np.array(v, float)[g.integers(0, len(v), (4000, len(v)))].mean(1), [.025, .975]))
m = lambda v, k='ar': float(np.mean([r[k] for r in v]))
O = {(r['part'], r['name'], r['i']): r for r in json.load(open('results/ex/kaggle-ex11.json'))['records']}; L = [r for r in R if r['how'] == 'left out']; fam = sorted({r['name'] for r in L}); old = {f: np.mean([r['ar'] for r in O.values() if r['part'] == 'T' and r['name'] == f]) for f in fam}
print('\nLEFT OUT', ci([r['ar'] for r in L]), '| minus HDBSCAN', ci([r['ar'] - r['hdb'] for r in L]), '| silhouette %.3f path %.3f ceiling %.3f | at .85 or more %.0f%%' % (m(L, 'sil'), m(L, 'path'), m(L, 'best'), 100 * np.mean([r['ar'] >= .85 for r in L])))
print('family: judge (95%), EX11 (other draws), change, hdbscan, ceiling | one group: right of | several: said one, too few, right, too many')
for f in fam:
    v = [r for r in L if r['name'] == f]; o = [r for r in v if r['k'] == [1]]; q = [r for r in v if r['k'] != [1]]; print(f"{f:8s} {ci([r['ar'] for r in v])} {old[f]:.3f} {m(v) - old[f]:+.3f} {m(v, 'hdb'):.3f} {m(v, 'best'):.3f} | {sum(r['groups'] == 1 for r in o)} of {len(o)} | {sum(r['groups'] == 1 for r in q)} {sum(1 < r['groups'] < r['k'][0] for r in q)} {sum(r['groups'] == r['k'][0] for r in q)} {sum(r['groups'] > r['k'][0] for r in q)}")
low = min(fam, key=lambda f: m([r for r in L if r['name'] == f])); a, b = m(L), m(L) - m(L, 'hdb'); c = m([r for r in L if r['name'] == low]); print(f"\nTHRESHOLD left out >= .80: {a:.3f} {a >= .8} | HDBSCAN + .10: {b:.3f} {b >= .1} | no family below .60: {low} {c:.3f} {c >= .6} -> {'PASSED' if a >= .8 and b >= .1 and c >= .6 else 'NOT PASSED'}")
for p, t in (('B', '32 sets'), ('R', '9 real sets'), ('E', 'empty')):
    v = [r for r in R if r['part'] == p]; both = [r for r in v if (p, r['name'], r['i']) in O]; print(f"\n{t}: {len(v)} judge {ci([r['ar'] for r in v])} solved {sum(r['ar'] >= .95 for r in v)} hdbscan {m(v, 'hdb'):.3f} ceiling {m(v, 'best'):.3f}", '| minus EX11, same sets', ci([r['ar'] - O[p, r['name'], r['i']]['ar'] for r in both]) if both else '')
    if p != 'E': print('\n'.join(f"  {r['name']:16s} true {str(r['k']):8s} said {r['groups']:3d} {r['chosen']:14s} AR {r['ar']:.2f} EX11 {O[p, r['name'], r['i']]['ar'] if (p, r['name'], r['i']) in O else float('nan'):.2f} hdb {r['hdb']:.2f} ceiling {r['best']:.2f}" for r in sorted(v, key=lambda r: r['ar'])))
print('\nmost used', [(c, round(v, 3)) for v, c in J['important'][:15]])
if len(L) > 500:
    t = time.time(); drop = [c for c, n in enumerate(col) if 'path' in n]; X = {}; r = np.random.default_rng(1); print('P6 drops', [col[c] for c in drop])
    for f in ('rings', 'curves'):
        I = [i for i, s in enumerate(S) if s[0] == 'T' and s[1] != f and r.random() < 1 / 3]; q = np.concatenate([np.arange(at[i], at[i + 1]) for i in I]); w = np.concatenate([np.full(Z['rows'][i], 1 / Z['rows'][i]) for i in I]); H = [i for i, s in enumerate(S) if s[0] == 'T' and s[1] == f]
        for v, c in (('with', list(range(len(col)))), ('without', [c for c in range(len(col)) if c not in drop])):
            k = ExtraTreesRegressor(40, min_samples_leaf=5, max_features=.4, n_jobs=2, random_state=0).fit(F[q][:, c], ar[q], sample_weight=w); X[f, v] = [float(ar[at[i] + int(np.argmax(k.predict(F[at[i]:at[i + 1]][:, c])))]) for i in H]
        print(f, 'with %.3f without %.3f' % (np.mean(X[f, 'with']), np.mean(X[f, 'without'])), '%.0f s' % (time.time() - t), flush=True)
    print('P6: loss without the path measure, at least .03:', ci(np.r_[X['rings', 'with'], X['curves', 'with']] - np.r_[X['rings', 'without'], X['curves', 'without']]))
