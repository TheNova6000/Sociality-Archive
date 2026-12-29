"""Words as in attention_prepare.py, the attention rule of attention.py (head ALL, unchanged) and the matching word by word, made to run in parts for 8,000 articles. EX31, card C73.
    x_i' = (1 - a) x_i + a * sum_j softmax_j( b <x_i, x_j> - gap(i, j) / tau ) (x_j - centre)      a .3, b 2, tau 3
Names, numbers and words GloVe does not know match only themselves."""
import re
import numpy as np
from scipy.sparse import csr_matrix
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS as STOP
import att_tagger as B

A, BETA, TAU, LIMIT = .3, 2, 3, .55
KIND = {'PROPN': 1, 'NUM': 2, 'VERB': 3}
INSIDE = {'ADJ', 'NOUN', 'PROPN', 'NUM'}
LIGHT = set('say says said saying tell tells told get gets got make makes made take takes took taken give gives gave given go goes went come comes came see seen seek seeks sought ask asks asked have has had do does did be been being'.split())
unit = lambda X: X / np.maximum(np.linalg.norm(X, axis=-1, keepdims=True), 1e-9)


def one(w):
    w = w.lower()
    w = w[:-2] if w.endswith("'s") else w
    return w[:-1] if len(w) > 4 and w.endswith('s') and not w.endswith(('ss', 'us', 'is')) else w


def concepts(tagger, text):
    """(word, place, is it a name or number) of every word that carries meaning"""
    w, out = B.tokens(text), []
    for p, (a, t) in enumerate(zip(w, tagger.tag(w) if w else [])):
        c = one(a)
        if c in STOP or len(c) < 2 and not c.isdigit():
            continue
        if t in INSIDE or t == 'VERB' and c not in LIGHT and len(c) > 2:
            out.append((c, p, any(x.isdigit() for x in c) or KIND.get(t, 0) in (1, 2)))
    return out


def step(X, w, p, centre, a=A):
    """one step of attention inside one article; a word does not look at itself, at the same word, or at words without vector"""
    if a == 0 or len(w) == 0:
        return X.copy()
    known = np.abs(X).sum(1) > 0
    ok = (w[:, None] != w[None]) & known[None] & known[:, None]
    s = np.where(ok, BETA * (X @ X.T) - np.abs(p[:, None].astype(float) - p[None]) / TAU, -np.inf)
    s = np.exp(s - np.where(ok.any(1), s.max(1), 0)[:, None])
    s[~ok] = 0
    s /= np.maximum(s.sum(1, keepdims=True), 1e-30)
    go, Z = s.sum(1) > .5, X.copy()
    Z[go] = unit((1 - a) * X[go] + a * (s @ (X - centre))[go])
    return Z


def moved(W, P, E, centre, a=A):
    """W, P: word numbers and places of every article -> vectors of its different words, their numbers, where each article begins"""
    X, w_, start, n = [np.zeros((0, E.shape[1]), np.float32)], [np.zeros(0, int)], [], 0
    for w, p in zip(W, P):
        V = step(E[w], w, p, centre, a)
        u, inv = np.unique(w, return_inverse=True)
        M = np.zeros((len(u), E.shape[1]), np.float32)
        np.add.at(M, inv, V)
        X.append(unit(M)); w_.append(u); start.append(n)
        n += len(u)
    return np.concatenate(X).astype(np.float32), np.concatenate(w_), np.array(start)


def level(W, P, E, strict, centre, seed=12):
    """the limit of the matching after attention: as many random pairs of unlike words pass it as pass .55 without attention. No labels."""
    g = np.random.default_rng(seed)
    full = np.array([k for k, w in enumerate(W) if len(w) >= 6])
    some = g.choice(full, min(1500, len(full)), False)

    def random_pairs(a):
        X, w, st = moved([W[k] for k in some], [P[k] for k in some], E, centre, a)
        art = np.repeat(np.arange(len(st)), np.diff(np.r_[st, len(w)]))
        f = np.flatnonzero(~strict[w])
        q = np.random.default_rng(seed + 1)
        i, j = q.choice(f, 1000000), q.choice(f, 1000000)
        ok = (w[i] != w[j]) & (art[i] != art[j])
        return np.einsum('ij,ij->i', X[i[ok]], X[j[ok]])
    over = float((random_pairs(0) > LIMIT).mean())
    return float(np.quantile(random_pairs(A), 1 - over)), over


