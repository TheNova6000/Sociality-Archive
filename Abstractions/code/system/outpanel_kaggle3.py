"""Loop 5 X98 on Kaggle: the deeper tier (X97) on the four fresh sets. Was: X80 on Kaggle (X77 rescored): soft score (purity >= .7, coverage >= .5) as well as strict, and the purity of every kept group.: the careful option (evidence >= 2, dip island) on four UCI sets never used in loop 5, all CC BY 4.0:
Raisin (850), Pen digits (81), Vehicle silhouettes (149), Rice (545). 3 seeds each. Prints classes found / false for all
groups and for evidence >= 2, and the majority class of every evidence >= 2 group."""
import io, sys, time, urllib.request, zipfile, warnings, numpy as np, pandas as pd
from collections import Counter
import levels_v1 as L, experiment as E
warnings.filterwarnings('ignore'); t0 = time.time()
def files(url):
    out = {}; stack = [zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(url, timeout=300).read()))]
    while stack:
        z = stack.pop()
        for n in z.namelist():
            b = z.read(n) if not n.endswith('/') else None
            if b is None: continue
            if n.lower().endswith('.zip'): stack.append(zipfile.ZipFile(io.BytesIO(b)))
            else: out[n] = b
    return out
def arff(b):
    lines = b.decode('latin-1').splitlines(); i = next(k for k, l in enumerate(lines) if l.strip().lower() == '@data')
    rows = [l.split(',') for l in lines[i + 1:] if l.strip() and not l.startswith('%')]; D = pd.DataFrame(rows)
    return D.iloc[:, :-1].astype(float).to_numpy(), D.iloc[:, -1].str.strip().to_numpy()
def load(name):
    if name == 'raisin':
        F = files('https://archive.ics.uci.edu/static/public/850/raisin.zip'); print(' raisin files', list(F), flush=True)
        k = next(n for n in F if n.lower().endswith(('.xlsx', '.arff')))
        if k.lower().endswith('.arff'): return arff(F[k])
        D = pd.read_excel(io.BytesIO(F[k])); return D.iloc[:, :-1].to_numpy(float), D.iloc[:, -1].astype(str).to_numpy()
    if name == 'rice':
        F = files('https://archive.ics.uci.edu/static/public/545/rice+cammeo+and+osmancik.zip'); print(' rice files', list(F), flush=True)
        k = next(n for n in F if n.lower().endswith('.arff')); return arff(F[k])
    if name == 'pendigits':
        F = files('https://archive.ics.uci.edu/static/public/81/pen+based+recognition+of+handwritten+digits.zip'); print(' pen files', list(F), flush=True)
        A = np.vstack([np.loadtxt(io.BytesIO(F[k]), delimiter=',') for k in F if k.endswith(('.tra', '.tes'))]); return A[:, :-1], A[:, -1].astype(int).astype(str)
    if name == 'vehicle':
        F = files('https://archive.ics.uci.edu/static/public/149/statlog+vehicle+silhouettes.zip'); print(' vehicle files', list(F), flush=True)
        rows = [l.split() for k in sorted(F) if k.endswith('.dat') for l in F[k].decode('latin-1').splitlines() if l.strip()]
        D = pd.DataFrame(rows); return D.iloc[:, :-1].astype(float).to_numpy(), D.iloc[:, -1].to_numpy()
per = {'raisin': 450, 'rice': 400, 'pendigits': 60, 'vehicle': 220}
tot = Counter()
def same(G, B): return any(len(G & b) >= .9 * len(G | b) for b in B)
for name in ('raisin', 'rice', 'pendigits', 'vehicle'):
    try: X_all, y_all = load(name)
    except Exception as e: print(f'{name}: LOAD FAILED {e!r}', flush=True); continue
    print(f'{name}: {X_all.shape}, classes {dict(Counter(y_all))}', flush=True)
    for seed in (8101, 8102, 8103):
        rng = np.random.default_rng(seed); i = np.concatenate([rng.choice(np.flatnonzero(y_all == c), min(per[name], (y_all == c).sum()), replace=False) for c in np.unique(y_all)])
        X, y = X_all[i], y_all[i]
        base = [set(g['items']) for g in L.find_levels(X, seed=seed, agree=True, replicate=True)['groups']]
        mix = L.find_levels(X, seed=seed, agree=True, replicate=True, stat='gmm', null='unicopula')['groups']
        ex = [g for g in mix if not same(set(g['items']), base)]; keep = [set(g['items']) for g in ex if g['evidence'] >= 2]
        for g in ex:
            r = E.union_score([set(g['items'])], y)[2] > 0; tot[('extra', 'real' if r else 'false', 'ev>=2' if g['evidence'] >= 2 else 'ev<2')] += 1
        a = E.union_score(base, y); b = E.union_score(base + keep, y)
        tot['v13 classes'] += a[0]; tot['v13 false'] += a[3]; tot['tier classes'] += b[0]; tot['tier false'] += b[3]; tot['classes'] += a[1]
        print(f'  seed {seed}: v1.3 {a[0]}/{a[1]} false {a[3]} | +deeper tier {b[0]}/{b[1]} false {b[3]} | extras {len(ex)}, kept {len(keep)} ({time.time() - t0:.0f} s)', flush=True)
print('TOTAL', dict(tot), flush=True)
