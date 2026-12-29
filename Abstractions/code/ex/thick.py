"""Fresh made-up shapes for EX9: long and thick groups. Never used before to choose anything.   Self-check: thick.py
With groups: spirals, waves, frames, bands (different densities), far (three round groups, one of them far away: only the three groups count as right).
Without: spiral, wave, frame, cross, fade (density falls along one side), tyre."""
import numpy as np
GROUPS = ('spirals', 'waves', 'frames', 'bands', 'far'); NONE = ('none:spiral', 'none:wave', 'none:frame', 'none:cross', 'none:fade', 'none:tyre')

def spiral(r, m, w, turn=0., a=1.):
    s = np.sqrt(r.uniform(.05, 1, m)); t = 3 * np.pi * s; R = a * (1 + t) + r.uniform(-w, w, m); return np.c_[R * np.cos(t + turn), R * np.sin(t + turn)]
def wave(r, m, w, y=0.): x = r.uniform(0, 12, m); return np.c_[x, y + 1.5 * np.sin(x * .8) + r.uniform(-w, w, m)]
def frame(r, m, a, b):
    P = np.zeros((0, 2))
    while len(P) < m: Q = r.uniform(-b, b, (4 * m, 2)); P = np.r_[P, Q[np.abs(Q).max(1) > a]]
    return P[:m]

def make(kind, r, n):
    k = kind.replace('none:', ''); u = r.uniform
    if k == 'spirals': w = u(.6, .9); P = [spiral(r, n // 2, w), spiral(r, n - n // 2, w, np.pi)]
    if k == 'waves': q = int(r.integers(2, 5)); w = u(.5, .9); P = [wave(r, n // q, w, 3.2 * i) for i in range(q)]
    if k == 'frames': P = [frame(r, n // 4, 0, 2), frame(r, 3 * n // 4, 3, 3 + u(1, 2))]
    if k == 'bands': P = [np.c_[u(0, 10, m), u(0, 1.6, m) + 2.6 * i] for i, m in enumerate((n // 2, n // 3, n // 6))]
    if k == 'far': D = u(20, 40); P = [r.normal(size=(n // 3, 2)) + c for c in ((0, 0), (7, 0), (3, D))]
    if k == 'spiral': P = [spiral(r, n, u(.6, .9))]
    if k == 'wave': P = [wave(r, n, u(.5, .9))]
    if k == 'frame': P = [frame(r, n, 3, 3 + u(1, 2))]
    if k == 'cross': X = np.c_[u(-6, 6, n), u(-1, 1, n)]; f = u(size=n) < .5; X[f] = X[f][:, ::-1]; P = [X]
    if k == 'fade': P = [np.c_[10 * u(0, 1, n) ** 2, u(0, 3, n)]]
    if k == 'tyre': t, R = u(0, 2 * np.pi, n), np.sqrt(u(9, 25, n)); P = [np.c_[R * np.cos(t), R * np.sin(t)]]
    return np.concatenate(P), [] if kind.startswith('none') else [np.repeat(np.arange(len(P)), [len(p) for p in P]) + 1]

if __name__ == '__main__':
    from judges import dist
    r = np.random.default_rng(2)
    for k in GROUPS + NONE:
        X, L = make(k, r, 1200); assert np.isfinite(X).all() and len(X) > 1150 and bool(L) == (k in GROUPS)
        if L:                                                         # every group must be apart: nearest point of another group further than the usual neighbour
            D = dist(X); y = L[0]; same = y[:, None] == y[None]; a = np.where(same, np.inf, D).min(); b = np.median(np.where(same & ~np.eye(len(X), dtype=bool), D, np.inf).min(1)); print(k, len(set(y)), 'groups; gap over usual neighbour distance %.1f' % (a / b)); assert a > 2 * b
    print('thick: all checks pass')
