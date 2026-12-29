"""Why does `steps` break? Rounded columns or category columns? EX18's saved picks, the picked answers made again.   look78.py <part> <parts>"""
import json, sys, numpy as np, ex18m, look76
from sklearn.metrics import adjusted_rand_score as AR
X17 = ex18m.X; p, q = int(sys.argv[1]), int(sys.argv[2]); O = {r['i']: r for r in json.load(open('results/ex18/kaggle-ex18-1.json'))['records'] if r['name'] == 'steps'}; out = []
for i in sorted(O)[p::q]:
    X = X17.data('T', 'steps', i); y = look76.truth('steps', i); D = X17.O.Q.scaled(X); A = X17.Q2.propose(D)[0]; A = {h: A[g] for g, v in X17.Q2.TWINS.items() for h in v}; u = np.array([len(np.unique(c)) for c in X.T]); cat = u == 2; o = O[i]; z = A[o['D_chosen']]; combo = np.unique(D[:, cat].round(6), axis=0, return_inverse=True)[1].ravel() if cat.any() else np.zeros(len(D), int); rest = D[:, ~cat]
    out.append(dict(i=i, n=len(X), columns=X.shape[1], cat=int(cat.sum()), rounded=float((u[~cat] < .5 * len(X)).mean()), twins=1 - len(np.unique(rest.round(9), axis=0)) / len(X), combos=int(combo.max()) + 1, D=o['D'], best=o['best'], k=o['k'], groups=o['D_groups'], pick_is_combo=AR(z, combo), true_is_combo=AR(y, combo), spread_in_cat=float(cat.sum() / X.shape[1])))
json.dump(out, open(f'results/ex/look78-{p}.json', 'w')); print('done', len(out))
