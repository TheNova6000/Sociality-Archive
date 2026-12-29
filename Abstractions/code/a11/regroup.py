"""Second check for a found level: do the parents group their children better than
random regroupings of the same sizes?  After Wiest 2026, arXiv 2612.20107 (read in passages).

Steps (all NumPy):
1. energy distance between every pair of child groups:
   E(a, b) = 2 mean|x - y| - mean|x - x'| - mean|y - y'|
2. share of the spread among children that lies between parents (a pseudo R^2, as in PERMANOVA):
   A = 1 - within / total, with total = sum_{i<j} E_ij / k and within = sum_p sum_{i<j in p} E_ij / k_p
3. luck: shuffle which children go to which parent, keeping each parent's number of children.
   p = (1 + #luck >= A) / (1 + B);  z = (A - mean luck) / sd luck

Run this file to do the self-check on made-up data.
"""
import sys
import numpy as np
from scipy.spatial.distance import cdist


def energy(a, b):
    return 2 * cdist(a, b).mean() - cdist(a, a).mean() - cdist(b, b).mean()


def child_distances(X, child, cap=60, rng=None):
    rng = rng or np.random.default_rng(0)
    kids = np.unique(child)
    parts = []
    for c in kids:
        idx = np.flatnonzero(child == c)
        if len(idx) > cap:
            idx = rng.choice(idx, cap, replace=False)
        parts.append(X[idx])
    k = len(kids)
    E = np.zeros((k, k))
    for i in range(k):
        for j in range(i + 1, k):
            E[i, j] = E[j, i] = energy(parts[i], parts[j])
    return kids, E


def share(E, parent_of):
    k = len(E)
    total = E[np.triu_indices(k, 1)].sum() / k
    within = 0.0
    for p in np.unique(parent_of):
        m = np.flatnonzero(parent_of == p)
        if len(m) > 1:
            within += E[np.ix_(m, m)][np.triu_indices(len(m), 1)].sum() / len(m)
    return 1 - within / total


def regroup_test(X, child, parent_of_child, B=999, rng=None):
    """child: label per item.  parent_of_child: dict child label -> parent label."""
    rng = rng or np.random.default_rng(0)
    kids, E = child_distances(X, child, rng=rng)
    par = np.array([parent_of_child[c] for c in kids])
    A = share(E, par)
    luck = np.array([share(E, rng.permutation(par)) for _ in range(B)])
    p = (1 + (luck >= A).sum()) / (1 + B)
    z = (A - luck.mean()) / (luck.std() + 1e-12)
    return dict(A=A, p=p, z=z, parents=len(np.unique(par)), children=len(kids))


# ---------- made-up data for the self-check ----------
def two_levels(rng, n_par=4, n_kid=3, per=40, d=5, far=8.0, near=2.0, flat=False):
    """Parents far apart, children near their parent. flat=True: every child centre is
    placed independently (no parent structure), same number of children."""
    X, child, parent = [], [], {}
    c = 0
    for p in range(n_par):
        pc = rng.normal(0, far, d)
        for _ in range(n_kid):
            cc = rng.normal(0, far, d) if flat else pc + rng.normal(0, near, d)
            X.append(cc + rng.normal(0, 1, (per, d)))
            child += [c] * per
            parent[c] = p
            c += 1
    return np.vstack(X), np.array(child), parent


def self_check(reps=20, seed=11):
    rng = np.random.default_rng(seed)
    rows = []
    for case in ['real parents', 'wrong parents', 'no parent structure', 'real, 2 features', 'real, 22 features']:
        ps = []
        for _ in range(reps):
            d = 2 if '2 features' in case else 22 if '22 features' in case else 5
            X, child, parent = two_levels(rng, d=d, flat=(case == 'no parent structure'))
            if case == 'wrong parents':
                keys = list(parent)
                vals = rng.permutation([parent[k] for k in keys])
                parent = dict(zip(keys, vals))
            ps.append(regroup_test(X, child, parent, B=199, rng=rng)['p'])
        ps = np.array(ps)
        rows.append((case, (ps <= .05).mean(), np.median(ps)))
    for case, frac, med in rows:
        print(f'{case:22s}  passed at 5%: {frac:5.0%}   median p {med:.3f}')
    return rows


if __name__ == '__main__':
    self_check(reps=int(sys.argv[1]) if len(sys.argv) > 1 else 20)
