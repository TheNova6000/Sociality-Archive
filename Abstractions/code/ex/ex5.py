"""EX5: a split is kept only if each side beats luck on ground of its own local dimension.   ex5.py <seed> <scale> <processors>
Part 1: the 32 development sets and EX1's data with no groups (same draws, seed as EX1). Part 2: EX4's made-up data for levels, seed + 101.
scale 1 = the full run; scale 0 = small stand-ins. Plan: docs/experiment-log-ex.md, EX5. Saves the tree, both sides of every judged edge and the bars. Writes ex5.json."""
import json, os, sys, time, traceback, warnings
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np
from multiprocessing import Pool
from sklearn.metrics import adjusted_rand_score
import battery as A, ground as G, judges as J, lumber as U, mass as S
from ex1 import EMPTY
from ex3 import data
from ex4 import KINDS, make
warnings.filterwarnings('ignore')
RULES = ('own-ground', 'own-strict'); TOP = 4000                      # larger sets use the luck figures of 4,000 points
least = lambda n: max(5, n // 100)
ar = lambda a, b: float(adjusted_rand_score(a, b))

def flat(job): n, q, B = job; t = time.time(); return (n, q), G.ground(n, q, least(n), B, np.random.default_rng([5, n, q])), time.time() - t

def judge(X, bars):
    D = J.dist(X); E = U.tree(D); o = G.both(E, S.core(D), G.inverse_dimension(D), X.shape[1], least(len(X))); f = np.flatnonzero(np.isfinite(o[:, 0, 1]))
    save = dict(edge=f.tolist(), sides=[[[float(f'{v:.6g}') for v in s] for s in o[e]] for e in f], tree=[[int(a), int(b), float(f'{w:.8g}')] for a, b, w in E])
    return D, E, {h: G.keep(o, bars, h == 'own-strict') for h in RULES}, save

def real(job):
    name, seed, X, labs, bars = job; t = time.time()
    try:
        D, E, K, save = judge(X, bars); nb = J.near(D); out = {}
        for h, k in K.items():
            y = S.split_at(E, k); g = out[h] = dict(k=int(y.max()) + 1, sizes=sorted(np.bincount(y).tolist())[::-1][:80], labels=y.tolist(), levels=G.levels(E, k))
            if labs: g['ar'] = A.best(labs, y)
            if y.max(): g['dunn'] = J.dunn(D, y, nb=nb)
        return dict(part=1, name=name, seed=seed, n=len(X), d=X.shape[1], has_labels=bool(labs), k_true=[len(set(y[y > 0])) for y in labs] if labs else None, bars={str(q): v for q, v in bars.items()}, out=out, **save, seconds=time.time() - t)
    except Exception: return dict(part=1, name=name, seed=seed, error=traceback.format_exc())

def zoom(job):
    kind, seed, i, bars = job; t = time.time()
    try:
        X, labs, _ = make(kind, seed, i, 600); ks = [int(y.max()) + 1 for y in labs]; _, E, K, save = judge(X, bars); out = {}
        for h, k in K.items():
            e = np.flatnonzero(k)[np.argsort(-E[k, 2], kind='stable')]; at = lambda m: S.split_at(E, np.isin(np.arange(len(E)), e[:m - 1])); found = G.levels(E, k); cuts = [at(m) for m in range(2, len(e) + 2)]
            g = out[h] = dict(found=found, kept=len(e), level=[q in found and ar(y, at(q)) >= .9 for q, y in zip(ks, labs)], best=[max([ar(y, c) for c in cuts], default=0.) for y in labs]); g['exact'] = (found == ks and all(g['level'])) if labs else not found
        return dict(part=2, kind=kind, i=i, n=len(X), ks=ks, bars={str(q): v for q, v in bars.items()}, out=out, **save, seconds=time.time() - t)
    except Exception: return dict(part=2, kind=kind, i=i, error=traceback.format_exc())

def run(job): return (real if job[0] == 1 else zoom)(job[1:])

def report(R):
    ok = [r for r in R if 'out' in r]; B = [r for r in ok if r['part'] == 1 and r['has_labels']]; E = [r for r in ok if r['part'] == 1 and not r['has_labels']]; Z = [r for r in ok if r['part'] == 2]
    for h in RULES:
        v = {r['name']: r['out'][h]['ar'] for r in B}; e = {k: sum(r['out'][h]['k'] > 1 for r in E if r['name'].endswith(':' + k)) for k in EMPTY}
        print(f"\n{h}: solved {A.wilson(sum(x >= .95 for x in v.values()), len(v))} mean {np.mean(list(v.values())):.2f} {sorted(n for n, x in v.items() if x >= .95)} | empty {sum(e.values())}/{len(E)} {e}")
        for k in KINDS:
            q = [r for r in Z if r['kind'] == k]
            if q: print(f"  {k:15s} exact {sum(r['out'][h]['exact'] for r in q)}/{len(q)}  all levels among the kept cuts {sum(min(r['out'][h]['best'], default=0) >= .9 for r in q) if q[0]['ks'] else '-'}  levels said {np.mean([len(r['out'][h]['found']) for r in q]):.1f}")

if __name__ == '__main__':
    seed, scale, procs = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3])
    if seed >= 9000: raise SystemExit('development only')
    import scipy, sklearn
    ver = dict(python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__, sklearn=sklearn.__version__); print(ver, flush=True); full = scale >= 1; t0 = time.time(); clock = lambda: f'at {time.time() - t0:.0f} s'
    names = [(n, seed) for n in (A.DEV if full else ('blobs', 'ring', 'noisy', 'stretched'))] + [(f'empty:{e}', seed + i) for e in EMPTY for i in range(5 if full else 1)]
    data_ = {q: data(*q, 1 if full else 0) for q in names}; print('data ready', clock(), flush=True); need = {(600, 1), (600, 2)} | {(min(len(X), TOP), q) for X, _ in data_.values() for q in range(1, X.shape[1] + 1)}; T, R = {}, []
    with Pool(procs) as pool:
        for q, v, s in pool.imap_unordered(flat, [(*q, 200 if full else 20) for q in sorted(need, key=lambda q: (-q[0], -q[1]))], chunksize=1): T[q] = v; print('luck', q, v, f'[{s:.0f} s, {clock()}]', flush=True)
        bars = lambda n, d: {('line' if q == 1 else q): T[(min(n, TOP), q)] for q in range(1, d + 1)}
        jobs = [(1, *q, X, labs, bars(*X.shape)) for q, (X, labs) in sorted(data_.items(), key=lambda v: -len(v[1][0]))] + [(2, k, seed + 101, i, bars(600, 2)) for i in range(20 if full else 1) for k in KINDS]
        for r in pool.imap_unordered(run, jobs, chunksize=1):
            R.append(r); who = r.get('name', r.get('kind'))
            if 'error' in r: print(who, 'ERROR ' + r['error'], flush=True)
            elif r['part'] == 1: print(who, r['seed'], f"n{r['n']} true k {r['k_true']} " + ' '.join(f"{h} k{g['k']}" + (f":{g['ar']:.2f}" if 'ar' in g else '') for h, g in r['out'].items()) + f" [{r['seconds']:.0f} s, {clock()}]", flush=True)
    json.dump(dict(versions=ver, records=R), open('ex5.json', 'w')); report(R); print('errors:', [r.get('name', r.get('kind')) for r in R if 'error' in r], clock())
