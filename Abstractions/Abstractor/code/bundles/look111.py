"""look111: bundles inside an event by zooming in. Card C82.   look111.py <seed> <scale> <processors>"""
import base64, json, multiprocessing as mp, sys, time, zlib
import numpy as np
import recursive as R, zoom as Z
from titles_numbers import DATA
EV = json.loads(zlib.decompress(base64.b85decode(DATA))); ARMS = dict(NEW=dict(kind='new', rule='tested'), FREE=dict(kind='new', rule='untested'), OLD=dict(kind='old', rule='tested'))
def one(job):
    e, k, arm, seed = job; d = EV[e]; B = np.zeros((len(d['rows']), len(d['p'])), bool)
    for i, r in enumerate(d['rows']): B[i, r] = True
    if k: B = R.shuffle(B, np.random.default_rng([seed, e, k]))
    return dict(event=e, copy=k, arm=arm, rungs=[g.tolist() for g in Z.zoom(B, np.array(d['p']), seed=seed + k, **ARMS[arm])])
if __name__ == '__main__':
    t0 = time.time(); seed, real, cpu = int(sys.argv[1]), float(sys.argv[2]) >= 1, int(sys.argv[3]); jobs = [(e, k, a, seed) for e in (range(len(EV)) if real else [4]) for k in range(21 if real else 2) for a in ARMS]
    if cpu > 1:
        with mp.get_context('fork').Pool(cpu) as p: out = list(p.imap_unordered(one, jobs))
    else: out = [one(j) for j in jobs]
    json.dump(out, open('look111.json', 'w')); print('done', len(out), f'{time.time() - t0:.0f} s')
