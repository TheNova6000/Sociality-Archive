"""Diagnosis with labels, never a result: AR of cross-validated classifiers on the nine real sets.   ceiling.py"""
import json, warnings
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, adjusted_rand_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
import panel
warnings.filterwarnings('ignore'); R = {}
M = dict(logistic=make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)), svm=make_pipeline(StandardScaler(), SVC(C=3)), trees=ExtraTreesClassifier(300, random_state=0, n_jobs=2))
for name in ('iris', 'wine', 'cancer', 'digits', 'seeds', 'glass', 'ecoli', 'yeast', 'penguins'):
    X, y = panel.load(name, 8101); y = np.unique(y, return_inverse=True)[1]; R[name] = dict(n=len(X), d=X.shape[1], k=int(y.max()) + 1, smallest=int(np.bincount(y).min()))
    for m, c in M.items():
        p = cross_val_predict(c, X, y, cv=StratifiedKFold(5, shuffle=True, random_state=0)); R[name][m] = [round(float(adjusted_rand_score(y, p)), 3), round(float(accuracy_score(y, p)), 3)]
    print(name, R[name], flush=True)
b = {n: max(r[m][0] for m in M) for n, r in R.items()}; print('best of three', b, 'mean %.3f' % np.mean(list(b.values())), 'at .85 or more', sum(v >= .85 for v in b.values()))
json.dump(R, open('results/ex/ceiling-real.json', 'w'), indent=1)
