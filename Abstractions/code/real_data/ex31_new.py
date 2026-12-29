"""The arms NEW, NEW0, NEW-X of EX31 (card C73, "Added"): every comparison on the vectors after attention.
Words of an article: those of the title, of the first two sentences, and the 30 of the whole text with the highest TF-IDF (rarity from the learning part; a word found in only one article is
not among the 30). Every occurrence of such a word looks at the words around it in the running text (title and text, stop words left out but counted in the distance) and is moved by the
rule of attention.py (a .3, b 2, tau 3, centre); several occurrences: the mean, made length 1.
Matching: every word takes its best partner in the other article, by the moved vectors alone, both ways, weighed by rarity. The same word, names and numbers too, counts only as far as its two
moved vectors agree, and a name may match another name. Words without a vector match only themselves, with 1.
NEW0: vectors not moved. NEW-X: each occurrence looks at the same place of another article of the same set (beyond its end: from its start again)."""
import numpy as np
from scipy.sparse import csr_matrix
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS as STOP
import att_tagger as B
from ex31_attention import A, BETA, TAU, LIMIT, one, unit

KINDS = ('NEW', 'NEW0', 'NEW-X')


def running(title, lead, text):
    """words, places, and how many of them stand in title and first two sentences"""
    first = len(B.tokens(f'{title} . {lead}'))
    out = [(one(x), p) for p, x in enumerate(B.tokens(f'{title} . {text}')) if x[0].isalnum() and x.lower() not in STOP]
    out = [(c, p) for c, p in out if c not in STOP and (len(c) > 1 or c.isdigit())]
    return [c for c, _ in out], [p for _, p in out], sum(p < first for _, p in out)


def choose(w, near, idf, often, most):
    """numbers of the words that stand for the article"""
    u, n = np.unique(w, return_counts=True)
    ok = often[u]
    u, n = u[ok], n[ok]
    top = u[np.argsort(-(1 + np.log(n)) * idf[u], kind='stable')[:most]]
    return np.union1d(w[:near], top).astype(int)


def move(E, centre, w, p, chosen, other=None, a=A):
    """moved vector of every chosen word of one article"""
    here = np.isin(w, chosen)
    wo, po = w[here], p[here]
    X = E[wo]
    if a:
        wy, py = (w, p) if other is None else other
        if other is not None and len(py):
            po = po % (py[-1] + 1)
        k = np.abs(E[wy]).sum(1) > 0
        wy, py = wy[k], py[k]
        ok = (wo[:, None] != wy[None]) & (np.abs(X).sum(1) > 0)[:, None]
        go = ok.any(1)
        if go.any():
            s = np.where(ok, BETA * (X @ E[wy].T) - np.abs(po[:, None].astype(np.float32) - py[None]) / TAU, -np.inf)[go]
            s = np.exp(s - s.max(1, keepdims=True))
            s /= s.sum(1, keepdims=True)
            X = X.copy()
            X[go] = unit((1 - a) * X[go] + a * (s @ (E[wy] - centre)))
    M = np.zeros((len(chosen), E.shape[1]), np.float32)
    np.add.at(M, np.searchsorted(chosen, wo), X)
    return unit(M).astype(np.float32)


def limits(X, art, w, seed=31, pairs=1000000):
    """X: {kind: vectors of the learning part}. The level that as many random pairs of unlike words of unlike articles pass as pass .55 without attention."""
    g = np.random.default_rng(seed)
    f = np.flatnonzero(np.abs(X['NEW0']).sum(1) > 0)
    i, j = g.choice(f, pairs), g.choice(f, pairs)
    ok = (w[i] != w[j]) & (art[i] != art[j])
    i, j = i[ok], j[ok]
    c = {k: np.concatenate([np.einsum('ij,ij->i', x[i[a:a + 100000]], x[j[a:a + 100000]]) for a in range(0, len(i), 100000)]) for k, x in X.items()}
    over = float((c['NEW0'] > LIMIT).mean())
    return {k: LIMIT if k == 'NEW0' else float(np.quantile(v, 1 - over)) for k, v in c.items()}, over


class Match:
    """art, w, share: article, word number and share of the rarity of every word of every article, in order of the articles. part(lo, hi): articles lo to hi against themselves and all later ones."""
    def __init__(self, X, art, w, share, n, limit):
        self.n, self.limit = n, limit
        bare = np.abs(X).sum(1) == 0
        voc, col = np.unique(w[bare], return_inverse=True)
        shape = (n, max(len(voc), 1))
        self.S1 = csr_matrix((share[bare].astype(np.float32), (art[bare], col)), shape)
        self.S2 = csr_matrix((np.ones(bare.sum(), np.float32), (art[bare], col)), shape)
        self.X, self.art, self.share = X[~bare], art[~bare], share[~bare].astype(np.float32)

    def part(self, lo, hi):
        there = (self.S1[lo:hi] @ self.S2[lo:].T).toarray().astype(np.float32)          # how well the articles lo to hi are answered by article lo and later
        back = (self.S2[lo:hi] @ self.S1[lo:].T).toarray().astype(np.float32)           # and the other way round
        a, b = np.searchsorted(self.art, [lo, hi])
        X, art, share = self.X[a:], self.art[a:], self.share[a:]
        if b > a:
            has, first = np.unique(art, return_index=True)
            scale = lambda x: np.clip((x - self.limit) / (1 - self.limit), 0, 1)
            C = X[:b - a] @ X.T
            mine = first[has < hi]
            there[np.ix_(has[has < hi] - lo, has - lo)] += np.add.reduceat(scale(np.maximum.reduceat(C, first, axis=1)) * share[:b - a, None], mine, axis=0)
            back[np.ix_(has[has < hi] - lo, has - lo)] += np.add.reduceat(scale(np.maximum.reduceat(C, mine, axis=0)) * share[None], first, axis=1)
        return (there + back) / 2


