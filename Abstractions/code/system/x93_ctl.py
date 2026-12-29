"""X93 controls: made-up data under v1.3 and under the inheritance bar.   x93_ctl.py <gauss1|ring|gauss2>"""
import sys, warnings, numpy as np, levels_v1 as L
sys.path.insert(1, '../a09'); import data, validate_v1 as V
warnings.filterwarnings('ignore'); name = sys.argv[1]
for r in range(3):
    for d in (2, 10):
        r2 = np.random.default_rng([8900, r, d])
        X = r2.normal(size=(240, d)) if name == 'gauss1' else data.empty(r2, 'ring', 240, d) if name == 'ring' else V.two(r2, d, 5.)[0]
        a = len(L.find_levels(X, seed=8101)['groups']); b = len(L.find_levels(X, seed=8101, **{k: v for k, v in [a_.split('=') for a_ in sys.argv[2:]]})['groups'])
        print(f'{name} r{r} d{d}: v1.3 {a} groups | {sys.argv[2:]} {b} groups', flush=True)
