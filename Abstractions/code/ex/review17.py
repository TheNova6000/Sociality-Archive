"""Review of EX17 before it is sent (card C36, 6e). Uses saved EX15 sets; explains, claims nothing.   review17.py <part 0 or 1>
A. Are the answers made again the same? Compared by their AR with the truth, not only by their number of groups.
B. How often does an answer get repeatability 0 only because its name does not exist for a smaller part?
C. What does 'one group' get?"""
import sys, time, numpy as np, ex17 as X17, choosing, worlds
from sklearn.metrics import adjusted_rand_score as ar
O, Q2, E = X17.O, X17.Q2, X17.E; S = E.saved('results/ex/kaggle-ex15-table.npz'); part = int(sys.argv[1]); t0 = time.time()
want = [('rings', 3), ('gauss', 3), ('many', 3), ('curves', 3)] if part == 0 else [('highdim', 3), ('boxes', 3), ('dense', 3), ('tails', 3)]
for f, i in want:
    r = next(r for r in S if r['name'] == f and r['i'] == i); X, y = E.shapes(f, np.random.default_rng([8901, i, X17.index(f)])); X = O.Q.scaled(X); P = Q2.propose(X)[0]; P = {a: P[c] for c, v in Q2.TWINS.items() for a in v}; got = [a for a in r['names'] if a in P]; t = y > 0
    d = [abs(ar(y[t], P[a][t]) - r['ar'][r['names'].index(a)]) for a in got]
    seen = {a: 0 for a in got}; rng = np.random.default_rng(0); n = len(X)
    for _ in range(4):
        s = np.sort(rng.choice(n, min(int(.618 * n), 1000), replace=False)); N = Q2.propose(X[s])[0]; new = {q for v in Q2.TWINS.values() for q in v}
        for a in got: seen[a] += a in new
    none = [a for a in got if seen[a] == 0]; m = choosing.repeat(X, {'one': P['one']}) if 'one' in P else None
    best = r['names'][int(np.argmax(r['ar']))]
    print(f, i, 'n', n, 'answers', len(r['names']), 'missing', len(r['names']) - len(got), '| AR differs in', sum(q > 1e-3 for q in d), 'largest %.4f' % max(d), '| never in a part', len(none), none[:6], '| best answer', best, 'seen in', seen.get(best), 'of 4 | one:', m, f'| {time.time() - t0:.0f} s', flush=True)
