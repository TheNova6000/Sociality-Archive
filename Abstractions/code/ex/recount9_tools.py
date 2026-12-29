"""Rand index and Wilson interval used by the recounts (same text as in recount9.py)."""
import numpy as np
def rand(a, b):
    a, b = np.unique(a, return_inverse=True)[1], np.unique(b, return_inverse=True)[1]; T = np.zeros((a.max() + 1, b.max() + 1)); np.add.at(T, (a, b), 1); c = lambda v: (v * (v - 1) / 2).sum(); x, p, q, t = c(T), c(T.sum(1)), c(T.sum(0)), len(a) * (len(a) - 1) / 2; e = p * q / t; m = (p + q) / 2; return 1. if m == e else (x - e) / (m - e)
def ci(k, n, z=1.96): p = k / n; c = (p + z * z / 2 / n) / (1 + z * z / n); h = z * (p * (1 - p) / n + z * z / 4 / n / n) ** .5 / (1 + z * z / n); return f'{k}/{n} = {p:.0%} ({max(0, c - h):.0%} to {min(1, c + h):.0%})'
