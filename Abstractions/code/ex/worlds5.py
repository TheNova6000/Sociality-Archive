"""One new made-up kind for TESTING only (card C38): drops. Never for practice. It asks what `lone` (worlds4) practises, one hump stays one group, with humps made in other ways.   Self-check: worlds5.py
Half of the sets has one group. Humps: laplace (peaked, straight tails), banana (bent), cone (a wedge that thins out), slope (a triangle, thick at one side), stretch (spread itself drawn anew for each row and column)."""
import numpy as np
from worlds import centres, sizes, turn
NEW = ('drops',); FORMS = ('laplace', 'banana', 'cone', 'slope', 'stretch')

def hump(r, m, d, k):
    u = r.uniform; Z = r.normal(size=(m, d))
    if k == 'laplace': Z = Z / np.linalg.norm(Z, axis=1, keepdims=True) * r.gamma(d, 1 / np.sqrt(d), (m, 1))
    elif k == 'banana': Z[:, 1] = .6 * Z[:, 1] + u(.3, .8) * (Z[:, 0] ** 2 - 1)
    elif k == 'cone': h = r.gamma(2., 1., (m, 1)); Z = Z * h * u(.2, .5); Z[:, 0] = h[:, 0] * 1.5
    elif k == 'slope': Z = np.where(u(size=d) < .6, 1 - np.sqrt(u(size=(m, d))), .24 * Z) * 4
    else: Z = Z * np.exp(r.normal(0, u(.3, .7), (m, d)))
    Z = (Z - np.median(Z, 0)) / (Z.std(0) + 1e-9); return Z * np.exp(u(-.4, .4, d)) @ turn(r, d)

def make(fam, r):
    u, I = r.uniform, r.integers; one = u() < .5; n = int(np.exp(u(np.log(150), np.log(3000)))); d = int(np.exp(u(np.log(2), np.log(20)))); k = 1 if one else int(I(2, 7))
    P = [hump(r, m, d, r.choice(FORMS)) + c for m, c in zip(sizes(r, max(n, 40 * k), k, 20), centres(r, k, d, u(3.5, 8) * (d / 2) ** .25))]; X = np.concatenate(P); y = np.repeat(np.arange(k) + 1, [len(p) for p in P]); o = r.permutation(len(X)); return X[o], y[o]

if __name__ == '__main__':
    from dip import dip
    from sklearn.model_selection import cross_val_predict
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.metrics import adjusted_rand_score as ar
    r = np.random.default_rng(5); bar = np.quantile([dip(r.uniform(size=600)) for _ in range(200)], .99)
    for k in FORMS: print(f'{k:8s} more than one hump on some axis, share of 200 axes: {np.mean([dip(v) > bar for _ in range(40) for v in hump(r, 600, 5, k).T]):.3f}')
    S = [make('drops', np.random.default_rng([7777, i, 80])) for i in range(200)]; assert all(np.isfinite(X).all() and len(X) == len(y) and X.std(0).min() > 0 for X, y in S); told = np.array([ar(y, cross_val_predict(KNeighborsClassifier(7), X, y, cv=3)) for X, y in S if y.max() > 1])
    print(f'drops n {min(len(y) for _, y in S)} to {max(len(y) for _, y in S)} features {min(X.shape[1] for X, _ in S)} to {max(X.shape[1] for X, _ in S)} one group {np.mean([y.max() == 1 for _, y in S]):.2f} told the labels AR mean {told.mean():.3f} least {told.min():.2f}')
