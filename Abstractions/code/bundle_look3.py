"""look117, third part: headlines only; near words with and without attention; one line for all."""
import sys; sys.path.insert(0, 'Abstractions/code'); from bundle_look import *
def near(texts, att, start=.6, hold=5):
    n = len(texts); S = []; O = []
    for t in texts: w = X.cut(t); k = [x for x in dict.fromkeys(w) if x not in GENERAL] or list(dict.fromkeys(w)); S.append(k); O.append(np.array([w.index(x) for x in k], float))
    ST = [np.array([stem(x) for x in s]) for s in S]; df = Counter(x for s in ST for x in set(s)); w = lambda x: -np.log((df[x] + hold * (C[x] + 1) / N) / (n + hold)); W = [np.array([max(w(x), .01) for x in s]) for s in ST]; M = np.eye(n); V = []
    for s, o in zip(S, O):
        v = np.array([A.vector(x) for x in s]); v = X.attend(v, o, A.centre) if att else v; v = v.copy(); v[[not A.may_be_near(x) for x in s]] = 0; V.append(v)
    for i in range(n):
        for j in range(i): c = np.clip((V[i] @ V[j].T - start) / (1 - start), 0, 1); c[ST[i][:, None] == ST[j][None]] = 1; M[i, j] = M[j, i] = ((W[i] * c.max(1)).sum() / W[i].sum() + (W[j] * c.max(0)).sum() / W[j].sum()) / 2
    return M
if __name__ == '__main__':
    H = [np.flatnonzero(t) for t in T]; YH = [y[h] for y, h in zip(Y, H)]; g = np.arange(.14, .7, .02); now = [p[h] for p, h in zip(today(), H)]; print('today, headlines %.3f (right %.2f, found %.2f)' % f1(now, YH)); keep = {}
    for name, f in (('exact stems', lambda t: near(t, 0, 1.01 if False else .999)), ('near .6', lambda t: near(t, 0)), ('near .7', lambda t: near(t, 0, .7)), ('near .6 + attention', lambda t: near(t, 1)), ('near .75 + attention', lambda t: near(t, 1, .75))):
        S = [f([u[i]['text'] for i in h]) for u, h in zip(U, H)]; P = {c: [tree(s, c, 'average') for s in S] for c in g}; pred, cuts = [], []
        for e in range(11): o = [x for x in range(11) if x != e]; c = max(g, key=lambda c: f1([P[c][x] for x in o], [YH[x] for x in o])[0]); cuts.append(c); pred.append(P[c][e])
        keep[name] = pred; print(f"{name:22} %.3f (right %.2f, found %.2f)" % f1(pred, YH), 'lines', Counter(round(float(c), 2) for c in cuts).most_common(3), '| by line', {round(float(c), 2): round(float(f1(P[c], YH)[0]), 2) for c in g[2:14]})
    r = np.random.default_rng(1)
    for a, b in (('near .6', None), ('near .6 + attention', 'near .6')):
        q = keep[b] if b else now; d = [f1([keep[a][i] for i in k], [YH[i] for i in k])[0] - f1([q[i] for i in k], [YH[i] for i in k])[0] for k in (r.integers(0, 11, 11) for _ in range(2000))]; print(a, 'minus', b or 'today', '%+.3f (%+.3f to %+.3f)' % (f1(keep[a], YH)[0] - f1(q, YH)[0], *np.quantile(d, [.025, .975])))
