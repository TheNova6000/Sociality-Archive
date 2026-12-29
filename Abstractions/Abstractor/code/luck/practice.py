"""Practice for a less strict luck test. Card C81. Development data only.   practice.py <seed> <scale> <processors>
A test looks at a list of numbers for the real data and 19 copies: the share of the spread taken by the first k cuts of the Ward tree, seen in the m strongest directions (m 0 = all). Every number is
measured against its mean and spread over all 20; the real data must have the highest total. So by luck alone it passes once in 20, whatever the list."""
import json, multiprocessing as mp, sys, time
import numpy as np
from scipy.cluster.hierarchy import linkage
import abstractor as A, ladder as L
GR, FI, PI = 'groups', 'fit', 'pieces'; t0 = time.time(); ALL = (0, 2, 3, 5, 9)
TESTS = dict(OLD=((0,), (1,), max), CUTS=((0,), (1, 2, 3, 5), max), VIEWS=(ALL, (1,), max), BOTH_MAX=(ALL, (1, 2, 3, 5), max), BOTH_MEAN=(ALL, (1, 2, 3, 5), np.mean), FEW=((0, 2, 3), (1, 2, 3), max))
def numbers_of(Z, views, cuts):
    C = Z - Z.mean(0); out = []; U, s, _ = np.linalg.svd(C, full_matrices=False) if any(views) else (0, [], 0)
    for m in views:
        X = U[:, :m] * s[:m] if m else C; T = linkage(A.distances(X), 'ward')[::-1, 2] ** 2 / 2; out += [T[:k].sum() / max((X ** 2).sum(), 1e-12) for k in cuts]
    return out
def beats(rows, how):
    S = np.array(rows); z = (S - S.mean(0)) / np.maximum(S.std(0), 1e-9); t = z.max(1) if how is max else z.mean(1); return t[0] > t[1:].max()
def find(voices, luck, seed, test):
    views, cuts, how = TESTS[test]; r = np.random.default_rng(seed); nodes, todo = [], [np.arange(len(voices[0]))]
    while todo:
        q = todo.pop()
        if len(q) < A.SMALLEST: continue
        h = A.useful([v[q] for v in voices])
        if not h: continue
        Z = A.join(h); k = tuple(c for c in cuts if c < len(q) - 1); v = tuple(m for m in views if m < len(q) - 1)
        if beats([numbers_of(Z, v, k)] + [numbers_of(A.join(A.useful(luck(q, r)) or h), v, k) for _ in range(A.COPIES)], how): a = A.highest_split(Z)[1]; nodes += [q[a], q[~a]]; todo += [q[a], q[~a]]
    return nodes
SHAPES = ('round', 'stretched', 'flat box', 'skewed', 'heavy tails', 'ring')
def shape(name, g, n=120, d=20):
    X = g.normal(size=(n, d))
    if name == 'stretched': X *= np.linspace(3, .5, d)
    if name == 'flat box': X = g.random((n, d)); X[:, :2] *= 5
    if name == 'skewed': X = g.exponential(size=(n, d))
    if name == 'heavy tails': X = X / np.sqrt(g.chisquare(4, n) / 4)[:, None]
    if name == 'ring': a = g.random(n) * 2 * np.pi; X[:, 0] += 6 * np.cos(a); X[:, 1] += 6 * np.sin(a)
    return X
def data(job):
    form, s, k, seed = job; g = np.random.default_rng([seed, k, len(form), SHAPES.index(s) if form == 'empty' else s])
    if form == 'empty': return *A.translate_numbers(shape(s, g)), []
    X, y = (L.numbers if form == 'numbers' else L.words)(s, g)
    if form == 'numbers': return *A.translate_numbers(X), y
    T = A.text_table(X, token_pattern=r'\S+'); b = [t.split() for t in X]; f = lambda B: [T([' '.join(x) for x in B])]; return f(b), A.lucky_deal(b, f), y
def one(job):
    V, luck, y = data(job); r = {}
    for t in TESTS: N = find(V, luck, job[2], t); r[t] = dict(groups=len(N), fit=[L.fit(N, q) for q in y], pieces=L.pieces(N, y[-1]) if y else 0)
    return job[:3], r
if __name__ == '__main__':
    seed, sets, cpu = int(sys.argv[1]), 16 if float(sys.argv[2]) >= 1 else 1, int(sys.argv[3]); jobs = [('empty', s, k, seed) for s in SHAPES for k in range(sets)] + [(f, s, k, seed) for f in ('numbers', 'words') for s in (0, 1, 2, 3, 4) for k in range(sets)]; assert beats([[3, 3]] + [[1, 1], [1.1, .9]] * 9 + [[1, 1]], max) and not beats([[1, 1]] + [[1, 1.1], [1.1, .9]] * 9 + [[3, 1]], max)
    if cpu > 1:
        with mp.get_context('fork').Pool(cpu) as p: R = list(p.imap_unordered(one, jobs))
    else: R = [one(j) for j in jobs]
    json.dump(R, open('practice.json', 'w')); print(f'{time.time() - t0:.0f} s'); print(f"{'':22}" + ''.join(f'{t:>24}' for t in TESTS))
    for form, s in dict.fromkeys((a[0], a[1]) for a, _ in sorted(R, key=lambda r: str(r[0]))):
        q = [r for a, r in R if a[0] == form and a[1] == s]; print(f"{form + ' ' + str(s):22}" + ''.join(f"{(f'{sum(r[t][GR] > 0 for r in q)}/{len(q)} invent' if not q[0][t]['fit'] else f'{sum(min(r[t][FI]) >= .9 for r in q)}/{len(q)} ' + ' '.join(f'{x:.2f}' for x in np.mean([r[t]['fit'] for r in q], 0)) + f' p{np.mean([r[t][PI] for r in q]):.2f}'):>24}" for t in TESTS))
