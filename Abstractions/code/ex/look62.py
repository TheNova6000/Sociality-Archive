"""Does the forest know when its own score is shaky?   look62.py <kinds left out together, comma separated, or 'tables'>
Scores of answers can be lucky highs. Pulling each score to the middle changes a pick only where some scores are noisier than others (Coey & Hung, arXiv 2210.03905). Noise = spread over the trees.
Picks by mean score minus c times the spread, c = -.5 to 1 (c = 0 is today's judge), and by the middle tree. Small judge as in look61.py, two forest seeds. EX15's and EX16's saved tables, all used before. Explains, claims nothing; c may not be chosen from this."""
import sys, numpy as np
from sklearn.ensemble import ExtraTreesRegressor
TAB = ('bent', 'overlap', 'long', 'skewed', 'steps'); out = TAB if sys.argv[1] == 'tables' else tuple(sys.argv[1].split(','))
def load(n): Z = np.load(f'results/ex/kaggle-{n}-table.npz'); Z = {k: Z[k] for k in ('F', 'ar', 'rows', 'sets')}; at = np.r_[0, np.cumsum(Z['rows'])]; return Z, at, [s.split('|') for s in Z['sets']]
A, at, S = load('ex15'); g = np.random.default_rng(0); I = [i for i, s in enumerate(S) if s[0] == 'T' and s[1] not in out + ('frames', 'solid') and g.random() < .4]; q = np.concatenate([np.arange(at[i], at[i + 1]) for i in I]); w = np.concatenate([np.full(A['rows'][i], 1 / A['rows'][i]) for i in I])
B, bt, T = load('ex16') if sys.argv[1] == 'tables' else (A, at, S); J = [i for i, s in enumerate(T) if s[0] == 'T' and s[1] in out]; b = np.concatenate([np.arange(bt[i], bt[i + 1]) for i in J]); e = np.r_[0, np.cumsum([B['rows'][i] for i in J])]; C = (-.5, 0, .25, .5, 1); V = []
for seed in (0, 1):
    m = ExtraTreesRegressor(40, min_samples_leaf=5, max_features=.4, n_jobs=1, random_state=seed).fit(A['F'][q], A['ar'][q], sample_weight=w); P = np.array([t.predict(B['F'][b]) for t in m.estimators_]); mean, sd, med = P.mean(0), P.std(0), np.median(P, 0); v = B['ar'][b].astype(float); err = np.abs(mean - v)
    print('seed', seed, 'spread and real error go together: r', round(float(np.corrcoef(sd, err)[0, 1]), 2)); V.append([[v[a:z][s[a:z].argmax()] for s in [mean - c * sd for c in C] + [med]] for a, z in zip(e, e[1:])])
V = np.array(V); D = (V - V[:, :, 1:2]).mean(0); r = np.random.default_rng(0); R = r.integers(0, len(D), (4000, len(D)))
for i, n in enumerate([f'c {c}' for c in C] + ['middle tree']): print(f'{out[0]}.. {len(D)} {n:12s} {V[:, :, i].mean():.3f} minus today {D[:, i].mean():+.3f} ({np.quantile(D[R, i].mean(1), .025):+.3f} to {np.quantile(D[R, i].mean(1), .975):+.3f})')
