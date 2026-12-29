"""look86: which part made the gain, and does the recipe hold on other news? Cards C45 (section 10), C50.   look86.py <0> <scale> <processors>   (Kaggle, internet)
Part 1, our three sets, one cut chosen on the other two: RECIPE (whole window, fading 48 h), WINDOW (no fading), ONLINE+FADE (the app's one-by-one way, 72 h, score to an event times exp(-hours since its last article / 48)), ONLINE (no fading), LIVE (one by one, .38 fixed).
Part 2, described only: HLGD (Laban et al. 2021, Apache-2.0), headlines alone, whole days, nothing chosen on it: RECIPE .24, no fading .24, LIVE .38, and same day inside the story (told the story). Events = chains of true pairs. Writes look86.json; part 1 read by recount_bench.py against RECIPE."""
import io, json, sys, urllib.request, zipfile, numpy as np, bench as B
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
URL = 'https://github.com/tingofurro/headline_grouping/releases/download/0.1/hlgd_classification_0.1.zip'
def online(C, h, cut, fade):
    """The app's group_online, on hours; articles in time order"""
    o = np.argsort(h, kind='stable'); lab = np.empty(len(h), int); M, L = [], []
    for i in o:
        s = [(C[i, m].sum() / np.sqrt(l) * (np.exp(-(h[i] - h[m[-1]]) / 48) if fade else 1), k) for k, (m, l) in enumerate(zip(M, L)) if h[i] - h[m[-1]] <= 72]; s = [x for x in s if x[0] >= cut]
        if s: k = max(s, key=lambda x: (x[0], -x[1]))[1]; L[k] += 2 * C[i, M[k]].sum() + 1; M[k].append(i)
        else: k = len(M); M.append([i]); L.append(1.)
        lab[i] = k
    return lab
def full(d, v): C = np.eye(d['n']); C[d['i'], d['j']] = C[d['j'], d['i']] = v; return C
def check():
    C = np.array([[1, .5, 0], [.5, 1, 0], [0, 0, 1.]]); h = np.array([0., 10, 20]); assert online(C, h, .45, False).tolist() == [0, 0, 1] and online(C, h, .45, True).tolist() == [0, 1, 2] and online(C, h * 9, .1, False).tolist() == [0, 1, 2]
def part1():
    D = B.load(); out = {s: dict(y=D[s]['y'].tolist(), true=int(D[s]['same'].sum())) for s in B.SETS}; A = {}
    for s, d in D.items(): v = d['T']['LETTERS']; C = full(d, v); A[s] = {'RECIPE': B.groups(v * d['fade'], d['n']), 'WINDOW': B.groups(v, d['n']), 'ONLINE+FADE': {float(c): online(C, d['h'], c, True) for c in B.CUTS}, 'ONLINE': {float(c): online(C, d['h'], c, False) for c in B.CUTS}, 'LIVE': {.38: online(C, d['h'], .38, False)}}
    for a in A['old']:
        K = {s: {t: B.count(D[s], g) for t, g in A[s][a].items()} for s in B.SETS}
        for s in B.SETS: o = [x for x in B.SETS if x != s]; t = max(K[s], key=lambda t: B.f1(K[o[0]][t] + K[o[1]][t])); out[s][a] = dict(cut=t, groups=np.unique(A[s][a][t], return_inverse=True)[1].tolist(), best=max(map(B.f1, K[s].values())))
    return out
def part2():
    from sklearn.feature_extraction.text import TfidfVectorizer
    z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(URL, timeout=120).read())); R = {s: json.loads(z.read(next(n for n in z.namelist() if n.endswith(s + '.json')))) for s in ('train', 'dev', 'test')}; e = [(r, s) for s, v in R.items() for r in v]; key = sorted({(r['date_' + c][:10], r['headline_' + c]) for r, _ in e for c in 'ab'}); at = {k: i for i, k in enumerate(key)}; n = len(key); a, b = (np.array([at[r['date_' + c][:10], r['headline_' + c]] for r, _ in e]) for c in 'ab'); y = np.array([int(r['label']) for r, _ in e]); comp = lambda m: connected_components(coo_matrix((np.ones(m.sum()), (a[m], b[m])), (n, n)), False)[1]; ev, story = comp(y == 1), comp(y >= 0); h = np.array([np.datetime64(k[0]).astype(int) for k in key]) * 24.
    X = TfidfVectorizer(analyzer='char_wb', ngram_range=(3, 5), sublinear_tf=True).fit_transform([k[1] for k in key]); C = (X @ X.T).toarray(); i, j = np.triu_indices(n, 1); v = C[i, j]; f = np.exp(-abs(h[i] - h[j]) / 48); G = {'RECIPE': B.groups(v * f, n, [.24])[.24], 'WINDOW': B.groups(v, n, [.24])[.24], 'LIVE': online(C, h, .38, False), 'SAME DAY': np.unique(np.c_[story, h], axis=0, return_inverse=True)[1].ravel()}; test = np.zeros(n, bool)
    for r, s in e:
        if s == 'test': test[[at[r['date_' + c][:10], r['headline_' + c]] for c in 'ab']] = True
    best = {k: max((float(B.f1(B.count(dict(i=i, j=j, same=ev[i] == ev[j]), g))), c) for c, g in B.groups(w, n).items()) for k, w in (('RECIPE', v * f), ('WINDOW', v))}
    return dict(headlines=n, stories=int(story.max()) + 1, events=int(ev.max()) + 1, true_listed=int(y.sum()), true_chains=int((ev[i] == ev[j]).sum()), listed_false_inside_chain=int(((y == 0) & (ev[a] == ev[b])).sum()), ev=ev.tolist(), story=story.tolist(), test=test.tolist(), listed=[a.tolist(), b.tolist(), y.tolist()], groups={k: np.asarray(g).tolist() for k, g in G.items()}, best_cut_seen=best)
if __name__ == '__main__': check(); O = part1(); json.dump(dict(scale=float(sys.argv[2]), methods=['RECIPE', 'WINDOW', 'ONLINE+FADE', 'ONLINE', 'LIVE'], sets=O, hlgd=part2()), open('look86.json', 'w')); print('done')
