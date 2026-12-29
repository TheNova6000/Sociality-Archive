"""How high can plain accuracy get on the 9 real sets if the best answer in the list is always picked (with the labels: a ceiling, never a result)? EX11's list and number 14's list.   ceiling_real.py"""
import json, numpy as np, panel, answers2 as Q2, warnings
from scipy.optimize import linear_sum_assignment
warnings.filterwarnings('ignore')
def acc(y, l): C = np.zeros((y.max() + 1, l.max() + 1)); np.add.at(C, (y, l), 1); a, b = linear_sum_assignment(-C); return C[a, b].sum() / len(y)
T = json.load(open('results/ex/accuracy-real-ex11.json')); O = {}
for n in ('iris', 'wine', 'cancer', 'digits', 'seeds', 'glass', 'ecoli', 'yeast', 'penguins'):
    X, y = panel.load(n, 8101); y = np.unique(y, return_inverse=True)[1]; P = Q2.propose(Q2.scaled(X))[0]; new = {k: acc(y, p) for k, p in P.items()}; old = {k: v for k, v in new.items() if any(not t.startswith(('single', 'piece')) for t in Q2.TWINS[k])}; b, c = max(old, key=old.get), max(new, key=new.get)
    O[n] = dict(judge=T[n]['judge'], old=old[b], old_by=b, new=new[c], new_by=c, told=T[n]['told_labels']); print(f"{n:9s} judge {T[n]['judge']:.3f} | best in EX11's list {old[b]:.3f} ({b}) | with number 14's answers {new[c]:.3f} ({c}) | classifier told the labels {T[n]['told_labels']:.3f}")
for k in ('judge', 'old', 'new', 'told'): print('mean', k, '%.3f' % np.mean([o[k] for o in O.values()]))
json.dump(O, open('results/ex/ceiling-real.json', 'w'))
