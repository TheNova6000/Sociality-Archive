"""R6 (2026-12-22): animals. Downloads UCI Zoo (CC BY 4.0) and PanTHERIA 1.0 (CC0), screens each known level by its separation in
within-group noise units, then runs Kimes (sample, pca luck models) and the R5 whole-tree switch.   animals.py <seed> <scale> <processes>"""
import io, re, sys, time, urllib.request, zipfile
import numpy as np, pandas as pd
import r4_limit, r5_switch

def get(url): return urllib.request.urlopen(url, timeout=180).read()

def separation(X, lab):
    gs = [g for g in np.unique(lab) if (lab == g).sum() >= 5]
    if len(gs) < 2: return {}
    W = np.sqrt(np.mean([X[lab == g].var(0, ddof=1).mean() for g in gs])); C = {g: X[lab == g].mean(0) for g in gs}
    return {g: min(np.linalg.norm(C[g] - C[h]) for h in gs if h != g) / W for g in gs}

def found(B, lab, need=.8):
    out = set()
    for g in np.unique(lab):
        if (lab == g).sum() < 5: continue
        G = set(np.flatnonzero(lab == g).tolist())
        if any(len(set(b) & G) >= need * len(set(b) | G) for b in B): out.add(g)
    return out

def report(name, X, levels, seed):
    print(f'\n=== {name}: {X.shape[0]} items, {X.shape[1]} features', flush=True)
    for lv, lab in levels.items():
        s = separation(X, lab); v = np.array(list(s.values()))
        if len(v): print(f'  {lv}: {len(v)} groups with >= 5 items; nearest-group distance in noise units: median {np.median(v):.2f}, above 5: {(v >= 5).sum()}, above 4: {(v >= 4).sum()}', flush=True)
        if len(v) and len(v) <= 15: print('     ' + ', '.join(f'{g} {x:.1f}' for g, x in sorted(s.items(), key=lambda z: -z[1])), flush=True)
    rng = np.random.default_rng(seed)
    for rule in ('sample', 'pca', 'switch'):
        B = r5_switch.levels(rng, X) if rule == 'switch' else r4_limit.groups(rng, X, rule)
        print(f'  {rule:6s}: {len(B)} groups kept | ' + ' | '.join(f'{lv} found {len(found(B, lab))}/{sum((lab == g).sum() >= 5 for g in np.unique(lab))} {sorted(found(B, lab))[:12]}' for lv, lab in levels.items()), flush=True)

if __name__ == '__main__':
    seed = int(sys.argv[1]); t = time.time()
    z = zipfile.ZipFile(io.BytesIO(get('https://archive.ics.uci.edu/static/public/111/zoo.zip')))
    Z = pd.read_csv(io.BytesIO(z.read('zoo.data')), header=None); names = ['mammal', 'bird', 'reptile', 'fish', 'amphibian', 'insect', 'other invertebrate']
    X = Z.iloc[:, 1:17].to_numpy(float); X = (X - X.mean(0)) / X.std(0); lab = np.array([names[i - 1] for i in Z[17]])
    report('UCI Zoo', X, {'class': lab}, seed)

    z = zipfile.ZipFile(io.BytesIO(get('https://ndownloader.figshare.com/files/5604752'))); print('\nPanTHERIA zip:', z.namelist(), flush=True)
    f = next(n for n in z.namelist() if 'WR05' in n and n.endswith('.txt')); P = pd.read_csv(io.BytesIO(z.read(f)), sep='\t').replace(-999, np.nan)
    tax = {'order': 'MSW05_Order', 'family': 'MSW05_Family', 'genus': 'MSW05_Genus'}
    traits = [c for c in P.columns if re.match(r'^\d', c) and not re.search('GR_|AET|PET|Temp|Precip|HuPop', c)]
    miss = P[traits].isna().mean(); print('trait columns, share missing:', {c: round(m, 2) for c, m in miss.items()}, flush=True)
    keep = [c for c in traits if miss[c] <= .5]; Q = P.dropna(subset=keep).reset_index(drop=True); X = Q[keep].to_numpy(float)
    for j in range(X.shape[1]):
        if X[:, j].min() > 0 and X[:, j].max() / X[:, j].min() > 100: X[:, j] = np.log(X[:, j])
    X = (X - X.mean(0)) / X.std(0); print('kept columns:', keep, '| species complete on them:', len(Q), flush=True)
    report('PanTHERIA (mammals)', X, {lv: Q[c].to_numpy() for lv, c in tax.items()}, seed)
    print(f'\n({time.time() - t:.0f} s)')
