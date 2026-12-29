"""EX23, measuring what the suggesters say.   ex23m.py <part 0 to 2> <scale> <processors>   (Kaggle)   Card C43.
The same sets as EX22. For every listed answer: `ladder` = agreement (AR) with the entropy ladder's own answer (look75, `stable`), `near` = how near its number of groups is to the ladder's (exp of minus the distance in logs), `columns` = do other methods name the same columns (look70, `agree`). Writes ex23m-<part>.pkl."""
import pickle, sys, time, traceback, numpy as np, ex18m, ex21, ex21m, look70, look75
from multiprocessing import get_context
from sklearn.metrics import adjusted_rand_score as AR
X, O = ex21m.X, ex21m.O; JOBS = {}; SEED18 = ex18m.SEED; NEW = ('ladder', 'near', 'columns')
def one(q):
    where, key = q; t = time.time(); part, f, i = key; names, way = JOBS[q]
    try:
        fresh = where == 'N'; X.SHAPES, X.TABLES = (ex21m.SEED,) * 2 if fresh else (ex21m.S0, ex21m.T0); ex18m.SEED = ex21m.SEED if fresh else SEED18; ex21m.use(way)
        D = O.Q.scaled(X.data(part, f, i)); A = X.Q2.propose(D)[0]; A = {h: A[g] for g, v in X.Q2.TWINS.items() for h in v}; lost = [h for h in names if h not in A]
        if lost: raise RuntimeError(f'{len(lost)} answers not made again: {lost[:3]}')
        y = look75.answers(look75.ladder(look75.graph(D)))[1]; k = np.array([int(A[h].max()) + 1 for h in names]); s = int(y.max()) + 1; a = np.array([AR(y, A[h]) for h in names]); c = np.nan_to_num(look70.measures(D, {h: A[h] for h in names}, names)[:, 0])
        return dict(where=where, key=key, way=way, M=np.c_[a, np.exp(-abs(np.log(k / s))), c].astype(np.float32), groups=k, ladder=s, seconds=time.time() - t)
    except Exception: return dict(where=where, key=key, error=traceback.format_exc())
if __name__ == '__main__':
    part, scale, procs = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); P, N, _ = ex21.load(); m = 60 if scale >= 1 else 3
    for where, S in (('P', P), ('N', N)):
        for key, v in S.items():
            if key[2] < m and key[1] in ex21m.KINDS: r = v.get('W2', v['W0']); JOBS[where, key] = r['names'], 'W2' if 'W2' in v else 'W0'
    todo = sorted(JOBS, key=lambda q: (q[1][2], q[0], q[1][1]))[part::3]; print(len(todo), 'of', len(JOBS), 'sets', f'at {time.time() - t0:.0f} s', flush=True); R, bad = [], []
    with get_context('fork').Pool(procs) as pool:
        for r in pool.imap_unordered(one, todo, chunksize=1):
            (bad if 'error' in r else R).append(r)
            if 'error' in r: print('ERROR', r['where'], r['key'], r['error'][-400:], flush=True)
            if (len(R) + len(bad)) % 50 == 0: print(len(R), 'done,', len(bad), f'errors at {time.time() - t0:.0f} s', flush=True)
            if len(bad) > 10: raise SystemExit('too many errors')
    pickle.dump(dict(part=part, scale=scale, errors=[(r['where'], r['key']) for r in bad], rows=R), open(f'ex23m-{part}.pkl', 'wb')); print('done', len(R), 'errors', len(bad), f'{time.time() - t0:.0f} s')
