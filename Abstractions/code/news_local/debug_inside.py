"""Debug mode, the session's own count (card C69): is a better answer inside EQUAL, and what overwrites it? Five used sets, labels used to look, not to choose.   debug_inside.py"""
import sys, numpy as np
sys.path[:0] = ['Abstractor/code/ex30']; import look102 as K, look103 as A
S = ('old', 'mid', 'fresh', 'learn1', 'clean3'); K.load({s: dict(np.load(f'results/groups/{s}.npz')) for s in S}); f = K.f1; CUT = .22
def nodes(t, y):
    """every branch: number of members per event -> right pairs, pairs"""
    n = len(y); C = [{int(e): 1} for e in y]; m = [1] * n; r = [0] * n
    for a, b in t[:, :2].astype(int):
        A_, B = C[a], C[b]; A_, B = (A_, B) if len(A_) >= len(B) else (B, A_); D = dict(A_); x = 0
        for e, v in B.items(): x += v * D.get(e, 0); D[e] = D.get(e, 0) + v
        C.append(D); m.append(m[a] + m[b]); r.append(r[a] + r[b] + x)
    return C, np.array(m), np.array(r, float), np.array([v * (v - 1) / 2 for v in m])
def best(T):
    """best choice of branches for F1 over all sets: maximise right - w x joined, w = F1 / 2, until it settles"""
    F = .7
    for _ in range(40):
        tot = np.zeros(3)
        for t, (C, m, r, p), true in T:
            n = len(t) + 1; v = np.zeros(2 * n - 1); R, J = np.zeros(2 * n - 1), np.zeros(2 * n - 1)
            for k, (a, b) in enumerate(t[:, :2].astype(int)):
                q = n + k; own = r[q] - F / 2 * p[q]; kids = v[a] + v[b]
                if own >= kids: v[q], R[q], J[q] = own, r[q], p[q]
                else: v[q], R[q], J[q] = kids, R[a] + R[b], J[a] + J[b]
            tot += [R[-1], J[-1], true]
        G = f(tot)
        if abs(G - F) < 1e-6: break
        F = G
    return G, tot
T = []; W = np.zeros(8); ev = np.zeros(4); V = {}
for s in S:
    X = K.S[s]; C, tm = X['C'], X['t']; y = X['y']; raw = A.like(s, A.EQUAL) / np.maximum(tm, 1e-9); L = raw * tm; t = K.tree(s, L); N = nodes(t, y); T.append((t, N, X['true'])); g = K.cut(t, CUT); e = X['same']; i, j = X['i'], X['j']; i, j, e_ = i[e], j[e], e[e]; a, b, got = raw[e] >= CUT, L[e] >= CUT, g[i] == g[j]; W += [X['true'], a.sum(), b.sum(), got.sum(), (b & ~got).sum(), (~b & got).sum(), (a & ~b).sum(), X['true'] - e.sum()]
    z = np.bincount(y); C_, m, r, p = N
    for q in np.flatnonzero(z >= 2): h = max(((d.get(int(q), 0) / (m[k] + z[q] - d.get(int(q), 0))) for k, d in enumerate(C_) if int(q) in d), default=0); ev += [1, h >= .999, h >= .8, (np.bincount(g[y == q]).max() == z[q]) and (g == g[y == q][0]).sum() == z[q]]
    for n, v in (('letters', C['letters']), ('words', C['words']), ('first sentences', C['lead']), ('text', C['text'])): V.setdefault(n, []).append((s, v * tm))
now = sum((np.array([K.count(s, K.cut(T[k][0], CUT))]).sum(0) for k, s in enumerate(S)), np.zeros(3)); print('EQUAL with one cut: P %.3f R %.3f F1 %.3f' % (now[0] / now[1], now[0] / now[2], f(now))); G, c = best(T); print('the SAME tree, best branch chosen everywhere (with labels): P %.3f R %.3f F1 %.3f' % (c[0] / c[1], c[0] / c[2], G))
print('events of 2 or more: %d | exactly a branch of the tree %.0f%% | nearly (80%% the same) %.0f%% | shown exactly by the one cut %.0f%%' % (ev[0], *(100 * ev[1:] / ev[0])))
print('true pairs %d: alike enough before time %d, after time %d, in one group at the end %d' % tuple(W[:4])); print('  alike enough by themselves but the grouping parts them: %d | not alike enough but the grouping finds them: %d | pushed under by time: %d | never on the list: %d' % tuple(W[4:]))
found = {n: [] for n in V}; mean = []
for k, s in enumerate(S):
    X = K.S[s]; g = K.cut(T[k][0], CUT); y = X['y']; i, j = np.triu_indices(len(y), 1); e = y[i] == y[j]; i, j = i[e], j[e]; mean.append(g[i] == g[j])
    for n in V: t = K.tree(s, V[n][k][1]); c = max(np.arange(.10, .5, .02), key=lambda c: f(K.count(s, K.cut(t, c)))); h = K.cut(t, c); found[n].append(h[i] == h[j])
M = np.concatenate(mean); F = {n: np.concatenate(v) for n, v in found.items()}; U = np.any(list(F.values()), 0); print('found by a voice alone (own best cut):', {n: int(v.sum()) for n, v in F.items()}, '| by any voice', int(U.sum()), '| by EQUAL', int(M.sum())); print('  a single voice had it, EQUAL lost it: %d | EQUAL has it, no voice alone: %d | nobody: %d' % ((U & ~M).sum(), (M & ~U).sum(), (~U & ~M).sum()))
