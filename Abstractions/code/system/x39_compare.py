"""X39 comparison: dip (uniform null) vs one-hump test (X26) on 1-D cases, 30 draws each, share with p < .05."""
import numpy as np, levels_v1 as L, x39_dip as D
cases = {'one Gaussian': lambda r: r.normal(size=300), 'skewed (lognormal)': lambda r: r.lognormal(0, .8, 300),
         'heavy (t3)': lambda r: r.standard_t(3, 300), 'flat (uniform)': lambda r: r.uniform(size=300),
         'two Gaussians 2.5 apart': lambda r: np.r_[r.normal(size=150), r.normal(size=150) + 2.5],
         'two Gaussians 3 apart': lambda r: np.r_[r.normal(size=150), r.normal(size=150) + 3],
         'two Gaussians 4 apart': lambda r: np.r_[r.normal(size=150), r.normal(size=150) + 4],
         'unequal 4 apart (240/60)': lambda r: np.r_[r.normal(size=240), r.normal(size=60) + 4]}
for nm, f in cases.items():
    d = o = 0
    for k in range(30):
        r = np.random.default_rng([3901, k]); t = f(r); d += D.dip_p(t, r) < .05; o += L.onehump_p(t, r, B=20) < .05
    print(f'{nm:26s} dip {d:2d}/30   one-hump {o:2d}/30', flush=True)
