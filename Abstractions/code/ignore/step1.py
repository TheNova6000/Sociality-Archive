"""Card C84, step 1: development on the four used events.   step1.py <seed> <scale> <processors>"""
import json, sys
import numpy as np
import engine as E
from numbers_dev import load
def arms(d, V, soft, centre, seed, lots=20):
    rows = [np.array(r) for r in d['rows']]; W = E.weights(rows, d['article'], np.array(d['p'])); ids = np.array(d['vector']); X = V[ids]; s = soft[ids]; g = np.random.default_rng(seed); out = dict(ONE=E.one(rows, W), ALL=E.said(rows, W), NEAR=E.said(rows, W, X, s), ATT=E.said(rows, W, None, s, E.moved(rows, [np.array(o) for o in d['order']], X, centre))); q = np.flatnonzero(s); lot = []
    for _ in range(lots): Y = X.copy(); Y[q] = X[g.permutation(q)]; lot.append(E.said(rows, W, Y, s))
    return out | dict(LOT=np.array(lot)), rows, W
def boot(D, f, g, n=1000):
    """articles are drawn again inside every event"""
    out = []
    for _ in range(n):
        S = []
        for d in D: a = d['a']; u = np.unique(a); S.append(np.concatenate([np.flatnonzero(a == x) for x in g.choice(u, len(u))]))
        out.append(f(S))
    return [float(x) for x in np.nanquantile(out, [.025, .975])]
if __name__ == '__main__':
    seed, n = int(sys.argv[1]), 1000 if float(sys.argv[2]) >= 1 else 20; M = load(); g = np.random.default_rng(seed); D = []
    for d in M['events']:
        A, rows, W = arms(d, M['V'], M['soft'], M['centre'], seed); I = np.array([i for i, x in enumerate(d['answers']) if x != 'x']); D.append(dict(A={k: v[..., I] for k, v in A.items()}, k=np.array([d['answers'][i] != 'n' for i in I]), a=np.array(d['article'])[I], full=(d, A, rows, W)))
    R = {}; every = [np.arange(len(d['k'])) for d in D]; order = lambda arm: lambda S: np.nanmean([E.auc(d['A'][arm][i], d['k'][i]) for d, i in zip(D, S)])
    for arm in ('ONE', 'ALL', 'NEAR', 'ATT'):
        v = np.concatenate([d['A'][arm] for d in D]); k = np.concatenate([d['k'] for d in D]); L = E.line(v, k); out = []
        for e in range(len(D)): l = E.line(np.concatenate([d['A'][arm] for i, d in enumerate(D) if i != e]), np.concatenate([d['k'] for i, d in enumerate(D) if i != e])); out.append(D[e]['A'][arm] >= l)
        o = np.concatenate(out); R[arm] = dict(order=float(order(arm)(every)), interval=boot(D, order(arm), g, n), each=[E.auc(d['A'][arm], d['k']) for d in D], line=L, left_out=float(E.balanced(o, k)), told_found=float(o[k].mean()), new_found=float((~o[~k]).mean()), agreement=float((o == k).mean()))
    R['LOT'] = dict(order=float(np.mean([np.nanmean([E.auc(d['A']['LOT'][j], d['k']) for d in D]) for j in range(20)])))
    for a, b in (('ALL', 'ONE'), ('NEAR', 'ALL'), ('ATT', 'NEAR')): f = lambda S: order(a)(S) - order(b)(S); R[f'{a}-{b}'] = [float(f(every))] + boot(D, f, g, n)
    lot = lambda S: np.mean([np.nanmean([E.auc(d['A']['LOT'][j][i], d['k'][i]) for d, i in zip(D, S)]) for j in range(20)]); f = lambda S: order('NEAR')(S) - lot(S); R['NEAR-LOT'] = [float(f(every))] + boot(D, f, g, min(n, 400))
    c = []; B = []
    for d in D:
        q, A, rows, W = d['full']; r = E.bundles(rows, W, A['ALL'], R['ALL']['line'], q['title'], q['article'], q['number']); B.append(dict(answer=r[0], bundle=r[1], opener=r[2], names=r[3])); c += [(x, y) for x, y in zip(q['answers'], r[0]) if x != 'x']
    R['changed'] = dict(reader=sum(x == 'c' for x, _ in c), system=sum(y == 'c' for _, y in c), both=sum(x == y == 'c' for x, y in c)); json.dump(dict(result=R, bundles=B), open('step1.json', 'w'), default=float); print(json.dumps(R, indent=0)[:6000])
