"""X51: the soft score on the real panel (v1.3, seed 8101), to see how lenient it is compared with the strict score."""
import sys, warnings, levels_v1 as L, experiment as E, panel
warnings.filterwarnings('ignore')
for n in sys.argv[1:]:
    X, y = panel.load(n, 8101)[:2]; G = [set(g['items']) for g in L.find_levels(X, seed=8101)['groups']]
    c, k, r, f = E.union_score(G, y); sf, sk, _ = E.soft_score(G, y); print(f'{n:9s} strict {c}/{k} | soft {sf}/{sk}', flush=True)
