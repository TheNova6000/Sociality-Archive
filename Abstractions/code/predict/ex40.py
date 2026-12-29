"""EX40: does looking ahead find levels, and invent none? Card C92.   ex40.py <seed> <scale> <processors>
scale 1 = 40 sets of each kind; smaller = a trial. Writes ex40.json, one row for each set.   ex40.py check = self-check of the data"""
import json, multiprocessing as mp, platform, sys, time
import numpy as np
import scipy
import machine as M, predict as P
from ladder import fit

LEVELS = {'x1': 1, 'x2': 2, 'x4': 4, 'x8': 8, 'x16': 16, 'noisy': 8, 'drift': 8}
EMPTY = ['white', 'memory', 'walk', 'wave']
STEPS, COLUMNS, FAST = 1200, 20, 10
ARMS = ['AHEAD', 'ONCE', 'PLAIN', 'SMOOTH', 'BELL']


def slow_signal(n, k, stay, g):
    """k smooth signals with spread 1 that remember about `stay` steps"""
    a = np.exp(-1 / stay); S = np.zeros((n, k)); S[0] = g.normal(size=k); E = g.normal(size=(n, k)) * np.sqrt(1 - a * a)
    for i in range(1, n): S[i] = a * S[i - 1] + E[i]
    return S


def make(kind, g, n=STEPS):
    """-> table in the order of time, known levels from slow to fast"""
    X = g.normal(size=(n, COLUMNS)); mix = lambda S, far: S @ (lambda A: A / np.linalg.norm(A, axis=1, keepdims=True) * far)(g.normal(size=(S.shape[1], COLUMNS)))
    if kind in LEVELS:
        slow, fast = np.zeros(n, int), np.zeros(n, int); slow[0], fast[0] = g.integers(3, size=2)
        for i in range(1, n):
            moved = g.random() < 1 / (FAST * LEVELS[kind])
            slow[i] = (slow[i - 1] + g.integers(1, 3)) % 3 if moved else slow[i - 1]
            fast[i] = g.integers(3) if moved else (fast[i - 1] + g.integers(1, 3)) % 3 if g.random() < 1 / FAST else fast[i - 1]
        fine = slow * 3 + fast
        X += mix(np.eye(3)[slow], 8 / np.sqrt(2)) + mix(np.eye(9)[fine], 6 / np.sqrt(2))
        if kind == 'noisy': X = np.hstack([X, g.normal(size=(n, 40))])
        if kind == 'drift': X = np.hstack([X, slow_signal(n, 5, 200, g)])
        return X, [np.unique(y, return_inverse=True)[1] for y in (slow, fine)]
    if kind == 'memory': X += mix(slow_signal(n, 3, 80, g), 3) + mix(slow_signal(n, 6, 10, g), 2)
    if kind == 'walk': X += np.cumsum(g.normal(size=(n, COLUMNS)), 0) * .3
    if kind == 'wave': a = 2 * np.pi * np.arange(n) / 100 + g.random() * 6; X += mix(np.stack([np.sin(a), np.cos(a)], 1), 3)
    return X, []


def run(arm, X, seed):
    g = np.random.default_rng(seed)
    if arm == 'ONCE':
        voices, luck = M.translate_numbers(X); R = M.find_levels(voices, luck, seed)
        return [q for q, _ in R.nodes], []
    rungs = P.smooth_rungs(X) if arm == 'SMOOTH' else [(0, M.standard(X).astype(float))] if arm == 'PLAIN' else P.ahead_rungs(X, g)
    nodes = P.climb(rungs, g, bell=arm == 'BELL')[0]
    return [q for q, _, _ in nodes], [(len(q), int(d), int(t)) for q, d, t in nodes]


def one(job):
    kind, k, seed = job; g = np.random.default_rng([seed, k, sum(map(ord, kind))]); X, known = make(kind, g); out = dict(kind=kind, set=k, visits=[int((np.diff(y) != 0).sum()) + 1 for y in known], arms={})
    for arm in ARMS:
        t = time.time(); nodes, how = run(arm, X, seed + k)
        out['arms'][arm] = dict(groups=len(nodes), fit=[fit(nodes, y) for y in known], how=how, seconds=round(time.time() - t, 2))
    return out


if __name__ == '__main__':
    if sys.argv[1:] == ['check']:
        g = np.random.default_rng(1)
        for kind in [*LEVELS, *EMPTY]:
            X, known = make(kind, g, 300); assert np.isfinite(X).all() and len(X) == 300 and len(known) == (2 if kind in LEVELS else 0), kind
            if known: assert all(len(set(known[0][known[1] == f])) == 1 for f in set(known[1])), 'levels must lie inside each other'
        print('data: all', len(LEVELS) + len(EMPTY), 'kinds can be made'); sys.exit()
    seed, scale, cpu = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); sets = max(1, round(40 * scale)); t0 = time.time()
    jobs = [(kind, k, seed) for k in range(sets) for kind in [*LEVELS, *EMPTY]]
    if cpu > 1:
        with mp.get_context('fork').Pool(cpu) as p: rows = list(p.imap_unordered(one, jobs))
    else: rows = [one(j) for j in jobs]
    json.dump(dict(seed=seed, sets=sets, seconds=time.time() - t0, versions=dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__), rows=rows), open('ex40.json', 'w'))
    print('done', len(rows), 'sets', f'{time.time() - t0:.0f} s; slowest set {max(sum(a["seconds"] for a in r["arms"].values()) for r in rows):.0f} s')
