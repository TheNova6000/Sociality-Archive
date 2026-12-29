"""Loop 3 R4 (2026-12-22): moving the detection limit. Kimes-style descent (spread statistic = top Ward split, Meinshausen bar,
normal-fit p, B luck sets, kept groups >= 5) under different luck models (SigClust: Liu 2008, Huang et al. 2015):
  sample  Gaussian with the node's sample eigenvalues (current)
  hard    max(lambda, sN^2)               sN = MAD of centred entries / 0.6745
  soft    max(lambda - tau, sN^2), tau so that the total variance is kept
  pca     keep directions with lambda > sN^2 (1 + sqrt(d/n))^2, then sample eigenvalues in that space
and a comparison component  gmm  (Gaussian mixture, k = 1..12 by BIC; one level, no tree).
   r4_limit.py <part: borderless60 | borderless240 | empty | planted | frogs> <seed> <repeats> [models, comma-separated]"""
import os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ.setdefault(v, '1')
here = os.path.dirname(os.path.abspath(__file__))
for f in ('a09', 'a10'): sys.path.insert(1, os.path.join(here, '..', f))
import time, warnings
import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.stats import norm
from sklearn.mixture import GaussianMixture
import data, splits
warnings.filterwarnings('ignore')
B, DS, MODELS = 50, (2, 5, 10, 22), ('sample', 'hard', 'soft', 'pca', 'gmm')

def spread(X):
    Z = linkage(X, 'ward'); h = Z[-1, 2]; return np.log(h * h / 2 / ((X - X.mean(0)) ** 2).sum()), Z

def eig(X, model):
    """Returns (data to cluster, standard deviations of the luck Gaussian)."""
    C = X - X.mean(0); n, d = C.shape; U, s, Vt = np.linalg.svd(C, full_matrices=False); lam = s ** 2 / n; P = U * s
    sN2 = (np.median(np.abs(C - np.median(C))) / .6745) ** 2
    if model == 'sample': return P, np.sqrt(lam)
    if model == 'hard': return P, np.sqrt(np.maximum(lam, sN2))
    if model == 'soft':
        lo, hi = 0., lam.max()
        for _ in range(50):
            tau = (lo + hi) / 2
            if np.maximum(lam - tau, sN2).sum() > lam.sum(): lo = tau
            else: hi = tau
        return P, np.sqrt(np.maximum(lam - (lo + hi) / 2, sN2))
    if model == 'pca':
        q = max(1, int((lam > sN2 * (1 + np.sqrt(d / n)) ** 2).sum())); return P[:, :q], np.sqrt(lam[:q])
    raise ValueError(model)

def descend(rng, X, model, N=None, idx=None):
    N = N or len(X); idx = np.arange(len(X)) if idx is None else idx
    if len(idx) < 10: return []
    Y, sd = eig(X[idx], model); x, Z = spread(Y); null = np.array([spread(rng.normal(size=(len(Y), len(sd))) * sd)[0] for _ in range(B)])
    if norm.sf((x - null.mean()) / (null.std(ddof=1) + 1e-12)) >= .05 * (len(idx) - 1) / (N - 1): return []
    lab = fcluster(Z, 2, 'maxclust'); out = []
    for g in (1, 2):
        m = idx[lab == g]
        if len(m) >= 5: out.append(m.tolist()); out += descend(rng, X, model, N, m)
    return out

def groups(rng, X, model):
    if model != 'gmm': return descend(rng, X, model)
    fits = [GaussianMixture(k, random_state=int(rng.integers(1 << 30)), n_init=1).fit(X) for k in range(1, min(12, len(X) // 10) + 1)]
    best = min(fits, key=lambda g: g.bic(X)); lab = best.predict(X)
    return [] if best.n_components == 1 else [np.flatnonzero(lab == g).tolist() for g in np.unique(lab) if (lab == g).sum() >= 5]

def match(Bx, G, need=.9): return any(len(set(b) & G) >= need * len(set(b) | G) for b in Bx)

def part_borderless(seed, reps, ns=(60, 240)):
    rows = []
    for n in ns:
        for d in DS:
            for model in MODELS:
                s = []
                for dist in (0., 2., 3., 4., 5., 6.):
                    hit = 0
                    for r in range(reps):
                        rng = np.random.default_rng([seed, r, n, d, int(dist * 10)]); u = rng.normal(size=d); u /= np.linalg.norm(u); y = np.arange(n) % 2
                        X = rng.normal(size=(n, d)) + np.outer(y - .5, u) * dist; Bx = groups(rng, X, model)
                        hit += bool(Bx) if dist == 0 else all(match(Bx, set(np.flatnonzero(y == g).tolist())) for g in (0, 1))
                    s.append(hit)
                rows.append(f'  borderless n={n:3d} d={d:2d} {model:6s}: one Gaussian {s[0]}/{reps} | both found at dist 2 3 4 5 6: ' + ' '.join(f'{h}/{reps}' for h in s[1:]))
    return rows

def part_empty(seed, reps):
    rows = []
    for d in DS:
        for model in MODELS:
            c = {}
            for kind in splits.EMPTY + splits.NEW:
                c[kind] = 0
                for r in range(reps):
                    rng = np.random.default_rng([seed, r, d, sum(map(ord, kind))])
                    X = data.empty(rng, kind, 240, d) if kind in splits.EMPTY else splits.new_shape(rng, kind, 240, d); c[kind] += bool(groups(rng, X, model))
            rows.append(f'  empty d={d:2d} {model:6s}: any group {100 * sum(c.values()) / (reps * len(c)):5.1f}% | ' + ' '.join(f'{k}:{v}' for k, v in c.items() if v))
    return rows

def part_planted(seed, reps):
    rows = []
    for d in DS:
        for model in MODELS:
            f = t = 0
            for L in (1, 2, 3):
                for r in range(reps):
                    rng = np.random.default_rng([seed, r, d, L]); X, labs = data.planted(rng, 240, d, L); Bx = groups(rng, X, model)
                    truth = [set(np.flatnonzero(l == g).tolist()) for l in labs for g in np.unique(l)]; f += sum(match(Bx, G) for G in truth); t += len(truth)
            rows.append(f'  planted d={d:2d} {model:6s}: true found {f}/{t} = {100 * f / t:.1f}%')
    return rows

def part_frogs(seed, reps):
    import frogs
    X0, Y = frogs.load(); rec = np.unique(Y['RecordID']); u = np.searchsorted(rec, Y['RecordID']); sp = np.asarray(Y['Species']); rows = []
    for model in MODELS:
        out = []
        for r in range(reps):
            rng = np.random.default_rng([seed, r]); i = np.concatenate([rng.permutation(np.flatnonzero(u == k))[:12] for k in range(len(rec))])
            X = frogs.scale(X0[i]); s = sp[i]; Bx = groups(rng, X, model)
            out.append(f'{len(Bx)}/{sum(match(Bx, set(np.flatnonzero(s == g).tolist()), .8) for g in np.unique(s))}')
        rows.append(f'  frogs {model:6s}: groups/species found per repeat ' + ' | '.join(out))
    return rows

if __name__ == '__main__':
    part, seed, reps = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); t = time.time()
    if len(sys.argv) > 4: MODELS = tuple(sys.argv[4].split(','))
    rows = part_borderless(seed, reps, (int(part[10:]),)) if part.startswith('borderless') else globals()['part_' + part](seed, reps); print('\n'.join(rows)); print(f'  ({part}, seed {seed}, {reps} repeats, {time.time() - t:.0f} s)', flush=True)
