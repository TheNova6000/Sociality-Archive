"""Reader of EX35: the three marks of card C78, and tree F and Rand index counted again with other code."""
import json, numpy as np
from collections import Counter
K = json.load(open('results/ex35/kaggle-ex35.json'))['kinds']; Z = np.load('results/ex35/kaggle-ex35.npz', allow_pickle=True); G1, G2, G3 = [], [], []
def ari(a, b):
    two = lambda c: sum(v * (v - 1) / 2 for v in c.values()); n = len(a); s, x, y = two(Counter(zip(a, b))), two(Counter(a)), two(Counter(b)); e = x * y / (n * (n - 1) / 2); return (s - e) / ((x + y) / 2 - e)
for k, r in K.items():
    leaf = Z[f'{k}|leaf'].tolist(); ends = Z[f'{k}|ends'].astype(int).tolist(); flat = Z[f'{k}|nodes'].tolist(); N = [set(flat[a:b]) for a, b in zip([0] + ends, ends)] + [set(range(len(leaf)))]
    print(f"\n{k}: {r['items']} items | kept nodes {r['nodes']}, finest groups {r['finest']} | k-means {r['kmeans']}, HDBSCAN {r['hdbscan']} | level found without structure {sum(r['none'])} of {len(r['none'])}"); L = list(r['levels'].items())
    for l, v in L:
        y = Z[f'{k}|level {l}'].tolist(); T = {}; [T.setdefault(a, set()).add(i) for i, a in enumerate(y)]; F = {g: max(2 * len(s & q) / (len(s) + len(q)) for q in N) for g, s in T.items()}; f = sum(F[g] * len(T[g]) for g in T) / len(y); assert abs(f - v['tree_f']) < 1e-3 and abs(ari(y, leaf) - v['ari']['machine']) < 1e-6
        a = v['ari']; print(f"   {l:16}{v['groups']:4} groups, {sum(q >= .8 for q in F.values()):3} found well (F .8) | tree F {f:.3f}, chance {v['random']:.3f}, shuffled {v['shuffled']:.3f} | Rand: machine {a['machine']:.3f}, k-means {a['kmeans']:.3f}, HDBSCAN {a['hdbscan']:.3f}")
    v = L[-1][1]; G1.append(v['tree_f'] > v['random'] and v['tree_f'] > v['shuffled']); G2.append(np.mean(r['none']) <= .1); b = {m: max(v['ari'][m] for _, v in L) for m in ('machine', 'kmeans', 'hdbscan')}; G3.append(b['machine'] >= max(b['kmeans'], b['hdbscan']))
print()
for n, g, need in (('G1 carries over', G1, 4), ('G2 can say none', G2, 4), ('G3 as good as standard', G3, 3)): print(n, dict(zip(K, map(bool, g))), '->', 'PASSED' if sum(g) >= need else 'NOT PASSED', f'({sum(g)} of 5, needs {need})')
