"""EX26: our system changed for news.   news.py <0> <scale> <processors>   (Kaggle)   Card C45.
Same idea as the lab's system: many methods propose groupings, a learned judge picks one without labels. Changed for news: groupings down to single articles; articles compared by the main project's four clues (cosines); measures that make sense for tiny groups; the judge practises on the 555 older labelled articles; time may be used or ignored (no 72 hour limit).
Practice: parts of the 555 (whole loose stories drawn, so near events stay together); aim = pairwise F1 against the part's own mean, so the judge learns the choice and not how hard a part is. Equal groupings are measured once. Test: the 379 articles of the main project's final test.
TUNED = the one recipe and cut-off with the best mean F1 on the same practice parts, no judge: what plain tuning gives. Also judged inside the 555: practice on half of the stories, choice on the other half, 20 times. Writes ex26.json."""
import base64, io, json, lzma, sys, time, numpy as np
from multiprocessing import get_context
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
from sklearn.ensemble import ExtraTreesRegressor
import news_numbers
CLUES = ('headline', 'title', 'text', 'names'); RECIPES = {'headline': (0,), 'text': (0, 2), 'words': (0, 1, 2), 'all': (0, 1, 2, 3)}; FADES = (0, 24, 48, 96); JOINS = ('average', 'complete', 'single'); CUTS = np.round(np.arange(.10, .66, .02), 2)
NAMES = ['alone', 'groups', 'largest', 'pairs', 'big', 'inside', 'loosest', 'inside low', 'outside', 'outside high', 'gap', 'left near', 'left strong', 'kept near', 'clue spread', 'span', 'span high', 'agree', 'agree top', 'rank agree', 'log n']
def unpack():
    Z = np.load(io.BytesIO(lzma.decompress(base64.b85decode(news_numbers.DATA)))); D = {}
    for s in ('old', 'new'):
        y = Z[f'{s}_y'].astype(int); n = len(y); i, j = np.triu_indices(n, 1); T = np.full((4, n, n), np.nan)
        for t, c in zip(T, CLUES): v = Z[f'{s}_{c}'].astype(float); v = np.where(v == 65535, np.nan, v / 1000); t[i, j] = t[j, i] = v; np.fill_diagonal(t, 1)
        D[s] = dict(T=T, h=Z[f'{s}_hours'].astype(float), y=y, live=Z[f'{s}_live'].astype(int))
    D['old']['loose'] = Z['old_loose'].astype(int); return D
def part(D, i): return dict(T=D['T'][np.ix_(range(4), i, i)], h=D['h'][i], y=D['y'][i], live=D['live'][i])
def mean(T): k = ~np.isnan(T); return np.where(k, T, 0).sum(0) / np.maximum(k.sum(0), 1)
def score(D, recipe, fade): S = mean(D['T'][list(RECIPES[recipe])]); S = S * np.exp(-abs(D['h'][:, None] - D['h'][None]) / fade) if fade else S; np.fill_diagonal(S, 1); return S
def propose(D):
    P = {}
    for r in RECIPES:
        for f in FADES:
            d = squareform(np.clip(1 - score(D, r, f), 0, 1), checks=False)
            for m in JOINS:
                t = linkage(d, m)
                for c in CUTS: P[f'{r} {f} {m} {c:.2f}'] = np.unique(fcluster(t, 1 - c + 1e-9, 'distance'), return_inverse=True)[1]
    return P
