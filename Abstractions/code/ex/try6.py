"""EX6, before any scored run: evidence accumulation on made-up shapes. Of 5 sets each: how often right (AR .95, or one group when there is none)."""
import sys, numpy as np, evid as V, time
sys.path.insert(0, 'code/a09')
from sklearn.metrics import adjusted_rand_score as ar
r = np.random.default_rng(int(sys.argv[1])); n = 800; half = sys.argv[1] == '1'
def ring(m, R, s): a = r.uniform(0, 2 * np.pi, m); q = R + r.normal(0, s, m); return np.c_[q * np.cos(a), q * np.sin(a)]
def blobs(k, m, s): y = np.repeat(range(k), m); g = int(np.ceil(k ** .5)); return np.c_[y % g, y // g] + r.normal(size=(k * m, 2)) * s, y
two = lambda f, g: (np.r_[f, g], np.repeat([0, 1], [len(f), len(g)]))
S = {'9 round, sd .15': lambda: blobs(9, 89, .15), '9 round, sd .2': lambda: blobs(9, 89, .2), '25 round, sd .15': lambda: blobs(25, 32, .15), 'two thin rings': lambda: two(ring(270, 1, .05), ring(530, 2, .05)), 'two thick rings': lambda: two(ring(270, 1, .15), ring(530, 2, .15)),
     'two thick bars': lambda: two(r.uniform(size=(400, 2)) * [10, 1], r.uniform(size=(400, 2)) * [10, 1] + [0, 1.6]), 'uneven density': lambda: (np.r_[r.normal(size=(600, 2)) * .2, r.normal(size=(200, 2)) + [4.5, 0]], np.repeat([0, 1], [600, 200]))}
E = {'none: Gaussian': lambda: r.normal(size=(n, 2)), 'none: square': lambda: r.uniform(size=(n, 2)), 'none: skewed': lambda: r.exponential(size=(n, 2)), 'none: thick ring': lambda: ring(n, 1, .05), 'none: 10 features': lambda: r.normal(size=(n, 10))}
jobs = {**S, **{k: (lambda f=f: (f(), None)) for k, f in E.items()}}
for name, f in list(jobs.items())[::2] if half else list(jobs.items())[1::2]:
    T = {}
    for _ in range(5):
        X, y = f(); C = V.votes(V.kmeans_answers(X, 100, r))
        for how in ('single', 'average'):
            Z = V.tree(C, how)
            for tag, p in (('published', V.cut(Z)[0]), ('small', V.cut(Z, C, 8)[0])): T.setdefault(f'{how} {tag}', []).append((int(p.max()) + 1, (ar(y, p) >= .95) if y is not None else p.max() == 0))
    print(f'{name:18s}', {k: (int(sum(b for _, b in v)), [a for a, _ in v]) for k, v in T.items()}, flush=True)
