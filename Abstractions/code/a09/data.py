"""Made-up data where we know the right answer."""
import numpy as np

def _spread(rng, m, d, dist):
    """m centres, every pair between `dist` and 2.2 * `dist` apart (tries many random sets; stops with an error, never hangs)."""
    if m == 1: return np.zeros((1, d))
    iu = np.triu_indices(m, 1)
    for _ in range(200):
        r = rng.uniform(1, 2.2, (300, 1, 1)) * dist / np.sqrt(2 * d / 3)     # a random pair is then 1 to 2.2 * dist apart
        c = rng.uniform(-1, 1, (300, m, d)) * r
        D = np.linalg.norm(c[:, :, None] - c[:, None], axis=3)[:, iu[0], iu[1]]
        ok = np.flatnonzero((D.min(1) >= dist) & (D.max(1) <= 2.2 * dist))
        if len(ok): return c[ok[0]] - c[ok[0]].mean(0)
    raise RuntimeError(f'could not place {m} centres in {d} features')

def planted(rng, n=240, d=2, levels=2, sep=6., ratio=4., unequal=False):
    """Nested groups. Leaf noise has sd 1 per feature. Finest siblings are `sep` * leaf radius
    apart, and each level up is `ratio` times larger. Returns X and one label array per level (coarse->fine)."""
    leaf_r = np.sqrt(d)
    centres = np.zeros((1, d)); paths = [()]
    for l in range(levels):
        dist = sep * leaf_r / np.sqrt(2) * ratio ** (levels - 1 - l)
        nc, np_ = [], []
        for c, p in zip(centres, paths):
            m = int(rng.integers(2, 4)) if levels > 1 else int(rng.integers(2, 6))
            for j, o in enumerate(_spread(rng, m, d, dist)):
                nc.append(c + o); np_.append(p + (j,))
        centres, paths = np.array(nc), np_
    w = rng.dirichlet(np.ones(len(centres))) if unequal else np.full(len(centres), 1 / len(centres))
    leaf = np.concatenate([np.arange(len(centres)).repeat(4), rng.choice(len(centres), max(0, n - 4 * len(centres)), p=w)])[:n]
    X = centres[leaf] + rng.normal(size=(n, d))
    labs = []
    for l in range(levels):
        ids = {}; labs.append(np.array([ids.setdefault(paths[i][:l + 1], len(ids)) for i in leaf]))
    return X, labs

def empty(rng, kind, n=240, d=2):
    """Data with no levels."""
    Z = rng.normal(size=(n, d))
    if kind == 'round': return Z
    if kind == 'stretched': return Z * np.geomspace(6, 1, d)
    if kind == 'flat': return rng.uniform(-1, 1, (n, d))
    if kind == 'flatlong': return rng.uniform(-1, 1, (n, d)) * np.geomspace(4, 1, d)
    if kind == 'heavy': return Z / np.sqrt(rng.chisquare(4, (n, 1)) / 4)
    if kind == 'skewed': return rng.exponential(size=(n, d))
    if kind == 'ring':
        a = rng.uniform(0, 2 * np.pi, n); X = .1 * Z; X[:, 0] += np.cos(a); X[:, 1] += np.sin(a); return X
    if kind == 'curve':
        a = rng.uniform(0, np.pi, n); X = .1 * Z; X[:, 0] += np.cos(a); X[:, 1] += np.sin(a); return X
    raise ValueError(kind)
