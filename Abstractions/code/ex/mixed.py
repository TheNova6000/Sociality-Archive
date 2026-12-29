"""Scaling for tables with category columns. Card C42.   Self-check: mixed.py
A 0/1 column has exactly two values. Columns of one variable never meet and add up to 1. Tables without such columns are scaled exactly as before."""
import numpy as np, answers
plain = answers.scaled
def variables(X):
    """Lists of 0/1 columns that belong to one category variable; a lone 0/1 column is its own list."""
    two = [j for j in range(X.shape[1]) if len(np.unique(X[:, j])) == 2]; B = {j: X[:, j] == X[:, j].max() for j in two}; left, out = list(two), []
    while left:
        j = left.pop(0); g, s = [j], B[j].copy()
        for i in list(left):
            if not (s & B[i]).any(): g.append(i); s |= B[i]
        if len(g) > 1 and s.all(): left = [i for i in left if i not in g]; out.append(g)
        else: out.append([j])
    return out
def scaled(X, how='half'):
    V = variables(X); n = sum(map(len, V))
    if n in (0, X.shape[1]): return plain(X)
    cat = [j for g in V for j in g]; rest = np.delete(X, cat, 1); Z = plain(rest)
    if how == 'out': return Z
    C = [((X[:, g] == X[:, g].max(0)) - (X[:, g] == X[:, g].max(0)).mean(0)) * np.sqrt(.5 / sum(p * (1 - p) for p in (X[:, g] == X[:, g].max(0)).mean(0))) for g in V]; return np.hstack([Z, *C])
if __name__ == '__main__':
    r = np.random.default_rng(0); X = r.normal(size=(400, 5)); v = r.integers(0, 4, 400); b = r.random(400) < .3; T = np.c_[X * [1, 5, 2, 9, 1], np.eye(4)[v] * 3.7, b * 2.]; T = T[:, r.permutation(10)]
    assert sorted(map(len, variables(T))) == [1, 4] and np.array_equal(scaled(X), plain(X)); Z = scaled(T); d = lambda A: ((A[:, None] - A[None]) ** 2).sum(2).mean(); print('mean squared distance: one number column %.2f, category variable %.2f, yes/no column %.2f' % (d(Z[:, :1]), d(Z[:, 5:-1]) if len(variables(T)[0]) == 4 else d(Z[:, 6:]), d(Z[:, -1:]) if len(variables(T)[0]) == 4 else d(Z[:, 5:6]))); assert Z.shape == (400, 10) and scaled(T, 'out').shape == (400, 5)
