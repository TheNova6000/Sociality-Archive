"""EX19, small test. Card C38, section 9.   ex19.py <0> <scale> <processors>
EX18's 1,140 sets. New: the number of groups when comparison groups keep their own tails (look69, `radii`), three columns beside step C's.
D as in EX18; D2 = D + the new columns; D2s = the new columns with another set's number; E2 = D2 + practice on lone, thin, swarm. Left out as in ex18.py. Writes ex19.json."""
import json, os, sys, time, traceback, numpy as np, ex18, ex18m, look69
from multiprocessing import get_context
from ex18 import SHAPES, TAB, PAIRS, worlds4
H = ('D', 'D2', 'D2s', 'E2'); VIEW = dict(D='num', D2='two', D2s='twos', E2='two')
def one(q):
    t = time.time()
    try: return *q, look69.number(ex18m.X.data('T', *q), 'radii'), time.time() - t
    except Exception: return *q, traceback.format_exc(), 0
if __name__ == '__main__':
    scale, procs = float(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); trees = 100 if scale >= 1 else 10; R = [r for r in ex18.load() if r['i'] < 60 * scale]; N = {}; bad = 0; print('sets', len(R), flush=True)
    with get_context('fork' if os.name != 'nt' else 'spawn').Pool(procs) as pool:
        for f, i, n, s in pool.imap_unordered(one, sorted([(r['name'], r['i']) for r in R], key=lambda q: (q[0] not in ('many', 'swarm', 'scene'), q)), chunksize=1):
            if isinstance(n, str): bad += 1; print('ERROR', f, i, n[-300:], flush=True)
            else: N[f, i] = n
            if len(N) % 100 == 0: print('measured', len(N), f'at {time.time() - t0:.0f} s', flush=True)
    R = [r for r in R if (r['name'], r['i']) in N]; c = np.array([N[r['name'], r['i']] for r in R]); g = np.random.default_rng(19); o = np.arange(len(R))
    for w in (SHAPES, TAB, worlds4.NEW, ('drops',)): q = np.flatnonzero([r['name'] in w for r in R]); o[q] = g.permutation(q)
    for r, a, b in zip(R, c, c[o]):
        col = lambda s: np.c_[np.full(len(r['ar']), np.log(s)), r['F'][:, 0] - np.log(s), abs(r['F'][:, 0] - np.log(s))].astype(np.float32); r.update(two=np.hstack([r['num'], col(a)]), twos=np.hstack([r['num'], col(b)]), radii=int(a))
    out, used, imp = [], {}, {}; save = lambda done: json.dump(dict(scale=scale, trees=trees, finished=done, errors=bad, numbers=[[f, i, int(n)] for (f, i), n in sorted(N.items())], records=out, used=used, important=imp), open('ex19.json', 'w'))
    for away in PAIRS + tuple((f,) for f in (*TAB, 'drops')):
        S = [r for r in R if r['name'] in away]; p = [dict(name=r['name'], i=r['i'], k=r['k'], round=r['number'], radii=r['radii'], best=float(max(r['ar']))) for r in S]
        for h in H:
            L = ex18.practice(R, 'E' if h == 'E2' else 'D', away); m = ex18.fit(L, VIEW[h], trees); used['+'.join(away) + ' ' + h] = [len(L), sorted({r['name'] for r in L})]; imp[h] = [round(float(x), 4) for x in m.feature_importances_[-6:]]
            for r, a in zip(S, p): j = int(m.predict(r[VIEW[h]]).argmax()); a[h] = float(r['ar'][j]); a[h + '_chosen'] = r['names'][j]; a[h + '_groups'] = int(np.exp(float(r['F'][j, 0])) + .5)
        out += p; print('+'.join(away), len(p), *(f'{h} {np.mean([a[h] for a in p]):.3f}' for h in (*H, 'best')), f'at {time.time() - t0:.0f} s', flush=True); save(False)
    save(True); print('done errors', bad, f'{time.time() - t0:.0f} s')
