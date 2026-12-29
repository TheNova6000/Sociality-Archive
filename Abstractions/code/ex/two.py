"""Levels from two trees. Card C23.   Self-check: two.py
Ward's tree with A09's luck rule finds round levels; Lumbermark's tree with splits that are real on both sides (own-strict, card C21) finds levels of any shape.
Ward's levels are used when the other tree confirms them; otherwise the kept splits speak, a level ending where the next split is much shorter (FACTOR)."""
import time
import numpy as np
from sklearn.metrics import adjusted_rand_score
import ground as G, judges as J, lumber as U, mass as S
from levels import decide, strengths
FACTOR = 1.5; SAME = .9
ar = lambda a, b: float(adjusted_rand_score(a, b))

def splits(X, bars, strict=True):
    """All groupings made by the kept splits, longest edge first: a list of (edge length, labels with 2, 3, ... groups)."""
    D = J.dist(X); E = U.tree(D); q = G.keep(G.both(E, S.core(D), G.inverse_dimension(D), X.shape[1], max(5, len(X) // 100)), bars, strict); e = np.flatnonzero(q)[np.argsort(-E[q, 2], kind='stable')]
    return [(float(E[v, 2]), S.split_at(E, np.isin(np.arange(len(E)), e[:i + 1]))) for i, v in enumerate(e)]

def jumps(kept, factor=FACTOR): return [y for i, (w, y) in enumerate(kept) if i == len(kept) - 1 or w > factor * kept[i + 1][0]]

def ward(X, r, B=99): v, cut, N = strengths(r, X, 'ward', B); return [cut(k) for k in decide(v, N)]

def combine(kept, W, factor=FACTOR):
    """The levels and which tree gave them. 'plain': Ward whenever it finds any. 'confirmed': only if each Ward level is also a grouping of the kept splits."""
    mine = jumps(kept, factor); sure = bool(W) and all(any(ar(y, p) >= SAME for _, p in kept) for y in W)
    return dict(plain=(W, 'ward') if W else (mine, 'splits'), confirmed=(W, 'ward') if sure else (mine, 'splits'), splits=(mine, 'splits'), ward=(W, 'ward'))

if __name__ == '__main__':
    import zoom, data as A9
    r = np.random.default_rng(9); bars = {'line': G.ground(600, 1, 6, 40, r), 2: G.ground(600, 2, 6, 40, r)}
    def right(L, labs): return len(L) == len(labs) and all(ar(a, b) >= .9 for a, b in zip(L, labs))
    got = {}
    for name, (X, labs) in {'round 2': A9.planted(r, 600, 2, 2), 'bars 1': zoom.shapes(r, 'bars', 1), 'rings 1': zoom.shapes(r, 'rings', 1), 'none': (r.normal(size=(600, 2)), []), 'none ring': (zoom.shapes(r, 'rings', 1)[0][:200] * 0 + np.c_[np.cos(a := r.uniform(0, 6.283, 200)), np.sin(a)] + r.normal(size=(200, 2)) * .03, [])}.items():
        K, W = splits(X, bars), ward(X, r, 39); C = combine(K, W); got[name] = {m: right(L, labs) for m, (L, _) in C.items()}
        if K: assert [y.max() + 1 for _, y in K] == list(range(2, len(K) + 2))
    assert got['round 2']['confirmed'] and got['bars 1']['confirmed'] and got['rings 1']['confirmed'] and got['none']['confirmed'], got
    y = np.repeat([0, 1], 50); z = np.repeat([0, 1, 2, 3], 25); K = [(8., y), (2., z)]; assert combine(K, [y])['confirmed'][1] == 'ward' and combine(K, [r.permutation(y)])['confirmed'][1] == 'splits' and combine([], [y])['confirmed'][0] == [] and len(jumps([(2., y), (1.9, z)])) == 1
    print('two: all checks pass', got)
