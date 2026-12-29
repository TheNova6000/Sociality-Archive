"""Steps B and D of EX18 together, on EX17's 900 saved sets: does practice on tables still harm shapes when the judge sees EX17's columns? Card C38, section 5.   look67.py <tables|shapes> <folder>
Small judges (60 trees, half of the rows). Judges: A = 83 measures, practice on shapes; B = + EX17's seven; D0 = A + practice on tables; D = B + practice on tables. Kinds left out alone (tables) or two at a time (shapes). Explains, claims nothing."""
import json, sys, time, numpy as np
from sklearn.ensemble import ExtraTreesRegressor
t0 = time.time(); TAB = ('bent', 'overlap', 'long', 'skewed', 'steps'); PAIRS = (('gauss', 'dense'), ('many', 'boxes'), ('highdim', 'curves'), ('tails', 'scene'), ('rings', 'warp')); S = {}
for n in ('ex15', 'ex16'):
    Z = np.load(f'results/ex/kaggle-{n}-table.npz'); at = np.r_[0, np.cumsum(Z['rows'])]; F, v = Z['F'], Z['ar']
    for i, s in enumerate(Z['sets']): p, f, no = s.split('|')[:3]; S[p, f, no] = (F[at[i]:at[i + 1]].astype(np.float32), v[at[i]:at[i + 1]].astype(float), eval(s.split('|')[5])[0])
Q = []
for q in 'ab':
    Z = np.load(f'results/ex17{q}/kaggle-ex17-table.npz'); at = np.r_[0, np.cumsum(Z['rows'])]; F = Z['F'].astype(np.float32)
    for i, s in enumerate(Z['sets']): p, f, no = s.split('|')[:3]; a, v, k = S[p, f, no]; N = F[at[i]:at[i + 1]]; assert len(N) == len(a); Q.append(dict(f=f, i=int(no), old=a, new=np.hstack([a, N]), v=v, k=k))
del S; g = np.random.default_rng(0)
for r in Q: r['use'] = g.random(len(r['v'])) < .5
def fit(L, h): return ExtraTreesRegressor(60, min_samples_leaf=4, max_features=.4, n_jobs=1, random_state=0).fit(np.concatenate([r[h][r['use']] for r in L]), np.concatenate([r['v'][r['use']] for r in L]), sample_weight=np.concatenate([np.full(r['use'].sum(), 1 / max(r['use'].sum(), 1)) for r in L]))
X = [r for r in Q if r['f'] not in TAB]; T = [r for r in Q if r['f'] in TAB]; out = []
def test(E, J):
    for r in E:
        p = {h: m.predict(r['new' if h in ('B', 'D') else 'old']).argmax() for h, m in J.items()}; out.append(dict(f=r['f'], i=r['i'], k=int(r['k']), best=float(r['v'].max()), **{h: float(r['v'][j]) for h, j in p.items()}, **{h + 'k': int(round(float(np.exp(r['old'][j, 0])))) for h, j in p.items()}))
if sys.argv[1] == 'tables':
    J = dict(A=fit(X, 'old'), B=fit(X, 'new'))
    for f in TAB: L = X + [r for r in T if r['f'] != f]; J.update(D0=fit(L, 'old'), D=fit(L, 'new')); test([r for r in T if r['f'] == f], J)
else:
    for w in PAIRS: L = [r for r in X if r['f'] not in w]; test([r for r in X if r['f'] in w], dict(A=fit(L, 'old'), B=fit(L, 'new'), D0=fit(L + T, 'old'), D=fit(L + T, 'new')))
json.dump(out, open(f'{sys.argv[2]}/look67-{sys.argv[1]}.json', 'w')); g = np.random.default_rng(0); n = len(out); b = g.integers(0, n, (4000, n)); a = lambda h, s=out: np.array([o[h] for o in s])
print(sys.argv[1], n, f'{time.time() - t0:.0f} s', '| best %.3f' % a('best').mean())
for h in 'A B D0 D'.split(): d = a(h) - a('A'); one = a(h + 'k') == 1; print(f"  {h:2s} {a(h).mean():.3f} {d.mean():+.3f} ({np.quantile(d[b].mean(1), .025):+.3f} to {np.quantile(d[b].mean(1), .975):+.3f}) | single groups split {np.mean(~one[a('k') == 1]):.2f}, several called one {np.mean(one[a('k') > 1]):.2f} |", ' '.join(f'{f} {np.mean([o[h] for o in out if o["f"] == f]):.2f}' for f in dict.fromkeys(o['f'] for o in out)))
d = a('D') - a('D0'); print(f"  D minus D0 {d.mean():+.3f} ({np.quantile(d[b].mean(1), .025):+.3f} to {np.quantile(d[b].mean(1), .975):+.3f})")
