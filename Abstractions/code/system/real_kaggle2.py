"""Loop 5 X20 on Kaggle: v1.1, both and both+proj on Zoo and the frogs (4 repeats of 12 calls per recording), union scoring."""
import io, sys, urllib.request, zipfile, warnings, numpy as np, pandas as pd
import levels_v1 as L, experiment as E, frogs
warnings.filterwarnings('ignore'); seed = int(sys.argv[1]); V = ['v11', 'both', 'both_proj']
z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen('https://archive.ics.uci.edu/static/public/111/zoo.zip', timeout=120).read()))
Z = pd.read_csv(io.BytesIO(z.read('zoo.data')), header=None); X = Z.iloc[:, 1:17].to_numpy(float); y = Z[17].to_numpy()
keep = np.isin(y, [g for g in np.unique(y) if (y == g).sum() >= 5])
for v in V:
    R = L.find_levels(X, seed=seed, **E.VARIANTS[v]); G = [set(g['items']) for g in R['groups']]
    c, k, r, f = E.union_score(G, y); print(f'zoo      {v:10s} classes {c}/{k} real {r} false {f} | sizes {[g["size"] for g in R["groups"]]}', flush=True)
X0, Y = frogs.load(); rec = np.unique(Y['RecordID']); u = np.searchsorted(rec, Y['RecordID'])
for r_ in range(4):
    rng = np.random.default_rng([seed, r_]); i = np.concatenate([rng.permutation(np.flatnonzero(u == k))[:12] for k in range(len(rec))])
    for lev in ('Species', 'Genus', 'Family'):
        yy = np.asarray(Y[lev])[i]
        for v in V:
            R = L.find_levels(X0[i], seed=seed + r_, **E.VARIANTS[v]); c, k, rr, f = E.union_score([set(g['items']) for g in R['groups']], yy)
            print(f'frogs{r_} {lev:8s} {v:10s} classes {c}/{k} real {rr} false {f}', flush=True)
