"""Levels by looking ahead. Card C92. Items are the rows of a table in the order of time.

    guard -> look ahead -> predicted places at several distances -> climb down from far to near -> luck with memory

Needs numpy, scipy and machine.py (highest_split). No neural network.   Self-check: predict.py"""
import numpy as np
from machine import highest_split, lucky_curve, standard

COPIES, SMALLEST = 19, 6
TOGETHER = (1, 2, 4, 8)      # the directions come from these distances together (IVAC)


def guard(X):
    """every direction of the data gets spread 1, so that none can vanish and none can shout"""
    X = standard(np.asarray(X, float)).astype(float)
    U, size, _ = np.linalg.svd(X - X.mean(0), full_matrices=False)
    return U[:, size > 1e-6 * size[0]] * np.sqrt(len(X))


def look(W, far):
    """-> the directions (columns of V), and r[t][i]: how well direction i predicts itself t steps ahead"""
    def ahead(t):
        C = W[:-t].T @ W[t:] / (len(W) - t)
        return (C + C.T) / 2
    C = {t: ahead(t) for t in sorted({*far, *TOGETHER})}
    V = np.linalg.eigh(sum(C[t] for t in TOGETHER) / len(TOGETHER))[1][:, ::-1]
    return V, {t: np.einsum('ij,ik,kj->j', V, C[t], V) for t in far}


def ahead_rungs(X, random, copies=COPIES):
    """predicted places, from far to near: list of (distance, table). Two distances that keep the same directions count once."""
    W = guard(X); far = [t for t in 2 ** np.arange(12) if t <= len(W) // 8]
    V, r = look(W, far)
    luck = {t: 0. for t in far}                 # the best a direction reaches when the order of time is lost
    for _ in range(copies):
        q = look(W[random.permutation(len(W))], far)[1]
        luck = {t: max(luck[t], q[t].max()) for t in far}
    rungs, before = [], None
    for t in far[::-1]:
        keep = r[t] > luck[t]
        if keep.any() and (before is None or (keep != before).any()):
            rungs.append((int(t), (W @ V[:, keep]) * r[t][keep]))
            before = keep
    return rungs


def smooth_rungs(X, windows=(64, 16, 4, 1)):
    """the simple rival: a moving average, from wide to narrow"""
    X = standard(np.asarray(X, float)).astype(float); rungs = []
    for w in windows:
        sums = np.vstack([np.zeros(X.shape[1]), np.cumsum(X, 0)]); i = np.arange(len(X))
        a, b = np.maximum(i - w // 2, 0), np.minimum(i - w // 2 + w, len(X))
        rungs.append((w, (sums[b] - sums[a]) / (b - a)[:, None]))
    return rungs


def same_memory(D, random):
    """a copy that keeps the memory of the series and of its columns together, but no groups: every wave starts somewhere else"""
    F = np.fft.rfft(D, axis=0); turn = np.exp(2j * np.pi * random.random(len(F))); turn[0] = 1
    if len(D) % 2 == 0: turn[-1] = 1
    return np.fft.irfft(F * turn[:, None], len(D), axis=0)


def climb(rungs, random, bell=False, copies=COPIES, smallest=SMALLEST):
    """-> nodes: list of (items, depth, distance at which the split was found), and the finest group of every item"""
    n = len(rungs[0][1]) if rungs else 0
    place, nodes, todo = np.zeros(n, int), [], [(np.arange(n), 0, 0)] if n else []
    while todo:
        items, k, depth = todo.pop(0)
        while k < len(rungs) and len(items) >= smallest:
            t, D = rungs[k]
            share, half = highest_split(D[items])
            size = np.bincount(place); mean = np.stack([np.bincount(place, c) for c in D.T], 1) / size[:, None]
            rest = D - mean[place]              # what was split already is taken out
            real = True
            for _ in range(copies):
                L = lucky_curve([D])(items, random)[0] if bell else same_memory(rest, random)[items]
                if highest_split(L)[0] >= share: real = False; break
            if real:
                place[items[half]] = place.max() + 1
                for part in (items[half], items[~half]):
                    nodes.append((part, depth + 1, t)); todo.append((part, k, depth + 1))
                break
            k += 1
    return nodes, place


if __name__ == '__main__':
    g = np.random.default_rng(0); n = 400
    y = np.repeat([0, 1, 0, 1], n // 4); X = g.normal(size=(n, 5)); X[:, 0] += 8 * y
    S = same_memory(X, g); a = lambda Z, t: ((Z - Z.mean(0))[:, 0] * np.roll((Z - Z.mean(0))[:, 0], t)).mean()
    assert all(abs(a(X, t) - a(S, t)) < 1e-6 for t in (0, 1, 7)), 'the copy must keep the memory'
    R = ahead_rungs(X, g); nodes, place = climb(R, g)
    assert nodes and max((place[y == 0] == 0).mean(), (place[y == 0] != 0).mean()) > .95, 'two clear groups must be found'
    assert smooth_rungs(X)[-1][1].shape == X.shape and np.allclose(smooth_rungs(X)[-1][1], standard(X), atol=1e-5)
    Z = climb(ahead_rungs(g.normal(size=(n, 5)), g), g)[0]
    print('predict: distances', [t for t, _ in R], 'groups', len(nodes), '; noise alone', len(Z))
