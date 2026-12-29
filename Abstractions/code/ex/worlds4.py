"""New practice kinds for the judge (card C38, step E). For practice only, never for testing.   Self-check: worlds4.py
lone: groups with long or lopsided tails, half of the sets with ONE group (what EX16's judge split). thin: arcs, waves, bars, broken rings and crescents set apart. swarm: 8 to 40 small groups of unequal size, stretched, 2 to 8 features.
make(family, r) -> X, y (1.. = group). LIKE names the test kinds that must not be tested by a judge that practised on the look-alike."""
import numpy as np
from worlds import apart, centres, sizes, turn
NEW = ('lone', 'thin', 'swarm'); LIKE = {'lone': ('tails', 'skewed'), 'thin': ('rings', 'curves', 'scene'), 'swarm': ('many',)}

def tailed(r, m, d):
    """One hump with long or lopsided tails."""
    u = r.uniform; k = r.choice(['lognormal', 'gamma', 't', 'halo', 'weibull'])
    if k == 'lognormal': Z = np.exp(r.normal(size=(m, d)) * u(.2, .9, d)) * r.choice([-1, 1], d)
    elif k == 'gamma': Z = r.gamma(u(1, 5, d), size=(m, d))
    elif k == 't': Z = r.normal(size=(m, d)) / np.sqrt(r.chisquare(q := u(3, 8), size=(m, 1)) / q)      # the whole row shares its tail: far points in every direction
    elif k == 'halo': Z = r.normal(size=(m, d)) * np.where(r.uniform(size=(m, 1)) < u(.03, .25), u(2, 5), 1)
    else: Z = r.weibull(u(1.1, 3, d), size=(m, d)) * r.choice([-1, 1], d)
    Z = (Z - np.median(Z, 0)) / (Z.std(0) + 1e-9); return Z * np.exp(r.uniform(-.5, .5, d)) @ (turn(r, d) if u() < .6 else np.eye(d))

def strip(r, m):
    """One thin piece in two features."""
    u = r.uniform; k = r.choice(['arc', 'wave', 'bar', 'broken', 'crescent']); w = u(.08, .45); t = u(0, 1, m)
    if k == 'arc': R, a = u(2, 6), t * u(1.5, 5.5); L = np.c_[R * np.cos(a), R * np.sin(a) * u(.4, 1)]
    elif k == 'wave': x = t * u(6, 14); L = np.c_[x, u(.4, 2) * np.sin(x * u(.4, 1.2))]
    elif k == 'bar': L = np.c_[t * u(5, 14), np.zeros(m)]
    elif k == 'broken': R = u(2, 5); a = t * 2 * np.pi; h = u(.2, .9); L = np.c_[R * np.cos(h / 2 + a * (1 - h / 6.3)), R * np.sin(h / 2 + a * (1 - h / 6.3))]
    else: R, a = u(2, 5), (t - .5) * u(2, 3.5); L = np.c_[np.cos(a), np.sin(a)] * (R + (u(0, 1, m) - .5) * u(.6, 1.6) * np.cos(a * .9))[:, None]; w = .05
    return (L + (r.normal(size=(m, 2)) * w if u() < .5 else u(-1.5 * w, 1.5 * w, (m, 2)))) @ turn(r, 2)

def make(fam, r):
    u, I = r.uniform, r.integers; one = u() < (.5 if fam == 'lone' else .25); n = int(np.exp(u(np.log(150), np.log(3000))))
    if fam == 'lone': d = int(np.exp(u(np.log(2), np.log(25)))); k = 1 if one else int(I(2, 7)); S = [tailed(r, m, d) for m in sizes(r, max(n, 40 * k), k, 20)]; P = [s + c for s, c in zip(S, centres(r, k, d, u(3.5, 8) * (d / 2) ** .25))]
    elif fam == 'thin': k = 1 if one else int(I(2, 7)); P = apart(r, [strip(r, m) for m in sizes(r, max(n, 90 * k), k, 45)], u(.6, 1.8))
    else: k = 1 if one else int(I(8, 41)); d = int(I(2, 9)); n = max(n, 30 * k); P = [r.normal(size=(m, d)) * np.exp(r.uniform(-.5, .4, d)) @ turn(r, d) + c for m, c in zip(sizes(r, n, k, 12), centres(r, k, d, u(3.5, 7) * (d / 2) ** .25))]
    X = np.concatenate(P); y = np.repeat(np.arange(k) + 1, [len(p) for p in P]); X = X * np.exp(r.normal(0, .4, X.shape[1])) if u() < .3 else X; o = r.permutation(len(X)); return X[o], y[o]

if __name__ == '__main__':
    import time
    from sklearn.metrics import adjusted_rand_score as ar
    from sklearn.model_selection import cross_val_predict
    from sklearn.neighbors import KNeighborsClassifier
    for f in NEW:
        t = time.time(); S = [make(f, np.random.default_rng([7777, i, 70 + NEW.index(f)])) for i in range(50)]; t = time.time() - t; assert all(np.isfinite(X).all() and len(X) == len(y) and X.std(0).min() > 0 for X, y in S)
        told = np.array([ar(y, cross_val_predict(KNeighborsClassifier(7), (X - X.mean(0)) / X.std(0), y, cv=3)) for X, y in S if y.max() > 1]); print(f'{f:6s} n {min(len(y) for _, y in S)} to {max(len(y) for _, y in S)} features {min(X.shape[1] for X, _ in S)} to {max(X.shape[1] for X, _ in S)} one group {np.mean([y.max() == 1 for _, y in S]):.2f} groups {sorted({int(y.max()) for _, y in S})} | told the labels, near neighbours: AR mean {told.mean():.3f} least {told.min():.2f}, below .7: {(told < .7).sum()} | making {t:.1f} s')
