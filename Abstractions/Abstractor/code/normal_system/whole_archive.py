"""Average link with a cut, for a whole archive, without the full table. Card C45, section 5.   Self-check: whole_archive.py
Why the answer is the same: two groups are joined only if the mean of their pair scores is at least the cut, so at least one pair between them reaches it. Joined articles are therefore always linked by a chain of pairs at or above the cut. Articles in different chains never meet, so each chain can be solved alone.
Time: with score = mean cosine x exp(-hours apart / width) and cosines up to 1, a pair further apart than width x ln(1 / cut) can never reach the cut. For 48 hours and .24 that is 68.5 hours: the recipe has its own time limit for a single link; a chain can last longer."""
import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial.distance import squareform
def scores(clues, h, a, b, width):
    """clues: list of (rows of length 1, sparse; known, bool per article). -> table for the articles a against b."""
    total = np.zeros((len(a), len(b))); many = np.zeros_like(total)
    for M, known in clues: k = known[a][:, None] & known[b][None]; total += np.where(k, (M[a] @ M[b].T).toarray(), 0); many += k
    return total / np.maximum(many, 1) * np.exp(-abs(h[a][:, None] - h[b][None]) / width)
def chains(clues, h, cut, width, block=256):
    """Which articles are linked by pairs at or above the cut? Works in blocks over time."""
    n = len(h); o = np.argsort(h, kind='stable'); t = h[o]; reach = width * np.log(1 / cut); I, J = [], []
    for s in range(0, n, block):
        e = min(s + block, n); b = np.arange(s, np.searchsorted(t, t[e - 1] + reach, 'right')); S = scores(clues, h, o[s:e], o[b], width); i, j = np.nonzero(S >= cut - 1e-9); w = b[j] > s + i; I.append(o[s:e][i[w]]); J.append(o[b[j[w]]])
    I, J = np.concatenate(I), np.concatenate(J); return connected_components(coo_matrix((np.ones(len(I)), (I, J)), (n, n)), directed=False)[1], len(I)
def group(clues, h, cut=.24, width=48.):
    h = np.asarray(h, float); c, _ = chains(clues, h, cut, width); out = np.full(len(h), -1); k = 0; order = np.argsort(c, kind='stable'); at = np.flatnonzero(np.r_[True, np.diff(c[order]) > 0, True])
    for a, b in zip(at, at[1:]):
        m = order[a:b]
        if len(m) == 1: y = np.zeros(1, int)
        else: S = scores(clues, h, m, m, width); S = (S + S.T) / 2; np.fill_diagonal(S, 1); y = np.unique(fcluster(linkage(squareform(np.clip(1 - S, 0, 1), checks=False), 'average'), 1 - cut + 1e-9, 'distance'), return_inverse=True)[1]
        out[m] = k + y; k += y.max() + 1
    return out
if __name__ == '__main__':
    from scipy.sparse import csr_matrix
    from sklearn.preprocessing import normalize
    same = lambda a, b: len(set(zip(a, b))) == len(set(a)) == len(set(b)); g = np.random.default_rng(0); sizes = []
    for r in range(60):      # half with a small vocabulary (long chains), half with a large one (many short chains)
        n = int(g.integers(20, 400)); words = 60 if r % 2 else 3000; ev = g.integers(0, max(2, n // 2), n); h = g.uniform(0, 240, n); C = []
        for f in range(2): base = normalize(g.gamma(.3, size=(ev.max() + 1, words)) * (g.random((ev.max() + 1, words)) < 12 / words + .2 * (words == 60)) + 1e-9); X = normalize(csr_matrix(np.where(g.random((n, words)) < .7, base[ev] + (.15 * g.gamma(.3, size=(n, words)) if words == 60 else 0), 0))); C.append((X, g.random(n) < (1 if f == 0 else .6)))
        S = scores(C, h, np.arange(n), np.arange(n), 48.); S = (S + S.T) / 2; np.fill_diagonal(S, 1); full = fcluster(linkage(squareform(np.clip(1 - S, 0, 1), checks=False), 'average'), .76 + 1e-9, 'distance'); c, _ = chains(C, h, .24, 48., 37); sizes.append(np.bincount(c).max() / n); assert same(full, group(C, h)), r
    assert np.mean(np.array(sizes[::2]) < .5) > .8 and max(sizes) > .9, 'the check must see short and long chains'
    print('60 made-up archives: same groups as with the full table; largest chain, share of all articles: with many words %.2f, with few words %.2f' % (np.median(sizes[::2]), np.median(sizes[1::2])))
