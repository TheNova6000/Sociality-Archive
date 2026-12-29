"""Is the judge's loss the number of groups, or the answer?   look61.py <kinds left out together, comma separated, or 'tables'>
A small judge (60 trees, 40% of EX15's shapes, the tested kinds left out) picks once freely and once only among answers with the true number of groups, or within one of it. Told-k figures use the labels: a ceiling, never a result. Explains, claims nothing."""
import sys, numpy as np
from sklearn.ensemble import ExtraTreesRegressor
TAB = ('bent', 'overlap', 'long', 'skewed', 'steps'); out = TAB if sys.argv[1] == 'tables' else tuple(sys.argv[1].split(','))
def load(n): Z = np.load(f'results/ex/kaggle-{n}-table.npz'); Z = {k: Z[k] for k in ('F', 'ar', 'rows', 'sets', 'names')}; at = np.r_[0, np.cumsum(Z['rows'])]; return Z, at, [s.split('|') for s in Z['sets']]
A, at, S = load('ex15'); g = np.random.default_rng(0); I = [i for i, s in enumerate(S) if s[0] == 'T' and s[1] not in out + ('frames', 'solid') and g.random() < .4]; q = np.concatenate([np.arange(at[i], at[i + 1]) for i in I])
m = ExtraTreesRegressor(60, min_samples_leaf=5, max_features=.4, n_jobs=1, random_state=0).fit(A['F'][q], A['ar'][q], sample_weight=np.concatenate([np.full(A['rows'][i], 1 / A['rows'][i]) for i in I]))
B, bt, T = load('ex16') if sys.argv[1] == 'tables' else (A, at, S); R = []
for i, s in enumerate(T):
    if s[0] != 'T' or s[1] not in out: continue
    j = slice(bt[i], bt[i + 1]); F, v = B['F'][j], B['ar'][j].astype(float); p = m.predict(F); k = np.rint(np.exp(F[:, 0].astype(float))); t = eval(s[5])[0]; same, near = k == t, abs(k - t) <= 1
    R.append((s[1], t, v[p.argmax()], v[np.where(same, p, -9).argmax()] if same.any() else np.nan, v[np.where(near, p, -9).argmax()] if near.any() else np.nan, v[same].max() if same.any() else np.nan, v.max()))
for f in out + ('all',):
    z = np.array([r[1:] for r in R if f in (r[0], 'all')], float); w = z[z[:, 0] > 1]; print(f'{f:8s} sets {len(z)} free {np.nanmean(z[:, 1]):.3f} | told the number {np.nanmean(z[:, 2]):.3f} | within one {np.nanmean(z[:, 3]):.3f} | best with that number {np.nanmean(z[:, 4]):.3f} best of all {z[:, 5].mean():.3f} || several groups only: {np.nanmean(w[:, 1]):.3f} | {np.nanmean(w[:, 2]):.3f} | {np.nanmean(w[:, 3]):.3f} | {np.nanmean(w[:, 4]):.3f} {w[:, 5].mean():.3f} | no answer with that number {np.isnan(z[:, 2]).mean():.2f}')
