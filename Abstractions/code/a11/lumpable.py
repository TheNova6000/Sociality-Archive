"""Loop task T1b (idea I12, Rosas et al. 2024): do our levels on the rows of a transition matrix find the
'closed' (strongly lumpable) levels of a Markov chain?   lumpable.py <seed> <repeats>
Made-up chain: 3 top blocks x 4 sub-blocks x 5 states = 60 states. The chance of jumping into a sub-block depends
only on the current sub-block (exact lumpability at both levels); within a sub-block the mass is shared by a
Dirichlet draw (concentration c), then noise eps is mixed in. Features of a state = its row of P.
Lumpability gap of a partition H: share of the spread of the rows of P.H that lies inside the boxes
(0 = exactly lumpable). Compared with random partitions of the same sizes."""
import sys
import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from sklearn.metrics import adjusted_rand_score

TOP, SUB, PER = 3, 4, 5

def chain(rng, c=20., eps=0., stay=.6, near=.3):
    nb = TOP * SUB; top = np.repeat(np.arange(TOP), SUB)
    Q = np.where(top[:, None] == top[None, :], near / (SUB - 1), (1 - stay - near) / (nb - SUB))
    np.fill_diagonal(Q, stay)
    sub = np.repeat(np.arange(nb), PER); n = len(sub); P = np.zeros((n, n))
    for i in range(n):
        for b in range(nb): P[i, sub == b] = Q[sub[i], b] * rng.dirichlet(np.full(PER, c))
    P = (1 - eps) * P + eps * rng.dirichlet(np.ones(n), n)
    return P, sub, np.repeat(np.arange(TOP), SUB * PER)

def gap(P, lab):
    H = np.eye(lab.max() + 1)[lab]; Y = P @ H
    within = sum(((Y[lab == g] - Y[lab == g].mean(0)) ** 2).sum() for g in np.unique(lab))
    return within / ((Y - Y.mean(0)) ** 2).sum()

def run(seed, reps):
    rng = np.random.default_rng(seed); out = []
    for eps in (0., .1, .3):
        for c in (20., 2.):
            for r in range(reps):
                P, sub, top = chain(rng, c=c, eps=eps); Z = linkage(P, 'ward')
                f12, f3 = fcluster(Z, 12, 'maxclust') - 1, fcluster(Z, 3, 'maxclust') - 1
                rand12 = np.mean([gap(P, rng.permutation(sub)) for _ in range(99)])
                out.append((eps, c, adjusted_rand_score(sub, f12), adjusted_rand_score(top, f3),
                            gap(P, sub), gap(P, f12), rand12, Z[-2, 2] / Z[-3, 2], Z[-11, 2] / Z[-12, 2], np.median(Z[-40:, 2][1:] / Z[-40:, 2][:-1])))
    return np.array(out)

if __name__ == '__main__':
    seed, reps = int(sys.argv[1]), int(sys.argv[2]); A = run(seed, reps)
    print('eps  c    | ARI 12 boxes  ARI 3 boxes | gap true  gap found  gap random | jump at 3  jump at 12')
    for eps in (0., .1, .3):
        for c in (20., 2.):
            m = np.median(A[(A[:, 0] == eps) & (A[:, 1] == c)], 0)
            print(f'{eps:.1f}  {c:4.0f} | {m[2]:12.2f} {m[3]:12.2f} | {m[4]:8.3f} {m[5]:10.3f} {m[6]:11.3f} | {m[7]:9.2f} {m[8]:10.2f}   typical {m[9]:.2f}')
