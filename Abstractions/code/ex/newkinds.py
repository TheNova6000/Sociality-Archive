"""Made-up data for EX7 that was not used to choose its rule. Returns X and the labels, coarse first.   Self-check: newkinds.py"""
import numpy as np
NEW = ('moons 1', 'moons 2', 'mixed 1', 'mixed 2', 'even 1', 'even 2', 'none:half', 'none:banana')

def arc(r, m, R, a, b, s): t = r.uniform(a, b, m); return R * np.c_[np.cos(t), np.sin(t)] + r.normal(size=(m, 2)) * s

def make(kind, r, n=600):
    if kind == 'none:half': return arc(r, n, 8, 0, np.pi, .3), []
    if kind == 'none:banana': return arc(r, n, 5, 0, np.pi * r.uniform(.6, .9), .8), []
    k, lv = kind.split(); lv = int(lv); P = []                        # P: (points, coarse group)
    if k == 'moons':                                                  # two half circles that hold each other; with 2 levels each is broken into 2 to 4 pieces
        for j in (0, 1):
            p = int(r.integers(2, 5)) if lv == 2 else 1; gap = 2.3 / 8 if p > 1 else 0; w = (np.pi - gap * (p - 1)) / p
            for q in range(p): X = arc(r, max(n // 2 // p, 12), 8, q * (w + gap), q * (w + gap) + w, .2); P.append((X if j == 0 else [8, 4] - X, j))
    else:                                                             # 'even': the same with the outer group as far from the ring as the inner one. 'mixed': a ring, a round group inside, a round group outside; with 2 levels each round group is two
        P.append((arc(r, n // 2, 6, 0, 2 * np.pi, .2), 0))
        for j, c in ((1, (0, 0)), (2, (16 if k == 'mixed' else 12, 0))):
            for v in ((0,) if lv == 1 else (-1.2, 1.2)): P.append((np.array(c) + [0, v] + r.normal(size=(n // 4 // lv, 2)) * (.7 if lv == 1 else .3), j))
    X = np.concatenate([p[0] for p in P]); fine = np.repeat(np.arange(len(P)), [len(p[0]) for p in P]); coarse = np.array([p[1] for p in P])[fine]
    return X, [coarse, fine] if lv == 2 else [coarse]

if __name__ == '__main__':
    from judges import dist
    r = np.random.default_rng(1)
    for kind in NEW:
        for _ in range(10):
            X, labs = make(kind, r); assert abs(len(X) - 600) < 20 and len(labs) == (0 if kind.startswith('none') else int(kind[-1])); D = dist(X); s = [min(D[np.ix_(y == a, y != a)].min() for a in set(y)) for y in labs]; assert not s or (s[0] > 2 and s == sorted(s, reverse=True) and s[-1] > .4), (kind, s)
    print('newkinds: all checks pass')
