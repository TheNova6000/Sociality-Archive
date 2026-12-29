"""Simple or published methods that ours must beat."""
import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.stats import chi2

def _within(X, Z, ks):
    out = []
    for k in ks:
        lab = fcluster(Z, k, 'maxclust') - 1; m = lab.max() + 1
        c = np.bincount(lab, minlength=m)[:, None]
        mu = np.stack([np.bincount(lab, X[:, j], m) for j in range(X.shape[1])], 1) / c
        out.append(((X - mu[lab]) ** 2).sum())
    return np.log(np.array(out) + 1e-12)

def gap(rng, X, B=20, kmax=20, method='average'):
    """Gap statistic (Tibshirani et al. 2001), average linkage, box along the main directions.
    To be fair to it, every k that passes its rule Gap(k) >= Gap(k+1) - s(k+1) at a local peak counts as a level."""
    ks = range(1, kmax + 1); mu = X.mean(0); P = X - mu; Vt = np.linalg.svd(P, full_matrices=False)[2]; P = P @ Vt.T
    Z = linkage(X, method); w = _within(X, Z, ks)
    W = []
    for _ in range(B):
        Q = rng.uniform(P.min(0), P.max(0), P.shape); W.append(_within(Q, linkage(Q, method), ks))
    W = np.array(W); g = W.mean(0) - w; s = W.std(0) * np.sqrt(1 + 1 / B)
    one = next((k for k in range(1, kmax) if g[k - 1] >= g[k] - s[k]), kmax)
    many = [k for k in range(2, kmax) if g[k - 1] >= g[k] - s[k] and g[k - 1] > g[k - 2] + s[k - 1]]
    cut = lambda k: fcluster(Z, k, 'maxclust') - 1
    return ([one] if one > 1 else []), many, cut

def _sim(a, b):
    """Fowlkes-Mallows similarity of two groupings."""
    M = np.zeros((a.max() + 1, b.max() + 1)); np.add.at(M, (a, b), 1); n = len(a)
    t = (M ** 2).sum() - n; p = (M.sum(1) ** 2).sum() - n; q = (M.sum(0) ** 2).sum() - n
    return t / np.sqrt(p * q) if p * q > 0 else 0.

def bertoni_valentini(rng, X, pairs=20, kmax=20, alpha=1e-4, t0=.9, method='average'):
    """Stability under random projection with a chi-squared test (Bertoni & Valentini 2007), our own version.
    It has no 'one box' answer, by design. In 2 features a projection to 80% of them is not possible,
    so we use a random linear map to the same number of features."""
    n, d = X.shape; dd = max(2, int(np.ceil(.8 * d))); S = np.zeros((kmax + 1, pairs))
    for i in range(pairs):
        Za, Zb = (linkage(X @ rng.normal(size=(d, dd)), method) for _ in range(2))
        for k in range(2, kmax + 1): S[k, i] = _sim(fcluster(Za, k, 'maxclust') - 1, fcluster(Zb, k, 'maxclust') - 1)
    order = sorted(range(2, kmax + 1), key=lambda k: -S[k].mean()); good = (S > t0).sum(1); keep = list(order)
    while len(keep) > 1:
        x = good[keep]; th = x.sum() / (len(keep) * pairs)
        if th in (0, 1): break
        y = ((x - pairs * th) ** 2).sum() / (pairs * th * (1 - th))
        if chi2.sf(y, len(keep) - 1) >= alpha: break
        keep.pop()
    Z = linkage(X, method)
    return sorted(keep), lambda k: fcluster(Z, k, 'maxclust') - 1
