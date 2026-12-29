"""AuToMATo (Huber, Kalisnik & Schnider, arXiv 2408.06958v3), written from the paper; details not in the paper (order of merging, one-way neighbour lists, band) were
read in the authors' and GUDHI's public code, none of which is copied. Card C26.   Self-check: peaks.py
Hills of the density: walk from dense to thin points; a point joins the hill of its densest neighbour; two hills that meet are joined, the lower peak's height above the
meeting point is its prominence. Kept: hills with a prominence of at least twice the 65% point of how far the diagram moves when the data are drawn again."""
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
from scipy.spatial import cKDTree

def density(X, k=10):
    """Log of the distance-to-measure density without its constant, and the k nearest neighbours (the point itself counts)."""
    k = min(k, len(X)); T, N = cKDTree(X).query(X, k); T, N = T.reshape(len(X), k), N.reshape(len(X), k); return -np.log(np.maximum((T ** X.shape[1]).mean(1), 1e-300)), N

def hills(f, N):
    """first: per point the hill it joins first; merges: (prominence, hill, hill, peak, meeting height); top: peak height per hill. Hills that never meet stay apart."""
    n = len(f); order = np.argsort(-f, kind='stable'); rank = np.empty(n, int); rank[order] = np.arange(n); L = np.sort(rank[N[order]], axis=1).tolist(); g = f[order].tolist(); hill = [0] * n; boss = []; peak = []; merges = []
    def find(a):
        while boss[a] != a: boss[a] = boss[boss[a]]; a = boss[a]
        return a
    for i in range(n):
        up = L[i]
        if up[0] >= i: hill[i] = len(boss); boss.append(len(boss)); peak.append(i); continue
        h = hill[i] = hill[up[0]]; a = find(h)
        for j in up[1:]:
            if j >= i: break
            b = find(hill[j])
            if a != b:
                if peak[a] > peak[b]: a, b = b, a                     # a = the higher peak stays
                merges.append((g[peak[b]] - g[i], h, hill[j], g[peak[b]], g[i])); boss[b] = a
    first = np.empty(n, int); first[order] = hill; return first, merges, len(boss)

def cut(first, merges, m, width):
    """Labels when every hill with less prominence than width is joined to the one it meets."""
    boss = np.arange(m)
    def find(a):
        while boss[a] != a: a = boss[a]
        return a
    for p, a, b, *_ in sorted(merges):
        if p >= width: break
        boss[find(b)] = find(a)
    return np.unique(np.array([find(a) for a in range(m)])[first], return_inverse=True)[1]

def move(A, B, tol=1e-3):
    """Bottleneck distance between two diagrams (rows: peak, meeting height); a point may also go to the diagonal at half its prominence. Within a share tol."""
    a, b = (A[:, 0] - A[:, 1]) / 2, (B[:, 0] - B[:, 1]) / 2; hi = max(a.max(initial=0), b.max(initial=0)); lo = 0.
    def fits(e):                                                      # all points too prominent for the diagonal need partners; both sides can be asked apart (Mendelsohn & Dulmage)
        for P, p, Q in ((A, a, B), (B, b, A)):
            big = P[p > e]
            if len(big):
                if not len(Q): return False
                M = csr_matrix(np.abs(big[:, None] - Q[None]).max(2) <= e)
                if (maximum_bipartite_matching(M, perm_type='column') < 0).any(): return False
        return True
    while hi - lo > tol * max(hi, 1e-12):
        mid = (lo + hi) / 2
        if fits(mid): hi = mid
        else: lo = mid
    return hi

def automato(X, r, B=1000, alpha=.35, k=10):
    """X must be scaled before (the authors: every feature to 0..1). Returns labels, the band width, and (first, merges, hills) for other cuts."""
    dia = lambda M: np.array([(p, s) for *_, p, s in M]).reshape(-1, 2); H = hills(*density(X, k)); D = dia(H[1]); n = len(X)
    t = np.sort([move(dia(hills(*density(X[r.integers(n, size=n)], k))[1]), D) for _ in range(B)]); width = 2 * t[int(np.ceil(B * (1 - alpha))) - 1]; return cut(*H, width), float(width), H

if __name__ == '__main__':
    from itertools import permutations
    from sklearn.metrics import adjusted_rand_score as ar
    r = np.random.default_rng(7)
    def slow(A, B):                                                   # try every way to pair the points, the diagonal included
        n, m = len(A), len(B); best = 9e9
        for q in permutations(range(n + m)):
            c = 0.
            for i, j in enumerate(q):
                if i < n: c = max(c, np.abs(A[i] - B[j]).max() if j < m else (A[i, 0] - A[i, 1]) / 2)
                elif j < m: c = max(c, (B[j, 0] - B[j, 1]) / 2)
            best = min(best, c)
        return best
    for _ in range(25): A, B = (np.sort(r.uniform(size=(int(r.integers(1, 4)), 2)), axis=1)[:, ::-1] for _ in 'ab'); assert abs(move(A, B, 1e-6) - slow(A, B)) < 1e-5
    assert move(np.zeros((0, 2)), np.array([[1., 0]])) == .5 or abs(move(np.zeros((0, 2)), np.array([[1., 0]])) - .5) < 1e-3
    x = np.arange(7.); f = np.array([1, 5, 2, 4, 1.5, 3, .5]); N = np.array([[i, max(i - 1, 0), min(i + 1, 6)] for i in range(7)]); first, M, m = hills(f, N); assert m == 3 and sorted(round(p[0], 2) for p in M) == [1.5, 2.]        # three hills on a line: heights 5, 4, 3; valleys 2 and 1.5
    assert len(set(cut(first, M, m, 1.7))) == 2 and len(set(cut(first, M, m, 9))) == 1 and len(set(cut(first, M, m, 0))) == 3
    y = np.repeat([0, 1, 2], 100); X = r.normal(size=(300, 2)) + 9 * np.c_[y == 1, y == 2]; one = lambda X: automato((X - X.min(0)) / np.ptp(X, axis=0), r, 100); p, w, _ = one(X); assert ar(y, p) > .97, len(set(p))
    t = r.uniform(0, 2 * np.pi, 400); y = np.repeat([0, 1], 200); R = np.where(y, 3, 1) + r.normal(0, .05, 400); p, *_ = one(np.c_[R * np.cos(t), R * np.sin(t)]); print('two rings', ar(y, p)); g = [len(set(one(r.normal(size=(300, 2)))[0])) for _ in range(6)]; one(r.normal(size=(12, 2))); one(r.normal(size=(60, 10))); print('peaks: all checks pass; groups in six Gaussians', g)
