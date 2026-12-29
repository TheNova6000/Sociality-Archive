"""look117, card C85: bundles made when the whole story is known, against today's one pass. Truth: which earlier sentence each known one repeats (fresh AI readers). Development, 11 judged events."""
import sys; sys.path.insert(0, 'Abstractions/code'); from core_look import *
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform
from collections import Counter
RAW = json.load(open(D + 'pointers-raw.json')); src = [('0', '1'), ('1', '1'), ('1', '2'), ('1', '3')] + [('3', str(e)) for e in range(1, 8)]; other = [('2', str(e)) for e in range(1, 8)]
def truth(k, e): # known joins the sentence it repeats; new and changed open a bundle; unclear = -1
    d = RAW[k][e]; y = []
    for n in range(1, len(d) + 1): a, q = d[str(n)]; y.append(-1 if a == 'x' else y[q - 1] if a == 'k' else n)
    return np.array(y)
Y = [truth(*s) for s in src]; Y2 = [truth(*s) for s in other]
def f1(ps, ys, only=None):
    tp = p1 = t1 = 0
    for n, (p, y) in enumerate(zip(ps, ys)):
        i = np.flatnonzero((y > 0) & (np.ones(len(y), bool) if only is None else only[n])); a, b = np.triu_indices(len(i), 1); s, t = (p[i][a] == p[i][b]) & (p[i][a] >= 0), y[i][a] == y[i][b]; tp += (s & t).sum(); p1 += s.sum(); t1 += t.sum()
    return 2 * tp / max(p1 + t1, 1), tp / max(p1, 1), tp / max(t1, 1)
T = [np.array([x['title'] for x in u[:len(y)]]) for u, y in zip(U, Y)]; show = lambda n, p: print(f"{n:44} all F1 %.3f (right %.2f, found %.2f) | headlines F1 %.3f (right %.2f, found %.2f)" % (*f1(p, Y), *f1(p, Y, T)))
def today():
    out = []
    for u, y in zip(U, Y):
        A.before.clear(); A.read = 0; R = []
        for x in u[:len(y)]: w = X.cut(x['text']); e = list(dict.fromkeys(w)); R.append(dict(article=x['article'], headline=x['title'], text=x['text'], words=e, places=[w.index(z) for z in e]))
        X.read_event(R, A, u[0]['time']); out.append(np.array([-1 if r['piece'] is None else r['piece'] for r in R]))
    return out
C = Counter(); [C.update({stem(w) for w in f}) for _, f in A.articles]
def like(u, n, st, how, hold=5.):
    S = [list(words(x['text'], st, 1)) for x in u[:n]]; c = C if st else A.common; df = Counter(w for s in S for w in s); ar = lambda w: np.log((N + 1) / (c[w] + 1))
    w = {'archive': ar, 'event': lambda w: np.log((n + 1) / df[w]) + .2, 'both': lambda w: -np.log((df[w] + hold * (c[w] + 1) / N) / (n + hold)), 'soft': lambda w: ar(w) ** .5}[how]
    V = sorted(df); ix = {x: i for i, x in enumerate(V)}; M = np.zeros((n, len(V)))
    for i, s in enumerate(S):
        for x in s: M[i, ix[x]] = w(x)
    M /= np.maximum(np.linalg.norm(M, axis=1, keepdims=True), 1e-9); return M @ M.T
def tree(S, c, link): F = np.clip(1 - S, 0, 1); np.fill_diagonal(F, 0); return fcluster(linkage(squareform(F, checks=False), link), 1 - c + 1e-9, 'distance')
if __name__ == '__main__':
    print('sentences', sum(map(len, Y)), 'bundles by readers', sum(len(set(y[y > 0])) for y in Y)); print('the two readers against each other: F1 %.3f' % f1([np.where(y > 0, y, -1) for y in Y2], Y[4:])[0], '(ceiling, 7 events)')
    show('TODAY, one pass', today()); g = np.arange(.06, .8, .02)
    for link in ('average', 'complete', 'single'):
        for st in (0, 1):
            for how in ('archive', 'soft', 'event', 'both'):
                S = [like(u, len(y), st, how) for u, y in zip(U, Y)]; P = {c: [tree(s, c, link) for s in S] for c in g}; pred = []; cuts = []
                for e in range(11): o = [x for x in range(11) if x != e]; c = max(g, key=lambda c: f1([P[c][x] for x in o], [Y[x] for x in o])[0]); cuts.append(c); pred.append(P[c][e])
                show(f"{link}, {'stems' if st else 'words'}, {how} weights, line {np.median(cuts):.2f}", pred)
