"""look89, part 2: the three memories on the Gun Violence Corpus, settings chosen on OUR three sets (look89.json, pick).   recount89.py     Development data (used in EX28 and look88); incidents drawn again 5,000 times."""
import json, numpy as np
A = json.load(open('results/look89/kaggle-look89.json'))['pick']; J = json.load(open('results/look89/kaggle-gvc_memory.json')); y, h = np.array(J['y']), np.array(J['h']) / 24; m = y.max() + 1; z = np.bincount(y) * (np.bincount(y) - 1) / 2; i, j = np.triu_indices(len(y), 1); same = y[i] == y[j]; late = same & (abs(h[i] - h[j]) >= 2); rng = np.random.default_rng(89); W = np.array([np.bincount(rng.integers(0, m, m), minlength=m) for _ in range(5000)], float)
def table(p): c = np.zeros((m, p.max() + 1)); np.add.at(c, (y, p), 1); return (c * (c - 1) / 2).sum(1), np.triu(c @ c.T, 1)
def f(t, w): r = w @ t[0]; q = r + ((w @ t[1]) * w).sum(1); k = w @ z; return r / np.maximum(q, 1e-9), r / k, 2 * r / (q + k)
one = np.ones((1, m)); print('settings from our news:', A)
for name, O in J['options'].items():
    print(name); B = {}
    for a, t in A.items(): g = np.array(O[a][t]); T = table(g); p = f(T, one); B[a] = f(T, W)[2], p[2][0]; best = max((float(f(table(np.array(v)), one)[2][0]), k) for k, v in O[a].items()); print('  %-8s P %.3f R %.3f F1 %.3f | late pairs found %3d of %d | best setting there %.3f (%s)' % (a, *(v[0] for v in p), (late & (g[i] == g[j])).sum(), late.sum(), *best))
    for a, b in (('SESSION', 'LETTERS'), ('THREE', 'LETTERS'), ('SESSION', 'SLOW'), ('THREE', 'SESSION')): print('    %s - %s %+.3f (%+.3f to %+.3f)' % (a, b, B[a][1] - B[b][1], *np.quantile(B[a][0] - B[b][0], [.0063, .9937])))
