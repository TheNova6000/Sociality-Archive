"""Loop 5 X76 on Kaggle: a real set not used in loop 5, Dry Bean (UCI 602, CC BY 4.0), 7 varieties, 16 shape features.
100 beans per variety (700), 3 seeds: v1.3 all groups vs evidence >= 2 (dip island), classes found and false groups."""
import io, sys, time, urllib.request, zipfile, warnings, numpy as np, pandas as pd
import levels_v1 as L, experiment as E
warnings.filterwarnings('ignore'); t0 = time.time()
z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen('https://archive.ics.uci.edu/static/public/602/dry+bean+dataset.zip', timeout=300).read()))
print(z.namelist(), flush=True)
name = next(n for n in z.namelist() if n.lower().endswith('.xlsx'))
D = pd.read_excel(io.BytesIO(z.read(name))); y_all = D['Class'].astype(str).to_numpy(); X_all = D.drop(columns='Class').to_numpy(float)
print(D.shape, dict(pd.Series(y_all).value_counts()), flush=True)
for seed in (8101, 8102, 8103):
    rng = np.random.default_rng(seed); i = np.concatenate([rng.choice(np.flatnonzero(y_all == c), 100, replace=False) for c in np.unique(y_all)])
    X, y = X_all[i], y_all[i]; R = L.find_levels(X, seed=seed, agree=True, replicate=True, island_test='dip')
    a = E.union_score([set(g['items']) for g in R['groups']], y); b = E.union_score([set(g['items']) for g in R['groups'] if g['evidence'] >= 2], y)
    print(f'seed {seed}: all {a[0]}/{a[1]} classes, false {a[3]} | evidence>=2 {b[0]}/{b[1]}, false {b[3]} ({time.time() - t0:.0f} s)', flush=True)