def f1(y, p): i, j = np.triu_indices(len(y), 1); a, b = y[i] == y[j], p[i] == p[j]; r = (a & b).sum(); return (r / b.sum() if b.any() else 1., r / a.sum() if a.any() else 1., 2 * r / (a.sum() + b.sum()) if a.any() or b.any() else 1.)
def measure(D, P):
    n = len(D['h']); i, j = np.triu_indices(n, 1); names = list(P); J = np.array([P[p][i] == P[p][j] for p in names]); size = J.sum(1).astype(float); S = mean(D['T']); np.fill_diagonal(S, 1); s = S[i, j]; near = S - 2 * np.eye(n); q = near.argmax(1); top = near.max(1); C = [np.where(np.isnan(t[i, j]), s, t[i, j]) for t in D['T']]; span = abs(D['h'][:, None] - D['h'][None]); g = span[i, j]; F = np.zeros((len(names), len(NAMES)))
    I = J.astype(np.float32) @ J.T.astype(np.float32); A = 2 * I / np.maximum(size[:, None] + size[None], 1); np.fill_diagonal(A, 1); full = size > 0
    for a, p in enumerate(names):
        y = P[p]; c = np.bincount(y); k = len(c); M = np.zeros((n, k)); M[np.arange(n), y] = 1; to = (S @ M) / c; own = (np.einsum('ij,ij->i', S @ M, M) - 1) / np.maximum(c[y] - 1, 1); to[np.arange(n), y] = -1; other = to.max(1) if k > 1 else np.zeros(n); many = c[y] > 1; v, w = s[J[a]], J[a]; out = y[q] != y
        F[a, :17] = (c == 1).sum() / n, k / n, c.max() / n, np.log1p(size[a]) - np.log(n), (c > 5).sum() / n, v.mean() if len(v) else 0, v.min() if len(v) else 0, np.quantile(v, .1) if len(v) else 0, other.mean(), np.quantile(other, .95), (own - other)[many].mean() if many.any() else 0, out.mean(), top[out].mean() if out.any() else 0, top[~out].mean() if (~out).any() else 0, np.std([t[w].mean() for t in C]) if len(v) else 0, g[w].mean() if len(v) else 0, np.quantile(g[w], .9) if len(v) else 0
    F[:, 17] = A[:, full].mean(1) if full.any() else 0; F[:, 18] = np.sort(A, 1)[:, -max(2, len(names) // 10):].mean(1); F[:, 19] = F[:, 17].argsort().argsort() / len(names); F[:, 20] = np.log(n); return F
def once(P):
    seen = {}
    for a, p in P.items(): f = p[np.sort(np.unique(p, return_index=True)[1])]; seen.setdefault(np.argsort(f)[p].tobytes(), a)      # the same grouping under other numbers or names
    return {a: P[a] for a in seen.values()}
def one(job):
    D, _ = job; P = propose(D); Q = once(P); return dict(names=list(P), kept=list(Q), F=measure(D, Q).astype(np.float32), f1=np.array([f1(D['y'], p)[2] for p in P.values()]), aim=np.array([f1(D['y'], p)[2] for p in Q.values()]))
def draw(D, stories, g): i = np.concatenate([np.flatnonzero(D['loose'] == s) for s in g.permutation(stories)[:max(2, int(len(stories) * g.uniform(.4, .9)))]]); return part(D, np.sort(i))
def judge(L, trees, s): return ExtraTreesRegressor(trees, min_samples_leaf=5, max_features=.4, n_jobs=-1, random_state=s).fit(np.concatenate([r['F'] for r in L]), np.concatenate([r['aim'] - r['aim'].mean() for r in L]), sample_weight=np.concatenate([np.full(len(r['aim']), 1 / len(r['aim'])) for r in L]))
if __name__ == '__main__':
    scale, procs = float(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); full = scale >= 1; D = unpack(); old, new = D['old'], D['new']; m = 200 if full else 6; halves = 20 if full else 2; each = 40 if full else 4; trees = 200 if full else 10; g = np.random.default_rng(26); jobs = [(draw(old, np.unique(old['loose']), g), 1) for _ in range(m)]; H = []
    for _ in range(halves): q = g.permutation(np.unique(old['loose'])); a, b = q[:len(q) // 2], q[len(q) // 2:]; H.append(len(jobs)); jobs += [(draw(old, a, g), 1) for _ in range(each)] + [(part(old, np.flatnonzero(np.isin(old['loose'], b))), 1)]
    with get_context('fork').Pool(procs) as pool: R = pool.map(one, jobs, chunksize=1)
    print(len(jobs), 'parts', len(R[0]['names']), 'groupings each', f'at {time.time() - t0:.0f} s', flush=True); names = R[0]['names']; tuned = lambda L: int(np.mean([r['f1'] for r in L], 0).argmax()); inside = []
    for b, h in enumerate(H): L, t = R[h:h + each], R[h + each]; d = jobs[h + each][0]; j = int(judge(L, trees, b).predict(t['F']).argmax()); k = tuned(L); inside.append(dict(judge=float(t['aim'][j]), tuned=float(t['f1'][k]), live=float(f1(d['y'], d['live'])[2]), best=float(t['f1'].max()), chosen=[t['kept'][j], names[k]]))
    P = propose(new); Q = once(P); F = measure(new, Q); L = R[:m]; V = np.array([judge(L, trees, s).predict(F) for s in range(5)]); kept = list(Q); pick = [kept[int(V.mean(0).argmax())]]; alone = [kept[int(v.argmax())] for v in V]; k = names[tuned(L)]; y = new['y']; S = lambda r, f, c: P[f'{r} {f} average {c:.2f}']; f = np.array([f1(y, p)[2] for p in P.values()]); shown = {'JUDGE': [P[p] for p in pick], 'TUNED': [P[k]], 'live': [new['live']], '012': [S('all', 48, .30)], 'side': [S('text', 48, .24)], 'BEST': [P[names[int(f.argmax())]]]}
    json.dump(dict(scale=scale, inside=inside, chosen=dict(JUDGE=pick, each_forest=alone, TUNED=k, BEST=names[int(f.argmax())]), truth=y.tolist(), groups={a: [v.tolist() for v in b] for a, b in shown.items()}, listed=len(names), different=len(kept)), open('ex26.json', 'w')); print('done', f'{time.time() - t0:.0f} s')