def pieces(art, n, words=256):
    """articles in runs of about so many words"""
    size, out, lo, c = np.bincount(art, minlength=n), [], 0, 0
    for a in range(n):
        c += size[a]
        if c >= words or a == n - 1:
            out.append((lo, a + 1))
            lo, c = a + 1, 0
    return out


def fill(parts, n):
    """[(lo, hi, block)] -> upper half as one row"""
    out = np.zeros(n * (n - 1) // 2, np.float32)
    start = lambda a: a * n - a * (a + 1) // 2
    for lo, hi, M in parts:
        for a in range(lo, hi):
            out[start(a):start(a + 1)] = M[a - lo, a - lo + 1:]
    return np.clip(out, 0, 1)


def check():
    g = np.random.default_rng(2)
    d, voc, n = 50, 200, 23
    E = unit(g.normal(size=(voc, d)) + 1.5 * g.normal(size=(20, d))[g.integers(0, 20, voc)]).astype(np.float32)
    E[:15] = 0
    idf, c = g.random(voc) * 5 + .5, np.full(d, .01, np.float32)
    W = [g.choice(voc, g.integers(1, 40)) for _ in range(n)]
    P = [np.sort(g.choice(90, len(w), False)) for w in W]
    L = [choose(w, 3, idf, np.ones(voc, bool), 6) for w in W]
    assert all(set(w[:3]) <= set(l) and len(l) <= 9 for w, l in zip(W, L))
    for kind in KINDS:
        V = [move(E, c, W[k], P[k], L[k], (W[k - 1], P[k - 1]) if kind == 'NEW-X' else None, 0 if kind == 'NEW0' else A) for k in range(n)]
        art, w = np.repeat(np.arange(n), [len(x) for x in L]), np.concatenate(L)
        share = idf[w] / np.bincount(art, idf[w], n)[art]
        M = Match(np.concatenate(V), art, w, share, n, .5)
        fast = fill([(lo, hi, M.part(lo, hi)) for lo, hi in pieces(art, n, 17)], n)
        slow = []
        for a in range(n):
            for b in range(a + 1, n):
                C = np.clip((V[a] @ V[b].T - .5) / .5, 0, 1)
                C[(L[a][:, None] == L[b][None]) & (np.abs(V[a]).sum(1) == 0)[:, None]] = 1
                slow.append((share[art == a] @ C.max(1) + share[art == b] @ C.max(0)) / 2)
        assert abs(fast - np.array(slow)).max() < 1e-4, abs(fast - np.array(slow)).max()
    # one occurrence by hand
    w, p = W[0], P[0]
    k = next(q for q in range(len(w)) if w[q] >= 15 and (w == w[q]).sum() == 1)
    f = np.array([0 if x == w[k] or x < 15 else np.exp(BETA * E[w[k]] @ E[x] - abs(int(p[k]) - int(y)) / TAU) for x, y in zip(w, p)])
    assert np.allclose(move(E, c, w, p, np.array([w[k]]))[0], unit(.7 * E[w[k]] + .3 * (f / f.sum()) @ (E[w] - c)), atol=1e-5)
    # a word of two meanings in two unlike articles: matched less after attention; in two articles of one meaning less is lost
    law, sport = unit(g.normal(size=(2, d)))
    near = lambda t, m: unit(t + .8 * unit(g.normal(size=(m, d))))
    F = np.vstack([unit(law + sport)[None], near(law, 20), near(sport, 20)]).astype(np.float32)
    text = lambda pool: np.insert(g.choice(pool, 8, False), 4, 0)
    lost = {'unlike': [], 'like': []}
    for _ in range(50):
        T = [text(np.arange(1, 21)), text(np.arange(21, 41)), text(np.arange(1, 21))]
        def match_(a, b, kind):
            v = [move(F, np.zeros(d, np.float32), T[k], np.arange(9), np.array([0]), a=0 if kind == 'NEW0' else A) for k in (a, b)]
            return Match(np.concatenate(v), np.array([0, 1]), np.array([0, 0]), np.ones(2), 2, .55).part(0, 2)[0, 1]
        for name, b in (('unlike', 1), ('like', 2)):
            assert abs(match_(0, b, 'NEW0') - 1) < 1e-5
            lost[name].append(1 - match_(0, b, 'NEW'))
    assert min(lost['unlike']) > .01 and np.mean(lost['unlike']) > 2 * np.mean(lost['like']), {k: np.mean(v) for k, v in lost.items()}
    print('checks of NEW passed: fast matching = slow count; word of two meanings loses %.3f of its match between unlike articles, %.3f between like ones' % (np.mean(lost['unlike']), np.mean(lost['like'])), flush=True)
