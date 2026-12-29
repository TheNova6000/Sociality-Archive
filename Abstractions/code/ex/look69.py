"""Idea I66: step C with comparison groups that keep their own tails. Card C38, section 8.   look69.py <part> <parts> [sets per kind]"""
import json, sys, time, numpy as np, adequate, ex18m, look65
before = look65.draw
def draw(X, y, how, r):
    if how != 'radii': return before(X, y, how, r)
    out = []
    for j in np.unique(y):
        G = X[y == j]; n, d = G.shape
        if n < 8: out.append(G[r.integers(0, n, n)]); continue
        m = G.mean(0); _, s, V = np.linalg.svd(G - m, full_matrices=False); s = np.maximum(s / np.sqrt(n), 1e-6); R = np.sqrt((((G - m) @ V.T / s) ** 2).sum(1)); Z = r.standard_normal((n, len(s))); Z /= np.linalg.norm(Z, axis=1, keepdims=True); out.append(Z * r.choice(R, n)[:, None] * s @ V + m)
    return np.concatenate(out)
def number(X, how): adequate.draw = lambda D, y, _, r: draw(D, y, how, r); return adequate.smallest(X)
if __name__ == '__main__':
    p, q, m = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 12; out = []; t0 = time.time(); K = ('tails', 'drops', 'lone', 'gauss', 'many', 'overlap', 'long', 'skewed')
    k = {(s.split('|')[1], int(s.split('|')[2])): json.loads(s.split('|')[5 if w != 'm' else 4])[0] for f, w in (('results/ex/kaggle-ex15-table.npz', 'x'), ('results/ex/kaggle-ex16-table.npz', 'x'), ('results/ex18/kaggle-ex18m-0.npz', 'm'), ('results/ex18/kaggle-ex18m-1.npz', 'm')) for s in np.load(f)['sets'] if s.startswith('T|')}
    for f in K[p::q]:
        i = n = 0
        while n < m and i < 60:
            X = ex18m.X.data('T', f, i)
            if len(X) <= 1500: out.append((f, i, k[f, i], number(X, 'round'), number(X, 'radii'))); n += 1
            i += 1
        S = [o for o in out if o[0] == f]; one = [o for o in S if o[2] == 1]; more = [o for o in S if o[2] > 1]; near = lambda j: np.mean([abs(np.log(o[j] / o[2])) < .25 for o in more]) if more else np.nan
        print(f'{f:8s} one group: {len(one)} sets, called more: round {sum(o[3] > 1 for o in one)} radii {sum(o[4] > 1 for o in one)} | several: {len(more)}, within a quarter: round {near(3):.2f} radii {near(4):.2f} | too few round {sum(o[3] < o[2] for o in more)} radii {sum(o[4] < o[2] for o in more)} | {time.time() - t0:.0f} s', flush=True)
    json.dump(out, open(f'results/ex/look69-{p}.json', 'w'))
