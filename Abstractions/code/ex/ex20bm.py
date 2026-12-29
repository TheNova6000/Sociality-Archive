"""EX20, measuring. Card C42, section 5.   ex20bm.py <0> <scale> <processors>   (Kaggle)
With the scaling chosen by look79 (WAY): EX18's 60 `steps`, look79's 15 test sets of each cat- kind (seed 8904). The 60 test sets of the cat- kinds also as now (W0), for judge D. Writes ex20bm.pkl."""
import pickle, sys, time, look79k
from multiprocessing import get_context
WAY = 'W2'      # look79's choice, 2026-12-24
def one(job):
    part, f, i, way = job
    return dict(look79k.one((f, i, way, 8905) if part == 'practice' else (f, i, way)), part=part)
if __name__ == '__main__':
    assert WAY in ('W1', 'W2'), WAY
    scale, procs = float(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); a, b = max(2, round(60 * scale)), max(1, round(15 * scale)); K = ['cat-' + f for f in look79k.BASE]
    jobs = [('test', f, i, w) for f in K for i in range(b) for w in ('W0', WAY)] + [('test', 'steps', i, WAY) for i in range(a)]; print(len(jobs), 'measurings', flush=True); R, bad = [], []
    with get_context('fork').Pool(procs) as pool:
        for r in pool.imap_unordered(one, jobs, chunksize=1):
            (bad if 'error' in r else R).append(r)
            if 'error' in r: print('ERROR', r['name'], r['i'], r['way'], r['error'][-400:], flush=True)
            if (len(R) + len(bad)) % 20 == 0: print(len(R), 'done,', len(bad), f'errors at {time.time() - t0:.0f} s', flush=True)
            if len(bad) > 10: raise SystemExit('too many errors')
    pickle.dump(dict(scale=scale, way=WAY, errors=[(r['name'], r['i'], r['way']) for r in bad], rows=R), open('ex20bm.pkl', 'wb')); print('done errors', len(bad), f'{time.time() - t0:.0f} s')
