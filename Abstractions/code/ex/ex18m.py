"""EX18, measuring. Card C38, section 6.   ex18m.py <part 0 or 1> <scale> <processors>
Known sets (EX17's small test, 60 of each of 15 kinds): only step C's number of groups is new. New sets (seed 8903: lone, thin, swarm for practice, drops for testing, 60 each): all 83 measures, EX17's seven and step C.
Scale 1 = everything; below 1 the first 60 x scale sets of each kind. Writes ex18m-<part>.npz."""
import glob, json, os, sys, time, traceback
import ex17 as X, adequate, numpy as np, worlds, worlds3, worlds4, worlds5
from multiprocessing import get_context
E, M, O, Q2 = X.E, X.M, X.O, X.Q2; SEED = 8903; FRESH = {**{f: (worlds4, 70 + i) for i, f in enumerate(worlds4.NEW)}, 'drops': (worlds5, 80)}; KNOWN = (*worlds.FAMILIES, *worlds3.TABLES)
def fresh(f, i): W, z = FRESH[f]; return W.make(f, np.random.default_rng([SEED, i, z]))
class Names(tuple):
    def index(self, f): return FRESH[f][1] if f in FRESH else tuple.index(self, f)
before, given = O.W.make, X.data; O.W.FAMILIES = Names(O.W.FAMILIES)
O.W.make = lambda f, r: FRESH[f][0].make(f, r) if f in FRESH else before(f, r)
X.data = lambda part, name, i: fresh(name, i)[0] if name in FRESH else given(part, name, i)      # ex17 makes its data through this name
def one(job):
    f, i, n = job; t = time.time()
    try:
        D = X.data('T', f, i); c = adequate.smallest(D); r = dict(name=f, i=i, n=len(D), number=c)
        if n is not None and n != len(D): raise RuntimeError(f'{len(D)} rows, {n} in the saved table: wrong seed')
        if f in FRESH:
            a = M.one(('T', f, i, SEED, 1))
            if 'error' in a: return dict(name=f, i=i, error=a['error'])
            b = X.one(('T', f, i, a['names'], a['F'][:, :3].astype(float).tolist()))
            if 'error' in b: return dict(name=f, i=i, error=b['error'])
            if b['missing'] + b['moved']: raise RuntimeError(f"{b['missing']} answers missing, {b['moved']} moved when made again")
            r.update(F=np.hstack([a['F'], b['F']]), ar=a['ar'], names=a['names'], k=a['k'], hdb=a['hdb'])
        return dict(r, seconds=round(time.time() - t, 1))
    except Exception: return dict(name=f, i=i, error=traceback.format_exc())
if __name__ == '__main__':
    part, scale, procs = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); m = max(1, round(60 * scale)); n = {}
    for t in ('ex15', 'ex16'):
        for s in np.load((glob.glob(f'/kaggle/input/**/{t}-table.npz', recursive=True) or [f'results/ex/kaggle-{t}-table.npz'])[0])['sets']: p, f, i, q = s.split('|')[:4]; n[p, f, int(i)] = int(q)
    jobs = [(f, i, None) for i in range(m) for f in FRESH if (i + list(FRESH).index(f)) % 2 == part] + [(f, i, n['T', f, i]) for i in range(m) for f in KNOWN if (i + KNOWN.index(f)) % 2 == part]; print(len(jobs), 'sets', flush=True); R = []      # the long ones first
    with get_context('fork' if os.name != 'nt' else 'spawn').Pool(procs) as pool:
        for r in pool.imap_unordered(one, jobs, chunksize=1):
            R.append(r)
            if 'error' in r: print('ERROR', r['name'], r['i'], r['error'][-400:], flush=True)
            elif scale < 1 or len(R) % 25 == 0: print(len(R), r['name'], r['i'], r['n'], 'number', r['number'], r['seconds'], 's', f'at {time.time() - t0:.0f} s', flush=True)
            if len(R) >= 20 and sum('error' in q for q in R) > .2 * len(R): raise SystemExit('too many errors')
    G = sorted([r for r in R if 'error' not in r], key=lambda r: (r['name'], r['i'])); N = [r for r in G if 'F' in r]
    np.savez_compressed(f'ex18m-{part}.npz', number=np.array([f"{r['name']}|{r['i']}|{r['number']}" for r in G]), sets=np.array([f"T|{r['name']}|{r['i']}|{r['n']}|{json.dumps(r['k'])}|{r['hdb']}" for r in N]), rows=np.array([len(r['ar']) for r in N]), F=np.concatenate([r['F'] for r in N]).astype(np.float16), ar=np.concatenate([r['ar'] for r in N]).astype(np.float32), names=np.concatenate([r['names'] for r in N]), columns=np.array([*Q2.COLUMNS, *X.NEW]), seconds=np.array([r['seconds'] for r in G]), errors=np.array([f"{r['name']}|{r['i']}" for r in R if 'error' in r]), scale=scale)
    print('done', len(G), 'errors', len(R) - len(G), f'{time.time() - t0:.0f} s')
