"""Why does matching word by word beat averaging? Reads likenesses already made for look92; groups nothing, chooses nothing. Run from Abstractions/.   why_matching.py
1 How far do pairs of one event stand out from the nearest strangers? 2 Which true pairs does a way see that another misses? 3 The dilution, in made-up articles."""
import base64, io, lzma, sys, numpy as np
sys.path.insert(0, 'code/match'); import match_numbers
Z = np.load(io.BytesIO(lzma.decompress(base64.b85decode(match_numbers.DATA)))); W = ('AVERAGE', 'EXACT', 'MATCH', 'MATCHP', 'LETTERS'); R = {a: [] for a in W}; S = {a: [] for a in W}; true = []
for s in ('old', 'mid', 'fresh'):
    y, h = Z[s + '_y'].astype(int), Z[s + '_h'].astype(float); n = len(y); i, j = np.triu_indices(n, 1); e = y[i] == y[j]; F = np.exp(-abs(h[i] - h[j]) / 48); true.append(e)
    for a in W:
        v = np.zeros(len(i)); v[np.cumsum(Z[f'{s}_{a}_i'].astype(np.int64))] = Z[f'{s}_{a}_v'] / 250; v *= F; S[a].append(v); K = np.zeros((n, n)); K[i, j] = K[j, i] = v; E = y[:, None] == y[None]; np.fill_diagonal(E, False)
        for x in np.flatnonzero(E.any(1)): R[a].append((K[x][E[x]].max(), np.sort(K[x][(y != y[x])])[-1]))      # best partner of the same event, nearest stranger
e = np.concatenate(true); print('true pairs', int(e.sum()), 'strangers', int((~e).sum()))
for a in W: r = np.array(R[a]); v = np.concatenate(S[a]); cut = np.sort(v[~e])[-int(e.sum())]; print('%-8s true pairs: median %.2f | strangers: top 1 in 1,000 %.2f | an article is nearest to its own event: %.0f%% | true pairs above the same number of strangers: %.0f%%' % (a, np.median(v[e]), np.quantile(v[~e], .999), 100 * np.mean(r[:, 0] > r[:, 1]), 100 * np.mean(v[e] > cut)))
top = {a: (lambda v: v > np.sort(v[~e])[-int(e.sum())])(np.concatenate(S[a])) for a in W}
for a, b in (('MATCHP', 'AVERAGE'), ('MATCHP', 'LETTERS'), ('MATCHP', 'EXACT')): x, z = top[a][e], top[b][e]; print(f'true pairs seen by {a} and {b}: both {int((x & z).sum())}, only {a} {int((x & ~z).sum())}, only {b} {int((~x & z).sum())}, neither {int((~x & ~z).sum())}')
g = np.random.default_rng(0); d = 100; u = lambda X: X / np.linalg.norm(X, axis=-1, keepdims=True); print('made-up articles of n words, 4 of them shared; words are random directions with a common part, as in real vectors')
for n in (5, 10, 20, 40, 80):
    A, M = [], []
    for _ in range(400):
        c = np.zeros(d); c[0] = .3; B = lambda k: u(u(g.normal(size=(k, d))) + c); sh = B(4) if n > 4 else B(n); a, b, q = np.vstack([sh, B(n - len(sh))]), np.vstack([sh, B(n - len(sh))]), B(n); m = lambda x, y: float(np.clip(((x @ y.T).max(1) - .55) / .45, 0, 1).mean()); A.append((u(a.mean(0)) @ u(b.mean(0)), u(a.mean(0)) @ u(q.mean(0)))); M.append((m(a, b), m(a, q)))
    A, M = np.array(A), np.array(M); k = lambda X: (X[:, 0].mean() - X[:, 1].mean()) / (X.std(0).mean() + 1e-3); print('  %2d words: averaging same event %.2f stranger %.2f | matching same event %.2f stranger %.2f | how far apart, in spreads: averaging %.1f, matching %.1f' % (n, *A.mean(0), *M.mean(0), k(A), k(M)))
