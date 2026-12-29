"""EX22, measuring magnets.   ex22m.py <part 0 to 2> <scale> <processors>   (Kaggle)   Card C39, section 20.
For the practice sets (first 60 of each of 15 kinds) and EX21's 960 fresh sets: look72's three magnet measures for every listed answer, on the data as judge DW sees it. Writes ex22m-<part>.pkl."""
import pickle, sys, time, traceback, numpy as np, ex18m, ex21, ex21m, look72
from multiprocessing import get_context
X, O = ex21m.X, ex21m.O; JOBS = {}; SEED18 = ex18m.SEED
def one(q):
    where, key = q; t = time.time(); part, f, i = key; names, way, ar = JOBS[q]
    try:
        fresh = where == 'N'; X.SHAPES, X.TABLES = (ex21m.SEED,) * 2 if fresh else (ex21m.S0, ex21m.T0)
        ex18m.SEED = ex21m.SEED if fresh else SEED18      # set for every job: a worker keeps what the last job left
        ex21m.use(way); D = O.Q.scaled(X.data(part, f, i)); A = X.Q2.propose(D)[0]; A = {h: A[g] for g, v in X.Q2.TWINS.items() for h in v}; lost = [h for h in names if h not in A]
        if lost: raise RuntimeError(f'{len(lost)} answers not made again: {lost[:3]}')
        return dict(where=where, key=key, way=way, M=look72.measures(look72.magnet(D), A, names).astype(np.float32), groups=np.array([int(A[h].max()) + 1 for h in names]), seconds=time.time() - t)
    except Exception: return dict(where=where, key=key, error=traceback.format_exc())
if __name__ == '__main__':
    part, scale, procs = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); P, N, _ = ex21.load(); m = 60 if scale >= 1 else 3
    for where, S in (('P', P), ('N', N)):
        for key, v in S.items():
            if key[2] < m and key[1] in ex21m.KINDS: r = v.get('W2', v['W0']); JOBS[where, key] = r['names'], 'W2' if 'W2' in v else 'W0', None
    todo = sorted(JOBS, key=lambda q: (q[1][2], q[0], q[1][1]))[part::3]; print(len(todo), 'of', len(JOBS), 'sets', f'at {time.time() - t0:.0f} s', flush=True); R, bad = [], []
    with get_context('fork').Pool(procs) as pool:
        for r in pool.imap_unordered(one, todo, chunksize=1):
            (bad if 'error' in r else R).append(r)
            if 'error' in r: print('ERROR', r['where'], r['key'], r['error'][-400:], flush=True)
            if (len(R) + len(bad)) % 50 == 0: print(len(R), 'done,', len(bad), f'errors at {time.time() - t0:.0f} s', flush=True)
            if len(bad) > 10: raise SystemExit('too many errors')
    pickle.dump(dict(part=part, scale=scale, errors=[(r['where'], r['key']) for r in bad], rows=R), open(f'ex22m-{part}.pkl', 'wb')); print('done', len(R), 'errors', len(bad), f'{time.time() - t0:.0f} s')
