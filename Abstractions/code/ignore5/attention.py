"""Attention without a network: a word looks at the words around it and takes a step towards those it fits. Card C71.   Self-check: attention.py
    x_i' = (1 - a) x_i + a * sum_j softmax_j( b <x_i, x_j> - gap(i, j) / tau ) x_j
A head = a rule who may look at whom. Several heads: the mean of what they bring. Nothing is learned, except the one matrix of the marked arm (queries()).
A word never looks at itself, at the same word elsewhere in the article, or at words without a vector."""
import numpy as np

THING, NAME, NUMBER, ACTION = 0, 1, 2, 3
HEADS = {'ALL': lambda q, k, gap: np.ones(gap.shape, bool),                                             # every word looks at every other word
         'NEAR': lambda q, k, gap: gap <= 5,                                                            # only at its near neighbours
         'NAME': lambda q, k, gap: (q == NAME)[:, None] & ((k == THING) | (k == ACTION))[None],         # names look at things and actions
         'ACTION': lambda q, k, gap: ((q == ACTION) | (q == THING))[:, None] & (k == NAME)[None],       # actions and things look at names
         'WHAT': lambda q, k, gap: (q != NAME)[:, None] & ((k == THING) | (k == ACTION))[None]}         # words look at things and actions, names left out
unit = lambda X: X / np.maximum(np.linalg.norm(X, axis=-1, keepdims=True), 1e-9)


def weights(X, w, p, k, Y, wy, py, ky, head, b, tau, Q=None):
    """share of its look every word of X gives to every word of Y; each row adds up to 1, or is 0 where nobody may be looked at"""
    gap = np.abs(p[:, None].astype(float) - py[None]); ok = HEADS[head](k, ky, gap) & (w[:, None] != wy[None]) & (np.abs(Y).sum(1) > 0)[None] & (np.abs(X).sum(1) > 0)[:, None]
    s = b * ((X if Q is None else unit(X @ Q)) @ Y.T) - gap / tau; s = np.where(ok, s, -np.inf); top = np.where(ok.any(1), np.max(s, 1, initial=-np.inf), 0)[:, None]; s = np.exp(s - top); s[~ok] = 0
    return s / np.maximum(s.sum(1, keepdims=True), 1e-30)


def attend(X, w, p, k, a, b, tau=np.inf, heads=('ALL',), steps=1, other=None, Q=None, centre=None):
    """X: one row of length 1 per word in order; w: word numbers; p: places; k: kinds; other: (Y, wy, py, ky), another article to look at instead (control)"""
    if a == 0: return X.copy()
    for _ in range(steps):
        Y, wy, py, ky = (X, w, p, k) if other is None else other
        out, n = np.zeros_like(X), np.zeros(len(X))
        for h in heads:
            A = weights(X, w, p, k, Y, wy, py, ky, h, b, tau, Q); out += A @ (Y if centre is None else Y - centre); n += A.sum(1) > .5
        go = n > 0; Z = X.copy(); Z[go] = unit((1 - a) * X[go] + a * out[go] / n[go, None]); X = Z
    return X


def queries(X, T, lam):
    """THE LEARNED ARM: one matrix, ridge. Rows of X are words, rows of T what they should look for."""
    return np.linalg.solve(X.T @ X + lam * len(X) * np.eye(X.shape[1]) / X.shape[1], X.T @ T).astype(np.float32)


def match(X, w, own, share, start, limit, agree=None, block=64):
    """Articles matched word by word. X: moved vector of every word of every article (each word once per article), w: word numbers, own: this word matches only itself
    (names, numbers, words without vector), share: rarity, adding up to 1 in an article, start: where each article begins. Best partner both ways.
    agree: a level; then the same word counts one half, and up to one more half by how far its two moved vectors agree beyond this level (what chance surroundings give)."""
    n = len(start); end = np.r_[start[1:], len(w)]; S = np.zeros((n, n), np.float32); V = X; X = np.where(own[:, None], 0, X).astype(np.float32); order = np.argsort(w, kind='stable'); ws = w[order]
    for a in range(0, n, block):
        i, j = start[a], end[min(a + block, n) - 1]; C = np.clip((X[i:j] @ X.T - limit) / (1 - limit), 0, 1)
        for r in np.flatnonzero(own[i:j]) if agree is None else range(j - i):
            same = order[np.searchsorted(ws, w[i + r], 'left'):np.searchsorted(ws, w[i + r], 'right')]
            C[r, same] = 1 if agree is None or np.abs(V[i + r]).sum() == 0 else .5 + .5 * np.clip((V[same] @ V[i + r] - agree) / (1 - agree), 0, 1)
        full = end > start; best = np.zeros((j - i, n), np.float32); best[:, full] = np.maximum.reduceat(C, start[full], axis=1); D = best * share[i:j, None]
        rows = np.arange(a, min(a + block, n)); rows = rows[full[rows]]; S[rows] = np.add.reduceat(D, start[rows] - i, axis=0)
    S = (S + S.T) / 2; np.fill_diagonal(S, 1); return S


