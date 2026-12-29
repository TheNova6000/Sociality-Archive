"""The Abstractor's tools, all on one thing: a table K of likenesses between items (1 on the diagonal, 0 = strangers, time included).   Self-check: tools.py
From alone to together:  recipe (tree, average link) | climb (descent: hold and pull) | pushpull (descent: pull and push) | rungs (entropy ladder) | magnets (heat)
Judging a grouping:       closure, stay (random walk)  | lasting (which zooms keep their groups)
Every way returns groupings as arrays 0..k-1. Nothing here sees true groups. Nothing here chooses for you."""
import numpy as np
import descent, ladder as _ladder
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial.distance import squareform
from sklearn.metrics import adjusted_rand_score as ARI
tidy = lambda y: np.unique(y, return_inverse=True)[1]
def fade(C, hours, width=48., slow=False):
    """time into the likenesses: e^(-hours/width), or the slow law of Bay's lab, (1 + days)^(-1/2)"""
    d = abs(hours[:, None] - hours[None]); K = C * ((1 + d / 24) ** -.5 if slow else np.exp(-d / width)); np.fill_diagonal(K, 1); return K
def recipe(K, cuts=(.24,)):
    """our normal system for news (EX27)"""
    D = np.clip(1 - K, 0, 1); np.fill_diagonal(D, 0); t = linkage(squareform(D, checks=False), 'average'); return {float(c): tidy(fcluster(t, 1 - c + 1e-9, 'distance')) for c in cuts}
def climb(K, pulls=np.geomspace(.05, 60, 44)): return dict(zip(map(float, pulls), descent.path(K, pulls)))
def pushpull(K, limits=(.1, .2, .3)): return {float(c): descent.push(K, c) for c in limits}
def rungs(K, start=.05, top=200., nearest=10):
    """card C40; the rung at time 1 is where it stops by itself"""
    return {float(r[0]): r[3] for r in _ladder.ladder(_ladder.near(K, min(nearest, len(K) - 1)), start=start, top=top)}
def magnets(K, q=20, nearest=10, temps=12, settle=20, steps=100, seed=0):
    """card C39: every item is a small magnet, linked ones turn together; which stay together when heated? -> {temperature: groups}, cold to hot"""
    n = len(K); g = np.random.default_rng(seed); A = _ladder.near(K, min(nearest, n - 1)).tocoo(); u = A.row < A.col; i, j, w = A.row[u], A.col[u], A.data[u]; parts = lambda a, b: connected_components(coo_matrix((np.ones(len(a)), (a, b)), (n, n)), False)[1]; J = w * n / (2 * len(i)); top = J.mean() / (np.log(1 + np.sqrt(q))) ; out = {}
    for T in top * np.geomspace(.1, 4, temps):
        p = 1 - np.exp(-J / T); s = np.zeros(n, int); c = np.zeros(len(i))
        for r in range(settle + steps):
            f = (s[i] == s[j]) & (g.random(len(i)) < p); m = parts(i[f], j[f]); s = g.integers(0, q, m.max() + 1)[m]
            if r >= settle: c += m[i] == m[j]
        k = c / steps > .5; out[float(T)] = parts(i[k], j[k])
    return out
def _walk(K, nearest=10): A = _ladder.near(K, min(nearest, len(K) - 1)).toarray() + 1e-9 * np.eye(len(K)); return A.sum(1) / A.sum(), A / A.sum(1, keepdims=True)
def closure(K, y, steps=8):
    """card C39, survey 11: do all members of a group leave to the other groups in the same way? 0 = yes, closed; larger = no (bits lost by zooming out)"""
    pi, P = _walk(K); H = np.eye(y.max() + 1)[y]; Q = H
    for _ in range(steps): Q = P @ Q
    ent = lambda p: -(p * np.log(np.maximum(p, 1e-300))).sum(-1); z = np.bincount(y, pi); T = (H.T * pi) @ Q / np.maximum(z, 1e-300)[:, None]; return float(z @ ent(T) - pi @ ent(Q))
def stay(K, y):
    """chance that a walker stays in its group for one step, worst group"""
    pi, P = _walk(K); H = np.eye(y.max() + 1)[y]; return float(np.min(((H.T * pi) @ (P @ H)).diagonal() / np.maximum(np.bincount(y, pi), 1e-300)))
def lasting(G, same=.9):
    """G: {zoom: groups}, zooms evenly spaced. -> [(how many zooms it lasts, number of groups, groups)], longest first; all alone and all together left out"""
    z = sorted(G); n = len(G[z[0]]); ok = [1 < G[a].max() + 1 < n for a in z]; out, a = [], 0
    for i in range(1, len(z) + 1):
        if i == len(z) or not (ok[a] and ok[i] and ARI(G[z[a]], G[z[i]]) >= same):
            if ok[a]: m = G[z[a + (i - a) // 2]]; out.append((i - a, int(m.max()) + 1, m))
            a = i
    return sorted(out, key=lambda r: -r[0])
if __name__ == '__main__':
    g = np.random.default_rng(1); st, ev = np.repeat(np.arange(4), 15), np.repeat(np.arange(12), 5); K = .08 * (st[:, None] == st) + .5 * (ev[:, None] == ev) + g.uniform(0, .03, (60, 60)); K = (K + K.T) / 2; np.fill_diagonal(K, 1); best = lambda G, y: max(ARI(y, p) for p in G.values()); luck = g.permutation(ev)
    for name, G in (('recipe', recipe(K, np.arange(.02, .8, .02))), ('climb', climb(K)), ('pushpull', pushpull(K, (.06, .3))), ('entropy ladder', rungs(K)), ('magnets', magnets(K))): print('%-15s best agreement with events %.2f, stories %.2f; lasts longest at %s groups' % (name, best(G, ev), best(G, st), [r[1] for r in lasting(G)[:3]]))
    print('closure: events %.3f stories %.3f shuffled %.3f | stay: %.2f %.2f %.2f' % (closure(K, ev), closure(K, st), closure(K, luck), stay(K, ev), stay(K, st), stay(K, luck))); assert closure(K, ev) < closure(K, luck) and stay(K, st) > stay(K, luck) and best(climb(K), ev) > .99 and best(rungs(K), ev) > .99
