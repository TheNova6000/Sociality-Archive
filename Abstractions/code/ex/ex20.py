"""DO NOT SEND: withdrawn after the review of 2026-12-24 (docs/review-2026-12-24.md): wrong base, rule too easy, magnets fail on one-group sets.
EX20, small test: SVD and columns (the owner's idea) and magnets, inside the judge. Card C39.   ex20.py <0 columns | 1 magnets and both> <scale> <processors>
EX18's 1,140 sets. Per answer six columns from look70.measures (which columns separate its groups, do other methods name the same ones) and three from look72 (do magnets hold its groups together).
B = the judge EX19 chose (BASE); S = B + six; Ss = B + the same six dealt to other answers of the same set (control); M = B + three; Ms = its control; SM = B + all nine. Left out as in ex18.py. Writes ex20-<part>.json."""
import json, os, sys, time, traceback, numpy as np, ex18, ex18m, look70, look72
from multiprocessing import get_context
from ex18 import SHAPES, TAB, PAIRS, worlds4
BASE = os.environ.get('BASE', 'D2'); X17 = ex18m.X; PART = int(sys.argv[1]) if len(sys.argv) > 2 else 0; H = (('B', 'S', 'Ss'), ('M', 'Ms', 'SM'))[PART]
def one(q):
    f, i, names = q; t = time.time()
    try:
        D = X17.O.Q.scaled(X17.data('T', f, i)); A = X17.Q2.propose(D)[0]; A = {h: A[g] for g, v in X17.Q2.TWINS.items() for h in v}; lost = [h for h in names if h not in A]
        if lost: raise RuntimeError(f'{len(lost)} saved answers not made again: {lost[:3]}')
        k = [int(A[h].max()) + 1 for h in names]; F = look70.measures(D, {h: A[h] for h in names}, names); F = np.hstack([F, look72.measures(look72.magnet(D), A, names)]) if PART else F; return f, i, np.nan_to_num(F, nan=0., posinf=0., neginf=0.).astype(np.float32), k, time.time() - t
    except Exception: return f, i, traceback.format_exc(), None, 0
if __name__ == '__main__':
    raise SystemExit('withdrawn, see docs/review-2026-12-24.md')
    scale, procs = float(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); trees = 100 if scale >= 1 else 10; R = [r for r in ex18.load() if r['i'] < 60 * scale]; N = {}; bad = 0; print('sets', len(R), 'base', BASE, flush=True); assert BASE in ('C', 'D2', 'E2')
    if BASE != 'C':      # EX19's own-radii number, with its three columns
        L = {(f, i): n for f, i, n in json.load(open(ex18.find('ex19.json')[0]))['numbers']}; assert all((r['name'], r['i']) in L for r in R)
        for r in R: s = np.log(L[r['name'], r['i']]); r['num'] = np.hstack([r['num'], np.c_[np.full(len(r['ar']), s), r['F'][:, 0] - s, abs(r['F'][:, 0] - s)].astype(np.float32)])
    with get_context('fork' if os.name != 'nt' else 'spawn').Pool(procs) as pool:
        for f, i, F, k, s in pool.imap_unordered(one, sorted([(r['name'], r['i'], r['names']) for r in R], key=lambda q: (q[0] not in ('dense', 'many', 'swarm', 'scene'), q[:2])), chunksize=1):
            if isinstance(F, str): bad += 1; print('ERROR', f, i, F[-300:], flush=True)
            else: N[f, i] = F, k
            if (len(N) + bad) % 100 == 0: print('measured', len(N), f'at {time.time() - t0:.0f} s', flush=True)
            if bad > 20: raise SystemExit('too many errors')
    R = [r for r in R if (r['name'], r['i']) in N]; g = np.random.default_rng(20); moved = 0
    for r in R:
        F, k = N[r['name'], r['i']]; moved += int((abs(np.log(k) - r['F'][:, 0]) > .01).sum()); q = np.array([h != 'one' for h in r['names']]); Z = F.copy(); Z[q] = F[q][g.permutation(q.sum())]; b = r['num']; r.update(new=F, **(dict(M=np.hstack([b, F[:, 6:]]), Ms=np.hstack([b, Z[:, 6:]]), SM=np.hstack([b, F])) if PART else dict(B=b, S=np.hstack([b, F]), Ss=np.hstack([b, Z]))))
    print('rows', sum(len(r['ar']) for r in R), 'answers whose number of groups moved', moved, flush=True); out, used, imp = [], {}, {}
    save = lambda done: json.dump(dict(part=PART, scale=scale, base=BASE, trees=trees, finished=done, errors=bad, moved=moved, records=out, used=used, important=imp), open(f'ex20-{PART}.json', 'w')); np.savez_compressed(f'ex20-columns-{PART}.npz', sets=np.array([f"{r['name']}|{r['i']}" for r in R]), rows=np.array([len(r['ar']) for r in R]), F=np.concatenate([r['new'] for r in R]), columns=np.array([*look70.NEW, *look72.NEW][:9 if PART else 6]))
    for away in PAIRS + tuple((f,) for f in (*TAB, 'drops')):
        S = [r for r in R if r['name'] in away]; p = [dict(name=r['name'], i=r['i'], k=r['k'], best=float(max(r['ar']))) for r in S]; L = ex18.practice(R, dict(C='C', D2='D', E2='E')[BASE], away); used['+'.join(away)] = [len(L), sorted({r['name'] for r in L})]
        for h in H:
            m = ex18.fit(L, h, trees); imp['+'.join(away) + ' ' + h] = [round(float(x), 4) for x in m.feature_importances_[-9:]]
            for r, a in zip(S, p): j = int(m.predict(r[h]).argmax()); a[h] = float(r['ar'][j]); a[h + '_chosen'] = r['names'][j]; a[h + '_groups'] = int(np.exp(float(r['F'][j, 0])) + .5)
        out += p; print('+'.join(away), len(p), *(f'{h} {np.mean([a[h] for a in p]):.3f}' for h in (*H, 'best')), f'at {time.time() - t0:.0f} s', flush=True); save(False)
    save(True); print('done errors', bad, f'{time.time() - t0:.0f} s')
