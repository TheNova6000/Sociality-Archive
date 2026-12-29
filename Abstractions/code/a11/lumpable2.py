"""Loop 2, V7: harder lumpable chain, rows do not point at their own block. Compare Ward on rows of P with
refinement on rows of P.H.   lumpable2.py <seed> <chains per setting>"""
import sys
import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from sklearn.metrics import adjusted_rand_score as ari
from lumpable import gap

NB, PER = 12, 5

def chain(rng, c, eps):
    perm = rng.permutation(NB)
    while (perm == np.arange(NB)).any(): perm = rng.permutation(NB)
    Q = np.full((NB, NB), .4 / (NB - 1)); Q[np.arange(NB), perm] = .6; Q[np.arange(NB), np.arange(NB)] = 0
    Q[np.arange(NB), perm] = .6; Q /= Q.sum(1, keepdims=True)
    sub = np.repeat(np.arange(NB), PER); n = len(sub); P = np.zeros((n, n))
    for i in range(n):
        for b in range(NB): P[i, sub == b] = Q[sub[i], b] * rng.dirichlet(np.full(PER, c))
    return (1 - eps) * P + eps * rng.dirichlet(np.ones(n), n), sub

def cut(F): return fcluster(linkage(F, 'ward'), NB, 'maxclust') - 1

def refine(P, lab, steps=20):
    for _ in range(steps):
        new = cut(P @ np.eye(lab.max() + 1)[lab])
        if ari(new, lab) > .999: break
        lab = new
    return lab

def self_check():
    rng = np.random.default_rng(0)
    for c in (20., .3):
        P, sub = chain(rng, c, 0.); assert np.allclose(P.sum(1), 1) and gap(P, sub) < 1e-9          # exactly lumpable
        H = np.eye(NB)[sub]; Y = P @ H; assert np.allclose(np.diag(Y[::PER] @ np.eye(NB)[sub][::PER].T), 0)  # no mass kept in own block
    print('self-check ok', flush=True)

if __name__ == '__main__':
    self_check(); seed, reps = int(sys.argv[1]), int(sys.argv[2]); rng = np.random.default_rng(seed)
    print('eps  c    | ARI rows of P   ARI refined | gap true  rows of P  refined  random')
    for eps in (0., .1):
        for c in (20., 2., .3):
            r = []
            for _ in range(reps):
                P, sub = chain(rng, c, eps); a = cut(P); b = refine(P, a)
                r.append((ari(sub, a), ari(sub, b), gap(P, sub), gap(P, a), gap(P, b), np.mean([gap(P, rng.permutation(sub)) for _ in range(49)])))
            m = np.median(r, 0); print(f'{eps:.1f}  {c:4.1f} | {m[0]:13.2f} {m[1]:13.2f} | {m[2]:8.3f} {m[3]:9.3f} {m[4]:8.3f} {m[5]:7.3f}', flush=True)
