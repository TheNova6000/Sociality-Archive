"""Three memory blocks for news, after the owner's Bay's lab (Concept-Graph-Architecture, section 10). Card C53.   Self-check: memory3.py
KNOWLEDGE, permanent: how rare a letter piece, a concept or a combination is in all articles. It is inside the likeness C that comes in.
RUNNING, the newest articles: all grouped at once, average link, likeness fading with e^(-hours/48), cut c1.
SESSION, open stories: groups enter in time order. A group is compared with each story as a whole (cosine of the summed articles), times the story's activation: sum over its reports of (1 + days since)^(-1/2), at most 1 (ACT-R's base level: every report refreshes the story). Best story at c2 or more: the group joins it and refreshes it; else a new story."""
import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
def running(C, h, cuts, slow=False):
    d = abs(h[:, None] - h[None]); F = (1 + d / 24) ** -.5 if slow else np.exp(-d / 48); S = np.clip(1 - C * F, 0, 1); np.fill_diagonal(S, 0); t = linkage(squareform(S, checks=False), 'average'); return {float(c): np.unique(fcluster(t, 1 - c + 1e-9, 'distance'), return_inverse=True)[1] for c in cuts}
def session(C, h, g, cuts):
    """g: groups of running memory. -> {c2: story per article}"""
    k = g.max() + 1; M = np.zeros((k, len(g))); M[g, np.arange(len(g))] = 1; start = np.array([h[g == a].min() for a in range(k)]); o = np.lexsort((np.arange(k), start)); M, start = M[o], start[o]; X0 = M @ C @ M.T; act = M @ (1 + np.maximum(start[None] - h[:, None], 0) / 24) ** -.5; out = {}      # act[a, b]: activation of group a when group b begins
    for c in cuts:
        X, A, own, n, story = np.zeros((k, k)), np.zeros((k, k)), np.zeros(k), 0, np.empty(k, int)
        for b in range(k):
            s = X[:n, b] / np.sqrt(own[:n] * X0[b, b]) * np.minimum(A[:n, b], 1); a = int(s.argmax()) if n and s.max() >= c else n; n += a == n; own[a] += X0[b, b] + 2 * X[a, b]; X[a] += X0[b]; A[a] += act[b]; story[b] = a
        out[float(c)] = np.unique(story[M.argmax(0)], return_inverse=True)[1]
    return out
def surprise(sets, rows):
    """How rare is the whole shared combination? sets: concepts of all articles."""
    inv = {}
    for i, c in enumerate(sets):
        for x in c: inv.setdefault(x, set()).add(i)
    n = len(sets); out = np.zeros((len(rows), len(rows)))
    for a in range(len(rows)):
        for b in range(a):
            s = sets[rows[a]] & sets[rows[b]]
            if s: q = sorted((inv[x] for x in s), key=len); m = q[0] if len(q) == 1 else set.intersection(*q); out[a, b] = out[b, a] = max(np.log(n / max(len(m), 2)) / np.log(n / 2), 0)
    return out
if __name__ == '__main__':
    C = np.full((5, 5), .05); C[:3, :3] = .5; np.fill_diagonal(C, 1); h = np.array([0., 5, 100, 101, 300]); g = running(C, h, [.24])[.24]; assert g[0] == g[1] != g[2] and len(set(g.tolist())) == 4, g
    s = session(C, h, g, [.3, .9]); assert s[.3][2] == s[.3][0] != s[.3][3] and len(set(s[.3].tolist())) == 3, s; assert len(set(s[.9].tolist())) == 4
    r = np.random.default_rng(0); V = r.normal(size=(60, 8)); V /= np.linalg.norm(V, axis=1)[:, None]; C = np.clip(V @ V.T, 0, 1); h = np.sort(r.uniform(0, 200, 60)); g = running(C, h, [.4])[.4]      # against a slow, plain version
    def plain(c):
        S = []; k = sorted(range(g.max() + 1), key=lambda a: (h[g == a].min(), a))
        for a in k:
            m = np.flatnonzero(g == a); v = [(C[np.ix_(m, s)].sum() / np.sqrt(C[np.ix_(m, m)].sum() * C[np.ix_(s, s)].sum()) * min(1, sum((1 + max(h[m].min() - h[q], 0) / 24) ** -.5 for q in s)), -i) for i, s in enumerate(S)]
            if v and max(v)[0] >= c: S[-max(v)[1]] += m.tolist()
            else: S.append(m.tolist())
        return {tuple(sorted(s)) for s in S}
    for c, y in session(C, h, g, [.3, .5, .7]).items(): assert {tuple(np.flatnonzero(y == a).tolist()) for a in set(y.tolist())} == plain(c), c
    print('three memories: a late report joins its story, an unrelated one does not; equal to the plain version')
