"""Loop 5 X38: an unknown nuisance factor (like sex = overall size) often lies along the first principal component. Remove
PC1 (project it out after standardising) and run v1.3. Penguins and the real panel.   x38_pc1.py <seed> <set...>"""
import os, sys, numpy as np, warnings, levels_v1 as L, experiment as E, panel
warnings.filterwarnings('ignore'); seed = int(sys.argv[1])
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'results', 'loop5', 'panel-data')
def drop_pc1(X):
    Z = L.standardise(X); u = np.linalg.svd(Z - Z.mean(0), full_matrices=False)[2][0]; return Z - np.outer(Z @ u, u)
for nm in sys.argv[2:]:
    if nm == 'penguins3': X, y = np.load(f'{D}/kaggle-penguins3_X.npy'), np.load(f'{D}/kaggle-penguins3_species.npy')
    else: X, y = panel.load(nm, seed)[:2]
    out = []
    for tag, Z in (('raw', X), ('no PC1', drop_pc1(X))):
        R = L.find_levels(Z, seed=seed); c, k, r, f = E.union_score([set(g['items']) for g in R['groups']], y); out.append(f'{tag}: {c}/{k} classes, {f} false')
    print(f'{nm:9s} ' + ' | '.join(out), flush=True)
