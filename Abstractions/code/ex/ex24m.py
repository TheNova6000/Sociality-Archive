"""EX24, measuring.   ex24m.py <part 0 to 4> <scale> <processors>   (Kaggle)   Card C43, section 10.
Parts 0, 1, 2: 960 NEW sets (seed 8912; 60 of each of the 15 kinds and of drops): everything ex21m.py measures, and the entropy ladder. Parts 3, 4 (internet: public benchmark data): only the ladder, for practice sets 60 to 149 of each kind and the 32 development, nine real and 35 empty sets.
Ladder, for every listed answer as judge DW sees the data: `lad` = AR with the ladder's own answer, `near` = nearness of the number of groups; per set the ladder's number. Writes ex24m-<part>.pkl."""
import pickle, sys, time, traceback, numpy as np, ex18m, ex21, ex21m, look75
from multiprocessing import get_context
from sklearn.metrics import adjusted_rand_score as AR
X, O = ex21m.X, ex21m.O; NEW = 8912; SEED18 = ex18m.SEED; JOBS = {}
def ladder(part, f, i, way, names, seed):
    X.SHAPES, X.TABLES = (seed, seed) if seed else (ex21m.S0, ex21m.T0); ex18m.SEED = seed or SEED18; ex21m.use(way)      # set for every job: a worker keeps what the last job left
    D = O.Q.scaled(X.data(part, f, i)); A = X.Q2.propose(D)[0]; A = {h: A[g] for g, v in X.Q2.TWINS.items() for h in v}; lost = [h for h in names if h not in A]
    if len(lost) > .02 * len(names): raise RuntimeError(f'{len(lost)} of {len(names)} answers not made again: {lost[:3]}')
    y = look75.answers(look75.ladder(look75.graph(D)))[1]; s = int(y.max()) + 1; k = np.array([int(A[h].max()) + 1 if h in A else 0 for h in names]); return dict(part=part, name=f, i=i, way=way, lad=np.array([AR(y, A[h]) if h in A else 0. for h in names], np.float32), near=np.where(k > 0, np.exp(-abs(np.log(np.maximum(k, 1) / s))), 0).astype(np.float32), groups=k, says=s, lost=len(lost))
def one(q):
    t = time.time(); part, f, i = q
    try:
        if q in JOBS: R, L = [], ladder(part, f, i, *JOBS[q], None)
        else:
            ex21m.SEED = NEW; R = ex21m.one((part, f, i, None, None))
            if 'error' in R[0]: return dict(key=q, error=R[0]['error'])
            r = R[-1]; L = ladder(part, f, i, r['way'], r['names'], NEW)
        return dict(key=q, rows=R, ladder=L, seconds=time.time() - t)
    except Exception: return dict(key=q, error=traceback.format_exc())
if __name__ == '__main__':
    part, scale, procs = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); m = 60 if scale >= 1 else 3
    if part < 3: todo = [('T', f, i) for i in range(m) for f in ex21m.KINDS][part::3]
    else:
        P, _, B = ex21.load(); S = {q: v for q, v in P.items() if 60 <= q[2] < (150 if scale >= 1 else 63) and q[1] in ex18m.KNOWN}; S.update({q: v for j, (q, v) in enumerate(sorted(B.items())) if scale >= 1 or q[0] == 'R' or j % 8 == 0}); JOBS.update({q: ('W2' if 'W2' in v else 'W0', v.get('W2', v['W0'])['names']) for q, v in S.items()}); todo = sorted(JOBS, key=lambda q: (q[0] == 'T', q[2], q[1]))[part - 3::2]
    print(len(todo), 'sets', f'at {time.time() - t0:.0f} s', flush=True); R, bad = [], []
    with get_context('fork').Pool(procs) as pool:
        for r in pool.imap_unordered(one, todo, chunksize=1):
            (bad if 'error' in r else R).append(r)
            if 'error' in r: print('ERROR', r['key'], r['error'][-400:], flush=True)
            if (len(R) + len(bad)) % 50 == 0: print(len(R), 'done,', len(bad), f'errors at {time.time() - t0:.0f} s', flush=True)
            if len(bad) > 10: raise SystemExit('too many errors')
    pickle.dump(dict(part=part, scale=scale, errors=[r['key'] for r in bad], sets=R), open(f'ex24m-{part}.pkl', 'wb')); print('done', len(R), 'errors', len(bad), 'answers lost', sum(r['ladder']['lost'] for r in R), f'{time.time() - t0:.0f} s')
