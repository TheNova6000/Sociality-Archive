"""Is anything left to split in this answer? Card C24.   Self-check: left.py
left = share of the well supported splits (own-strict, ground.py) whose two sides the answer puts, for the larger part each, into the same group.
The judge: throw away the answers with more left than the least, then take the best dunn. It can only blame an answer for joining, never for cutting."""
import itertools
import numpy as np

def sides(E, ok):
    """The two groups of points on either side of every edge marked ok, after breaking it and all longer edges. Equal lengths: in the order of E, as in ground.both."""
    n = len(E) + 1; g = [[i] for i in range(n)]; at = np.arange(n); out = {}
    for e in np.argsort(E[:, 2], kind='stable'):
        a, b = at[int(E[e, 0])], at[int(E[e, 1])]
        if ok[e]: out[int(e)] = (np.array(g[a]), np.array(g[b]))
        if len(g[a]) < len(g[b]): a, b = b, a
        at[g[b]] = a; g[a] = g[a] + g[b]; g[b] = None
    return list(out.values())

def repaired(E, ok, sizes):
    """Order of the edges for a tree read back from a file. Saving rounds away the tiny term that decides between equal lengths (lumber.tree), so equal edges are
    put in the order that gives every kept split the sizes noted in the original run. sizes: {edge: (small, large)}. Returns new lengths 0, 1, 2, ... in that order."""
    n = len(E) + 1; at = np.arange(n); num = np.ones(n, int); rank = np.zeros(n - 1); O = np.argsort(E[:, 2], kind='stable'); i = 0; t = 0
    def root(v):
        while at[v] != v: v = at[v]
        return v
    while i < n - 1:
        j = i
        while j < n - 1 and E[O[j], 2] == E[O[i], 2]: j += 1
        tied = O[i:j].tolist(); K = [e for e in tied if ok[e]]; best = tied
        if K:
            for q in itertools.permutations(tied) if len(tied) <= 6 else [[e for e in tied if not ok[e]] + K]:
                p, m, good = {}, {}, True
                def r2(v):
                    v = root(v)
                    while v in p: v = p[v]
                    return v
                for e in q:
                    a, b = r2(int(E[e, 0])), r2(int(E[e, 1])); x, y = m.get(a, num[a]), m.get(b, num[b])
                    if ok[e] and tuple(sorted((x, y))) != tuple(sorted(sizes[e])): good = False; break
                    p[b] = a; m[a] = x + y
                if good: best = list(q); break
            else: raise ValueError(f'no order of the equal edges {tied} gives the noted sizes')
        for e in best: a, b = root(int(E[e, 0])), root(int(E[e, 1])); (a, b) = (a, b) if num[a] >= num[b] else (b, a); at[b] = a; num[a] += num[b]; rank[e] = t; t += 1
        i = j
    return np.c_[E[:, :2], rank]

def left(y, S):
    if not S: return 0.
    big = lambda s: (lambda c: (int(c.argmax()), c.max() >= len(s) / 2))(np.bincount(y[s])); v = [(big(a), big(b)) for a, b in S]; return float(np.mean([p[1] and q[1] and p[0] == q[0] for p, q in v]))

def judge(P, S, dunn):
    """P: {name: labels}. The chosen name; answers with one group must be left out before."""
    f = {m: left(y, S) for m, y in P.items()}; low = min(f.values()); return max((m for m in P if f[m] <= low + 1e-12), key=lambda m: dunn[m])

if __name__ == '__main__':
    from judges import dist
    import lumber as U
    r = np.random.default_rng(6); y = np.repeat([0, 1, 2, 3], 40); X = r.normal(size=(160, 2)) + 9 * np.c_[y % 2, 5 * (y // 2)]; E = U.tree(dist(X)); ok = np.zeros(159, bool); ok[np.argsort(-E[:, 2])[:3]] = True; S = sides(E, ok); assert sorted(sorted((len(a), len(b))) for a, b in S) == [[40, 40], [40, 40], [80, 80]]
    assert left(y, S) == 0 and abs(left(y // 2, S) - 2 / 3) < 1e-9 and left(0 * y, S) == 1 and left(y, []) == 0 and judge(dict(a=y, b=y // 2), S, dict(a=1., b=np.inf)) == 'a'
    T = U.tree(dist(np.round(X, 1))); k = np.zeros(159, bool); k[np.argsort(-T[:, 2])[:3]] = True; S = sides(T, k); O = [e for e in np.argsort(T[:, 2], kind='stable') if k[e]]; F = T.copy(); F[:, 2] = np.round(F[:, 2], 2)      # a rounded copy with many ties
    N = repaired(F, k, {e: (len(a), len(b)) for e, (a, b) in zip(O, S)}); assert sorted(sorted((len(a), len(b))) for a, b in sides(N, k)) == sorted(sorted((len(a), len(b))) for a, b in S); print('left: all checks pass')
