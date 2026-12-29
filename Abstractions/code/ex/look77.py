"""Does a small judge get better when it sees the guide? Card C41, section 6.   look77.py answers <part> <parts>  |  look77.py judge <part> <parts>"""
import json, pickle, sys, time, numpy as np, ex18, ex18m, look76
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.metrics import adjusted_rand_score as AR
X17 = ex18m.X; AWAY = ex18.PAIRS + tuple((f,) for f in ex18.TAB); H = ('S0', 'S1', 'S1s')
def sets(): return sorted([r for p in (0, 1) for r in pickle.load(open(f'results/ex/look76-measure-{p}.pkl', 'rb'))], key=lambda r: (r['name'], r['i']))
def guide(L, T, trees):
    """Cuts for the sets T by a forest that practised on L: two label rows (chosen tree, ladder tree) and the value."""
    w = np.concatenate([(lambda s: s / s.sum())(np.array([len(g['S']) for g in G], float)) for r in L for G in r['G']]); m = ExtraTreesRegressor(trees, min_samples_leaf=5, max_features=.4, n_jobs=1, random_state=0).fit(np.concatenate([f for r in L for f in r['F']]), np.concatenate([q for r in L for q in r['q']]), sample_weight=w); out = {}
    for r in T: C = [look76.best(G, m.predict(f), r['X']) for G, f in zip(r['G'], r['F'])]; out[r['name'], r['i']] = C[int(C[1][1] > C[0][1])][0], C[0][0], max(C[0][1], C[1][1])
    return out
def rows(): return pickle.load(open('results/ex/look77-rows.pkl', 'rb'))
if __name__ == '__main__':
    what, p, q = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); S = sets()
    if what == 'rows':      # only the sets needed here: the whole load takes about 600 MB
        have = {(r['name'], r['i']) for r in S}; pickle.dump({(r['name'], r['i']): {h: r[h] for h in ('name', 'i', 'k', 'F', 'ar', 'names', 'num')} for r in ex18.load() if (r['name'], r['i']) in have}, open('results/ex/look77-rows.pkl', 'wb')); print('rows saved')
    elif what == 'answers':
        J = {k: r['names'] for k, r in rows().items()}; out = {}
        for r in S[p::q]: A = X17.Q2.propose(X17.O.Q.scaled(X17.data('T', r['name'], r['i'])))[0]; A = {h: A[g] for g, v in X17.Q2.TWINS.items() for h in v}; out[r['name'], r['i']] = np.array([A[h] for h in J[r['name'], r['i']]], np.int16)
        pickle.dump(out, open(f'results/ex/look77-answers-{p}.pkl', 'wb')); print('done', len(out), f'{time.time() - t0:.0f} s')
    else:
        P = {}; [P.update(pickle.load(open(f'results/ex/look77-answers-{a}.pkl', 'rb'))) for a in (0, 1)]; R = rows(); out = []; g = np.random.default_rng(77)
        for away in AWAY[p::q]:
            T = [r for r in S if r['name'] in away]; L = [r for r in S if r['name'] not in away]; kinds = sorted({r['name'] for r in L}); C = guide(L, T, 100)
            for f in range(4): inner = kinds[f::4]; C.update(guide([r for r in L if r['name'] not in inner], [r for r in L if r['name'] in inner], 60))
            for r in S:
                k = r['name'], r['i']; e = R[k]; a, b, v = C[k]; n = e['F'][:, 0]; F = np.c_[[AR(a, z) for z in P[k]], [AR(b, z) for z in P[k]], abs(n - np.log(a.max() + 1)), np.full(len(n), v)].astype(np.float32); e.update(S0=e['num'], S1=np.hstack([e['num'], F]), S1s=np.hstack([e['num'], F[g.permutation(len(n))]]), cut=AR(r['y'], a))
            U = [R[r['name'], r['i']] for r in L]; W = np.concatenate([np.full(len(r['ar']), 1 / len(r['ar'])) for r in U]); y = np.concatenate([r['ar'] for r in U]); new = [dict(name=r['name'], i=r['i'], k=R[r['name'], r['i']]['k'], best=float(R[r['name'], r['i']]['ar'].max()), guide=R[r['name'], r['i']]['cut']) for r in T]
            for h in H:
                m = ExtraTreesRegressor(100, min_samples_leaf=5, max_features=.4, n_jobs=1, random_state=0).fit(np.concatenate([r[h] for r in U]), y, sample_weight=W)
                for a in new: r = R[a['name'], a['i']]; j = int(m.predict(r[h]).argmax()); a[h] = float(r['ar'][j]); a[h + '_groups'] = int(np.exp(float(r['F'][j, 0])) + .5)
            out += new; print('+'.join(away), *(f'{h} {np.mean([a[h] for a in new]):.3f}' for h in (*H, 'guide')), f'{time.time() - t0:.0f} s', flush=True)
        json.dump(out, open(f'results/ex/look77-{p}.json', 'w'))
