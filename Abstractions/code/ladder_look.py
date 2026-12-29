"""look119, card C87: the present boxes and the ladder together. The ladder looks at all heights of the story's tree and suggests a line; the fixed line .30 is the judge.   Development, 11 used events."""
import sys; sys.path.insert(0, 'Abstractions/code'); from bundle_look import *
sys.path.insert(0, 'Abstractions/code/bundles'); import zoom as Zm
LINE = .30; g = np.round(np.arange(.12, .62, .02), 2); R = []
for u, y in zip(U, Y):
    r = []
    for x in u[:len(y)]: w = list(dict.fromkeys(X.cut(x['text']))); r.append(dict(words=[z for z in w if z not in X.GENERAL] or w))
    t = X.likeness(r, A); F = np.clip(1 - t, 0, 1); np.fill_diagonal(F, 0); L_ = linkage(squareform(F, checks=False), 'average'); R.append((r, t, L_))
cutat = lambda e, c: fcluster(R[e][2], 1 - c + 1e-9, 'distance'); P = [{c: cutat(e, c) for c in g} for e in range(11)]; at = lambda cs: [P[e][c] for e, c in enumerate(cs)]; near = lambda c: g[np.abs(g - c).argmin()]
def bits(e):  # the entropy ladder of C59: bits saved when the story is told box by box
    r = R[e][0]; v = sorted({X.stem(w) for q in r for w in q['words']}); ix = {w: i for i, w in enumerate(v)}; B = np.zeros((len(r), len(v)), bool)
    for i, q in enumerate(r): B[i, [ix[X.stem(w)] for w in q['words']]] = True
    p = np.clip(np.array([(A.stems[w] + 1) / N for w in v]), 1e-6, .5); s = Zm.savings(B, p, R[e][2]); h = 1 - R[e][2][:, 2]; return np.array([s[max(np.searchsorted(-h, -c, 'right') - 1, 0)] for c in g])
def stretch(e):  # the longest steady stretch: how long does the number of boxes stay the same around this height?
    h = np.sort(1 - R[e][2][:, 2]); out = []
    for c in g: lo = h[h < c]; hi = h[h >= c]; out.append((hi[0] if len(hi) else 1) - (lo[-1] if len(lo) else 0))
    return np.array(out)
def silhouette(e):
    from sklearn.metrics import silhouette_score; F = np.clip(1 - R[e][1], 0, 1); np.fill_diagonal(F, 0); return np.array([silhouette_score(F, P[e][c], metric='precomputed') if 1 < len(set(P[e][c])) < len(F) else -1 for c in g])
z = lambda v: (v - v.mean()) / max(v.std(), 1e-9); prior = lambda s: -((g - LINE) / s) ** 2 / 2; two = lambda n, cs: show(n, at(cs))
two('NOW: one line .30 for all', [near(LINE)] * 11); best = [max(g, key=lambda c: f1([P[e][c]], [Y[e]], [T[e]])[0]) for e in range(11)]; two('perfect line for every story (uses the answers)', best); print('   perfect lines', [float(b) for b in best])
for name, f in (('bits', bits), ('longest stretch', stretch), ('silhouette', silhouette)):
    V = [z(f(e)) for e in range(11)]; two(f'ladder alone: {name}', [g[v.argmax()] for v in V])
    for s in (.03, .06, .1): two(f'line .30, ladder suggests ({name}), reach {s}', [g[(v + prior(s)).argmax()] for v in V])
