"""X68: classes found / false groups on the real panel when only groups with evidence >= 2 are reported (v1.3, sd scale)."""
import sys, warnings, levels_v1 as L, experiment as E, panel
warnings.filterwarnings('ignore'); seed = int(sys.argv[1])
for n in sys.argv[2:]:
    X, y = panel.load(n, seed)[:2]; R = L.find_levels(X, seed=seed, agree=True, replicate=True, **__import__('json').loads(__import__('os').environ.get('XCFG', '{}')))
    a = E.union_score([set(g['items']) for g in R['groups']], y); b = E.union_score([set(g['items']) for g in R['groups'] if g['evidence'] >= 2], y)
    print(f'{n:9s} all: {a[0]}/{a[1]} false {a[3]} | evidence>=2: {b[0]}/{b[1]} false {b[3]}', flush=True)
