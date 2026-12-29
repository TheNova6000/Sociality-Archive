"""EX21, the long run, measuring.   ex21m.py <part 0 to 4> <scale> <processors>   (Kaggle)
Parts 0, 1, 2: FRESH sets for testing (seed 8911; 60 of each of the 15 kinds and of drops). Parts 3, 4: sets measured before (90 more practice sets of each kind; 32 development, 9 real, 35 empty): only what is missing.
Each set as now (W0). A set with category columns (0/1) beside number columns also with those left out (W2, card C42), everything measured again. Writes ex21m-<part>.pkl."""
import glob, json, os, pickle, sys, time, traceback, numpy as np, adequate, answers, answers2, ex18m, mixed
from multiprocessing import get_context
X, M, O = ex18m.X, ex18m.M, ex18m.O; SEED = 8911; KINDS = (*ex18m.KNOWN, 'drops'); old = adequate.SCALE; SEEDS = {'T': None, 'B': 8101, 'R': 8101, 'E': 8101}
class Names(tuple):
    def index(self, f): return ex18m.FRESH[f][1] if f in ex18m.FRESH else 60 + X.worlds3.TABLES.index(f) if f in X.worlds3.TABLES else tuple.index(self, f)      # X.index itself asks this tuple
O.W.FAMILIES = Names(O.W.FAMILIES); S0, T0 = X.SHAPES, X.TABLES
def use(way): f = mixed.plain if way == 'W0' else (lambda Z: mixed.scaled(Z, 'out')); answers.scaled = answers2.scaled = f; adequate.SCALE = old if way == 'W0' else lambda Z: f(Z) if len(mixed.variables(Z)) else old(Z)
def measure(part, f, i, way, names, k, seed):
    use(way); a = None
    if names is None or way != 'W0':
        a = M.one((part, f, i, seed, 1))
        if 'error' in a: raise RuntimeError(a['error'])
        names, k = a['names'], a['F'][:, :3].astype(float).tolist()
    D = X.data(part, f, i); b = X.one((part, f, i, names, k))
    if 'error' in b: raise RuntimeError(b['error'])
    if a and b['missing'] + b['moved']: raise RuntimeError(f"{b['missing']} missing, {b['moved']} moved when made again")
    r = dict(part=part, name=f, i=i, way=way, n=len(D), d=D.shape[1], rep=np.asarray(b['F'], np.float32), number=adequate.smallest(np.asarray(D, float)), missing=b['missing'], moved=b['moved'], names=list(names), answers=b['answers'])
    return dict(r, F=np.asarray(a['F'], np.float32), ar=np.asarray(a['ar'], float), k=a['k'], hdb=a['hdb']) if a else r
def one(job):
    part, f, i, names, k = job; t = time.time(); out = []
    try:
        fresh = part == 'T' and names is None; X.SHAPES, X.TABLES = (SEED, SEED) if fresh else (S0, T0)
        if fresh: ex18m.SEED = SEED
        seed = SEED if fresh else (T0 if f in X.worlds3.TABLES else S0) if part == 'T' else SEEDS[part]; D = np.asarray(X.data(part, f, i), float); c = sum(map(len, mixed.variables(D)))
        for way in ('W0', 'W2') if 0 < c < D.shape[1] else ('W0',): out.append(dict(measure(part, f, i, way, names, k, seed), binary=c))
        if part == 'R': out[0]['truth'] = [str(v) for v in O.panel.load(f, 8101)[1]]
        out[0]['seconds'] = round(time.time() - t, 1); return out
    except Exception: return [dict(part=part, name=f, i=i, error=traceback.format_exc())]
if __name__ == '__main__':
    part, scale, procs = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); R, bad, done = [], [], 0
    if part < 3: jobs = [('T', f, i, None, None) for i in range(60) for f in KINDS][part::3]
    else:
        find = lambda n: (glob.glob(f'/kaggle/input/**/{n}-table.npz', recursive=True) or [f'results/ex/kaggle-{n}-table.npz'])[0]; S = X.E.saved(find('ex15')) + X.E.saved(find('ex16')); S = [r for r in S if r['part'] != 'T' or r['name'] in ex18m.KNOWN and r['i'] >= 60]
        S.sort(key=lambda r: (r['part'] == 'T', r['i'], r['name'])); jobs = [(r['part'], r['name'], r['i'], r['names'], r['F'][:, :3].astype(float).tolist()) for r in S][part - 3::2]
    if scale < 1: q = round(1 / scale); real = [j for j in jobs if j[0] != 'T']; jobs = ([j for j in real if j[0] == 'R'] + real[::8] + [j for j in jobs if j[0] == 'T'][::q]) if real else jobs[::q] + [j for j in jobs if j[1] == 'steps'][:2]
    print(len(jobs), 'sets', flush=True)
    with get_context('fork').Pool(procs) as pool:
        for q in pool.imap_unordered(one, jobs, chunksize=1):
            done += 1; (bad if 'error' in q[0] else R).extend(q)
            if 'error' in q[0]: print('ERROR', q[0]['part'], q[0]['name'], q[0]['i'], q[0]['error'][-400:], flush=True)
            elif scale < 1 or done % 25 == 0: print(done, q[0]['part'], q[0]['name'], q[0]['i'], q[0]['n'], 'ways', len(q), 'number', [r['number'] for r in q], 'missing', q[0]['missing'], 'moved', q[0]['moved'], q[0]['seconds'], 's', f'at {time.time() - t0:.0f} s', flush=True)
            if len(bad) > 10: raise SystemExit('too many errors')
    pickle.dump(dict(part=part, scale=scale, errors=[(r['part'], r['name'], r['i']) for r in bad], rows=R), open(f'ex21m-{part}.pkl', 'wb')); print('done', len(R), 'errors', len(bad), f'{time.time() - t0:.0f} s')
