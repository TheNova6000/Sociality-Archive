"""look80: facts as extra ways to group news, the judge chooses. Card C45, section 4.   look80.py <0> <scale> <processors>   (Kaggle)
Only the 555 older articles. Again and again: half of the stories for practice, choice and scoring on the other half. Three lists of groupings: WORDS (the four clues of EX26 and a trained pair rule on words), FACTS (the same and what the facts add), MIXED (the same as FACTS, but every article carries the facts of another one: what more choices alone give).
Two-step method: pairs under .10 word similarity are strangers; for the rest a small rule (logistic regression) learned on the practice half says how likely "same event" is. Practice pairs are judged by a rule that did not see their story.
In each list: TUNED (best recipe on the practice parts), JUDGE (forest), BEST (with the labels). Writes look80.json."""
import base64, io, json, lzma, sys, time, numpy as np, news, facts_numbers
from multiprocessing import get_context
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
FACTS = ('action', 'lead', 'numbers', 'place', 'day', 'conflict'); WORD = {'headline': (0,), 'text': (0, 2), 'words': (0, 1, 2), 'all': (0, 1, 2, 3)}; MORE = {'text+action': ((0, 2), ('action',)), 'text+numbers': ((0, 2), ('numbers',)), 'text+lead': ((0, 2), ('lead',)), 'text+day': ((0, 2), ('day',)), 'all+facts': ((0, 1, 2, 3), ('action', 'lead', 'numbers'))}
FADES = (0, 48); JOINS = ('average', 'complete'); CUTS = np.round(np.arange(.10, .66, .03), 2); CHANCE = np.round(np.linspace(.05, .90, 19), 3); LISTS = ('WORDS', 'FACTS', 'MIXED')
def load():
    D = news.unpack()['old']; Z = np.load(io.BytesIO(lzma.decompress(base64.b85decode(facts_numbers.DATA)))); n = len(D['y']); assert (Z['y'] == D['y']).all(); i, j = np.triu_indices(n, 1); G = {}
    for c in (*FACTS, 'paper'): v = Z[c].astype(float); v = np.where(v == 65535, np.nan, v / 1000); t = np.full((n, n), np.nan); t[i, j] = t[j, i] = v; np.fill_diagonal(t, 0 if c == 'conflict' else 1); G[c] = t
    return D, G
def pairs(D, G, use):      # one row per pair: known value, or 0 and a flag
    i, j = np.triu_indices(len(D['y']), 1); C = [t[i, j] for t in D['T']] + [news.mean(D['T'])[i, j], abs(D['h'][i] - D['h'][j]) / 24, G['paper'][i, j]] + ([G[c][i, j] for c in FACTS] if use else []); return np.column_stack([np.nan_to_num(c) for c in C] + [np.isnan(c).astype(float) for c in C if np.isnan(c).any()]), i, j
def rule(X, y): return make_pipeline(StandardScaler(), LogisticRegression(C=.3, max_iter=3000)).fit(X, y)
def chance(D, G, a, b, use, g):
    """-> table of 'same event' for all articles: between articles of b by a rule from a; inside a by rules that left the story out (5 parts)."""
    X, i, j = pairs(D, G, use); near = news.mean(D['T'])[i, j] >= .10; same = (D['y'][i] == D['y'][j]); s = D['loose']; ina = np.isin(s, a); P = np.zeros((len(s),) * 2); w = near & ina[i] & ina[j]; r = rule(X[w], same[w]); q = near & ~ina[i] & ~ina[j]; v = np.zeros(len(i)); v[q] = r.predict_proba(X[q])[:, 1]; fold = dict(zip(g.permutation(a), np.arange(len(a)) % 5)); f = np.array([fold.get(t, -1) for t in s]); V = np.zeros((5, len(i)))
    for k in range(5): z = w & (f[i] != k) & (f[j] != k); u = w & ((f[i] == k) | (f[j] == k)); V[k, u] = rule(X[z], same[z]).predict_proba(X[u])[:, 1]
    p = np.flatnonzero(w); v[p] = (V[f[i[p]], p] + V[f[j[p]], p]) / 2; P[i, j] = P[j, i] = v; np.fill_diagonal(P, 1); return P
def propose(D, G, L, facts):
    P = {}; n = len(D['y'])
    def add(name, S, cuts, joins, fades):
        for f in fades:
            Q = S * np.exp(-abs(D['h'][:, None] - D['h'][None]) / f) if f else S.copy(); np.fill_diagonal(Q, 1); d = squareform(np.clip(1 - Q, 0, 1), checks=False)
            for m in joins:
                t = linkage(d, m)
                for c in cuts: P[f'{name} {f} {m} {c:.3f}'] = np.unique(fcluster(t, 1 - c + 1e-9, 'distance'), return_inverse=True)[1]
    for r, c in WORD.items(): add(r, news.mean(D['T'][list(c)]), CUTS, JOINS, FADES)
    add('rule on words', L['words'], CHANCE, JOINS, (0,))
    if facts:
        for r, (c, e) in MORE.items(): add(r, news.mean(np.concatenate([D['T'][list(c)], [G[x] for x in e]])), CUTS, JOINS, FADES)
        add('rule on facts', L['facts'], CHANCE, JOINS, (0,))
    return P
