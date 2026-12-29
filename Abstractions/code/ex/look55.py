"""Card C36, 6b: do the measures of agreement between methods mislead the judge?   look55.py [families]   Looks at EX15's saved table AFTER the result: explains, claims nothing.
Small copies of EX14's judge as in after14.py (a third of the practice sets, 40 trees, two forest seeds), each family left out: all measures / without the agreement measures. Only made-up sets; the 32 and the real sets are not touched."""
import sys, time, numpy as np
from sklearn.ensemble import ExtraTreesRegressor
Z = np.load('results/ex/kaggle-ex15-table.npz'); Z = {k: Z[k] for k in Z.files}; at = np.r_[0, np.cumsum(Z['rows'])]; col = Z['columns'].tolist(); S = [s.split('|') for s in Z['sets']]; F, ar = Z['F'], Z['ar']; NEW = ('frames', 'solid')
print({p: sorted({s[1] for s in S if s[0] == p})[:12] for p in sorted({s[0] for s in S})}); fam = sorted({s[1] for s in S if s[0] == 'T'} - set(NEW)); assert len(fam) == 10
V = {'all': list(range(len(col))), 'no agreement': [c for c, n in enumerate(col) if 'agree' not in n]}; D = {}; t = time.time(); g = np.random.default_rng(0); k0 = np.round(np.exp(F[:, 0].astype(float))).astype(int)
ci = lambda d: '%+.3f (%+.3f to %+.3f)' % (d.mean(), *np.quantile(d[g.integers(0, len(d), (4000, len(d)))].mean(1), [.025, .975]))
for f in (sys.argv[1:] or fam):
    H = [i for i, s in enumerate(S) if s[0] == 'T' and s[1] == f]; W = {v: [] for v in V}; one = {v: 0 for v in V}
    for seed in (0, 1):
        r = np.random.default_rng(seed + 1); I = [i for i, s in enumerate(S) if s[0] == 'T' and s[1] in fam and s[1] != f and r.random() < 1 / 3]; q = np.concatenate([np.arange(at[i], at[i + 1]) for i in I]); w = np.concatenate([np.full(Z['rows'][i], 1 / Z['rows'][i]) for i in I])
        for v, c in V.items(): m = ExtraTreesRegressor(40, min_samples_leaf=5, max_features=.4, n_jobs=2, random_state=seed).fit(F[q][:, c], ar[q], sample_weight=w); b = [at[i] + int(np.argmax(m.predict(F[at[i]:at[i + 1]][:, c]))) for i in H]; W[v].append(ar[b]); one[v] += sum(k0[x] == 1 and k0[at[i] + int(np.argmax(ar[at[i]:at[i + 1]]))] > 1 for x, i in zip(b, H)) / 2
    D[f] = np.mean(W['no agreement'], 0) - np.mean(W['all'], 0); print(f'{f:8s} {len(H)} all %.3f, no agreement %.3f, difference %s | wrong "one" %.1f, %.1f | %.0f s' % (np.mean(W['all']), np.mean(W['no agreement']), ci(D[f]), one['all'], one['no agreement'], time.time() - t), flush=True)
print('ALL', ci(np.concatenate(list(D.values()))))
