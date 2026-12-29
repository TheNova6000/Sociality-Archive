"""EX27: the clean test on 563 fresh articles, once.   ex27.py <0> <scale> <processors>   (Kaggle; scale below 1 = made-up numbers, no fresh article is touched)
FROZEN = one recipe without any choice: letters of headline and excerpt, whole window, average link, fading over 48 hours, cut .24. LIVE = the app today. Described only: TEXT = headline and article text, 48 hours, .24; 012 = four clues, 48 hours, .30. Writes the groups; the reader scores them."""
import base64, io, json, lzma, sys, numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
def recipe(T, h, cut, width=48.):
    k = ~np.isnan(T); S = np.where(k, T, 0).sum(0) / np.maximum(k.sum(0), 1) * np.exp(-abs(h[:, None] - h[None]) / width); np.fill_diagonal(S, 1); return np.unique(fcluster(linkage(squareform(np.clip(1 - S, 0, 1), checks=False), 'average'), 1 - cut + 1e-9, 'distance'), return_inverse=True)[1]
if __name__ == '__main__':
    scale = float(sys.argv[2])
    if scale < 1:
        g = np.random.default_rng(0); n = 80; y = g.integers(0, 60, n); h = np.sort(g.uniform(0, 20, n)); T = {c: np.where(y[:, None] == y[None], .6, .1) for c in ('headline', 'title', 'text', 'names')}; Z = dict(live=y, strict=y, wide=y, first=y)
    else:
        import fresh_numbers
        Z = np.load(io.BytesIO(lzma.decompress(base64.b85decode(fresh_numbers.DATA)))); h = Z['h']; n = len(h); i, j = np.triu_indices(n, 1); T = {}
        for c in ('headline', 'title', 'text', 'names'): v = Z[c].astype(float); t = np.full((n, n), np.nan); t[i, j] = t[j, i] = np.where(v == 65535, np.nan, v / 10000); np.fill_diagonal(t, 1); T[c] = t
    A = lambda *c: np.array([T[x] for x in c]); G = dict(LIVE=Z['live'], FROZEN=recipe(A('headline'), h, .24), TEXT=recipe(A('headline', 'text'), h, .24)); G['012'] = recipe(A('headline', 'title', 'text', 'names'), h, .30)
    if scale < 1: assert all(len(set(zip(p, y))) == len(set(y)) for k, p in G.items()); print('made-up news: every recipe finds the groups')
    json.dump(dict(scale=scale, n=int(n), with_text=int((np.nansum(T['text'] > 0, 1) > 0).sum()), labels={k: np.asarray(Z[k]).tolist() for k in ('strict', 'wide', 'first')}, groups={k: np.asarray(v).tolist() for k, v in G.items()}), open('ex27.json', 'w')); print('done', n)
