"""Loop 2, V4: tendency instruments on the frogs. (1) growth curve of the random-regrouping z over subsets of the
recordings; (2) prediction strength (Tibshirani & Walther 2005) of Ward k-cuts on recording means.
   tendency.py <seed>"""
import os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '2'
here = os.path.dirname(os.path.abspath(__file__))
for f in ('a09', 'a10', 'a11'): sys.path.insert(1, os.path.join(here, '..', f))
import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
import frogs
from regroup import regroup_test

def ps(rng, M, k, reps=20):
    """Prediction strength of a Ward k-cut on the rows of M."""
    out = []
    for _ in range(reps):
        i = rng.permutation(len(M)); tr, te = M[i[:len(M) // 2]], M[i[len(M) // 2:]]
        ctr = fcluster(linkage(tr, 'ward'), k, 'maxclust'); C = np.array([tr[ctr == g].mean(0) for g in np.unique(ctr)])
        pred = ((te[:, None] - C[None]) ** 2).sum(2).argmin(1); own = fcluster(linkage(te, 'ward'), k, 'maxclust')
        worst = 1.
        for g in np.unique(own):
            j = np.flatnonzero(own == g)
            if len(j) < 2: continue
            same = pred[j][:, None] == pred[j][None]; worst = min(worst, (same.sum() - len(j)) / (len(j) * (len(j) - 1)))
        out.append(worst)
    return float(np.mean(out))

def self_check(rng):
    a = np.repeat(np.arange(3), 30); M = np.eye(3)[a] * 20 + rng.normal(size=(90, 3)); assert ps(rng, M, 3) > .95
    assert ps(rng, rng.normal(size=(90, 3)), 6) < .8; print('self-check ok', flush=True)

if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); self_check(rng)
    X, Y = frogs.load(); X = frogs.scale(X); rec = np.asarray(Y['RecordID']); R = np.unique(rec)
    sp = {r: np.asarray(Y['Species'])[rec == r][0] for r in R}; ge = {s: np.asarray(Y['Genus'])[np.asarray(Y['Species']) == s][0] for s in np.unique(Y['Species'])}
    print(f'{len(X)} syllables, {len(R)} recordings, {len(ge)} species', flush=True)
    for frac in (.25, .5, .75, 1.):
        z1, z2 = [], []
        for _ in range(5 if frac < 1 else 1):
            keep = rng.choice(R, max(4, int(round(frac * len(R)))), replace=False); m = np.isin(rec, keep)
            z1.append(regroup_test(X[m], rec[m], {r: sp[r] for r in keep}, B=199, rng=rng)['z'])
            s = np.asarray(Y['Species'])[m]; z2.append(regroup_test(X[m], s, {q: ge[q] for q in np.unique(s)}, B=199, rng=rng)['z'])
        print(f'recordings {frac:4.0%}: recording->species z median {np.median(z1):6.2f} (range {min(z1):.2f} to {max(z1):.2f}) | species->genus z median {np.median(z2):6.2f} (range {min(z2):.2f} to {max(z2):.2f})', flush=True)
    M = np.array([X[rec == r].mean(0) for r in R])
    print('prediction strength on recording means, k = 2..12: ' + ', '.join(f'{k}:{ps(rng, M, k):.2f}' for k in range(2, 13)), flush=True)
