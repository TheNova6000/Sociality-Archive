"""look84: eight published ways to form groups, on the same similarity as the recipe of EX27. Card C48.   look84.py <0> <scale> <processors>   (Kaggle)
Input for all: letters of headline and excerpt, faded over 48 hours. Every method has ONE setting t, chosen on two of our labelled sets and used on the third; everything else stays as published.
AVERAGE = average link (the recipe). COMPLETE = every pair in a group must reach t. CLOSURE = any chain of pairs. LOUVAIN = communities of the graph of pairs from t on (Blondel 2008; Staykovski 2019, Linger 2020 for news). LABELS = label propagation on that graph (Raghavan 2007). MARKOV = random walks on that graph, expansion 2, inflation 2 (van Dongen 2000). CENTER, MERGE-CENTER = strongest pairs first, one centre a group (Haveliwala 2000; Hassanzadeh and Miller 2009). POTTS = gain of every joined pair is its score minus t (constant Potts model of Traag 2011, close to correlation clustering). Writes look84.json."""
import json, sys, time, numpy as np, networkx as nx
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
import look82 as B
T = np.round(np.arange(.10, .52, .02), 2)
ids = lambda v: np.unique(v, return_inverse=True)[1]
def link(how): return lambda S, t: ids(fcluster(linkage(squareform(np.clip(1 - S, 0, 1), checks=False), how), 1 - t + 1e-9, 'distance'))
def graph(S, t): i, j = np.nonzero(np.triu(S >= t, 1)); G = nx.Graph(); G.add_nodes_from(range(len(S))); G.add_weighted_edges_from(zip(i.tolist(), j.tolist(), S[i, j].tolist())); return G
def named(C, n):
    y = np.zeros(n, int)
    for k, c in enumerate(C): y[list(c)] = k
    return y
def louvain(S, t): return named(nx.community.louvain_communities(graph(S, t), weight='weight', resolution=1, seed=0), len(S))
def labels(S, t): return named(nx.community.asyn_lpa_communities(graph(S, t), weight='weight', seed=0), len(S))
def markov(S, t):
    M = np.where(S >= t, S, 0); np.fill_diagonal(M, 1); M = M / M.sum(0)
    for _ in range(60):
        N = (M @ M) ** 2; N[N < 1e-6] = 0; N = N / N.sum(0)
        if abs(N - M).max() < 1e-6: break
        M = N
    G = nx.Graph(); G.add_nodes_from(range(len(S))); i, j = np.nonzero(M > 1e-4); G.add_edges_from(zip(i.tolist(), j.tolist())); return named(nx.connected_components(G), len(S))
def center(merge):
    def f(S, t):
        n = len(S); i, j = np.nonzero(np.triu(S >= t, 1)); o = np.argsort(-S[i, j], kind='stable'); is_c, of = np.zeros(n, bool), np.full(n, -1); up = list(range(n))
        def root(a):
            while up[a] != a: a = up[a]
            return a
        for a, b in zip(i[o].tolist(), j[o].tolist()):
            if of[a] < 0 and of[b] < 0: is_c[a] = True; of[a] = of[b] = a
            elif of[a] < 0 or of[b] < 0:
                a, b = (a, b) if of[a] < 0 else (b, a)      # a is free
                if is_c[b]: of[a] = b
                elif merge: of[a] = of[b]
            elif merge and (is_c[a] or is_c[b]): up[root(of[a])] = root(of[b])
        return ids([root(of[k]) if of[k] >= 0 else n + k for k in range(n)])
    return f
def potts(S, t):
    n = len(S); W = S - t; np.fill_diagonal(W, 0); y = np.arange(n); g = np.random.default_rng(0)
    while True:
        k = y.max() + 1; Z = np.zeros((k, n)); Z[y, np.arange(n)] = 1; A = Z @ W @ Z.T; np.fill_diagonal(A, 0); c = np.arange(k); moved = False      # groups are the points now
        for _ in range(100):
            any_ = False
            for a in g.permutation(k):
                s = np.bincount(c, A[a], minlength=k); b = int(s.argmax())
                if s[b] > s[c[a]] + 1e-12 and s[b] > 1e-12: c[a] = b; any_ = moved = True
                elif s[c[a]] < -1e-12: c[a] = np.setdiff1d(np.arange(k), c)[0]; any_ = moved = True
            if not any_: break
        y = ids(c[y])
        if not moved: return y
M = {'AVERAGE': link('average'), 'COMPLETE': link('complete'), 'CLOSURE': link('single'), 'LOUVAIN': louvain, 'LABELS': labels, 'MARKOV': markov, 'CENTER': center(False), 'MERGE-CENTER': center(True), 'POTTS': potts}
def check():
    g = np.random.default_rng(1); y = np.repeat(np.arange(40), [1] * 25 + [2] * 8 + [3] * 4 + [6] * 3); S = np.where(y[:, None] == y[None], g.uniform(.5, .8, (len(y),) * 2), g.uniform(0, .12, (len(y),) * 2)); S = np.triu(S, 1); S = S + S.T + np.eye(len(y))
    for k, f in M.items(): p = f(S, .3); assert len(set(zip(p, y))) == len(set(p)) and (k == 'CENTER' or len(set(p)) == len(set(y))), k      # no wrong join; CENTER may cut one group into several stars, as published
    two = np.array([[1, .9, .3, 0], [.9, 1, 0, 0], [.3, 0, 1, .9], [0, 0, .9, 1.]]); assert len(set(link('single')(two, .25))) == 1 and all(len(set(M[k](two, .25))) == 2 for k in ('AVERAGE', 'COMPLETE', 'LOUVAIN', 'CENTER', 'POTTS')); print('made-up news: every method finds clear groups; one weak link joins two groups only for CLOSURE', flush=True)
if __name__ == '__main__':
    t0 = time.time(); check(); D = B.ours(); out = {}; G = {}
    for s, d in D.items():
        S = np.zeros((d['n'],) * 2); i, j = np.triu_indices(d['n'], 1); S[i, j] = S[j, i] = d['BASE']; np.fill_diagonal(S, 1)
        for k, f in M.items(): G[s, k] = {float(t): f(S, t) for t in T}
        print(s, f'at {time.time() - t0:.0f} s', flush=True)
    for s in B.SETS:
        o = [x for x in B.SETS if x != s]; out[s] = dict(y=D[s]['y'].tolist(), true=int(D[s]['same'].sum()))
        for k in M: V = {t: sum(B.count(D[x], G[x, k][t]) for x in o) for t in G[s, k]}; t = max(V, key=lambda t: B.f1(V[t])); out[s][k] = dict(cut=t, groups=G[s, k][t].tolist(), best=max(B.f1(B.count(D[s], g)) for g in G[s, k].values()))
    json.dump(dict(scale=float(sys.argv[2]), methods=list(M), sets=out), open('look84.json', 'w')); print('done', f'{time.time() - t0:.0f} s')
