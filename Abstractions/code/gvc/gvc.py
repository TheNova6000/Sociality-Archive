"""EX28: the recipe of EX27, unchanged, on news it never saw: the Gun Violence Corpus. Card C50. Once.   gvc.py <0> <scale> <processors>   (Kaggle, internet; scale below 1 = made-up articles, the corpus is not opened)
Vossen et al. 2018, github.com/cltl/GunViolenceCorpus, CC-BY-4.0. One event = one incident (the most marked one if an article has two). Input as ours: title and the first 32 words (median of our excerpts), whole days.
RECIPE .24, 48 h | LIVE one by one, .38, 72 h | NO TIME = recipe without fading | SAME DAY | ALONE. Other systems of the kind, no labels, no number of groups told: HDBSCAN, k-means and average link with silhouette, Louvain on pairs above .24. Told the number of incidents (an unfair help, described): KMEANS TOLD, AVERAGE TOLD.
FULL = the recipe on title and whole body (described). Best cut with the labels: described. Writes the groups; the reader scores."""
import collections, json, re, sys, urllib.request, numpy as np
from scipy.cluster.hierarchy import cut_tree, fcluster, linkage
from scipy.spatial.distance import squareform
from sklearn.cluster import HDBSCAN, KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import silhouette_score
from look86 import online
URL = 'https://raw.githubusercontent.com/cltl/GunViolenceCorpus/master/verbose.conll'; WORDS = 32
def corpus():
    D, cur = {}, None
    for l in urllib.request.urlopen(URL, timeout=120).read().decode('utf-8').splitlines():
        if l.startswith('#begin'): cur = l; D[cur] = dict(DCT=[], TITLE=[], BODY=[], inc=collections.Counter())
        elif l.startswith('#end'): cur = None
        elif cur and l.strip():
            r = l.split('\t'); D[cur][r[2]].append(r[1]); m = re.match(r'(\d+)\.', r[3])
            if m: D[cur]['inc'][m.group(1)] += 1
    D = sorted(D.items(), key=lambda q: (q[1]['DCT'][0], q[0])); assert len(D) == 510 and all(v['inc'] for _, v in D); R = [v for _, v in D]; return [' '.join(r['TITLE'] + r['BODY'][:WORDS]) for r in R], [' '.join(r['TITLE'] + r['BODY']) for r in R], np.array([np.datetime64(r['DCT'][0]).astype(int) * 24. for r in R]), np.unique([r['inc'].most_common(1)[0][0] for r in R], return_inverse=True)[1]
def made():
    g = np.random.default_rng(0); y = np.repeat(np.arange(30), 2); w = [[f'{chr(97 + a % 26)}{b}word{a}' for b in range(6)] for a in range(30)]; t = [' '.join(g.permutation(w[a])) for a in y]; return t, t, np.sort(np.repeat(np.arange(30) * 24., 2)), y
def link(S, cut): return fcluster(linkage(squareform(np.clip(1 - S, 0, 1), checks=False), 'average'), 1 - cut + 1e-9, 'distance')
def cosine(texts): X = TfidfVectorizer(analyzer='char_wb', ngram_range=(3, 5), sublinear_tf=True).fit_transform(texts); C = (X @ X.T).toarray(); np.fill_diagonal(C, 1); return X, C
def run(short, long, h, y):
    n = len(y); X, C = cosine(short); F = np.exp(-abs(h[:, None] - h[None]) / 48); S = C * F; k = int(y.max()) + 1; D = np.clip(1 - C, 0, 1); np.fill_diagonal(D, 0); T = linkage(squareform(D, checks=False), 'average'); ks = [q for q in range(2, n - 1) if q < 60 or q % 10 == 0]; A = cut_tree(T, ks); G = dict(RECIPE=link(S, .24), LIVE=online(C, h, .38, False), ALONE=np.arange(n)); G['NO TIME'] = link(C, .24); G['SAME DAY'] = np.unique(h, return_inverse=True)[1]
    p = HDBSCAN(min_cluster_size=2, metric='precomputed').fit_predict(D.copy()); G['HDBSCAN'] = np.where(p < 0, n + np.arange(n), p); best = lambda Q: max(Q, key=lambda q: silhouette_score(D, q, metric='precomputed')); G['AVERAGE SIL'] = best([A[:, a] for a in range(len(ks))]); km = {q: KMeans(q, n_init=2, random_state=0).fit_predict(X) for q in [2, 5, 10, 20, 40, 60, 80, 100, 130, 160, 200, 240, 280, 320, 360, 400] if q < n - 1}; G['KMEANS SIL'] = best([v for v in km.values() if len(set(v.tolist())) > 1])
    import networkx as nx
    g = nx.Graph(); g.add_nodes_from(range(n)); i, j = np.triu_indices(n, 1); m = S[i, j] >= .24; g.add_weighted_edges_from(zip(i[m].tolist(), j[m].tolist(), S[i, j][m].tolist())); q = np.empty(n, int)
    for a, c in enumerate(nx.community.louvain_communities(g, seed=0)): q[list(c)] = a
    G['LOUVAIN'] = q; G['KMEANS TOLD'] = KMeans(k, n_init=5, random_state=0).fit_predict(X); G['AVERAGE TOLD'] = cut_tree(T, [k])[:, 0]; G['FULL'] = link(cosine(long)[1] * F, .24); return G, {f'{c:.2f}': np.unique(link(S, c), return_inverse=True)[1].tolist() for c in np.arange(.08, .62, .02)}
if __name__ == '__main__':
    scale = float(sys.argv[2]); s, l, h, y = corpus() if scale >= 1 else made(); G, cuts = run(s, l, h, y); json.dump(dict(scale=scale, words=WORDS, y=y.tolist(), h=h.tolist(), groups={k: np.unique(v, return_inverse=True)[1].tolist() for k, v in G.items()}, cuts=cuts), open('gvc.json', 'w')); print('done', len(y), 'articles', int(y.max()) + 1, 'events')
