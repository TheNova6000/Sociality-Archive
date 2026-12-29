"""Hartigans' dip test (1985), and UniForCE's pair test built on it (Vardakas, Kalogeratos & Likas, arXiv 2312.11323). Card C24.   Self-check: dip.py
dip = the smallest distance between the data's own distribution function and any with one peak. Bar: 99.9% point for uniform data of the same size."""
import numpy as np

def dip(x):
    x = np.sort(np.asarray(x, float)).tolist(); n = len(x)
    if n < 2 or x[0] == x[-1]: return .5 / n
    x = [0.] + x; mn = [0, 1] + [0] * (n - 1); mj = [0] * n + [n]                        # counted from 1, as in Hartigan's program
    for j in range(2, n + 1):
        mn[j] = j - 1
        while True:
            a = mn[j]; b = mn[a]
            if a == 1 or (x[j] - x[a]) * (a - b) < (x[a] - x[b]) * (j - a): break
            mn[j] = b
    for k in range(n - 1, 0, -1):
        mj[k] = k + 1
        while True:
            a = mj[k]; b = mj[a]
            if a == n or (x[k] - x[a]) * (a - b) < (x[a] - x[b]) * (k - a): break
            mj[k] = b
    low, high, best = 1, n, 1.
    while True:
        g = [0, high]; h = [0, low]
        while g[-1] > low: g.append(mn[g[-1]])
        while h[-1] < high: h.append(mj[h[-1]])
        lg, lh = len(g) - 1, len(h) - 1; ig, ih, ix, iv, d = lg, lh, lg - 1, 2, 0.
        if lg != 2 or lh != 2:
            while True:
                p, q = g[ix], h[iv]
                if p > q:
                    s = g[ix + 1]; v = (q - s + 1) - (x[q] - x[s]) * (p - s) / (x[p] - x[s]); iv += 1
                    if v >= d: d, ig, ih = v, ix + 1, iv - 1
                else:
                    s = h[iv - 1]; v = (x[p] - x[s]) * (q - s) / (x[q] - x[s]) - (p - s - 1); ix -= 1
                    if v >= d: d, ig, ih = v, ix + 1, iv
                ix = max(ix, 1); iv = min(iv, lh)
                if g[ix] == h[iv]: break
        else: d = 1.
        if d < best: break
        new = 1.
        for side, pts, rng in ((1, g, range(ig, lg)), (-1, h, range(ih, lh))):
            for j in rng:
                b, e = (pts[j + 1], pts[j]) if side == 1 else (pts[j], pts[j + 1])
                if e - b > 1 and x[e] != x[b]:
                    c = (e - b) / (x[e] - x[b]); new = max(new, max(side * ((i - b) - (x[i] - x[b]) * c) + 1 for i in range(b, e + 1)))
        best = max(best, new)
        if low == g[ig] and high == h[ih]: break
        low, high = g[ig], h[ih]
    return best / (2 * n)

SIZES = (20, 50, 100, 200, 500); BAR = (0.6225, 0.6551, 0.6882, 0.6973, 0.7205)          # root(n) * 99.9% point, 20,000 uniform draws each (bars(20000, seed 1))
def bars(B, r): return [float(np.quantile([dip(r.uniform(size=n)) for _ in range(B)], .999) * n ** .5) for n in SIZES]
def split(x): n = len(x); return dip(x) * n ** .5 > np.interp(n, SIZES, BAR)          # True = more than one peak

def pair(A, B, r, runs=11):
    """Share of `runs` balanced draws in which the two pieces, laid on the line through their centres, show two peaks."""
    v = B.mean(0) - A.mean(0); a, b = A @ v, B @ v; m = min(len(a), len(b)); return float(np.mean([split(np.r_[a if len(a) == m else r.choice(a, m, False), b if len(b) == m else r.choice(b, m, False)]) for _ in range(runs if len(a) != len(b) else 1)]))

if __name__ == '__main__':
    from scipy.optimize import linprog
    def slow(x):                                                      # the definition: best one-peaked curve, peak at each point in turn, by linear programming
        x = np.sort(x); n = len(x); best = 1
        for m in range(n):                                            # variables: g_0..g_m (left), h_m..h_n-1 (right), D
            N = n + 2; A, b = [], []; L = lambda i: i; H = lambda i: i + 1
            def add(t, c): z = np.zeros(N); [z.__setitem__(i, z[i] + v) for i, v in t]; A.append(z); b.append(c)
            for i in range(n):
                for V, use in ((L, i <= m), (H, i >= m)):
                    if not use: continue
                    lo, hi = (i / n, i / n) if i == m and V is L else ((i + 1) / n, (i + 1) / n) if i == m else ((i + 1) / n, i / n); add([(V(i), -1), (N - 1, -1)], -lo); add([(V(i), 1), (N - 1, -1)], hi)
            add([(L(m), 1), (H(m), -1)], 0)
            for i in range(1, n - 1):
                p, q = 1 / (x[i] - x[i - 1]), 1 / (x[i + 1] - x[i])
                if i < m: add([(L(i), p + q), (L(i - 1), -p), (L(i + 1), -q)], 0)
                if i > m: add([(H(i), -p - q), (H(i - 1), p), (H(i + 1), q)], 0)
            for i in range(n - 1):
                V = L if i < m else H; add([(V(i), 1), (V(i + 1), -1)], 0)
            best = min(best, linprog(np.eye(N)[-1], A, b, bounds=[(0, 1)] * N).fun)
        return best
    r = np.random.default_rng(3); err = [abs(dip(x) - slow(x)) for x in [r.uniform(size=12) for _ in range(6)] + [r.normal(size=14) for _ in range(6)] + [np.r_[r.normal(size=7), r.normal(size=6) + 8] for _ in range(6)]]; print('largest difference from the definition', max(err)); assert max(err) < 1e-6
    print('bars', [round(b, 4) for b in bars(4000, np.random.default_rng(0))]); g = lambda m, s=(100, 2): r.normal(size=s) + [m, 0]
    assert pair(g(0), g(8), r) == 1 and np.mean([pair(g(0), g(1), r) for _ in range(20)]) < .1 and pair(g(0), g(8, (300, 2)), r) == 1; dip(np.zeros(5)); dip(np.r_[np.zeros(9), np.ones(9)]); print('dip: all checks pass')
