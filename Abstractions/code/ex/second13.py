"""EX13, second count: some made-up sets computed again on the laptop, and plain accuracy on the real sets whose laptop copy is complete."""
import json, time, numpy as np, panel, knob as K, worlds as W
from scipy.optimize import linear_sum_assignment
from sklearn.metrics import adjusted_rand_score as AR
R = json.load(open('results/ex/kaggle-ex13.json'))['records']; t = time.time(); d = []
for r in R:
    if r['part'] == 'F' and r['i'] in (3, 17) and r['n'] < 2500 and time.time() - t < 75:
        X, y = W.make(r['name'], np.random.default_rng([8701, r['i'], W.FAMILIES.index(r['name'])])); s = lambda l: AR(y[y > 0], l[y > 0]); d.append((r['name'], r['i'], s(K.knob(X)[0]) - r['ar']['knob'], s(K.touch(X)[0]) - r['ar']['touch']))
print(len(d), 'sets computed again; different by more than .001:', [x for x in d if max(abs(x[2]), abs(x[3])) > 1e-3], '%.0f s' % (time.time() - t))
def acc(y, l): l = np.unique(l, return_inverse=True)[1]; C = np.zeros((y.max() + 1, l.max() + 1)); np.add.at(C, (y, l), 1); a, b = linear_sum_assignment(-C); return C[a, b].sum() / len(y)
O = {}
for r in R:
    if r['part'] == 'R':
        y = np.unique(panel.load(r['name'], 8101)[1], return_inverse=True)[1]
        if len(y) == len(r['labels']['knob']): O[r['name']] = {m: round(acc(y, np.array(l)), 3) for m, l in r['labels'].items()}
for n, o in O.items(): print(n, o)
print('mean of', len(O), {m: round(float(np.mean([o[m] for o in O.values()])), 3) for m in ('knob', 'touch', 'hdb', 'ks')})
