"""EX44: every part pays for the place of its middle by its own size. Card C99.   ex44.py <seed> <scale> <processors>
scale 1 = 40 sets of each kind; smaller = a trial. Writes ex44.json. One change against EX43.   ex44.py check = plumbing"""
import json, multiprocessing as mp, platform, sys, time
import numpy as np
import scipy
import machine as M
from ex41 import KINDS, make
from ladder import fit
import bothways as B

ARMS = ['ONCE', 'BOTH', 'OWN']


def run(arm, X, seed):
    """-> groups, height of the first cut, heights of all kept cuts"""
    if arm == 'ONCE': return [q for q, _ in M.find_levels(*M.translate_numbers(X), seed).nodes], None, []
    D = M.standard(X).astype(float); nodes, first = B.climb(D, own=arm == 'OWN'); return [q for q, _ in nodes], first, [h for _, h in nodes]


def one(job):
    kind, k, seed = job; X, known = make(kind, np.random.default_rng([seed, k, KINDS.index(kind)])); out = dict(kind=kind, set=k, levels=len(known), arms={})
    for arm in ARMS:
        t = time.time(); nodes, first, kept = run(arm, X, seed + k)
        out['arms'][arm] = dict(groups=len(nodes), fit=[fit(nodes, y) for y in known], first=first and round(float(first), 3), kept=[round(float(h), 2) for h in kept], seconds=round(time.time() - t, 2))
    return out


if __name__ == '__main__':
    if sys.argv[1:] == ['check']:
        g = np.random.default_rng(1)
        for kind in ('easy', 'white'):
            X, known = make(kind, g, 200)
            for arm in ARMS: nodes, first, kept = run(arm, X, 1); assert all(len(q) for q in nodes) and all(0 <= fit(nodes, y) <= 1 for y in known), arm
        print('ex44: every arm runs'); sys.exit()
    seed, scale, cpu = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); sets = max(1, round(40 * scale)); t0 = time.time(); jobs = [(kind, k, seed) for k in range(sets) for kind in KINDS]
    if cpu > 1:
        with mp.get_context('fork').Pool(cpu) as p: rows = list(p.imap_unordered(one, jobs))
    else: rows = [one(j) for j in jobs]
    json.dump(dict(seed=seed, sets=sets, seconds=time.time() - t0, versions=dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__), rows=rows), open('ex44.json', 'w'))
    print('done', len(rows), 'sets', f'{time.time() - t0:.0f} s')
