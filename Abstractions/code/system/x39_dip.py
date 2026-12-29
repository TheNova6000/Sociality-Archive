"""Loop 5 X39: Hartigan's dip statistic (distance of the empirical CDF from the closest unimodal CDF), computed with the
greatest-convex-minorant / least-concave-majorant algorithm, as the island label instead of the one-hump histogram test
(X26). p-value from uniform draws (Hartigan's conservative null). Compare on the X27 cases: two Gaussians (real),
shapes (artefacts) and the real panel kept groups.   x39_dip.py"""
import numpy as np

def _hull(px, py, convex):
    h = [0]
    for i in range(1, len(px)):
        while len(h) >= 2:
            a, b = h[-2], h[-1]; cr = (px[b] - px[a]) * (py[i] - py[a]) - (py[b] - py[a]) * (px[i] - px[a])
            if (cr <= 0) if convex else (cr >= 0): h.pop()
            else: break
        h.append(i)
    return h

def dip(x, grid=60):
    """Dip, mode-point version: for a candidate mode m, the closest unimodal CDF is convex left of m and concave right
    of m; its distance from the ECDF is at least half the largest gap between the ECDF steps and the convex minorant
    (left) / concave majorant (right). dip ~= min over m of that (Hartigan & Hartigan 1985 shrink the mode to an
    interval; the point version is a slight over-estimate, the same for data and null draws). m on a grid of 60 quantiles."""
    x = np.sort(np.asarray(x, float)); n = len(x)
    if n < 5 or x[0] == x[-1]: return 0.
    Fu = np.arange(1, n + 1) / n; Fl = np.arange(n) / n; best = np.inf
    for m in np.unique(np.linspace(1, n - 2, min(grid, n - 2)).astype(int)):
        xl, xr = x[:m + 1], x[m:]
        g = _hull(xl, Fl[:m + 1], True); gi = np.interp(xl, xl[g], Fl[:m + 1][g]); dl = np.max(Fu[:m + 1] - gi) if len(g) > 1 else 0.
        l = _hull(xr, Fu[m:], False); li = np.interp(xr, xr[l], Fu[m:][l]); dr = np.max(li - Fl[m:]) if len(l) > 1 else 0.
        best = min(best, max(dl, dr))
    return best / 2

_null = {}
def dip_p(t, rng, B=200):
    n = len(t); key = min(n, 2000)
    if key not in _null: _null[key] = np.array([dip(rng.uniform(size=key)) for _ in range(B)])
    return float((1 + np.sum(_null[key] * np.sqrt(key) >= dip(t) * np.sqrt(n))) / (B + 1))

if __name__ == '__main__':
    rng = np.random.default_rng(1)
    for nm, t in (('one Gaussian', rng.normal(size=400)), ('uniform', rng.uniform(size=400)),
                  ('two Gaussians 2 apart', np.r_[rng.normal(size=200), rng.normal(size=200) + 2]),
                  ('two Gaussians 3 apart', np.r_[rng.normal(size=200), rng.normal(size=200) + 3]),
                  ('two Gaussians 4 apart', np.r_[rng.normal(size=200), rng.normal(size=200) + 4])):
        print(f'{nm:24s} dip {dip(t):.4f}  p {dip_p(t, rng):.3f}', flush=True)
