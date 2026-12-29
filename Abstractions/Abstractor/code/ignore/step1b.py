"""Card C84, step 1b: attention for the meaning of repeated words; development on the four used events.   step1.py <seed> <scale> <processors>"""
import json, sys
import numpy as np
import engine as E
from numbers_dev import load
def arms(d, V, soft, centre, seed, lots=20):
    rows = [np.array(r) for r in d['rows']]; W = E.weights(rows, d['article'], np.array(d['p'])); ids = np.array(d['vector']); X = V[ids]; s = soft[ids]; g = np.random.default_rng(seed); out = dict(ONE=E.one(rows, W), ALL=E.said(rows, W), NEAR=E.said(rows, W, X, s), ATT=E.said(rows, W, None, s, E.moved(rows, [np.array(o) for o in d['order']], X, centre))); q = np.flatnonzero(s); lot = []
    for _ in range(lots): Y = X.copy(); Y[q] = X[g.permutation(q)]; lot.append(E.said(rows, W, Y, s))
    return out | dict(LOT=np.array(lot)), rows, W
def meaning(rows, W, V, own, soft, level):
    """like NEAR with attention, but an ordinary word said before is ignored only as far as its surroundings fit: 0 at the level of strange surroundings, 1 if the same"""
    out, seen, bank, whose = [], set(), [], []
    for i, r in enumerate(rows):
        a = np.array([float(w in seen) for w in r]); s = np.flatnonzero(soft[r])
        if bank and len(s):
            C = own[i][s] @ np.concatenate(bank).T; w = np.concatenate(whose)
            for x, c in zip(s, C): m = w == r[x]; a[x] = max(np.clip((c[m].max() - level) / (1 - level), 0, 1) if m.any() else 0, np.clip((c[~m].max() - E.NEAR) / (1 - E.NEAR), 0, 1) if (~m).any() else 0)
        if len(s): bank.append(own[i][s]); whose.append(r[s])
        out.append(float((W[i] * a).sum() / max(W[i].sum(), 1e-9))); seen |= set(r.tolist())
    return np.array(out)
def strange(D, V, centre, g):
    """every sentence's words, moved by the words of a sentence of ANOTHER event"""
    S = [(e, np.array(d['vector'])[np.array(r)], np.array(o)) for e, d in enumerate(D) for r, o in zip(d['rows'], d['order'])]; out = [[] for _ in D]
    for e, ids, o in S:
        other = [x for x in S if x[0] != e]; _, q, p = other[g.integers(len(other))]; out[e].append(E.T.attend(V[ids], ids, o, np.zeros(len(ids), int), .3, 2., 3., other=(V[q], q, p, np.zeros(len(q), int)), centre=centre))
    return out
def boot(D, f, g, n=1000):
    """articles are drawn again inside every event"""
    out = []
    for _ in range(n):
        S = []
        for d in D: a = d['a']; u = np.unique(a); S.append(np.concatenate([np.flatnonzero(a == x) for x in g.choice(u, len(u))]))
        out.append(f(S))
    return [float(x) for x in np.nanquantile(out, [.025, .975])]
if __name__ == '__main__':
    seed, n = int(sys.argv[1]), 1000 if float(sys.argv[2]) >= 1 else 20; M = load(); g = np.random.default_rng(seed); V, soft, c = M['V'], M['soft'], M['centre']; ev = M['events']; odd = strange(ev, V, c, g); D = []; same = []
    for d, o in zip(ev, odd): X = V[np.array(d['vector'])]; own = E.moved([np.array(r) for r in d['rows']], [np.array(x) for x in d['order']], X, c); d['own'] = own; same += [float(x @ y) for r, A, B in zip(d['rows'], own, o) for w, x, y in zip(r, A, B) if soft[d['vector'][w]]]
    level = float(np.median(same))
    for d, o in zip(ev, odd):
        A, rows, W = arms(d, V, soft, c, seed); s = soft[np.array(d['vector'])]; A |= dict(MEANING=meaning(rows, W, V, d['own'], s, level), STRANGE=meaning(rows, W, V, o, s, level)); I = np.array([i for i, x in enumerate(d['answers']) if x != 'x']); D.append(dict(A={k: v[..., I] for k, v in A.items()}, k=np.array([d['answers'][i] != 'n' for i in I]), a=np.array(d['article'])[I]))
    R = dict(level=level); every = [np.arange(len(d['k'])) for d in D]; order = lambda arm: lambda S: np.nanmean([E.auc(d['A'][arm][i], d['k'][i]) for d, i in zip(D, S)])
    for arm in ('ALL', 'NEAR', 'ATT', 'MEANING', 'STRANGE'):
        v = np.concatenate([d['A'][arm] for d in D]); k = np.concatenate([d['k'] for d in D]); out = []
        for e in range(len(D)): l = E.line(np.concatenate([d['A'][arm] for i, d in enumerate(D) if i != e]), np.concatenate([d['k'] for i, d in enumerate(D) if i != e])); out.append(D[e]['A'][arm] >= l)
        o = np.concatenate(out); R[arm] = dict(order=float(order(arm)(every)), each=[E.auc(d['A'][arm], d['k']) for d in D], line=E.line(v, k), left_out=float(E.balanced(o, k)), told_found=float(o[k].mean()), new_found=float((~o[~k]).mean()))
    for a, b in (('ATT', 'NEAR'), ('MEANING', 'NEAR'), ('MEANING', 'ATT'), ('MEANING', 'STRANGE')): f = lambda S: order(a)(S) - order(b)(S); R[f'{a}-{b}'] = [float(f(every))] + boot(D, f, g, n)
    json.dump(R, open('step1b.json', 'w'), default=float); print(json.dumps(R))
