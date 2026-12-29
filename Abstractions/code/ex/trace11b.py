"""EX11 error tracing: does the judge cut thin shapes too fine BECAUSE of the agreement measures? Same left-out-family test on the saved table, with and without them. Made-up families only; a third of the training sets, 40 trees (a small copy of the judge).   trace11b.py"""
import json, time, numpy as np
from sklearn.ensemble import ExtraTreesRegressor
Z = dict(np.load('results/ex/kaggle-ex11-table.npz')); at = np.r_[0, np.cumsum(Z['rows'])]; col = Z['columns'].tolist(); F = Z['F']; ar = Z['ar']; k = np.exp(F[:, 0].astype(float)); S = [s.split('|') for s in Z['sets']]
T = [j for j, s in enumerate(S) if s[0] == 'T']; fam = {j: S[j][1] for j in T}; names = sorted(set(fam.values()))
AG = [c for c, n in enumerate(col) if 'agree' in n]; TYPE = [c for c, n in enumerate(col) if n.startswith('is ') and n != 'is one']; V = {'all measures': [], 'no agreement': AG, 'no method name': TYPE}
def rows(J): return np.concatenate([np.arange(at[j], at[j + 1]) for j in J])
O = {v: {} for v in V}; t = time.time(); r = np.random.default_rng(1)
for f in names:
    J = [j for j in T if fam[j] != f and r.random() < 1 / 3]; I = rows(J); w = np.concatenate([np.full(Z['rows'][j], 1 / Z['rows'][j]) for j in J])
    for v, drop in V.items():
        c = [i for i in range(len(col)) if i not in drop]; m = ExtraTreesRegressor(40, min_samples_leaf=5, max_features=.4, n_jobs=2, random_state=0).fit(F[I][:, c], ar[I], sample_weight=w)
        for j in T:
            if fam[j] == f: s = slice(at[j], at[j + 1]); q = int(np.argmax(m.predict(F[s][:, c]))); g = int(np.argmax(ar[s])); a = ar[s]; O[v][j] = (float(a[q]), float(a[g] - a[q]), round(k[s][q]), round(k[s][g]))
    if f == names[0]: print('one family %.0f s' % (time.time() - t), flush=True)
g = np.random.default_rng(0); base = O['all measures']; fine = lambda o, J: sum(o[j][1] > .1 and o[j][2] > o[j][3] and o[j][3] > 1 for j in J)
print('family   ' + '  '.join(f'{v:>22s}' for v in V), '  (mean AR, number cut too fine)')
for f in names + ['all']:
    J = [j for j in T if f in (fam[j], 'all')]; print(f'{f:8s} ' + '  '.join(f'{np.mean([O[v][j][0] for j in J]):16.3f} {fine(O[v], J):5d}' for v in V))
for v in list(V)[1:]:
    for f in ('all', 'rings', 'curves', 'scene'): d = np.array([O[v][j][0] - base[j][0] for j in T if f in (fam[j], 'all')]); b = d[g.integers(0, len(d), (4000, len(d)))].mean(1); print(v, 'minus all measures,', f, '%.3f (%.3f to %.3f)' % (d.mean(), *np.quantile(b, [.025, .975])))
json.dump({v: {'|'.join(S[j][:3]): x for j, x in o.items()} for v, o in O.items()}, open('results/ex/trace11b.json', 'w')); print('%.0f s' % (time.time() - t))
