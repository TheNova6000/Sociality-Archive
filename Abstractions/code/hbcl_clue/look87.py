"""look87: the surprise clue, after HBCL (the owner's non-neural language model). Card C52.   look87.py <0> <scale> <processors>   (Kaggle)
How much less surprising is article B after reading article A? As in HBCL: experts are mixed, then a memory suggests.
Experts for the next words, given A: background (all articles), cache (A's own words), classes (words of the same class as A's words; 200 classes from counts). Memory: triggers, pairs of words that share articles more often than chance; P = experts * lift^strength / Z, the strongest link counts.
Weights by EM and strength by likelihood on ONE task without labels: predict an article's excerpt from its own headline. Links, classes, weights and strength are learned without the labelled articles; only the plain word frequencies count all articles, as in LETTERS.
Clue(A, B) = gain of B after A / gain of B after B, both ways, mean, 0 to 1. HBCL = all parts; CACHE = background and cache only (query likelihood, Ponte and Croft 1998); MIX = mean of LETTERS and HBCL. Then the recipe: 48 hours, average link, cut chosen on two sets, used on the third. Writes look87.json, read by recount_bench.py against LETTERS."""
import base64, io, json, lzma, sys, numpy as np, hbcl_numbers
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.sparse import csr_matrix, diags
from sklearn.cluster import KMeans
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize
SETS = ('old', 'mid', 'fresh'); CUTS = np.round(np.arange(.02, .64, .02), 2); f1 = lambda c: 2 * c[0] / max(c[1] + c[2], 1)
def matrix(Z, k, V): n = Z[k + '_n'].astype(int); return csr_matrix((np.ones(n.sum()), Z[k + '_i'].astype(int), np.r_[0, np.cumsum(n)]), (len(n), V))
class Reader:
    def __init__(s, H, X, train, classes=200):
        s.V = H.shape[1]; A = (H + X).tocsr(); s.once = 1 / (A.sum() + s.V); s.bg = (np.asarray(A.sum(0)).ravel() + .5) / (A.sum() + .5 * s.V + 1); B = (A[train] > 0).astype(float); n = np.asarray(B.sum(0)).ravel(); C = (B.T @ B).tocoo(); m = (C.row != C.col) & (C.data >= 4); r, c, v = C.row[m], C.col[m], C.data[m]; lift = v * len(train) / (n[r] * n[c]); k = lift >= 3; s.links = csr_matrix((np.log(lift[k]), (r[k], c[k])), (s.V, s.V))
        P = csr_matrix((np.log1p(np.maximum(lift, 0)), (r, c)), (s.V, s.V)); s.cl = KMeans(min(classes, s.V // 4), n_init=1, random_state=0).fit_predict(normalize(TruncatedSVD(min(50, s.V // 4), random_state=0).fit_transform(P))); K = s.cl.max() + 1; s.inc = csr_matrix((s.bg / np.bincount(s.cl, s.bg, K)[s.cl], (np.arange(s.V), s.cl)), (s.V, K)); s.of = csr_matrix((np.ones(s.V), (np.arange(s.V), s.cl)), (s.V, K))
        g = np.random.default_rng(87); q = np.array([i for i in g.permutation(train) if H[i].nnz >= 3 and X[i].nnz >= 5]); m = min(4000, int(.7 * len(q))); a, b = q[:m], q[m:m + 1500]; s.w, s.w2, s.strength = None, None, 0.; s.w = s.em(H[a], X[a], (0, 1, 2)); s.w2 = s.em(H[a], X[a], (0, 1)); G = {t: s.like(H[b], X[b], t) for t in (0, .1, .2, .3, .4, .5, .6)}; s.strength = max(G, key=G.get); s.note = dict(weights=[float(v) for v in s.w], cache_only=[float(v) for v in s.w2], strength=s.strength, links=int(k.sum()), per_word={str(t): float(v) for t, v in G.items()}, cache_per_word=float(s.like(H[b], X[b], 0, s.w2)), background_per_word=float(s.like(H[b], X[b], 0, np.array([1., 0, 0]))))
    def experts(s, A): c = np.maximum(np.asarray(A.sum(1)), 1); N = diags(1 / c.ravel()) @ A; return N, (N @ s.of @ s.inc.T)
    def em(s, A, B, use):
        w = np.zeros(3); w[list(use)] = 1 / len(use); N, K = s.experts(A); B = B.tocoo(); p = np.column_stack([s.bg[B.col], np.asarray(N.tocsr()[B.row, B.col]).ravel(), np.asarray(K.tocsr()[B.row, B.col]).ravel()])
        for _ in range(60): r = p * w; r /= r.sum(1, keepdims=True); w = (r * B.data[:, None]).sum(0) / B.data.sum()
        return w
    def predict(s, A, strength, w):
        N, K = s.experts(A); P = w[0] * s.bg[None] + w[1] * N.toarray() + (w[2] * K.toarray() if w[2] else 0)
        if strength:
            L = np.zeros_like(P); A = A.tocsr(); k = s.links
            for i in range(A.shape[0]):
                q = A.indices[A.indptr[i]:A.indptr[i + 1]]
                if len(q): L[i] = np.asarray(k[q].max(0).todense()).ravel()
            P *= np.exp(strength * L); P /= P.sum(1, keepdims=True)
        return P
    def like(s, A, B, strength, w=None):
        t = 0.
        for i in range(0, A.shape[0], 250): P = np.log(s.predict(A[i:i + 250], strength, s.w if w is None else w)); t += B[i:i + 250].multiply(P).sum()
        return t / B.sum()
    def clue(s, A, once, strength, w):
        G = np.vstack([np.asarray((A @ (np.log(s.predict(A[i:i + 200], strength, w)) - np.log(s.bg)[None]).T)).T for i in range(0, A.shape[0], 200)]); own = np.diag(G) + once * np.log(1 + w[1] / np.maximum(np.asarray(A.sum(1)).ravel() + once, 1) / s.once); R = G / np.maximum(own, 1e-9)[None]; return np.clip((R + R.T) / 2, 0, 1)
def made():
    g = np.random.default_rng(0); V = 300; y = np.r_[np.repeat(np.arange(30), 2), np.arange(30, 530)]; t = [g.choice(V, 12, replace=False) for _ in range(530)]; f = lambda n: csr_matrix(np.array([np.bincount(g.permutation(t[a])[:n], minlength=V) for a in y], float)); return f(5), f(8), y
def score(D, S, name, scale, note):
    out = {s: dict(y=D[s]['y'].tolist(), true=int(D[s]['same'].sum())) for s in SETS}
    for a in S:
        C, G = {}, {}
        for s in SETS: d = D[s]; t = linkage(np.clip(1 - S[a][s] * d['fade'], 0, 1), 'average'); G[s] = {float(c): np.unique(fcluster(t, 1 - c + 1e-9, 'distance'), return_inverse=True)[1] for c in CUTS}; C[s] = {c: (lambda b: np.array([(b & d['same']).sum(), b.sum(), d['same'].sum()], float))(g[d['i']] == g[d['j']]) for c, g in G[s].items()}
        for s in SETS: o = [x for x in SETS if x != s]; t = max(G[s], key=lambda t: f1(C[o[0]][t] + C[o[1]][t])); out[s][a] = dict(cut=t, groups=G[s][t].tolist(), best=float(max(map(f1, C[s].values()))))
    json.dump(dict(scale=scale, methods=list(S), sets=out, note=note), open(name, 'w'))
if __name__ == '__main__':
    scale = float(sys.argv[2])
    if scale < 1: H, X, y = made(); R = Reader(H, X, np.arange(60, 560), 20); C = R.clue((H + X).tocsr()[:60], np.zeros(60), R.strength, R.w); np.fill_diagonal(C, 0); print('made-up news', R.note, 'nearest is the partner', float(np.mean(C.argmax(1) == np.arange(60) ^ 1))); sys.exit()
    Z = np.load(io.BytesIO(lzma.decompress(base64.b85decode(hbcl_numbers.DATA)))); V = int(max(Z['h_i'].max(), Z['x_i'].max())) + 1; H, X = matrix(Z, 'h', V), matrix(Z, 'x', V); lab = np.unique(np.concatenate([Z[s + '_row'] for s in SETS])); train = np.setdiff1d(np.arange(H.shape[0]), lab); R = Reader(H, X, train); print(len(train), 'articles read;', R.note, flush=True); D, S = {}, {'LETTERS': {}, 'HBCL': {}, 'CACHE': {}, 'MIX': {}}; A = (H + X).tocsr()
    for s in SETS:
        y, h, r = Z[s + '_y'].astype(int), Z[s + '_h'].astype(float), Z[s + '_row']; i, j = np.triu_indices(len(y), 1); v = np.zeros(len(i)); v[np.cumsum(Z[s + '_LETTERS_i'].astype(np.int64))] = Z[s + '_LETTERS_v'] / 250; D[s] = dict(y=y, i=i, j=j, same=y[i] == y[j], fade=np.exp(-abs(h[i] - h[j]) / 48)); u = Z['once'][r].astype(float); b, c = R.clue(A[r], u, R.strength, R.w)[i, j], R.clue(A[r], u, 0, R.w2)[i, j]; S['LETTERS'][s], S['HBCL'][s], S['CACHE'][s], S['MIX'][s] = v, b, c, (v + b) / 2
    score(D, S, 'look87.json', scale, R.note); print('done')
