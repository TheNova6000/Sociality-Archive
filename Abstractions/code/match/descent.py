"""Gradient descent on a space of likenesses: articles move, events, stories and topics are where they come to rest. Card C56.   Self-check: descent.py
places: start of every article, so that the products of the places give the likenesses K (time included).
PATH, hold and pull: E(u) = sum |u_i - x_i|^2 / 2 + pull * sum over linked pairs K_ij |u_i - u_j|. Solved by gradient steps on its dual (one force per link, never stronger than pull * K_ij), so the one best answer is reached; pull rises slowly, articles that meet are a group. Links: the k most alike.
PUSH, pull and push: E(u) = - sum (K_ij - limit) s_ij for alike pairs + sum (limit - K_ij) max(s_ij, 0) for strangers, s_ij = u_i . u_j, places of length 1. Plain gradient steps on the sphere; the limit is the zoom."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def places(K, dims=300):
    w, U = np.linalg.eigh((K + K.T) / 2); o = np.argsort(-w)[:dims]; return U[:, o] * np.sqrt(np.maximum(w[o], 0))
def links(K, k=12):
    S = K.copy(); np.fill_diagonal(S, 0); n = len(S); k = min(k, n - 1); top = np.argpartition(-S, k - 1, 1)[:, :k]; r = np.repeat(np.arange(n), k); c = top.ravel(); a, b = np.minimum(r, c), np.maximum(r, c); e = np.unique(np.c_[a, b][S[a, b] > 0], axis=0); return e[:, 0], e[:, 1], S[e[:, 0], e[:, 1]]
def path(K, pulls, steps=400, near=.02, dims=300, k=12):
    """-> groups for every pull, from alone to together"""
    X = places(K, dims); n = len(X); i, j, w = links(K, k); m = len(i); D = coo_matrix((np.r_[np.ones(m), -np.ones(m)], (np.r_[np.arange(m), np.arange(m)], np.r_[i, j])), (m, n)).tocsr(); step = 1 / (2 * np.bincount(np.r_[i, j], minlength=n).max()); F = np.zeros((m, X.shape[1])); start = np.linalg.norm(X[i] - X[j], axis=1); out = []
    for p in pulls:
        G, t = F.copy(), 1.
        for q in range(steps):
            u = X - D.T @ G; new = G + step * (D @ u); r = np.linalg.norm(new, axis=1); new *= np.minimum(1, p * w / np.maximum(r, 1e-12))[:, None]; s = (1 + np.sqrt(1 + 4 * t * t)) / 2; G = new + (t - 1) / s * (new - F); done = abs(new - F).max() < 1e-6; F, t = new, s
            if done: break
        u = X - D.T @ F; met = np.linalg.norm(u[i] - u[j], axis=1) < near * np.maximum(start, 1e-9); out.append(connected_components(coo_matrix((np.ones(met.sum()), (i[met], j[met])), (n, n)), False)[1])
    return out
def push(K, limit, steps=600, rate=.5, seed=0):
    n = len(K); U = places(K, n); U = np.pad(U, ((0, 0), (0, max(0, n - U.shape[1])))) + 1e-3 * np.random.default_rng(seed).normal(size=(n, n)); U /= np.linalg.norm(U, axis=1, keepdims=True); A = K - limit; np.fill_diagonal(A, 0); P, N = np.maximum(A, 0), np.minimum(A, 0); 
    for _ in range(steps):
        S = U @ U.T; H = P + N * (S > 0); V = U + rate * (H @ U) / np.maximum(abs(H).sum(1), 1e-9)[:, None]; V /= np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-12); stop = abs(V - U).max() < 1e-5; U = V
        if stop: break
    return connected_components(coo_matrix(U @ U.T > .7), False)[1]
if __name__ == '__main__':
    g = np.random.default_rng(1); st, ev = np.repeat(np.arange(4), 15), np.repeat(np.arange(12), 5); K = .08 * (st[:, None] == st) + .5 * (ev[:, None] == ev) + g.uniform(0, .03, (60, 60)); K = (K + K.T) / 2; np.fill_diagonal(K, 1); same = lambda a, b: len(set(zip(a, b))) == len(set(a)) == len(set(b)); R = path(K, np.geomspace(.02, 60, 40)); k = [r.max() + 1 for r in R]; print('path', k); assert any(same(r, ev) for r in R) and any(same(r, st) for r in R), 'both levels must be met'
    assert all(len(set(zip(a, b))) == len(set(a)) for a, b in zip(R, R[1:]) if a.max() > b.max()), 'groups only join'
    assert same(push(K, .3), ev) and same(push(K, .06), st), [push(K, c).max() + 1 for c in (.3, .06)]; print('hold and pull climbs from 60 articles to 12 events to 4 stories; pull and push finds them at two limits')
