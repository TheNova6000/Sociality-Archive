"""EX7: levels from two trees that must agree.   ex7.py <seed> <scale> <processors>
Made-up data only. scale 1 = 680 sets and 99 luck sets per model; less = a short run. Plan: docs/experiment-log-ex.md, EX7. Saves the kept splits, every level's labels and the truth. Writes ex7.json."""
import json, os, sys, time, traceback, warnings
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np
from multiprocessing import Pool
import newkinds as NK, two as T
from bars5 import BARS
from ex4 import KINDS, make
warnings.filterwarnings('ignore')
HOW = ('confirmed', 'plain', 'ward', 'splits', 'splits-2')
def right(L, labs): return len(L) == len(labs) and all(T.ar(a, b) >= .9 for a, b in zip(L, labs))

def one(job):
    part, kind, seed, i, n, B = job; t = time.time()
    try:
        if part == 'C': r = np.random.default_rng([seed, i, sum(map(ord, kind))]); X, labs = NK.make(kind, r, n)
        else: X, labs, r = make(kind, seed + (0 if n == 600 else n), i, n)
        K = T.splits(X, BARS[n, 2]); W = T.ward(X, r, B); C = T.combine(K, W); C['splits-2'] = (T.jumps(K, 2.), 'splits')
        held = [bool(max([T.ar(y, p) for _, p in K], default=0) >= .9) for y in labs]
        return dict(part=part, kind=kind, i=i, n=n, truth=[y.tolist() for y in labs], held=held, out={m: dict(levels=[y.tolist() for y in L], by=who, exact=right(L, labs)) for m, (L, who) in C.items()}, kept=[[round(w, 5), int(y.max()) + 1] for w, y in K], finest=K[-1][1].tolist() if K else None, seconds=time.time() - t)
    except Exception: return dict(part=part, kind=kind, i=i, n=n, error=traceback.format_exc())

def report(R):
    for part, n in sorted({(r['part'], r['n']) for r in R}):
        for k in (NK.NEW if part == 'C' else KINDS):
            q = [r for r in R if (r['part'], r['n'], r['kind']) == (part, n, k) and 'out' in r]
            if q: print(part, n, f'{k:15s}', len(q), ' '.join(f"{m} {sum(r['out'][m]['exact'] for r in q)}" for m in HOW), '| held by the kept splits', sum(all(r['held']) for r in q) if q[0]['truth'] else '-')
    print({m: sum(r['out'][m]['exact'] for r in R if 'out' in r) for m in HOW}, 'of', len(R))

if __name__ == '__main__':
    seed, scale, procs = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3])
    if seed >= 9000: raise SystemExit('development only')
    import scipy, sklearn
    ver = dict(python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__, sklearn=sklearn.__version__); print(ver, flush=True); full = scale >= 1; t0 = time.time(); B = 99 if full else 19; R = []
    jobs = [('B', k, seed, i, n, B) for n in (1000, 300) for k in KINDS for i in range(10 if full else 1)] + [(p, k, seed, i, 600, B) for p, ks in (('A', KINDS), ('C', NK.NEW)) for k in ks for i in range(20 if full else 1)]
    with Pool(procs) as pool:
        for j, r in enumerate(pool.imap_unordered(one, jobs, chunksize=1)):
            R.append(r)
            if 'error' in r: print(r['kind'], 'ERROR ' + r['error'], flush=True)
            if j % 100 == 0: print(j, f"{r['seconds'] if 'seconds' in r else 0:.1f} s, at {time.time() - t0:.0f} s", flush=True)
    json.dump(dict(versions=ver, records=R), open('ex7.json', 'w')); report(R); print('errors:', [r['kind'] for r in R if 'error' in r], f'at {time.time() - t0:.0f} s')
