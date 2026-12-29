"""The reviewer's main findings (2026-12-24), checked again by the author.   check_review41.py"""
import json, pickle, numpy as np, look72, look75, look76, look77
from sklearn.cluster import HDBSCAN
from sklearn.metrics import adjusted_rand_score as AR
g = np.random.default_rng(0)
def ci(v): v = np.asarray(v, float); q = v[g.integers(0, len(v), (4000, len(v)))].mean(1); return '%+.3f (%+.3f to %+.3f)' % (v.mean(), *np.quantile(q, [.025, .975]))
R = json.load(open('results/ex/look76.json'))['records']; print('F3 gain above D by a second voice, best of two with labels:', {h: round(float(np.mean([max(r[h], r['D']) - r['D'] for r in R])), 3) for h in ('ladder', 'guide', 'stable', 'A', 'hdb', 'C')}); print('   that gain, guide minus untrained stop', ci([max(r['guide'], r['D']) - max(r['stable'], r['D']) for r in R]))
print('F4 guide above the best listed answer by .01 on', sum(r['guide'] > r['best'] + .01 for r in R), 'of', len(R))
L = [r for p in (0, 1) for r in json.load(open(f'results/ex/look70-{p}.json'))]; a = np.array([r['part'] for r in L]); print('F8 left over in look70:', {h: ci(a[:, j]) for j, h in enumerate(('agree', 'share', 'rank', 'across', 'few', 'weak'))})
Q = json.load(open('results/ex/look73-0.json')); s = np.array([[r['true'][4] - r[b][4] for b in ('cut', 'join')] for r in Q]); c = np.array([r['true'][2] - r['cut'][2] for r in Q]); print('F9 stay: strictly better than cut %.2f, join %.2f, ties with cut %.2f | closure strictly better than cut %.2f' % ((s[:, 0] > 0).mean(), (s[:, 1] > 0).mean(), (s[:, 0] == 0).mean(), (c > 0).mean()))
for n in (72,): print('F2 one-group sets in look72:', sum(np.atleast_1d(r['k'])[0] == 1 for p in (0, 1) for r in json.load(open(f'results/ex/look{n}-{p}.json'))))
S = look77.sets(); W = look77.rows(); P = {}; [P.update(pickle.load(open(f'results/ex/look77-answers-{p}.pkl', 'rb'))) for p in (0, 1)]; one = []
for r in S:
    k = r['name'], r['i']; e = W[k]
    if e['k'][0] != 1: continue
    M = look72.magnet(r['X'].astype(float)); j = e['names'].index('one'); N = look72.measures(M, {str(i): P[k][i].astype(int) for i in range(len(P[k]))}, [str(i) for i in range(len(P[k]))]); rest = np.arange(len(N)) != j; h = HDBSCAN(min_cluster_size=max(5, round(.01 * r['n'])), allow_single_cluster=True, copy=True).fit_predict(r['X'].astype(float)); one.append((r['name'], *(N[j, :2] > N[rest, :2].max(0)), N[j, 1], N[rest, 1].max(), len(set(h) - {-1}) <= 1))
print('F2', len(one), 'one-group sets; "one" has the highest match', sum(o[1] for o in one), 'life', sum(o[2] for o in one), '| mean life of one %.2f, of the best split %.2f' % (np.mean([o[3] for o in one]), np.mean([o[4] for o in one])))
for f in sorted({o[0] for o in one}): v = [o for o in one if o[0] == f]; print('   ', f, 'life right', sum(o[2] for o in v), 'of', len(v))
print('F12 HDBSCAN allowed to say one: right on', sum(o[5] for o in one), 'of', len(one))
