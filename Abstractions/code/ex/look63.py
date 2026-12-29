"""Idea I61: a second judge that sees the whole list.   look63.py <kinds left out together, comma separated, or 'tables'> [forest seed]
Today every answer is scored alone. Here the first judge's scores of all answers of a set become a curve over the number of groups; a forest guesses the number from that curve; a second judge scores each answer again, seeing its measures, the first scores, the curve and the guess.
Everything the second step learns from is made by judges that had not seen that family (three parts, by family). A = today, B = second judge with scores and curve, C = B plus the guess, G = first judge, only answers near the guess. EX15's and EX16's saved tables, used before. Explains, claims nothing."""
import sys, time, numpy as np
from sklearn.ensemble import ExtraTreesRegressor
TAB = ('bent', 'overlap', 'long', 'skewed', 'steps'); out = TAB if sys.argv[1] == 'tables' else tuple(sys.argv[1].split(',')); seed = int(sys.argv[2]) if len(sys.argv) > 2 else 0; t0 = time.time()
def load(n): Z = np.load(f'results/ex/kaggle-{n}-table.npz'); Z = {k: Z[k] for k in ('F', 'ar', 'rows', 'sets', 'columns')}; at = np.r_[0, np.cumsum(Z['rows'])]; return Z, at, [s.split('|') for s in Z['sets']]
A, at, S = load('ex15'); col = A['columns'].tolist(); ABOUT = [col.index(c) for c in ('log n', 'log d', 'dimension', 'best sil', 'best dunn', 'best dip', 'best agree', 'best path')]; g = np.random.default_rng(seed)
def sets(Z, at, S, I): return [dict(kind=S[i][1], F=Z['F'][at[i]:at[i + 1]].astype(np.float32), v=Z['ar'][at[i]:at[i + 1]].astype(float), t=np.log(eval(S[i][5])[0])) for i in I]
L = sets(A, at, S, [i for i, s in enumerate(S) if s[0] == 'T' and s[1] not in out + ('frames', 'solid') and g.random() < .4]); B, bt, T = load('ex16') if sys.argv[1] == 'tables' else (A, at, S); E = sets(B, bt, T, [i for i, s in enumerate(T) if s[0] == 'T' and s[1] in out])
def fit(X, y, w, leaf=5, trees=40): return ExtraTreesRegressor(trees, min_samples_leaf=leaf, max_features=.4, n_jobs=1, random_state=seed).fit(X, y, sample_weight=w)
def judge(Q, X): return fit(np.concatenate([X(r) for r in Q]), np.concatenate([r['v'] for r in Q]), np.concatenate([np.full(len(r['v']), 1 / len(r['v'])) for r in Q]))
EDGE = np.log([1.5, 2.5, 3.5, 4.5, 5.5, 7.5, 10.5, 15.5, 25.5])
def curve(r, p): b = np.digitize(r['F'][:, 0], EDGE); m = p.max(); c = np.array([p[b == j].max() - m if (b == j).any() else -1. for j in range(10)]); return np.r_[c, m, r['F'][p.argmax(), 0], r['F'][0, ABOUT]]
fam = sorted({r['kind'] for r in L}); part = {f: j % 3 for j, f in enumerate(fam)}
for j in range(3):
    m = judge([r for r in L if part[r['kind']] != j], lambda r: r['F'])
    for r in L:
        if part[r['kind']] == j: r['p'] = m.predict(r['F']); r['c'] = curve(r, r['p'])
first = judge(L, lambda r: r['F'])
for r in E: r['p'] = first.predict(r['F']); r['c'] = curve(r, r['p'])
num = lambda Q: fit(np.array([r['c'] for r in Q]), np.array([r['t'] for r in Q]), None, 3, 200)
for j in range(3):
    m = num([r for r in L if part[r['kind']] != j])
    for r in L:
        if part[r['kind']] == j: r['h'] = m.predict(r['c'][None])[0]
m = num(L)
for r in E: r['h'] = m.predict(r['c'][None])[0]
def seen(r, guess): p = r['p']; k = r['F'][:, 0]; X = np.c_[r['F'], p, p - p.max(), np.argsort(np.argsort(p)) / len(p), np.repeat(r['c'][None], len(p), 0)]; return np.c_[X, np.full(len(p), r['h']), k - r['h'], abs(k - r['h'])] if guess else X
J = {n: judge(L, lambda r: seen(r, q)) for n, q in (('B', 0), ('C', 1))}; R = []
for r in E: near = abs(r['F'][:, 0] - r['h']) <= .35; R.append((r['v'][r['p'].argmax()], *(r['v'][J[n].predict(seen(r, q)).argmax()] for n, q in (('B', 0), ('C', 1))), r['v'][np.where(near, r['p'], -9).argmax()] if near.any() else r['v'][r['p'].argmax()], r['v'].max()))
R = np.array(R); K = np.array([r['kind'] for r in E]); b = np.random.default_rng(0).integers(0, len(R), (4000, len(R))); t = np.array([r['t'] for r in E]); h = np.array([r['h'] for r in E]); now = np.array([r['F'][r['p'].argmax(), 0] for r in E])
print(f'{sys.argv[1]} seed {seed}: practice {len(L)}, tested {len(E)} | number right (rounded): today {np.mean(np.rint(np.exp(now)) == np.rint(np.exp(t))):.2f} guess {np.mean(np.rint(np.exp(h)) == np.rint(np.exp(t))):.2f} | typical error of log number: today {np.abs(now - t).mean():.2f} guess {np.abs(h - t).mean():.2f} | {time.time() - t0:.0f} s')
for i, n in enumerate(('A today', 'B whole list', 'C + guess', 'G near guess')): d = R[:, i] - R[:, 0]; print(f'  {n:13s} {R[:, i].mean():.3f} {d.mean():+.3f} ({np.quantile(d[b].mean(1), .025):+.3f} to {np.quantile(d[b].mean(1), .975):+.3f}) |', ' '.join(f'{f} {R[K == f, i].mean():.2f}' for f in out))
