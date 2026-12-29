"""Card C36, 6b: on rings and curves that EX14's judge cut too fine, does repeatability prefer the right answer?   look56.py [share of the points in each part, .618] [most points in a part, 1000] [noise, 0]
With noise > 0 (after Mourer et al., arXiv 2006.08530) no points are removed: uniform noise of +- noise x the spread of each column is added, and the methods run again on all points.
Sets of EX14 (seed 8801) made again from their numbers; EX17 uses seeds 8901 and 8902 and never sees these. Explains, claims nothing."""
import json, sys, time, numpy as np, answers as Q, answers2 as Q2, choosing, worlds
from sklearn.metrics import adjusted_rand_score as ar
def noisy(X, P, size, rounds=4, seed=0):
    g = np.random.default_rng(seed); S = {a: [] for a in P}; sd = X.std(0)
    for _ in range(rounds):
        N = Q2.propose(X + g.uniform(-size, size, X.shape) * sd)[0]; new = {t: N[a] for a, v in Q2.TWINS.items() if a in N for t in v}
        for a, p in P.items():
            if a in new: u, v = Q.tidy(p), Q.tidy(new[a]); S[a].append(Q.rand(u, v, u.max() + 1, v.max() + 1))
    return np.array([np.mean(S[a]) if S[a] else 0. for a in P])
noise = float(sys.argv[3]) if len(sys.argv) > 3 else 0.
R = [r for r in json.load(open('results/ex/kaggle-ex14.json'))['records'] if r['how'] == 'left out' and r['name'] in ('rings', 'curves') and r['n'] <= 2500 and len(r['k']) == 1 and r['k'][0] > 1]
wrong = [r for r in R if r['groups'] > r['k'][0] and r['best'] - r['ar'] > .2]; g = np.random.default_rng(0); wrong = [wrong[i] for i in g.permutation(len(wrong))[:30]]; t0 = time.time(); D = []; share, top = float((sys.argv + ['.618'])[1]), int((sys.argv + ['', '1000'])[2] if len(sys.argv) > 2 else 1000); print('cut too fine', len(wrong))
for r in wrong:
    X, y = worlds.make(r['name'], np.random.default_rng([8801, r['i'], worlds.FAMILIES.index(r['name'])])); X = Q.scaled(X); P = Q2.propose(X)[0]; P = {a: P[c] for c, v in Q2.TWINS.items() for a in v}; t = y > 0; h = list(P)
    if r['chosen'] not in P: print('missing', r['name'], r['i']); continue
    v = np.array([ar(y[t], P[a][t]) for a in h]); m, f = noisy(X, P, noise) if noise else choosing.repeat(X, P, share=share, top=top)[:, 0], choosing.fsil(X, P); j = h.index(r['chosen']); assert abs(v[j] - r['ar']) < .02, (r['name'], r['i'], v[j], r['ar'])
    q = np.array([a != 'one' for a in h]); good = q & (v > v.max() - .02); b = np.flatnonzero(good)[m[good].argmax()]; c = np.flatnonzero(good)[f[good].argmax()]
    D.append((v[b], v[j], m[b], m[j], (m[q] > m[b]).mean(), f[c], f[j])); print(r['name'], r['i'], r['k'], '->', r['groups'], ' '.join('%.2f' % z for z in D[-1]), f'{time.time() - t0:.0f} s', flush=True)
D = np.array(D); ci = lambda d: '%.2f (%.2f to %.2f)' % (d.mean(), *np.quantile(d[g.integers(0, len(d), (4000, len(d)))].mean(1), [.025, .975]))
print('part', share, top, 'noise', noise, '| repeats at .98 or more: right', (D[:, 2] >= .98).sum(), 'picked', (D[:, 3] >= .98).sum()); print(len(D), 'AR right, picked', D[:, :2].mean(0).round(2), '| repeat: right', ci(D[:, 2]), 'picked', ci(D[:, 3]), 'right one higher in', ci((D[:, 2] > D[:, 3]) * 1.), '| share of answers that repeat better than the right one', ci(D[:, 4]), '| weighted silhouette: right one higher in', ci((D[:, 5] > D[:, 6]) * 1.))