class Match:
    """Every word of one article looks for its best partner in the other; mean of both ways, weighed by rarity. part(k, parts) can run in several processes."""
    def __init__(self, X, w, start, strict, idf, limit):
        n = len(start)
        art = np.repeat(np.arange(n), np.diff(np.r_[start, len(w)]))
        share = idf[w] / np.maximum(np.bincount(art, idf[w], n), 1e-9)[art]
        own = strict[w]
        voc, col = np.unique(w[own], return_inverse=True)
        shape = (n, max(len(voc), 1))
        self.S1 = csr_matrix((share[own].astype(np.float32), (art[own], col)), shape)
        self.S2 = csr_matrix((np.ones(own.sum(), np.float32), (art[own], col)), shape).T.tocsr()
        self.X, self.art, self.share = X[~own], art[~own], share[~own].astype(np.float32)
        self.has, self.first = np.unique(self.art, return_index=True)       # articles with plain words and where they begin
        self.n, self.limit = n, limit

    def part(self, k, parts):
        """rows of a share of the articles -> (articles, their one-way likeness to all)"""
        rows = np.array_split(np.arange(self.n), parts)[k]
        S = (self.S1[rows] @ self.S2).toarray().astype(np.float32)
        lo, hi = np.searchsorted(self.art, [rows[0], rows[-1] + 1]) if len(rows) else (0, 0)
        for a in range(lo, hi, 256):
            b = min(a + 256, hi)
            C = self.X[a:b] @ self.X.T
            best = np.maximum.reduceat(C, self.first, axis=1)
            best = np.clip((best - self.limit) / (1 - self.limit), 0, 1) * self.share[a:b, None]
            who, at = np.unique(self.art[a:b], return_index=True)
            S[np.ix_(who - rows[0], self.has)] += np.add.reduceat(best, at, axis=0)
        return rows, S


def join(parts, n):
    S = np.zeros((n, n), np.float32)
    for rows, x in parts:
        S[rows] = x
    S = (S + S.T) / 2
    np.fill_diagonal(S, 1)
    return S


def check():
    """the fast matching against a slow count; the step against its formula; the planted word of two meanings"""
    g = np.random.default_rng(1)
    d, voc, n = 50, 300, 40
    E = unit(g.normal(size=(voc, d)) + 1.5 * g.normal(size=(30, d))[g.integers(0, 30, voc)]).astype(np.float32)
    E[:10] = 0
    strict, idf = g.random(voc) < .3, g.random(voc) * 5 + .5
    strict[:10] = True
    W = [g.choice(voc, g.integers(0, 15)) for _ in range(n)]
    P = [np.arange(len(w)) * 2 for w in W]
    X, w, st = moved(W, P, E, np.zeros(d))
    M = Match(X, w, st, strict, idf, .5)
    fast = join([M.part(k, 7) for k in range(7)], n)
    end, slow = np.r_[st[1:], len(w)], np.zeros((n, n))
    for a in range(n):
        for b in range(n):
            wa, wb = w[st[a]:end[a]], w[st[b]:end[b]]
            for r in range(len(wa)):
                c = [1. if strict[wa[r]] and wa[r] == y else 0. if strict[wa[r]] or strict[y] else max(0, (X[st[a] + r] @ X[st[b] + q] - .5) / .5) for q, y in enumerate(wb)]
                slow[a, b] += idf[wa[r]] / idf[wa].sum() * max(c, default=0)
    slow = (slow + slow.T) / 2
    np.fill_diagonal(slow, 1)
    assert abs(fast - slow).max() < 1e-4, abs(fast - slow).max()
    w, p = np.array([20, 21, 22, 20, 3, 25]), np.array([0, 2, 3, 6, 7, 9])
    c = np.full(d, .01)
    V, new = E[w], step(E[w], w, p, c)
    look = {j: np.exp(BETA * V[0] @ V[j] - p[j] / TAU) for j in (1, 2, 5)}
    want = unit(.7 * V[0] + .3 * sum(v * (V[j] - c) for j, v in look.items()) / sum(look.values()))
    assert np.allclose(new[0], want, atol=1e-5) and (new[4] == 0).all()
    law, sport = unit(g.normal(size=(2, d)))
    near = lambda t, k: unit(t + .8 * unit(g.normal(size=(k, d))))
    L, S, right = near(law, 40), near(sport, 40), 0
    court = unit(law + sport)
    for t in range(200):
        Y = np.vstack([court[None], (L, S)[t % 2][g.choice(40, 5, False)], unit(g.normal(size=(3, d)))])
        z = step(Y, np.arange(9), g.permutation(9), np.zeros(d))[0]
        right += (z @ law > z @ sport) == (t % 2 == 0)
    assert right > 185, right
    print(f'attention checks passed: fast matching = slow count, word of two meanings right {right / 200:.2f}', flush=True)
