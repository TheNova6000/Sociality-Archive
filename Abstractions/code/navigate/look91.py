"""look91, question 1: does navigating the space find events in our news? Card C55.   look91.py <0> <scale> <processors>   (Kaggle)
LETTERS = the recipe (tree on letters). NAV-LETTERS = navigation in the same space. TREE-VECTORS, NAV-VECTORS = tree and navigation in the space of learned pieces. NAV-ROPE = navigation with real rotation of the 300 directions. All with 48 hours. One zoom chosen on two sets, used on the third. Read by recount_bench.py against LETTERS."""
import base64, io, json, lzma, sys, numpy as np, pieces_numbers, space as S
from multiprocessing import get_context
from scipy.sparse import csr_matrix
SETS = ('old', 'mid', 'fresh'); CUTS = np.round(np.arange(.04, .92, .02), 2); f1 = lambda c: 2 * c[0] / max(c[1] + c[2], 1); K = {}
def one(q): s, a, b = q; return q, S.navigate(K[a, s], b)
if __name__ == '__main__':
    Z = np.load(io.BytesIO(lzma.decompress(base64.b85decode(pieces_numbers.DATA)))); n = Z['n'].astype(int); at = np.r_[0, np.cumsum(n)]; i = np.concatenate([np.cumsum(Z['i'][a:b].astype(int)) for a, b in zip(at, at[1:])]); B = csr_matrix((np.ones(len(i), np.float32), i, at), (len(n), i.max() + 1)); lab = np.unique(np.concatenate([Z[s + '_row'] for s in SETS])); free = np.setdiff1d(np.arange(len(n)), lab); V = S.pieces_to_vectors(B[free]); X = S.mix(B, V, np.asarray(B.mean(0)).ravel()); print('vectors', V.shape, flush=True); out, G = {}, {}
    for s in SETS:
        y, h = Z[s + '_y'].astype(int), Z[s + '_h'].astype(float); i, j = np.triu_indices(len(y), 1); L = np.eye(len(y)); v = np.zeros(len(i)); v[np.cumsum(Z[s + '_LETTERS_i'].astype(np.int64))] = Z[s + '_LETTERS_v'] / 250; L[i, j] = L[j, i] = v; F = np.exp(-abs(h[:, None] - h[None]) / 48); Q = X[Z[s + '_row']]; C = Q @ Q.T; K['LETTERS', s], K['VECTORS', s], K['ROPE', s] = L * F, C * F, S.rotate(Q, h); out[s] = dict(y=y.tolist(), true=int((y[i] == y[j]).sum()))
        for a, m in (('LETTERS', 'LETTERS'), ('TREE-VECTORS', 'VECTORS')): G[a, s] = dict(zip(map(float, CUTS), S.tree(K[m, s], CUTS)))
        for a in ('NAV-LETTERS', 'NAV-VECTORS', 'NAV-ROPE'): G[a, s] = {}
    with get_context('fork').Pool(int(sys.argv[3])) as p:
        for (s, a, b), g in p.imap_unordered(one, [(s, a, float(b)) for s in SETS for a in ('LETTERS', 'VECTORS', 'ROPE') for b in S.SHARP]): G['NAV-' + a, s][b] = np.unique(g, return_inverse=True)[1]
    M = ['LETTERS', 'NAV-LETTERS', 'TREE-VECTORS', 'NAV-VECTORS', 'NAV-ROPE']; C = {}
    for (a, s), g in G.items(): y = np.array(out[s]['y']); i, j = np.triu_indices(len(y), 1); e = y[i] == y[j]; C[a, s] = {t: (lambda b: np.array([(b & e).sum(), b.sum(), e.sum()], float))(p[i] == p[j]) for t, p in g.items()}
    for a in M:
        for s in SETS: o = [x for x in SETS if x != s]; t = max(G[a, s], key=lambda t: f1(C[a, o[0]][t] + C[a, o[1]][t])); out[s][a] = dict(cut=round(t, 2), groups=G[a, s][t].tolist(), best=float(max(map(f1, C[a, s].values()))))
    json.dump(dict(scale=float(sys.argv[2]), methods=M, sets=out), open('look91.json', 'w')); print('done')
