"""look86, part 2: HLGD, described only.   recount86.py <look86.json>"""
import json, sys, numpy as np
H = json.load(open(sys.argv[1]))['hlgd']; ev, st, te = (np.array(H[k]) for k in ('ev', 'story', 'test')); print({k: H[k] for k in ('headlines', 'stories', 'events', 'true_listed', 'true_chains', 'listed_false_inside_chain', 'best_cut_seen')}); i, j = np.triu_indices(len(ev), 1); s = ev[i] == ev[j]; a, b, y = (np.array(v) for v in H['listed']); y = y == 1; rng = np.random.default_rng(0); m = st.max() + 1
W = [np.bincount(rng.integers(0, m, m), minlength=m).astype(float) for _ in range(2000)]; prf = lambda r, p, t: (r / max(p, 1), r / t, 2 * r / (p + t)); D = {}
for k, g in H['groups'].items():
    g = np.array(g); p = g[i] == g[j]; q = g[a] == g[b]; inside = st[i] == st[j]; R = np.bincount(st[i][p & s], minlength=m); T = np.bincount(st[i][s], minlength=m); J = np.bincount(st[i][p & inside], minlength=m); cross = (p & ~inside).sum(); D[k] = [2 * (w @ R) / max(w @ J + w @ T, 1) for w in W]; t = te[a] & te[b]
    print('  %-9s all pairs P %.3f R %.3f F1 %.3f (stories redrawn, inside stories %.2f to %.2f) wrong joins across stories %d | listed pairs F1 %.3f | listed, test stories F1 %.3f' % (k, *prf((p & s).sum(), p.sum(), s.sum()), *np.quantile(D[k], [.025, .975]), cross, prf((q & y).sum(), q.sum(), y.sum())[2], prf((q & y & t).sum(), (q & t).sum(), (y & t).sum())[2]))
for k in ('WINDOW', 'LIVE', 'SAME DAY'): d = np.array(D['RECIPE']) - np.array(D[k]); print('  RECIPE -', k, '(inside stories) %+.3f to %+.3f' % tuple(np.quantile(d, [.025, .975])))
