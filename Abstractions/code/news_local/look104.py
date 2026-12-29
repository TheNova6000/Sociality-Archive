"""look104, on the laptop at the owner's word: does language knowledge raise the event score? Card C67.   look104.py
Vectors of headline and excerpt by minilm.py; then RECIPE, EQUAL, MODEL, EQUAL + MODEL on five used sets, each left out once, the cut from the other four. Writes results/look104/look104.json (groups only) and the read-out."""
import json, sys, time, numpy as np
from pathlib import Path
t0 = time.time(); A = Path(__file__).resolve().parents[2]; D = A / 'results/look104'; D.mkdir(exist_ok=True); SETS = ('old', 'mid', 'fresh', 'learn1', 'clean3'); say = lambda *a: print(*a, f'{time.time() - t0:.0f} s', flush=True)
if not (D / 'vectors.npz').exists():
    import minilm, groups_prepare as G; O = {}
    for s in SETS: r, y = G.rows(s); O[s] = minilm.encode([f"{G.R[a]['title']}. {G.R[a]['excerpt'] or ''}" for a in r]); O[s + '_y'] = np.unique(y, return_inverse=True)[1]; say('vectors', s, len(r))
    np.savez_compressed(D / 'vectors.npz', **O)
sys.path[:0] = [str(A / 'Abstractor/code/ex30')]; import look102 as K, look103 as B
V = np.load(D / 'vectors.npz'); Q = {}
for s in SETS: Q[s] = dict(np.load(A / f'results/groups/{s}.npz')); assert (Q[s]['y'] == V[s + '_y']).all(), s
K.load(Q); CUTS = np.round(np.arange(.10, .72, .02), 2)
def full(s, v): n = K.S[s]['n']; M = np.zeros((n, n), np.float32); M[K.S[s]['i'], K.S[s]['j']] = v; return np.maximum(M, M.T)
def tables(s):
    S = K.S[s]; h = S['h']; f = np.exp(-abs(h[:, None] - h[None]) / 48).astype(np.float32); m = np.clip(V[s] @ V[s].T, 0, 1); C = S['C']; b = C['both'] > .5; e = full(s, C['letters'] + C['words'] + C['lead'] + C['text'] * b); k = 3 + full(s, b * 1.); return {'RECIPE': full(s, C['letters']) * f, 'EQUAL': e / k * f, 'MODEL': m * f, 'EQUAL + MODEL': (e + m) / (k + 1) * f}
def tree(M): from scipy.cluster.hierarchy import linkage; from scipy.spatial.distance import squareform; D_ = 1 - M; np.fill_diagonal(D_, 0); return linkage(squareform((D_ + D_.T) / 2, checks=False), 'average')
G = {}; F = {}
for s in SETS:
    for a, M in tables(s).items(): t = tree(M); G[a, s] = {float(c): K.cut(t, c) for c in CUTS}; F[a, s] = {c: K.count(s, g) for c, g in G[a, s].items()}
    say('groups', s)
out = dict(sets={s: dict(y=Q[s]['y'].tolist(), true=K.S[s]['true'], arms={}) for s in SETS}); ARMS = ('RECIPE', 'EQUAL', 'MODEL', 'EQUAL + MODEL')
for s in SETS:
    for a in ARMS: m = np.mean([[K.f1(F[a, q][float(c)]) for c in CUTS] for q in SETS if q != s], 0); c = float(CUTS[int(((m[:-2] + m[1:-1] + m[2:]) / 3).argmax()) + 1]); out['sets'][s]['arms'][a] = dict(groups=G[a, s][c].tolist(), cut=c, best=max(K.f1(x) for x in F[a, s].values()))
json.dump(out, open(D / 'look104.json', 'w')); c2 = lambda n: n * (n - 1) / 2; Y = {s: np.array(out['sets'][s]['y']) for s in SETS}
def table(s, p): m = np.zeros((Y[s].max() + 1, max(p) + 1)); np.add.at(m, (Y[s], p), 1); return c2(m).sum(1), np.triu(m @ m.T, 1), c2(np.bincount(Y[s]))
def score(t, w): r = w @ t[0]; return np.array([r, r + w @ t[1] @ w, w @ t[2]])
f = lambda c: 2 * c[0] / max(c[1] + c[2], 1e-9); P = {(a, s): table(s, out['sets'][s]['arms'][a]['groups']) for a in ARMS for s in SETS}; one = {s: np.ones(Y[s].max() + 1) for s in SETS}; big = {s: np.where(np.arange(Y[s].max() + 1) == np.bincount(Y[s]).argmax(), 0., 1.) for s in SETS}; g = np.random.default_rng(104); W = [{s: np.bincount(g.integers(0, len(one[s]), len(one[s])), minlength=len(one[s])).astype(float) for s in SETS} for _ in range(300)]; tot = lambda a, w: f(sum(score(P[a, s], w[s]) for s in SETS)); R = {a: np.array([tot(a, w) for w in W]) for a in ARMS}; each = lambda a: [f(score(P[a, s], one[s])) for s in SETS]
with open(D / 'recount.txt', 'w', encoding='utf-8') as o:
    def put(x): print(x); print(x, file=o)
    put(f'five used sets, {sum(map(len, Y.values()))} articles, {sum(out["sets"][s]["true"] for s in SETS)} true pairs; each set left out once')
    for a in ARMS: c = sum(score(P[a, s], one[s]) for s in SETS); d = R[a] - R['EQUAL']; put('  %-14s P %.3f R %.3f F1 %.3f | without the largest events %.3f | against EQUAL %+.3f (95%%: %+.3f to %+.3f) better on %d of 5 | ' % (a, c[0] / c[1], c[0] / c[2], f(c), tot(a, big), f(c) - tot('EQUAL', one), *np.quantile(d, [.025, .975]), sum(x > y for x, y in zip(each(a), each('EQUAL')))) + ' '.join('%s %.3f (cut %.2f, best %.3f)' % (s, x, out['sets'][s]['arms'][a]['cut'], out['sets'][s]['arms'][a]['best']) for s, x in zip(SETS, each(a))))
    d = tot('EQUAL + MODEL', one) - tot('EQUAL', one); n = sum(x > y for x, y in zip(each('EQUAL + MODEL'), each('EQUAL'))); put(f'READING: gain {d:+.3f}, better on {n} of 5 -> ' + ('language is the limit' if d >= .05 and n >= 4 else 'language is not the limit' if d < .02 else 'open'))
say('done')
