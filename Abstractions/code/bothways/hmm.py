"""The rival: a hidden Markov model with bell-shaped states, learned by Baum-Welch, number of states by BIC or ICL. Card C105. Written here because Kaggle and the laptop have no ready one.   hmm.py = self-check"""
import numpy as np
from scipy.cluster.vq import kmeans2
from scipy.special import logsumexp

TRIED = (1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20)


def signal(X, mean, cov, free):
    """log chance of every row in every state"""
    d, out = X.shape[1], np.empty((len(X), len(mean)))
    for k in range(len(mean)):
        Z = X - mean[k]
        if free: L = np.linalg.cholesky(cov[k]); out[:, k] = -.5 * (np.linalg.solve(L, Z.T) ** 2).sum(0) - np.log(np.diag(L)).sum()
        else: out[:, k] = -.5 * (Z ** 2 / cov[k]).sum(1) - .5 * np.log(cov[k]).sum()
    return out - d / 2 * np.log(2 * np.pi)


def walk(B, start, move):
    """forwards and backwards, scaled. -> log likelihood, chance of each state at each step, expected moves"""
    top = B.max(1, keepdims=True); b = np.exp(B - top); T, K = B.shape; a, z, back = np.empty((T, K)), np.empty(T), np.ones((T, K)); v = start * b[0]; z[0] = v.sum(); a[0] = v / z[0]
    for t in range(1, T): v = (a[t - 1] @ move) * b[t]; z[t] = v.sum(); a[t] = v / z[t]
    for t in range(T - 2, -1, -1): back[t] = move @ (b[t + 1] * back[t + 1]) / z[t + 1]
    g = a * back; g /= g.sum(1, keepdims=True); return float(np.log(z).sum() + top.sum()), g, move * (a[:-1].T @ (b[1:] * back[1:] / z[1:, None]))


def learn(X, K, free, seed, rounds=40):
    d, T = X.shape[1], len(X); g = np.zeros((T, K)); g[np.arange(T), kmeans2(X, K, minit='++', seed=seed)[1] if K > 1 else 0] = 1; g = .95 * g + .05 / K; start, move, before = np.full(K, 1 / K), np.full((K, K), .1 / K) + .9 * np.eye(K), -np.inf
    for r in range(rounds):
        w = g.sum(0) + 1e-9; mean = g.T @ X / w[:, None]
        cov = np.stack([((g[:, k, None] * (X - mean[k])).T @ (X - mean[k]) + np.eye(d) * 1e-2 * d) / (w[k] + d) + 1e-3 * np.eye(d) for k in range(K)]) if free else np.stack([(g[:, k] @ (X - mean[k]) ** 2 + 1e-2) / (w[k] + 1) + 1e-3 for k in range(K)])
        like, g, moves = walk(signal(X, mean, cov, free), start, move); start = g[0] + 1e-6; start /= start.sum(); move = moves + 1e-3; move /= move.sum(1, keepdims=True)
        if like - before < 1e-4 * abs(like): break
        before = like
    size = K * d + (K * d * (d + 1) // 2 if free else K * d) + K * (K - 1) + K - 1; return like, g, size


def best_states(X, free, seed, starts=2):
    """-> {'BIC': state of every row, 'ICL': the same}"""
    out = {}
    for K in TRIED:
        for s in range(starts if K > 1 else 1):
            try: like, g, size = learn(X, K, free, seed + s)
            except np.linalg.LinAlgError: continue
            bic = -2 * like + size * np.log(len(X)); unsure = -2 * float((g * np.log(np.maximum(g, 1e-300))).sum())
            for name, value in (('BIC', bic), ('ICL', bic + unsure)):
                if name not in out or value < out[name][0]: out[name] = value, g.argmax(1)
    return {a: np.unique(v[1], return_inverse=True)[1] for a, v in out.items()}


if __name__ == '__main__':
    g = np.random.default_rng(0); y = np.zeros(1500, int)
    for i in range(1, len(y)): y[i] = g.integers(3) if g.random() < .03 else y[i - 1]
    X = g.normal(size=(1500, 5)) + 3 * np.eye(5)[y]; W = g.normal(size=(1500, 5))
    for free in (False, True):
        a, b = best_states(X, free, 1), best_states(W, free, 1)
        for name in a: C = np.zeros((a[name].max() + 1, 3)); np.add.at(C, (a[name], y), 1); assert a[name].max() == 2 and C.max(1).sum() / 1500 > .98 and b[name].max() == 0, (free, name, a[name].max() + 1, b[name].max() + 1)
    print('hmm: three true states found by all four versions, none in noise')
