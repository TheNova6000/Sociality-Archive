"""EX49: the first moment after a gap is counted. Card C106.   ex49.py <seed> <scale> <processors>
scale 1 = 40 sets of each of 19 kinds; smaller = a trial. Writes ex49.json.   ex49.py check = plumbing"""
import json, multiprocessing as mp, platform, sys, time
import numpy as np
import scipy
import machine as M
from ex41 import COLUMNS, FAST, KINDS as BEFORE, LEVELS, STEPS, make as make_before
from ladder import fit
from ex40 import slow_signal
import bothways as B

ARMS = ['ONCE', 'BEST', 'ENTRY']
UNEQUAL = dict(wide='easy', wide1='medium', wide2='medium2'); ONE_VISIT = dict(once='easy', once1='medium', once2='hard'); KINDS = [*BEFORE, *UNEQUAL, *ONE_VISIT, 'drift']


def make(kind, g, n=STEPS):
    """the kinds of EX41; the unequal ones: in every slow state one fast state is half as wide, one twice as wide"""
    def mix(S, far): A = g.normal(size=(S.shape[1], COLUMNS)); return S @ (A / np.linalg.norm(A, axis=1, keepdims=True) * far)
    if kind in ONE_VISIT:                                                                   # nine states, each visited once, in mixed order
        a, b, _ = LEVELS[ONE_VISIT[kind]]; long = g.integers(60, 200, size=9); fine = np.repeat(g.permutation(9), long); slow = fine // 3
        return g.normal(size=(len(fine), COLUMNS)) + mix(np.eye(3)[slow], a / np.sqrt(2)) + mix(np.eye(9)[fine], b / np.sqrt(2)), [slow, fine]
    if kind == 'drift': y = np.cumsum(g.random(n) < 1 / 15) % 2; return g.normal(size=(n, COLUMNS)) + mix(np.eye(2)[y], 8) + mix(slow_signal(n, 3, 80, g), 3), [y]
    if kind not in UNEQUAL: return make_before(kind, g, n)
    a, b, times = LEVELS[UNEQUAL[kind]]; slow, fast = np.zeros(n, int), np.zeros(n, int); slow[0], fast[0] = g.integers(3, size=2)
    for i in range(1, n):
        moved = g.random() < 1 / (FAST * times); slow[i] = (slow[i - 1] + g.integers(1, 3)) % 3 if moved else slow[i - 1]
        fast[i] = g.integers(3) if moved else (fast[i - 1] + g.integers(1, 3)) % 3 if g.random() < 1 / FAST else fast[i - 1]
    fine = slow * 3 + fast; width = np.concatenate([g.permutation([.5, 1, 2]) for _ in range(3)])
    X = g.normal(size=(n, COLUMNS)) * width[fine][:, None] + mix(np.eye(3)[slow], a / np.sqrt(2)) + mix(np.eye(9)[fine], b / np.sqrt(2))
    return X, [np.unique(y, return_inverse=True)[1] for y in (slow, fine)]


def run(arm, X, seed):
    """-> groups, height of the first cut, heights of all kept cuts"""
    if arm == 'ONCE': return [q for q, _ in M.find_levels(*M.translate_numbers(X), seed).nodes], None, []
    D = M.standard(X).astype(float); nodes, first = B.climb(D, own=True, wide=True, wide_pull='best', entry=arm == 'ENTRY'); return [q for q, _ in nodes], first, [h for _, h in nodes]


def one(job):
    kind, k, seed = job; X, known = make(kind, np.random.default_rng([seed, k, KINDS.index(kind)])); out = dict(kind=kind, set=k, levels=len(known), arms={})
    for arm in ARMS:
        t = time.time(); nodes, first, kept = run(arm, X, seed + k)
        out['arms'][arm] = dict(groups=len(nodes), fit=[fit(nodes, y) for y in known], first=first and round(float(first), 3), kept=[round(float(h), 2) for h in kept], seconds=round(time.time() - t, 2))
    return out


if __name__ == '__main__':
    if sys.argv[1:] == ['check']:
        g = np.random.default_rng(1)
        for kind in ('easy', 'white', 'once', 'drift'):
            X, known = make(kind, g, 300)
            for arm in ARMS: nodes, first, kept = run(arm, X, 1); assert all(len(q) for q in nodes) and all(0 <= fit(nodes, y) <= 1 for y in known), arm
        print('ex49: every arm runs'); sys.exit()
    seed, scale, cpu = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); sets = max(1, round(40 * scale)); t0 = time.time(); jobs = [(kind, k, seed) for k in range(sets) for kind in KINDS]
    if cpu > 1:
        with mp.get_context('fork').Pool(cpu) as p: rows = list(p.imap_unordered(one, jobs))
    else: rows = [one(j) for j in jobs]
    json.dump(dict(seed=seed, sets=sets, seconds=time.time() - t0, versions=dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__), rows=rows), open('ex49.json', 'w'))
    print('done', len(rows), 'sets', f'{time.time() - t0:.0f} s')
