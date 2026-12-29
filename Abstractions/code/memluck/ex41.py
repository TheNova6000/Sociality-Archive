"""EX41: a luck test that keeps the memory of a time series. Card C93.   ex41.py <seed> <scale> <processors>
scale 1 = 40 sets of each kind; smaller = a trial. Writes ex41.json.   ex41.py check = self-check
One change only: the luck. Tree and table are the same in BELL, WAVES and STEP."""
import json, multiprocessing as mp, platform, sys, time
import numpy as np
import scipy
import machine as M
from ladder import fit
from predict import COPIES, SMALLEST, same_memory
from ex40 import slow_signal

LEVELS = {'easy': (8, 6, 8), 'medium': (6, 4, 8), 'hard': (4, 3, 8), 'easy2': (8, 6, 2), 'medium2': (6, 4, 2), 'hard2': (4, 3, 2)}   # slow apart, fast apart, slow lasts x times as long
EMPTY, WEAK = ['white', 'memory', 'walk', 'wave'], ['trend', 'bursts']
KINDS = [*LEVELS, *EMPTY, *WEAK]
STEPS, COLUMNS, FAST = 1200, 20, 10
ARMS = ['ONCE', 'BELL', 'WAVES', 'STEP']


def make(kind, g, n=STEPS):
    """-> table in the order of time, known levels from slow to fast"""
    X = g.normal(size=(n, COLUMNS))
    def mix(S, far):
        A = g.normal(size=(S.shape[1], COLUMNS)); return S @ (A / np.linalg.norm(A, axis=1, keepdims=True) * far)
    if kind in LEVELS:
        a, b, times = LEVELS[kind]; slow, fast = np.zeros(n, int), np.zeros(n, int); slow[0], fast[0] = g.integers(3, size=2)
        for i in range(1, n):
            moved = g.random() < 1 / (FAST * times)
            slow[i] = (slow[i - 1] + g.integers(1, 3)) % 3 if moved else slow[i - 1]
            fast[i] = g.integers(3) if moved else (fast[i - 1] + g.integers(1, 3)) % 3 if g.random() < 1 / FAST else fast[i - 1]
        fine = slow * 3 + fast
        X += mix(np.eye(3)[slow], a / np.sqrt(2)) + mix(np.eye(9)[fine], b / np.sqrt(2))
        return X, [np.unique(y, return_inverse=True)[1] for y in (slow, fine)]
    if kind == 'memory': X += mix(slow_signal(n, 3, 80, g), 3) + mix(slow_signal(n, 6, 10, g), 2)
    if kind == 'walk': X += np.cumsum(g.normal(size=(n, COLUMNS)), 0) * .3
    if kind == 'wave': w = 2 * np.pi * np.arange(n) / 100 + g.random() * 6; X += mix(np.stack([np.sin(w), np.cos(w)], 1), 3)
    if kind == 'trend': X += mix(np.linspace(-1, 1, n)[:, None], 5)
    if kind == 'bursts': X += mix(np.exp(slow_signal(n, 3, 20, g)), 2)
    return X, []


def step_copies(R, g):
    """rival: every step depends only on the step before (AR-1), learned from the series itself"""
    A = np.linalg.lstsq(R[:-1], R[1:], rcond=None)[0]; E = R[1:] - R[:-1] @ A; size, turn = np.linalg.svd(E - E.mean(0), full_matrices=False)[1:]
    def copy():
        N = (g.normal(size=(len(R), len(size))) * size / np.sqrt(len(E) - 1)) @ turn; S = np.empty_like(R); S[0] = R[g.integers(len(R))]
        for i in range(1, len(R)): S[i] = S[i - 1] @ A + N[i]
        return S
    return copy


def climb(D, luck, g):
    """Ward's highest split, kept if it beats all copies, then the same inside. What was split already is taken out before the copies are made."""
    place, nodes, todo = np.zeros(len(D), int), [], [np.arange(len(D))]
    while todo:
        items = todo.pop(0)
        if len(items) < SMALLEST: continue
        share, half = M.highest_split(D[items])
        if luck == 'BELL':
            bell = M.lucky_curve([D]); copy = lambda: bell(items, g)[0]
        else:
            size = np.bincount(place); rest = D - (np.stack([np.bincount(place, c) for c in D.T], 1) / size[:, None])[place]
            step = step_copies(rest, g) if luck == 'STEP' else None
            copy = (lambda: step()[items]) if step else (lambda: same_memory(rest, g)[items])
        if all(M.highest_split(copy())[0] < share for _ in range(COPIES)):
            place[items[half]] = place.max() + 1
            for part in (items[half], items[~half]): nodes.append(part); todo.append(part)
    return nodes


def run(arm, X, seed):
    if arm == 'ONCE': return [q for q, _ in M.find_levels(*M.translate_numbers(X), seed).nodes]
    return climb(M.standard(X).astype(float), arm, np.random.default_rng(seed))


def one(job):
    kind, k, seed = job; X, known = make(kind, np.random.default_rng([seed, k, KINDS.index(kind)])); ends = float(((X[0] - X[-1]) ** 2).sum() / ((X - X.mean(0)) ** 2).sum()); out = dict(kind=kind, set=k, levels=len(known), ends=ends, arms={})
    for arm in ARMS:
        t = time.time(); nodes = run(arm, X, seed + k); out['arms'][arm] = dict(groups=len(nodes), fit=[fit(nodes, y) for y in known], seconds=round(time.time() - t, 2))
    return out


if __name__ == '__main__':
    if sys.argv[1:] == ['check']:
        g = np.random.default_rng(1)
        for kind in KINDS:
            X, known = make(kind, g, 240); assert np.isfinite(X).all() and len(known) == 2 * (kind in LEVELS), kind
        R = slow_signal(4000, 2, 10, g); S = step_copies(R, g)(); c = lambda Z: np.corrcoef(Z[:-1, 0], Z[1:, 0])[0, 1]
        assert abs(c(R) - c(S)) < .05 and abs(R.std() - S.std()) < .25, 'the AR-1 copy must keep the memory of one step'
        X = g.normal(size=(200, 4)); X[:, 0] += 9 * (np.arange(200) // 50 % 2); found = {a: len(run(a, X, 1)) for a in ARMS}
        assert all(v >= 2 for v in found.values()), found
        print('ex41: data can be made, copies keep the memory, two clear groups found by', list(found)); sys.exit()
    seed, scale, cpu = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); sets = max(1, round(40 * scale)); t0 = time.time(); jobs = [(kind, k, seed) for k in range(sets) for kind in KINDS]
    if cpu > 1:
        with mp.get_context('fork').Pool(cpu) as p: rows = list(p.imap_unordered(one, jobs))
    else: rows = [one(j) for j in jobs]
    json.dump(dict(seed=seed, sets=sets, seconds=time.time() - t0, versions=dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__), rows=rows), open('ex41.json', 'w'))
    print('done', len(rows), 'sets', f'{time.time() - t0:.0f} s')
