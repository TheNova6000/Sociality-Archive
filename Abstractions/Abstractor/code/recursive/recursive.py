"""The recursive Abstractor: one matching rule used again on its own results. Card C58, idea ../../RECURSIVE.md.   Self-check: recursive.py
words -> articles: match(). articles -> events: tree with time. Then again and again: groups are matched part by part, corrected by shuffled news with the same groups, joined at the height where real news joins most beyond shuffled news. Stops by itself."""
import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
CUTS = np.round(np.arange(.02, .8, .005), 3); tidy = lambda y: np.unique(y, return_inverse=True)[1]
def match(B, idf, C=None):
    """B: things x words, true/false; C: worth of a pair of words (None = only equal words). Every word takes its best partner."""
    M = B * idf; M = (M / np.maximum(M.sum(1, keepdims=True), 1e-9)).astype(np.float32); best = B.T.astype(np.float32) if C is None else np.stack([C[:, b].max(1) if b.any() else np.zeros(len(C), np.float32) for b in B], 1); S = M @ best; S = (S + S.T) / 2; np.fill_diagonal(S, 1); return S
def lift(K, g, how='best'):
    """likeness of groups from the likeness of their parts: mean of best partners both ways ('best'), or plain mean ('bag')"""
    k = g.max() + 1; H = np.eye(k, dtype=np.float32)[g]; z = H.sum(0)
    if how == 'bag': S = H.T @ K @ H / np.outer(z, z)
    else: b = np.stack([K[:, g == a].max(1) for a in range(k)], 1); S = H.T @ b / z[:, None]; S = (S + S.T) / 2
    np.fill_diagonal(S, 1); return S
def shuffle(B, g, rounds=8):
    """things exchange words; every thing keeps its number of words, every word its number of things"""
    rows = [set(np.flatnonzero(b).tolist()) for b in B]
    for _ in range(rounds):
        p = g.permutation(len(B))
        for a, b in zip(p[::2], p[1::2]):
            x, y = rows[a] - rows[b], rows[b] - rows[a]
            if x and y: pool = g.permutation(np.array(sorted(x | y))).tolist(); c = rows[a] & rows[b]; rows[a] = c | set(pool[:len(x)]); rows[b] = c | set(pool[len(x):])
    out = np.zeros_like(B)
    for a, r in enumerate(rows): out[a, list(r)] = True
    return out
def tree(S): D = np.clip(1 - S, 0, 1); np.fill_diagonal(D, 0); return linkage(squareform((D + D.T) / 2, checks=False), 'average')
cut = lambda t, c: tidy(fcluster(t, 1 - c + 1e-9, 'distance'))
def fair(K, null):
    """take away what shuffled news gives the same groups -> corrected likeness, corrected copies (each by the others)"""
    s = sum(null); n = len(null); fix = lambda S, m: np.clip((S - m) / np.maximum(1 - m, .05), 0, 1); return fix(K, s / n), [fix(x, (s - x) / (n - 1)) for x in null]
def height(t, null_trees):
    """the cut where real news makes most joins more than shuffled news (after the gap statistic); None unless this surplus is larger than in 95% of the shuffled copies themselves"""
    j = lambda t: ((1 - t[:, 2])[None] >= CUTS[:, None] - 1e-9).sum(1); real, luck = j(t), np.array([j(x) for x in null_trees]); m, n = luck.sum(0), len(luck); more = real - m / n; own = [(x - (m - x) / (n - 1)).max() for x in luck]; return float(CUTS[more.argmax()]) if more.max() > np.quantile(own, .95) else None
def climb(K, null, g, how='best', correct=True, most=6):
    """K: articles, no time; null: the same from shuffled news; g: events. -> rounds: groups of articles, cut, tree over the things of the round"""
    out, whole = [], g.copy()
    for _ in range(most):
        K, null = lift(K, g, how), [lift(x, g, how) for x in null]
        if len(K) < 3: break
        if correct: K, null = fair(K, null)
        t = tree(K); c = height(t, [tree(x) for x in null]); q = dict(cut=c, before=whole.copy(), tree=t)
        if c is None: out.append(q | dict(groups=None)); break
        g = cut(t, c); whole = g[whole]; out.append(q | dict(groups=whole.copy()))
    return out
def f1(p, y): i, j = np.triu_indices(len(y), 1); a, b = p[i] == p[j], y[i] == y[j]; return 2 * (a & b).sum() / max(a.sum() + b.sum(), 1)
def made_up(g, stories=12, singles=80, voc=1500):
    ev, st, W = [], [], []; e = 0; idf = np.log(1 / (1 / np.arange(1, voc + 1) ** .8)) + 1; pr = 1 / np.arange(1, voc + 1) ** .8; pr /= pr.sum(); pick = lambda n: set(g.choice(voc, n, False, pr).tolist()); rare = lambda n: set(g.integers(voc // 4, voc, n).tolist())
    for s in range(stories + singles):
        about = rare(5)
        for _ in range(3 if s < stories else 1):
            fact = rare(6)
            for _ in range(g.integers(1, 4) if s < stories else 1): W.append({w for w in about if g.random() < .7} | {w for w in fact if g.random() < .8} | pick(8)); ev.append(e); st.append(s)
            e += 1
    B = np.zeros((len(W), voc), bool)
    for i, w in enumerate(W): B[i, list(w)] = True
    return B, np.log(len(W) / np.maximum(B.sum(0), 1)), np.array(ev), np.array(st)
if __name__ == '__main__':
    g = np.random.default_rng(3); B, idf, ev, st = made_up(g); K = match(B, idf); x, y = B[0], B[5]; m = idf * x; slow = (m[x & y].sum() / m.sum() + (idf * y)[x & y].sum() / (idf * y).sum()) / 2; assert abs(K[0, 5] - slow) < 1e-5 and np.allclose(match(B, idf, np.eye(B.shape[1], dtype=np.float32)), K, atol=1e-5)
    X = shuffle(B, g); assert (X.sum(1) == B.sum(1)).all() and (X.sum(0) == B.sum(0)).all() and (X != B).any(); h = np.array([0, 0, 1, 2, 2]); Q = K[:5, :5]; L = lift(Q, h); assert abs(L[0, 2] - (np.mean([max(Q[a, 3], Q[a, 4]) for a in (0, 1)]) + np.mean([max(Q[b, 0], Q[b, 1]) for b in (3, 4)])) / 2) < 1e-5
    N = [match(shuffle(B, g), idf) for _ in range(30)]; R = climb(K, N, ev); print('made-up news:', len(B), 'articles; story F1 of events alone %.2f' % f1(ev, st), '| rounds', [(r['cut'], None if r['groups'] is None else round(f1(r['groups'], st), 2)) for r in R]); assert R[0]['groups'] is not None and f1(R[0]['groups'], st) > f1(ev, st) + .2
    wrong = 0
    for q in range(20): Z = shuffle(B, g); r = climb(match(Z, idf), N, ev, most=1)[0]; wrong += r['groups'] is not None
    print('shuffled news: a level is wrongly found in', wrong, 'of 20'); assert wrong <= 5