if __name__ == '__main__':
    import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'recursive')); import recursive
    g = np.random.default_rng(1); d = 50; law, sport = unit(g.normal(size=(2, d))); near = lambda t, n: unit(t + .8 * unit(g.normal(size=(n, d)))); L, S_ = near(law, 40), near(sport, 40); court = unit(unit(law + unit(g.normal(size=d)) * .3) + unit(sport + unit(g.normal(size=d)) * .3))
    right = other = cold = 0
    for t in range(400):
        q = t % 2; pool, off = (L, S_) if q == 0 else (S_, L); m = g.choice(40, 5, False); noise = unit(g.normal(size=(3, d))); X = np.vstack([court[None], pool[m], noise]); w = np.arange(9); p = g.permutation(9); k = np.zeros(9, int); f = lambda Z: (Z[0] @ law > Z[0] @ sport) == (q == 0); right += f(attend(X, w, p, k, .4, 5.)); cold += f(attend(X, w, p, k, 0, 5.))
        Y = np.vstack([(L, S_)[g.integers(2)][m], noise]); other += f(attend(X, w, p, k, .4, 5., other=(Y, w[:8] + 20, p[:8], k[:8])))
    print(f'planted word of two meanings: right with attention {right / 400:.2f}, without {cold / 400:.2f}, looking at another article {other / 400:.2f}'); assert right > 380 and cold == 200 and 140 < other < 260
    X = unit(g.normal(size=(12, d))); w = np.r_[np.arange(10), 0, 3]; p = np.arange(12); k = g.integers(0, 4, 12)
    for h in HEADS:
        for b, tau in ((0, np.inf), (5, 3.), (50, 1.)): A = weights(X, w, p, k, X, w, p, k, h, b, tau); s = A.sum(1); assert (np.isclose(s, 1, atol=1e-6) | (s == 0)).all() and (A >= 0).all() and A[0, 10] == 0 and (np.diag(A) == 0).all()
    A = weights(X, w, p, k, X, w, p, k, 'ALL', 5, 3.); slow = np.array([0 if j in (2,) or w[j] == w[2] else np.exp(5 * X[2] @ X[j] - abs(2 - j) / 3) for j in range(12)]); assert np.allclose(A[2], slow / slow.sum(), atol=1e-6)
    assert np.array_equal(attend(X, w, p, k, 0, 5.), X) and np.allclose(attend(X[:1], w[:1], p[:1], k[:1], .5, 5.), X[:1]); Z = X.copy()
    for _ in range(30): Z = attend(Z, w, p, k, .5, 5.)
    c = lambda Q_: (Q_ @ Q_.T)[np.triu_indices(12, 1)].mean(); print(f'words washed together: likeness {c(X):.2f} at the start, {c(attend(X, w, p, k, .5, 5.)):.2f} after 1 step, {c(Z):.2f} after 30'); assert c(Z) > .9
    n, voc = 40, 300; V = unit(g.normal(size=(voc, d)) + 1.5 * g.normal(size=(30, d))[g.integers(0, 30, voc)]); strict = g.random(voc) < .3; idf = g.random(voc) * 5 + .5; rows = [np.sort(g.choice(voc, g.integers(1, 15), False)) for _ in range(n)]; B = np.zeros((n, voc), bool)
    for i, r in enumerate(rows): B[i, r] = True
    E = V.copy(); E[strict] = 0; C = np.clip((E @ E.T - .55) / .45, 0, 1); np.fill_diagonal(C, 1); w = np.concatenate(rows); start = np.r_[0, np.cumsum([len(r) for r in rows])[:-1]]; share = np.concatenate([idf[r] / idf[r].sum() for r in rows]).astype(np.float32); new, old = match(V[w], w, strict[w], share, start, .55), recursive.match(B, idf, C.astype(np.float32)); print('attention off against the old matching: largest gap %.1e' % abs(new - old).max()); assert abs(new - old).max() < 1e-5
    T = g.normal(size=(500, d)); M = g.normal(size=(d, d)); assert np.allclose(queries(T, T @ M, 1e-8), M, atol=1e-3); print('self-check passed')
