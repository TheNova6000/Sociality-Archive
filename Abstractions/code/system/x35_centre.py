"""Loop 5 X35: centre each branch (subtract its mean, divide by its sd) and run the pooled system. Crossed branch (sex) vs
nested-ish branch (island).   x35_centre.py"""
import os, numpy as np, levels_v1 as L, experiment as E
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'results', 'loop5', 'panel-data')
ld = lambda c: np.load(os.path.join(D, f'kaggle-penguins3_{c}.npy'), allow_pickle=False)
X, y = ld('X'), ld('species')
for b in (None, 'sex', 'island'):
    Z = X.copy()
    if b:
        br = ld(b)
        for v in np.unique(br): Z[br == v] = L.standardise(X[br == v])
    for sd in (8101, 8102, 8103):
        R = L.find_levels(Z, seed=sd); c, k, r, f = E.union_score([set(g['items']) for g in R['groups']], y)
        print(f'centred by {str(b):6s} seed {sd}: species {c}/{k}, real groups {r}, false {f}', flush=True)
