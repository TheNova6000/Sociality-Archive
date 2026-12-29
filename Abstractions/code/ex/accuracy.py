"""Plain accuracy on the nine real sets (goal measure from 2026-12-23, before any EX11 real-set score).   accuracy.py [ex11.json]
Each group is matched to at most one class (best one-to-one matching); points in unmatched groups count as wrong. Beside it: everything in one group, HDBSCAN 1% and k-means with the best silhouette (k 2 to 20), a classifier told the labels, and AR.
With a file: also the judge's answers; AR is recomputed from the saved labels and must equal the noted AR. All figures are on classes with 10 or more members."""
import json, os, sys, warnings
from itertools import permutations
import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import HDBSCAN, KMeans
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.mixture import GaussianMixture
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
import answers as Q, panel
warnings.filterwarnings('ignore')
def judged(name, r, X, y):
    """The judge's labels on the rows we have. The laptop copies of glass, ecoli and yeast lack classes with fewer than 10 members; Kaggle had all rows. Glass and ecoli are sorted by class: the missing blocks were placed where the AR equals Kaggle's (checked here again).
    Yeast is not sorted: the chosen answer (average link, 4 groups) is made again here; its group sizes equal Kaggle's within the 5 missing rows."""
    l = np.array(r['labels']); y = y.astype(str)
    if len(l) == len(y): assert abs(adjusted_rand_score(y, l) - r['ar']) < 1e-3; return l
    if name == 'yeast':
        Z = Q.scaled(X); m = {'average 4': lambda: fcluster(linkage(Z, 'average'), 4, 'maxclust'), 'diag 3': lambda: GaussianMixture(3, covariance_type='diag', reg_covar=1e-4, random_state=0, max_iter=60).fit_predict(Z)}[r['chosen']]()
        print('yeast made again: sizes', sorted(np.unique(m, return_counts=True)[1].tolist()), 'Kaggle', sorted(np.unique(l, return_counts=True)[1].tolist()), 'AR %.4f, Kaggle %.4f' % (adjusted_rand_score(y, m), r['ar'])); return m
    put = {'glass': [(176, ['new'] * 9)], 'ecoli': [(220, ['a', 'a', 'b', 'b']), (275, ['c'] * 5)]}[name]; at = np.concatenate([np.full(len(v), a) for a, v in put]); q = np.insert(y.astype(object), at, sum((v for _, v in put), [])).astype(str)
    assert len(q) == len(l) and abs(adjusted_rand_score(q, l) - r['ar']) < 1e-4, name; return l[~np.isin(q, ['new', 'a', 'b', 'c'])]
def told(X, y): return {m: (float(np.mean(q == y)), float(adjusted_rand_score(y, q))) for m, c in (('logistic', make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000))), ('svm', make_pipeline(StandardScaler(), SVC(C=3))), ('trees', ExtraTreesClassifier(300, random_state=0, n_jobs=2))) for q in [cross_val_predict(c, X, y, cv=StratifiedKFold(5, shuffle=True, random_state=0))]}
def acc(y, l):
    y, l = (np.unique(v, return_inverse=True)[1] for v in (y, l)); C = np.zeros((y.max() + 1, l.max() + 1), int); np.add.at(C, (y, l), 1); i, j = linear_sum_assignment(-C); return C[i, j].sum() / len(y)
def slow(y, l):
    y, l = (np.unique(v, return_inverse=True)[1] for v in (y, l)); m = max(y.max(), l.max()) + 1; return max(np.mean(np.array(p)[l] == y) for p in permutations(range(m)))
rng = np.random.default_rng(0)
for _ in range(60): y, l = rng.integers(0, rng.integers(1, 6), 40), rng.integers(0, rng.integers(1, 6), 40); assert abs(acc(y, l) - slow(y, l)) < 1e-12
if __name__ == '__main__':
    T = json.load(open('results/ex/ceiling-real.json')); J = {r['name']: r for r in json.load(open(sys.argv[1]))['records'] if r['part'] == 'R'} if len(sys.argv) > 1 else {}; O = {}
    for name in T:
        X, y = panel.load(name, 8101); y0 = y; y = np.unique(y, return_inverse=True)[1]; t = told(X, y); O[name] = o = dict(one_group=float(np.bincount(np.unique(y, return_inverse=True)[1]).max() / len(y)), told_labels=max(v[0] for v in t.values()), told_ar=max(v[1] for v in t.values()))
        Z = Q.scaled(X); h = Q.fill(Z, HDBSCAN(min_cluster_size=max(5, int(len(X) * .01)), copy=True).fit_predict(Z)); K = [KMeans(k, n_init=10, random_state=0).fit_predict(Z) for k in range(2, 21)]; b = max(K, key=lambda l: silhouette_score(Z, l))
        for m, l in (('hdbscan', h), ('kmeans_sil', b)): o[m] = acc(y, l); o[m + '_ar'] = float(adjusted_rand_score(y, l))
        if name in J:
            l = judged(name, J[name], X, y0); o.update(judge=acc(y, l), judge_ar=float(adjusted_rand_score(y, l)))
        print(f'{name:10s}', {k: round(float(v), 3) for k, v in o.items()})
    for k in next(iter(O.values())): print(f'mean {k:12s} {np.mean([o[k] for o in O.values()]):.3f}')
    json.dump(O, open('results/ex/accuracy-real%s.json' % ('-' + os.path.basename(sys.argv[1]).split('.')[0].replace('kaggle-', '') if J else ''), 'w'), indent=1)
