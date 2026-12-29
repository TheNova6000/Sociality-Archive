"""Idea I62: does the order of merges in a tree tell the number of groups? After Zalay 2020 (PLoS ONE 0227788), with a forest in place of a network.
look64.py trees <part> <parts>  makes EX15's and EX16's made-up sets again from their seeds, checks n, d and k against the saved tables, and saves tree measures.
look64.py <kinds left out, or 'tables'>  guesses the number for kinds never seen, and gives the guess to the judge. Card C38. Explains, claims nothing."""
import sys, time, numpy as np
from sklearn.ensemble import ExtraTreesRegressor
t0 = time.time(); R0 = 15; UP = np.triu_indices(R0); TAB = ('bent', 'overlap', 'long', 'skewed', 'steps')
def load(n): Z = np.load(f'results/ex/kaggle-{n}-table.npz'); return Z, np.r_[0, np.cumsum(Z['rows'])], [s.split('|') for s in Z['sets']]
if sys.argv[1] == 'trees':
    import ex16, ex14; from scipy.cluster.hierarchy import linkage
    W = ex14.O.W; a, b = int(sys.argv[2]), int(sys.argv[3]); out = {}
    def tree(X, how):
        n = len(X); Z = linkage(X, how); lo, hi = np.sort(Z[:, :2], 1).T; H = np.zeros((R0, R0)); np.add.at(H, ((lo / (2 * n - 1) * R0).astype(int), (hi / (2 * n - 1) * R0).astype(int)), 1 / (n - 1)); size = np.r_[np.ones(n), Z[:, 3]]; m = min(30, n - 1); last = Z[::-1][:m]; small = np.minimum(size[last[:, 0].astype(int)], size[last[:, 1].astype(int)]) / n; h = np.log(last[:, 2] + 1e-9); return np.r_[H[UP]], np.r_[np.pad(small, (0, 30 - m)), np.pad(h[:-1] - h[1:], (0, 30 - m)), [(small > c).sum() for c in (.01, .02, .05, .1)]]
    for n, seed in (('ex15', 8901), ('ex16', 8902)):
        for i, s in enumerate(load(n)[2]):
            if s[0] != 'T' or i % b != a or s[1] in ('frames', 'solid'): continue
            X, y = W.make(s[1], np.random.default_rng([seed, int(s[2]), W.FAMILIES.index(s[1])])); assert X.shape == (int(s[3]), int(s[4])) and len(set(y[y > 0] if 0 in y else y)) in (eval(s[5])[0], eval(s[5])[0] + 1), (s, X.shape, len(set(y)))
            X = (X - X.mean(0)) / (X.std(0) + 1e-12); X = X[np.random.default_rng(0).permutation(len(X))[:1500]]; (o1, l1), (o2, l2) = tree(X, 'ward'), tree(X, 'complete'); out[f'{n}|{i}'] = np.r_[o1, o2, l1, l2]
    np.savez(f'/tmp/l64-{a}.npz' if False else f'{sys.argv[4]}/l64-{a}.npz', keys=np.array(list(out)), V=np.array(list(out.values()))); print(len(out), 'sets', f'{time.time() - t0:.0f} s'); sys.exit()
T = {}
for a in (0, 1): z = np.load(f'{sys.argv[2]}/l64-{a}.npz'); T.update(zip(z['keys'], z['V']))
O = 2 * len(UP[0]); out = TAB if sys.argv[1] == 'tables' else tuple(sys.argv[1].split(',')); g = np.random.default_rng(0); A, at, S = load('ex15'); col = A['columns'].tolist(); ABOUT = [col.index(c) for c in ('log n', 'log d', 'dimension', 'best sil', 'best dunn', 'best dip', 'best agree', 'best path')]
def sets(n, ok): Z, at, S = load(n); F, v = Z['F'], Z['ar']; return [dict(kind=s[1], F=F[at[i]:at[i + 1]].astype(np.float32), v=v[at[i]:at[i + 1]].astype(float), t=np.log(eval(s[5])[0]), T=T[f'{n}|{i}']) for i, s in enumerate(S) if f'{n}|{i}' in T and ok(s[1])]
L = sets('ex15', lambda f: f not in out); E = sets('ex16' if sys.argv[1] == 'tables' else 'ex15', lambda f: f in out); X = {'whole set': lambda r: r['F'][0, ABOUT], 'order': lambda r: np.r_[r['T'][:O], r['F'][0, ABOUT[:2]]], 'last merges': lambda r: np.r_[r['T'][O:], r['F'][0, ABOUT[:2]]], 'all': lambda r: np.r_[r['T'], r['F'][0, ABOUT]]}
def fit(x, y, w=None, leaf=5, trees=40): return ExtraTreesRegressor(trees, min_samples_leaf=leaf, max_features=.4, n_jobs=1, random_state=0).fit(x, y, sample_weight=w)
num = lambda Q, f: fit(np.array([f(r) for r in Q]), np.array([r['t'] for r in Q]), None, 2, 300); t = np.array([r['t'] for r in E]); same = lambda h: np.mean(np.rint(np.exp(h)) == np.rint(np.exp(t)))
print(f'{sys.argv[1]}: practice {len(L)}, tested {len(E)}'); G = {}
for n, f in X.items(): G[n] = num(L, f).predict(np.array([f(r) for r in E])); print(f'  number from {n:12s} right {same(G[n]):.2f} within one {np.mean(abs(np.rint(np.exp(G[n])) - np.rint(np.exp(t))) <= 1):.2f} error of log {abs(G[n] - t).mean():.2f}')
f = X['all']; fam = sorted({r['kind'] for r in L}); part = {k: j % 3 for j, k in enumerate(fam)}
for j in range(3):
    m = num([r for r in L if part[r['kind']] != j], f)
    for r in L:
        if part[r['kind']] == j: r['h'] = m.predict(f(r)[None])[0]
for r, h in zip(E, G['all']): r['h'] = h
P = [r for r in L if g.random() < .4]; seen = lambda r: np.c_[r['F'], np.full(len(r['v']), r['h']), r['F'][:, 0] - r['h'], abs(r['F'][:, 0] - r['h'])]
def judge(x): return fit(np.concatenate([x(r) for r in P]), np.concatenate([r['v'] for r in P]), np.concatenate([np.full(len(r['v']), 1 / len(r['v'])) for r in P]))
a, b = judge(lambda r: r['F']), judge(seen); pa = [a.predict(r['F']) for r in E]; pb = [b.predict(seen(r)) for r in E]; V = np.array([(r['v'][p.argmax()], r['v'][q.argmax()], r['v'].max()) for r, p, q in zip(E, pa, pb)]); now = np.array([r['F'][p.argmax(), 0] for r, p in zip(E, pa)]); K = np.array([r['kind'] for r in E]); d = V[:, 1] - V[:, 0]; B = np.random.default_rng(0).integers(0, len(d), (4000, len(d)))
print(f"  number of today's pick     right {same(now):.2f} within one {np.mean(abs(np.rint(np.exp(now)) - np.rint(np.exp(t))) <= 1):.2f} error of log {abs(now - t).mean():.2f}\n  judge today {V[:, 0].mean():.3f} with guess {V[:, 1].mean():.3f}: {d.mean():+.3f} ({np.quantile(d[B].mean(1), .025):+.3f} to {np.quantile(d[B].mean(1), .975):+.3f}), best {V[:, 2].mean():.3f} |", ' '.join(f'{k} {V[K == k, 0].mean():.2f}>{V[K == k, 1].mean():.2f}' for k in out), f'| {time.time() - t0:.0f} s')