def measure(D, G, P, facts):
    F = news.measure(D, P)
    if not facts: return F
    i, j = np.triu_indices(len(D['y']), 1); W = [G[c][i, j] for c in FACTS]; E = np.zeros((len(P), len(W)))
    for a, p in enumerate(P.values()): w = p[i] == p[j]; E[a] = [np.nanmean(v[w]) if (~np.isnan(v[w])).any() else -1 for v in W]
    return np.hstack([F, E])      # do the articles inside a group agree on the facts?
def one(job):
    D, G, L, facts = job; P = propose(D, G, L, facts); Q = news.once(P); f = {a: news.f1(D['y'], p) for a, p in Q.items()}; return dict(names=list(P), kept=list(Q), F=measure(D, G, Q, facts).astype(np.float32), f1=np.array([news.f1(D['y'], p)[2] for p in P.values()]), aim=np.array([v[2] for v in f.values()]), pr=np.array([v[:2] for v in f.values()]))
def cut(D, G, L, w): x = np.ix_(w, w); return news.part(D, w), {c: t[x] for c, t in G.items()}, {c: t[x] for c, t in L.items()}
def half(job):
    b, scale = job; D, G = load(); g = np.random.default_rng([80, b]); s = np.unique(D['loose']); q = g.permutation(s); a, o = q[:len(q) // 2], q[len(q) // 2:]; m = 24 if scale >= 1 else 4; W = [np.sort(np.concatenate([np.flatnonzero(D['loose'] == t) for t in g.permutation(a)[:max(2, int(len(a) * g.uniform(.5, 1)))]])) for _ in range(m)]; T = np.flatnonzero(np.isin(D['loose'], o)); mix = g.permutation(len(D['y'])); out = dict(b=b, n=len(T)); words = chance(D, G, a, o, False, np.random.default_rng(b))
    for l in LISTS:
        H = {c: t[np.ix_(mix, mix)] if l == 'MIXED' and c in FACTS else t for c, t in G.items()}; L = dict(words=words); f = l != 'WORDS'
        if f: L['facts'] = chance(D, H, a, o, True, np.random.default_rng(b))
        R = [one((*cut(D, H, L, w), f)) for w in W]; t = one((*cut(D, H, L, T), f)); k = int(np.mean([r['f1'] for r in R], 0).argmax()); V = np.mean([news.judge(R, 100 if scale >= 1 else 10, z).predict(t['F']) for z in range(3)], 0); j = int(V.argmax()); fam = {}
        for r in sorted({x.rsplit(' ', 3)[0] for x in t['names']}): z = [e for e, x in enumerate(t['names']) if x.rsplit(' ', 3)[0] == r]; y = z[int(np.mean([p['f1'][z] for p in R], 0).argmax())]; fam[r] = float(t['f1'][y])
        out[l] = dict(tuned=float(t['f1'][k]), tuned_name=t['names'][k], judge=float(t['aim'][j]), judge_name=t['kept'][j], pr=t['pr'][j].tolist(), best=float(t['aim'].max()), best_name=t['kept'][int(t['aim'].argmax())], recipes=fam)
    N, _, _ = cut(D, G, {}, T); out['live'] = float(news.f1(N['y'], N['live'])[2]); return out
def missed():
    """Where do the pairs lie that method 012 misses, and what do the facts say there?"""
    D, G = load(); S = news.score(D, 'all', 48); p = fcluster(linkage(squareform(np.clip(1 - S, 0, 1), checks=False), 'average'), .7 + 1e-9, 'distance'); i, j = np.triu_indices(len(p), 1); y = D['y'][i] == D['y'][j]; q = p[i] == p[j]; M = news.mean(D['T'])[i, j]; band = np.digitize(M, [.05, .10, .20, .30, .40]); out = {}
    for n, w in (('missed', y & ~q), ('found', y & q), ('strangers', ~y)): out[n] = dict(pairs=int(w.sum()), bands=np.bincount(band[w], minlength=6).tolist())
    mid = (M >= .10) & (M < .40); out['middle'] = {c: [round(float(np.nanmean(G[c][i, j][mid & k])), 3) for k in (y, ~y)] for c in FACTS}; return out
if __name__ == '__main__':
    scale, procs = float(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); n = 40 if scale >= 1 else 4; R = []
    with get_context('fork').Pool(procs) as pool:
        for r in pool.imap_unordered(half, [(b, scale) for b in range(n)]): R.append(r); print(len(R), 'halves', f'at {time.time() - t0:.0f} s', flush=True)
    json.dump(dict(scale=scale, halves=sorted(R, key=lambda r: r['b']), missed=missed()), open('look80.json', 'w')); print('done', len(R), f'{time.time() - t0:.0f} s')
