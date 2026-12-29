"""A09 as planned: every method on the same data sets.   test.py <first seed> <scale> <processes>
Seeds 9000+ are the real test, run once after the lock. Any other seed is a trial. scale 1 = full size, 0.1 = a tenth."""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import sys, json, time, platform
from multiprocessing import Pool
import numpy as np, scipy, sklearn
import data
from levels import strengths, decide
from baselines import gap
from trees import KMAX
from dev import right, EMPTY

CUTOFF = .85
SEEN = EMPTY + ['triangle', 'hollow', 'lognormal']      # shapes looked at in development or in the Kaggle trial
NEW = ['banana', 'laplace', 'ball']                      # never scored before the real test: trials leave them out

def empty(rng, kind, n, d):
    if kind == 'triangle': return rng.dirichlet(np.ones(d + 1), n)[:, :d]
    if kind == 'hollow':
        Z = rng.normal(size=(n, d)); return Z / np.linalg.norm(Z, axis=1, keepdims=True) * rng.uniform(.8, 1, (n, 1))
    if kind == 'lognormal': return np.exp(.5 * rng.normal(size=(n, d)))
    if kind == 'banana': X = rng.normal(size=(n, d)); X[:, 1] += .5 * X[:, 0] ** 2; return X
    if kind == 'laplace': return rng.laplace(size=(n, d))
    if kind == 'ball': Z = rng.normal(size=(n, d)); return Z / np.linalg.norm(Z, axis=1, keepdims=True) * rng.uniform(size=(n, 1)) ** (1 / d)
    return data.empty(rng, kind, n, d)

def jobs(seed, scale):
    k = lambda x: max(1, round(x * scale)); J = []
    def add(part, reps, **kw): J.extend((len(J), dict(part=part, rep=r, **kw)) for r in range(k(reps)))
    for d in (2, 10):
        for L in (1, 2, 3):
            for s in (5., 6.): add('familiar', 40, d=d, L=L, sep=s)
            for h in (dict(sep=3.), dict(sep=4.), dict(ratio=2.5), dict(unequal=True)): add('hard', 10, d=d, L=L, **h)
        for e in SEEN: add('familiar', 60, d=d, shape=e)
    for n in (120, 1000):
        for d in (5, 30):
            for L in (1, 2, 3): add('new', 20, n=n, d=d, L=L)
            for e in (NEW if seed >= 9000 else []): add('new', 40, n=n, d=d, shape=e)
    return [(seed, i, c) for i, (_, c) in enumerate(J)]

def one(job):
    seed, i, c = job; rng = np.random.default_rng([seed, i]); n = c.get('n', 240)
    if 'shape' in c: X, labs = empty(rng, c['shape'], n, c['d']), None
    else: X, labs = data.planted(rng, n=n, d=c['d'], levels=c['L'], **{k: c[k] for k in ('sep', 'ratio', 'unequal') if k in c})
    v, cut, N = strengths(rng, X, 'ward', 99); g1, g2, gcut = gap(rng, X, method='ward')
    luck = decide(v, N, 'raw', .05); big = [k for k in range(2, KMAX - 1) if v[k] > CUTOFF]
    F = {'luck': (luck, cut), 'cutoff': (big, cut), 'both': ([k for k in luck if k in big], cut),
         'gap one': (g1, gcut), 'gap many': (g2, gcut)}
    return {**c, 'ok': {m: int(right(f, labs, q) if labs else not f) for m, (f, q) in F.items()}, 'found': {m: [int(x) for x in f] for m, (f, _) in F.items()}}

def interval(x):
    """95% interval for a rate (Wilson)."""
    n, p, z = len(x), np.mean(x), 1.96; m = (p + z * z / 2 / n) / (1 + z * z / n); h = z * np.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / (1 + z * z / n)
    return round(float(m - h), 3), round(float(m + h), 3)

def report(R):
    out = {}
    for part in ('familiar', 'new', 'hard'):
        for kind in ('levels', 'empty'):
            S = [r for r in R if r['part'] == part and ('shape' in r) == (kind == 'empty')]
            if not S: continue
            for m in S[0]['ok']:
                x = [r['ok'][m] for r in S]; out[f'{part} / {kind} / {m}'] = dict(right=sum(x), n=len(x), rate=round(sum(x) / len(x), 4), ci=interval(x))
            for other in ('luck', 'both'):
                D = np.array([r['ok'][other] - r['ok']['cutoff'] for r in S]); b = np.random.default_rng(0).choice(D, (4000, len(D))).mean(1)
                out[f'{part} / {kind} / {other} minus cutoff'] = dict(diff=round(float(D.mean()), 4), ci=[round(float(q), 4) for q in np.quantile(b, (.025, .975))])
            key = 'shape' if kind == 'empty' else 'L'
            for g in sorted({r[key] for r in S}, key=str):
                T = [r for r in S if r[key] == g]; out[f'{part} / {kind} / {key} {g}'] = {'n': len(T), **{m: round(float(np.mean([r['ok'][m] for r in T])), 3) for m in T[0]['ok']}}
    return out

if __name__ == '__main__':
    seed, scale, procs = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); t = time.time(); J = jobs(seed, scale); R = []
    with Pool(procs) as pool:
        for i, r in enumerate(pool.imap(one, J, chunksize=4), 1):
            R.append(r)
            if i % 200 == 0: print(i, 'of', len(J), f'{time.time()-t:.0f}s', flush=True)
    out = dict(kind='test' if seed >= 9000 else 'trial', seed=seed, scale=scale, seconds=round(time.time() - t), procs=procs,
               versions=dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__, sklearn=sklearn.__version__), summary=report(R), rows=R)
    name = f'{out["kind"]}-{seed}.json'; json.dump(out, open(name, 'w')); print(len(R), 'data sets', out['seconds'], 's ->', name)
    for k, v in out['summary'].items(): print(k, v)
