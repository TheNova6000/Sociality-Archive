"""look91, question 2, by the plan of card C55.   recount91.py     ARI of the levels found without labels (best of at most three) with stories and with events; beside it the best zoom of all 36, seen with the labels. BAR: NAV minus TREE for stories, same space, no time: 95% interval above 0, stories drawn again 500 times."""
import json, numpy as np
from sklearn.metrics import adjusted_rand_score as ARI
J = json.load(open('results/look91/kaggle-look91b.json')); ev, st = np.array(J['ev']), np.array(J['story']); m = st.max() + 1; print('story field:', J['field'], '| headlines', len(ev), 'events', ev.max() + 1, 'stories', m); rng = np.random.default_rng(91); at = [np.flatnonzero(st == s) for s in range(m)]; D = [rng.integers(0, m, m) for _ in range(500)]
top = {}
for k in sorted(J['groups'], key=lambda k: k.split(' ', 1)[::-1]):
    G = [np.array(g) for g in J['groups'][k]]; L = J['levels'][k]; r = {}
    for name, y in (('stories', st), ('events', ev)): A = [ARI(y, g) for g in G]; b = max(L, key=lambda i: A[i]) if L else None; r[name] = (A[b] if L else 0, max(A)); top[k, name] = G[b] if L else np.zeros(len(ev), int)
    print('%-18s levels found (groups) %-18s | stories: found %.3f, best zoom %.3f | events: found %.3f, best zoom %.3f' % (k, [int(G[i].max()) + 1 for i in L], *r['stories'], *r['events']))
def draw_ari(p, y, d):
    i = np.concatenate([at[s] for s in d]); return ARI(y[i], p[i])
for sp in ('letters none', 'glove none', 'letters 48h', 'glove 48h'):
    for name, y in (('stories', st), ('events', ev)): a, b = top['NAV ' + sp, name], top['TREE ' + sp, name]; v = [draw_ari(a, y, d) - draw_ari(b, y, d) for d in D]; print('  NAV - TREE %-13s %-8s %+.3f (%+.3f to %+.3f)' % (sp, name, ARI(y, a) - ARI(y, b), *np.quantile(v, [.025, .975])))
