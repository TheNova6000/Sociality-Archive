"""Decide which levels are real: a level must last longer than it does in data with no levels."""
import numpy as np
from trees import build, KMAX

def surrogate(rng, X, null):
    n, d = X.shape; mu = X.mean(0); U, S, Vt = np.linalg.svd(X - mu, full_matrices=False)
    P = U * S
    if null == 'gauss': Q = rng.normal(size=P.shape) * S / np.sqrt(n)
    else: Q = rng.uniform(P.min(0), P.max(0), P.shape)      # flat box along the main directions (gap statistic)
    return Q @ Vt

def strengths(rng, X, tree, B, nulls=('gauss', 'flat')):
    v, cut = build(X, tree)
    N = {q: np.array([build(surrogate(rng, X, q), tree)[0] for _ in range(B)]) for q in nulls}
    return v, cut, N

def decide(v, N, rule='raw', alpha=.05):
    """Return the numbers of boxes k that are real levels. Must beat every luck model used."""
    ok = np.ones(KMAX + 1, bool); ok[:2] = False; ok[KMAX - 1:] = False
    for W in N.values():
        W = W[:, 2:KMAX - 1]; x = v[2:KMAX - 1]
        if rule == 'raw': stat, null = x, W.max(1)
        else:
            m, s = W.mean(0), W.std(0) + .25 * W.std(0).mean() + 1e-9
            stat, null = (x - m) / s, ((W - m) / s).max(1)
        B = len(null); t = np.sort(null)[min(B - 1, int(np.ceil((1 - alpha) * (B + 1))) - 1)]
        ok[2:KMAX - 1] &= stat > t
    return np.flatnonzero(ok).tolist()
