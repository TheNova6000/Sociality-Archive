"""Look at idea I65: how much of the data stands above a group's border (Wang & Hu 2609.01958, our own form and code). Card C38, section 7.   look68.py <any> <scale> <processors>
For group i: height = density at its best crossing to a neighbour (third best, against luck); weight = sum over its points of max(0, log density - log height). A cut through one hump leaves a piece with weight near 0.
Judges on EX17's 900 sets: BD (90 measures, practice on shapes and tables), S = BD + four new columns, N = the same columns shuffled inside each set. Kinds left out as in ex18.py. 100 trees."""
import json, os, sys, time, traceback, numpy as np, ex17 as X17, ex18
from multiprocessing import get_context
from scipy.spatial import cKDTree
K = 10
def density(X):
    d, j = cKDTree(X).query(X, K + 1); d = np.log(np.maximum(d[:, 1:], 1e-9)); m = min(1 / max(np.median((d[:, -1:] - d[:, :-1]).mean(1)), 1e-3), X.shape[1]); return -m * d[:, -1], np.repeat(np.arange(len(X)), K), j[:, 1:].ravel()
def weights(y, f, a, b):
    """-> smallest weight (log), smallest and middle weight per point, share of groups with weight under 5"""
    k = int(y.max()) + 1; c = np.bincount(y, minlength=k); h = np.full(k, np.quantile(f, .01)); x = y[a] != y[b]; e = np.minimum(f[a[x]], f[b[x]]); g = np.r_[y[a[x]], y[b[x]]]; e = np.r_[e, e]; o = np.lexsort((-e, g)); g, e = g[o], e[o]; u, s, n = np.unique(g, return_index=True, return_counts=True)
    if len(u): h[u] = e[s + np.minimum(4, n - 1)]      # nearly every crossing is listed from both ends: the fifth is about the third best
    w = np.bincount(y, np.maximum(f - h[y], 0), minlength=k); return np.log1p(w.min()), (w / c).min(), np.median(w / c), (w < 5).mean()
def one(r):
    try:
        D = X17.O.Q.scaled(X17.data('T', r['name'], r['i'])); P = X17.Q2.propose(D)[0]; P = {q: P[c] for c, v in X17.Q2.TWINS.items() for q in v}; f, a, b = density(D); return r['name'], r['i'], [weights(P[q], f, a, b) if q in P else (np.nan,) * 4 for q in r['names']]
    except Exception: return r['name'], r['i'], traceback.format_exc()
def check():
    g = np.random.default_rng(0); Z = np.r_[g.normal(size=(400, 2)), g.normal(size=(400, 2)) + [9, 0]]; f, a, b = density(Z); y = np.repeat([0, 1], 400); z = y + (Z[:, 0] > 9) * (y == 1); o, t = weights(y, f, a, b), weights(z, f, a, b); print('two true groups', np.round(o, 2), '| one of them cut in half', np.round(t, 2)); assert o[1] > 2 * t[1]
if __name__ == '__main__':
    scale, procs = float(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); check(); trees = 100 if scale >= 1 else 10; ex18_find = ex18.find; ex18.find = lambda p: [] if 'ex18m' in p else ex18_find(p); N0 = {}
    import glob
    S = {}; R = []      # the 900 sets, without step C's numbers
    for t in ('ex15', 'ex16'):
        Z = np.load(ex18.find(f'{t}-table.npz')[0]); at = np.r_[0, np.cumsum(Z['rows'])]; F, v, a = Z['F'], Z['ar'], Z['names']
        for i, s in enumerate(Z['sets']):
            p, f, no, _, _, k = s.split('|')
            if p == 'T' and int(no) < 60 * scale: j = slice(at[i], at[i + 1]); S[f, int(no)] = dict(name=f, i=int(no), k=json.loads(k), F=F[j].astype(np.float32), ar=v[j].astype(float), names=a[j].tolist())
    for p in ex18.find('ex17-table.npz'):
        Z = np.load(p); at = np.r_[0, np.cumsum(Z['rows'])]; F = Z['F'].astype(np.float32)
        for i, s in enumerate(Z['sets']):
            _, f, no = s.split('|')[:3]
            if (f, int(no)) in S: r = S[f, int(no)]; r['rep'] = np.hstack([r['F'], F[at[i]:at[i + 1]]])
    R = [r for q, r in sorted(S.items()) if 'rep' in r]; print('sets', len(R), flush=True); G = {}; bad = 0
    with get_context('fork' if os.name != 'nt' else 'spawn').Pool(procs) as pool:
        for f, i, q in pool.imap_unordered(one, [dict(name=r['name'], i=r['i'], names=r['names']) for r in R], chunksize=1):
            if isinstance(q, str): bad += 1; print('ERROR', f, i, q[-300:], flush=True)
            else: G[f, i] = np.array(q, np.float32)
    g = np.random.default_rng(68); R = [r for r in R if (r['name'], r['i']) in G]; miss = np.mean(np.concatenate([np.isnan(q[:, 0]) for q in G.values()])); print(f'measured {len(R)} errors {bad} answers not made again {miss:.4f} at {time.time() - t0:.0f} s', flush=True)
    for r in R: q = np.nan_to_num(G[r['name'], r['i']], nan=0.); r['S'] = np.hstack([r['rep'], q]); r['N'] = np.hstack([r['rep'], q[g.permutation(len(q))]]); r['q'] = q
    out = []
    for away in ex18.PAIRS + tuple((f,) for f in ex18.TAB):
        T = [r for r in R if r['name'] in away]; L = [r for r in R if r['name'] not in away]; o = [dict(name=r['name'], i=r['i'], k=r['k'], best=float(max(r['ar']))) for r in T]
        for h, v in (('BD', 'rep'), ('S', 'S'), ('N', 'N')):
            m = ex18.fit(L, v, trees)
            for r, a in zip(T, o): j = int(m.predict(r[v]).argmax()); a[h] = float(r['ar'][j]); a[h + '_groups'] = int(np.exp(float(r['F'][j, 0])) + .5)
            if h == 'S': imp = [round(float(x), 4) for x in m.feature_importances_[-4:]]
        out += o; print('+'.join(away), len(o), *(f'{h} {np.mean([a[h] for a in o]):.3f}' for h in ('BD', 'S', 'N', 'best')), 'weight in the forest', imp, f'at {time.time() - t0:.0f} s', flush=True)
    def d(a, b, S): v = np.array([r[a] - r[b] for r in S]); q = v[np.random.default_rng(0).integers(0, len(v), (4000, len(v)))].mean(1); return '%+.3f (%+.3f to %+.3f)' % (v.mean(), *np.quantile(q, [.025, .975]))
    for t, w in (('shapes', ex18.SHAPES), ('tables', ex18.TAB), ('all', (*ex18.SHAPES, *ex18.TAB))): Q = [r for r in out if r['name'] in w]; print(f'{t:7s}', 'S-BD', d('S', 'BD', Q), '| S-N', d('S', 'N', Q), '| too many groups', *(f"{h} {sum((r['best'] - r[h]) * (r[h + '_groups'] > r['k'][0]) for r in Q) / len(Q):.3f}" for h in ('BD', 'S', 'N')), '| single groups split', *(f"{h} {np.mean([r[h + '_groups'] > 1 for r in Q if r['k'][0] == 1] or [0]):.2f}" for h in ('BD', 'S', 'N')))
    json.dump(dict(scale=scale, records=out, errors=bad), open('look68.json', 'w'))
