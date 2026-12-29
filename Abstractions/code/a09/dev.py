"""Development runs (seeds 1000+). Not a test: used to choose the design."""
import sys, json, time, numpy as np
from sklearn.metrics import adjusted_rand_score as ari
from data import planted, empty
from levels import strengths, decide
NULLS = {'gauss': ('gauss',), 'flat': ('flat',), 'both': ('gauss', 'flat')}
EMPTY = ['round', 'stretched', 'flat', 'flatlong', 'heavy', 'skewed', 'ring', 'curve']

def right(found, labs, cut):
    ks = [int(l.max()) + 1 for l in labs]
    if sorted(found) != sorted(set(ks)): return False
    return all(ari(l, cut(k)) >= .9 for l, k in zip(labs, ks))

def run(tree, reps, B, dims, seed0=1000, sep=6., ratio=4.):
    out = {}
    def add(case, v, cut, N, labs):
        for q, qs in NULLS.items():
            for rule in ('raw', 'std'):
                f = decide(v, {a: N[a] for a in qs}, rule)
                out.setdefault(f'{q}/{rule}', {}).setdefault(case, []).append(int(right(f, labs, cut) if labs else len(f) == 0))
    for d in dims:
        for r in range(reps):
            for L in (1, 2, 3):
                rng = np.random.default_rng([seed0, r, d, L]); X, labs = planted(rng, d=d, levels=L, sep=sep, ratio=ratio)
                add(f'L{L} d{d}', *strengths(rng, X, tree, B), labs)
            for i, e in enumerate(EMPTY):
                rng = np.random.default_rng([seed0, r, d, 10 + i]); X = empty(rng, e, d=d)
                add(f'{e} d{d}', *strengths(rng, X, tree, B), None)
    return out

if __name__ == '__main__':
    tree, reps, B = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); t = time.time()
    o = run(tree, reps, B, [2, 10])
    s = {k: {c: round(float(np.mean(x)), 2) for c, x in v.items()} for k, v in o.items()}
    json.dump(s, open(f'../../results/a09/dev1-{tree}.json', 'w'), indent=1)
    print(f'## {tree} reps={reps} B={B} {time.time()-t:.0f}s')
    for k, v in s.items():
        L = [x for c, x in v.items() if c[0] == 'L']; E = [x for c, x in v.items() if c[0] != 'L']
        print(f'{k:10s} planted right {np.mean(L):.2f}  empty right {np.mean(E):.2f} |', ' '.join(f'{c.replace(" ","")}={x}' for c, x in v.items()))
