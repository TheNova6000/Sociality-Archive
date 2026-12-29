"""Loop 3 R3 (2026-12-22): frogs with recordings as units (pseudobulk: one point per recording = mean of its standardised
syllables). Scores the R2 rules (splits.study) and the R5 whole-tree switch.   r3_units.py <seed>"""
import os, sys
here = os.path.dirname(os.path.abspath(__file__))
for f in ('a09', 'a10'): sys.path.insert(1, os.path.join(here, '..', f))
import numpy as np
import frogs, splits, r2_rules, r5_switch

def found(B, lab, need=.8):
    out = []
    for g in np.unique(lab):
        G = set(np.flatnonzero(lab == g).tolist())
        if any(len(set(b) & G) >= need * len(set(b) | G) for b in B): out.append(int(g))
    return out

if __name__ == '__main__':
    seed = int(sys.argv[1]); rng = np.random.default_rng(seed)
    X0, Y = frogs.load(); rec, first = np.unique(Y['RecordID'], return_index=True); u = np.searchsorted(rec, Y['RecordID']); S = frogs.scale(X0)
    X = frogs.scale(np.array([S[u == k].mean(0) for k in range(len(rec))])); L = {l: np.asarray(Y[l])[first] for l in ('Species', 'Genus', 'Family')}
    tests, M = splits.study(rng, X); n, d = X.shape
    print(f'seed {seed}: {n} recordings, {d} features')
    for rule in ('kimes', 'round8', 'lastcal', 'k>lastcal1'):
        B = [M[k] for k, _, _ in r2_rules.boxes(tests, n, d, rule)]
        print(f'  {rule:10s} groups {len(B):2d} | ' + ' | '.join(f'{l} {found(B, L[l])}' for l in L))
    B = r5_switch.levels(rng, X); print(f'  {"R5 switch":10s} groups {len(B):2d} | ' + ' | '.join(f'{l} {found(B, L[l])}' for l in L) + f' | sizes {[len(b) for b in B]}')
