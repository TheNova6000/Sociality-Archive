"""look117, second part: several views together, and the owner's two stories."""
import sys; sys.path.insert(0, 'Abstractions/code'); from bundle_look import *
from sklearn.feature_extraction.text import TfidfVectorizer
def letters(u, n): t = [' '.join(X.cut(x['text'])) for x in u[:n]]; M = TfidfVectorizer(analyzer='char_wb', ngram_range=(3, 5), sublinear_tf=True).fit_transform(t); return (M @ M.T).toarray()
def soft(u, n):
    """words may meet a near word (cos from .6 on), names and numbers only themselves; weights as in 'both'"""
    S = [[w for w in dict.fromkeys(X.cut(x['text'])) if w not in GENERAL] for x in u[:n]]; df = Counter(stem(w) for s in S for w in s); w = lambda x: -np.log((df[stem(x)] + 5 * (C[stem(x)] + 1) / N) / (n + 5)); V = [np.array([A.vector(x) if A.may_be_near(x) else np.zeros(100) for x in s]).reshape(-1, 100) for s in S]; ST = [np.array([stem(x) for x in s]) for s in S]; W = [np.array([w(x) for x in s]) for s in S]; M = np.eye(n)
    for i in range(n):
        for j in range(i):
            if len(S[i]) and len(S[j]): c = np.clip((V[i] @ V[j].T - .6) / .4, 0, 1); c[ST[i][:, None] == ST[j][None]] = 1; M[i, j] = M[j, i] = ((W[i] * c.max(1)).sum() / W[i].sum() + (W[j] * c.max(0)).sum() / W[j].sum()) / 2
    return M
def run(name, S):
    P = {c: [tree(s, c, 'average') for s in S] for c in g}; pred = []; cuts = []
    for e in range(11): o = [x for x in range(11) if x != e]; c = max(g, key=lambda c: f1([P[c][x] for x in o], [Y[x] for x in o])[0]); cuts.append(c); pred.append(P[c][e])
    show(f'{name}, line {np.median(cuts):.2f}', pred); return pred
g = np.arange(.06, .8, .02)
if __name__ == '__main__':
    a, b, c = ([f(u, len(y)) for u, y in zip(U, Y)] for f in (lambda u, n: like(u, n, 1, 'both'), letters, soft)); run('stems', a); run('letters', b); run('near words', c); m = lambda *z: [sum(q) / len(q) for q in zip(*z)]; run('stems + letters', m(a, b)); run('stems + near', m(a, c)); best = run('all three', m(a, b, c)); now = today(); rng = np.random.default_rng(1); d = []
    for _ in range(2000): r = rng.integers(0, 11, 11); d.append(f1([best[i] for i in r], [Y[i] for i in r])[0] - f1([now[i] for i in r], [Y[i] for i in r])[0])
    print('all three minus today, events drawn again: %+.3f (%+.3f to %+.3f)' % (f1(best, Y)[0] - f1(now, Y)[0], *np.quantile(d, [.025, .975])))
    for key in ('Trade Truce For 6', 'Dense fog disrupts Delhi airport'):
        e = max((e for e in E if key in e['title'] and e['pieces']), key=lambda e: len(e['articles'])); u = [dict(text=x['title']) for x in e['articles']]; n = len(u); p = tree(m([like(u, n, 1, 'both')], [letters(u, n)], [soft(u, n)])[0], .20, 'average'); print('\n==', e['title'], len(set(p)))
        for k in dict.fromkeys(p): print(' --'); [print('   ', x['text'][:105]) for x, q in zip(u, p) if q == k]
