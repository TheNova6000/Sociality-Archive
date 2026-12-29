"""Loop 5 X4 on Kaggle: licences, then separation, v1.1 and the main variants on the downloaded real data sets."""
import sys, subprocess, numpy as np, panel
seed = int(sys.argv[1]); V = 'v11 nodirs nodirs_flatbar flatbar'.split()
for n, uid in [('seeds', 236), ('glass', 42), ('ecoli', 39), ('yeast', 110), ('penguins', None)]:
    print(f'--- {n}: licence {panel.licence(uid) if uid else "CC0 (palmerpenguins README)"}', flush=True)
    try:
        X, y = panel.load(n, seed); keep = np.isin(y, [g for g in np.unique(y) if (y == g).sum() >= 10]); X, y = X[keep], y[keep]
        sep = panel.separation(X, y); print(f'  {len(X)} items, {X.shape[1]} features; groups (>= 10 items) and separation: ' + ', '.join(f'{g}:{s:.1f}' for g, s in sep.items()), flush=True)
        np.save(f'/kaggle/working/{n}_X.npy', X); np.save(f'/kaggle/working/{n}_y.npy', y.astype(str))
    except Exception as e: print('  load failed', repr(e), flush=True)
