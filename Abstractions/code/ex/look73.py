"""What do true groups have in common? Nine properties, the truth against four spoiled groupings. Card C39, section 15.   look73.py <part> <parts>"""
import json, sys, time, numpy as np, worlds, worlds3, look72
from answers import scaled
from scipy.sparse import coo_matrix, diags
from sklearn.cluster import KMeans
from sklearn.neighbors import NearestNeighbors
PROP = ('order', 'raw order', 'closure', 'predict', 'stay', 'links', 'short', 'equation', 'magnet'); BAD = ('cut', 'join', 'shift', 'luck')
def tidy(y): return np.unique(y, return_inverse=True)[1]
def spoil(X, y, g):
    k = y.max() + 1; c = np.bincount(y); n = len(y); a = y.copy(); big = c.argmax(); a[y == big] += (KMeans(2, n_init=3, random_state=0).fit_predict(X[y == big]) * (k - big))
    d = np.full((n, k), np.inf)
    for h in range(k): q = NearestNeighbors(n_neighbors=1).fit(X[y == h]).kneighbors(X)[0][:, 0]; d[:, h] = q
    d[np.arange(n), y] = np.inf; near = d.min(1); to = d.argmin(1); D = np.array([[np.median(np.sort(d[y == a_, b])[:max(3, c[a_] // 20)]) if a_ != b else np.inf for b in range(k)] for a_ in range(k)]); i, j = np.unravel_index(D.argmin(), D.shape); b = y.copy(); b[y == j] = i
    s = y.copy(); q = np.argsort(near)[:int(.15 * n)]; s[q] = to[q]; return dict(cut=tidy(a), join=tidy(b), shift=tidy(s), luck=g.permutation(y))
def walk(X, K=10):
    n = len(X); j = NearestNeighbors(n_neighbors=min(K + 1, n)).fit(X).kneighbors(X, return_distance=False)[:, 1:]; A = coo_matrix((np.ones(j.size), (np.repeat(np.arange(n), j.shape[1]), j.ravel())), shape=(n, n)).tocsr(); A = A.maximum(A.T); return A, diags(1 / np.asarray(A.sum(1)).ravel()) @ A
ent = lambda p: -(p * np.log(np.maximum(p, 1e-300))).sum(-1)
def quad(X):      # smallest singular value of 1, columns, squares and products, each brought to size one: 0 = the points solve one quadratic equation
    d = X.shape[1]; i, j = np.triu_indices(d); return np.c_[np.ones(len(X)), X, X[:, i] * X[:, j]]
def values(X, y, G, M, V, base):
    A, P = G; n, d = X.shape; k = y.max() + 1; c = np.bincount(y, minlength=k); H = np.eye(k)[y]; C = H.T @ X / c[:, None]; W = ((X - C[y]) ** 2).sum(); B = ((X - X.mean(0)) ** 2).sum() - W; deg = np.asarray(A.sum(1)).ravel(); pi = deg / deg.sum()
    if k == 1: return [0.] * 9
    Q = H
    for _ in range(8): Q = P @ Q
    z = np.bincount(y, pi, k); T = (H.T * pi) @ Q / z[:, None]; low = z @ ent(T); gap = low - pi @ ent(Q); info = ent(pi @ Q) - low; vol = np.bincount(y, deg, k); inside = np.bincount(y, np.asarray(A.multiply(H @ H.T).sum(1)).ravel(), k); m = deg.sum(); L = 0.
    for h in range(k): x = X[y == h]; S = np.atleast_2d(np.cov(x.T, bias=True)) + 1e-3 * np.eye(d) if len(x) > 1 else np.eye(d); L += len(x) * (np.log(len(x) / n) - .5 * (np.linalg.slogdet(S)[1] + d * np.log(2 * np.pi) + np.trace(np.linalg.solve(S, np.atleast_2d(np.cov(x.T, bias=True)) if len(x) > 1 else 0 * S))))
    e = sum(c[h] * np.log(np.linalg.eigvalsh(V[y == h].T @ V[y == h] / c[h])[0] + 1e-6) for h in range(k)) / n
    i, j, out = M; life = np.mean([look72.AR(y, q) for _, q in out])
    return [(B / (k - 1)) / (W / (n - k)), B / W, -gap, info - gap, np.diag(T).min(), (inside / m - (vol / m) ** 2).sum(), 2 * L - np.log(n) * (k - 1 + k * (d + d * (d + 1) / 2)), base - e, life]
def one(f, i):
    g = np.random.default_rng([7790, i, sum(map(ord, f))]); W = worlds3 if f in worlds3.TABLES else worlds
    for _ in range(40):
        X, y = W.make(f, g); y = tidy(y)
        if y.max() > 0 and len(X) <= 1500 and np.bincount(y).min() >= 5: break
    else: return None
    X = scaled(X); E = X if X.shape[1] <= 4 else (X - X.mean(0)) @ np.linalg.svd(X - X.mean(0), full_matrices=False)[2][:4].T; V = quad(E / E.std(0)); V = V / np.sqrt((V ** 2).mean(0)); base = np.log(np.linalg.eigvalsh(V.T @ V / len(V))[0] + 1e-6); G = walk(X); M = look72.magnet(X); S = dict(true=y, **spoil(X, y, g)); return dict(name=f, i=i, k=int(y.max()) + 1, n=len(X), **{h: values(X, q, G, M, V, base) for h, q in S.items()})
if __name__ == '__main__':
    p, q = int(sys.argv[1]), int(sys.argv[2]); t = time.time(); m = int(sys.argv[3]) if len(sys.argv) > 3 else 10; R = [r for f, i in [(f, i) for f in (*worlds.FAMILIES, *worlds3.TABLES) for i in range(m)][p::q] if (r := one(f, i))]; json.dump(R, open(f'results/ex/look73-{p}.json', 'w')); print('done', len(R), f'{time.time() - t:.0f} s')
