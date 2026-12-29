"""Step C of EX18: the smallest number of round groups that could have made the data (card C38, section 4: `round`, repaired form, now up to 42 groups).
smallest(X) -> number. columns(X, ks) -> for each answer with ks groups: log of that number, log distance with sign, log distance.   Timing: adequate.py"""
import warnings, numpy as np
from look65 import draw, fit
STEPS = [*range(1, 13), 14, 17, 20, 24, 29, 35, 42]; DRAWS, N, DIM = 8, 700, 8
SCALE = lambda X: (X - X.mean(0)) / X.std(0)      # another scaling can be put here (card C42)
def smallest(X, seed=0):
    r = np.random.default_rng(seed); X = SCALE(X[:, X.std(0) > 0]); X = X[r.permutation(len(X))[:N]]; M = {}
    if X.shape[1] > DIM: X = X - X.mean(0); X = X @ np.linalg.svd(X, full_matrices=False)[2][:DIM].T
    with warnings.catch_warnings():
        warnings.simplefilter('ignore'); top = [k for k in STEPS if k <= len(X) // 10] or [1]
        for a, k in enumerate(top[:-1]):
            more = sorted({top[a + 1], min(2 * k, len(X) // 8)} - {k})
            for q in (k, *more):
                if q not in M: M[q] = fit(X, q)
            y = M[k].predict(X); G = []
            for _ in range(DRAWS): D = draw(X, y, 'round', r); b = fit(D, k).score(D); G.append([fit(D, q).score(D) - b for q in more])
            G = np.array(G); gain = np.array([M[q].score(X) - M[k].score(X) for q in more])
            if (gain <= G.mean(0) + 2 * G.std(0)).all(): return k
    return top[-1]
def columns(X, ks): e = np.log(np.asarray(ks, float)) - np.log(s := smallest(X)); return np.c_[np.full(len(e), np.log(s)), e, abs(e)]
if __name__ == '__main__':
    import time, worlds, worlds3, worlds5
    for f in ('gauss', 'many', 'rings', 'scene', 'overlap', 'steps', 'drops'):
        W, z = (worlds5, 80) if f == 'drops' else (worlds3, 60 + worlds3.TABLES.index(f)) if f in worlds3.TABLES else (worlds, worlds.FAMILIES.index(f)); o = []; t = time.time()
        for i in range(4): X, y = W.make(f, np.random.default_rng([7777, i, z])); a = time.time(); o.append((int(y.max()), smallest(X), round(time.time() - a, 1)))
        print(f'{f:8s} true, found, seconds:', o, flush=True)
