"""look110: is attention right on real words, and does it help where many subjects are mixed? Card C72 (bar and predictions there).   look110.py places | senses | subjects | read | longer
places    sentences of words with several meanings, written to a file without any model output. Their senses were then labelled by an AI reader who saw only these sentences (results/look110/label_senses.py -> senses.json, written before senses() existed).
senses    two places of the same word: is the moved word more alike when the sense is the same (AUC, mean over words; range: words redrawn)? And does it come nearer to the
          words that stand for its sense? Settings of look108, unchanged.
subjects  <arm>: every query against the whole archive, word by word; keeps the 10 best of every subject, so that any mix can be read off. Not counted as neighbours: the same
          paper, and articles that share 3 or more rare words (in 50 articles or fewer) or have a TF-IDF cosine of .35 or more: likely the same event.
read      right subject = most votes among the 10 nearest (draw: the larger sum); share of right ones per subject, then the mean over subjects. Range: queries redrawn.
          Step .5 is chosen or not on half of the queries and read on the other half. Mixes: 2, 4, all subjects, every draw of subjects.
longer    glued words of look108, looking at headline and excerpt or also at the 30 most telling words of the body.
"""
import json, re, sqlite3, sys, time
from pathlib import Path
import numpy as np
import attention as T
import look108 as L
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'code/news_local'))

A = Path(__file__).resolve().parents[3]; D = A / 'results/look110'; Z, E, O, WORDS, AT = L.Z, L.E, L.O, L.WORDS, L.AT
CAND = 'strike house match bank cell case press goal record seat pitch trial charge capital share stock order shot power drive track crash test plant party book board fine train degree pilot plot post run light'.split()


def texts():
    """headline and excerpt in the order of words.npz: the first lines of groups_prepare.py again, and a check that the order is the same"""
    sys.path.insert(0, str(A / 'code/news_local')); import news_prepare as N, clean
    db = sqlite3.connect(f"file:{(N.MAIN / 'data/archive.db').as_posix()}?mode=ro", uri=True); db.row_factory = sqlite3.Row; raw = {r['url']: dict(r) for r in db.execute('SELECT * FROM articles')}; db.close(); raw |= {r['url']: r for r in json.loads((A / 'results/news-server/articles-2026-12-24.json').read_text('utf-8')) if r['url'] not in raw}
    R = [r for r in clean.clean(list(raw.values())) if not r['reason'] and r['published'] and r['published'] < '2026-12-25']; R.sort(key=lambda r: r['published']); assert len(R) == len(Z['n']) and [r['source'] for r in R] == Z['source'].tolist(), (len(R), len(Z['n'])); return R


def places(most=20):
    R = texts(); g = np.random.default_rng(110); out = []
    for x in CAND:
        c = AT[x]; q = np.unique(L.ART[Z['w'] == c]); got = []; seen = []
        for i in g.permutation(q):
            t = f"{R[i]['title']} | {R[i]['excerpt'] or ''}"; m = re.search(rf"\b{x}(s|es|'s)?\b", t, re.I); w = set(L.art(i)[0].tolist()) - {c}
            if not m or len(w) < 5 or any(len(w & s) > 2 for s in seen): continue      # at most two shared words: not the same event
            seen.append(w); got.append(dict(word=x, article=int(i), text=t[max(0, m.start() - 90):m.end() + 70].replace('\n', ' ')))
            if len(got) == most: break
        out += got
    for n, r in enumerate(out): r['id'] = n
    (D / 'places.json').write_text(json.dumps(out, indent=0, ensure_ascii=False), encoding='utf-8'); last = ''
    for r in out:
        if r['word'] != last: last = r['word']; print('##', last)
        print(r['id'], r['text'])


S0 = {k: v for k, v in L.settings().items() if k != 'centre'}
ARMS = {'ATT0': dict(a=0, b=0), 'ATT': S0, 'ALIKE': dict(a=S0['a'], b=0), 'ATT-X': dict(S0, control=True), 'ATT.5': dict(S0, a=.5)}
def boot(v, n=2000): v = np.array(v); g = np.random.default_rng(0); r = v[g.integers(0, len(v), (n, len(v)))].mean(1); return v.mean(), *np.quantile(r, [.025, .975])


def senses():
    J = json.loads((D / 'senses.json').read_text('utf-8')); P, W = J['places'], J['stands_for']; GL, V = _glove(); full = np.flatnonzero(Z['n'] >= 6); words = list(W); arms = dict(ARMS); arms['SURROUNDINGS'] = dict(S0, a=1.); M = {}
    for n, k in arms.items():
        k = dict(k); control = k.pop('control', False); g = np.random.default_rng(7); draws = 10 if control else 1; M[n] = []
        for d in range(draws):
            X = np.zeros((len(P), E.shape[1]), np.float32)
            for r, q in enumerate(P):
                c = AT[q['word']]; w, p, kd = L.art(q['article']); other = None
                if control: j = L.art(g.choice(full)); keep = j[0] != c; other = (E[j[0][keep]], *(x[keep] for x in j))
                X[r] = T.unit(T.attend(E[w], w, p, kd, other=other, centre=L.CENTRE, **k)[w == c].mean(0))
            M[n].append(X)
    word = np.array([q['word'] for q in P]); sense = np.array([q['sense'] for q in P]); sure = ~np.array([q['doubtful'] for q in P])
    def aucs(X, use):
        out = []
        for w in words: q = np.flatnonzero((word == w) & use); S = X[q] @ X[q].T; i, j = np.triu_indices(len(q), 1); same = sense[q][i] == sense[q][j]; out.append(L.auc(np.round(S[i, j][same], 5), np.round(S[i, j][~same], 5)))
        return np.array(out)
    def pointing(X):
        """per word: share of places whose nearest stand-in words are those of the right sense, mean over the senses; margin right minus best wrong"""
        hit, mar = [], np.zeros(len(P))
        for w in words:
            names = list(W[w]); C = T.unit(np.array([V[[GL[x] for x in W[w][s].split()]].mean(0) for s in names]) - L.CENTRE); q = np.flatnonzero(word == w); S = T.unit(X[q] - L.CENTRE) @ C.T; t = np.array([names.index(s) for s in sense[q]]); own = S[np.arange(len(q)), t].copy(); S2 = S.copy(); S2[np.arange(len(q)), t] = -9; mar[q] = own - S2.max(1); hit.append(np.mean([(S.argmax(1) == t)[t == u].mean() for u in range(len(names))]))
        return np.array(hit), mar
    L.put(f'{len(words)} words, {len(P)} places, {(~sure).sum()} doubtful'); A_, H, G_ = {}, {}, {}
    for n in arms: A_[n] = np.mean([aucs(X, sure | ~sure) for X in M[n]], 0); q = [pointing(X) for X in M[n]]; H[n] = np.mean([x[0] for x in q], 0); G_[n] = np.mean([x[1] for x in q], 0)
    for n in arms: L.put('%-13s same sense more alike: AUC %.3f (%.3f to %.3f), above .5 for %d words, sure places only %.3f | right sense nearest %.3f (%.3f to %.3f) | nearer to the right sense than before: %.3f of places' % (n, *boot(A_[n]), (A_[n] > .5).sum(), np.mean([aucs(X, sure).mean() for X in M[n]]), *boot(H[n]), np.mean(G_[n] > G_['ATT0'] + 1e-6)))
    for a, b in (('ATT', 'ATT-X'), ('ATT', 'ALIKE'), ('ATT', 'SURROUNDINGS'), ('ATT', 'ATT0')): L.put('  %s minus %s: AUC %+.3f (%+.3f to %+.3f) | right sense %+.3f (%+.3f to %+.3f)' % (a, b, *boot(A_[a] - A_[b]), *boot(H[a] - H[b])))
    L.put('chance level of the right sense: %.3f' % np.mean([1 / len(W[w]) for w in words])); L.put('per word, AUC with attention: ' + ', '.join(f'{words[i]} {A_["ATT"][i]:.2f}' for i in np.argsort(-A_['ATT'])))
    voc = np.flatnonzero((Z['df'] >= 20) & (O['src'] > 0)); X = M['ATT'][0]; order = np.argsort(-(G_['ATT'] - G_['ATT0']))
    for r in [*order[:12], *order[-8:]]: q = P[r]; near = lambda x: ', '.join(WORDS[j] for j in [j for j in voc[np.argsort(-(E[voc] @ x))] if WORDS[j] != q['word']][:5]); L.put(f"  {q['word']} = {q['sense']} ({G_['ATT0'][r]:+.2f} -> {G_['ATT'][r]:+.2f}) before: {near(E[AT[q['word']]])} | after: {near(X[r])} | {q['text'][:150]}")
    json.dump(dict(words=words, auc={n: v.tolist() for n, v in A_.items()}, right={n: v.tolist() for n, v in H.items()}, margin={n: v.tolist() for n, v in G_.items()}, ids=[q['id'] for q in P]), open(D / 'senses-result.json', 'w')); _save('senses')
def _glove(): import attention_prepare as Q; return Q.glove()
def _save(n): L.put(f'{time.time() - L.t0:.0f} s'); (D / f'{n}.txt').write_text('\n'.join(L.LINES), encoding='utf-8')


NAMES = ['', 'sport', 'film', 'business', 'tech', 'stars', 'life', 'general']
def _queries(): g = np.random.default_rng(1100); ok = Z['n'] >= 4; return np.concatenate([np.sort(g.permutation(np.flatnonzero((Z['field'] == f) & ok))[:250]) for f in range(1, 8)])
def _tfidf():
    from scipy.sparse import csr_matrix, diags
    from sklearn.preprocessing import normalize
    B = csr_matrix((np.ones(len(Z['w']), np.float32), (L.ART, Z['w'])), (len(Z['n']), len(WORDS))); B.data[:] = 1; idf = np.log((Z['base'] + 1) / (Z['df'] + 1)).astype(np.float32); return B, normalize(B @ diags(idf)).tocsr()
def _limit(k):
    """as look108: the level that as many random pairs of unlike words pass as pass .55 without attention"""
    g = np.random.default_rng(12); early = g.choice(np.flatnonzero(Z['early'] & (Z['n'] >= 6)), 1500, False)
    def c(k): X, w, st = L.articles(early, k); a = np.repeat(np.arange(len(st)), np.diff(np.r_[st, len(w)])); f = np.flatnonzero(~L.STRICT[w]); q = np.random.default_rng(13); i, j = q.choice(f, 1000000), q.choice(f, 1000000); ok = (w[i] != w[j]) & (a[i] != a[j]); return (X[i[ok]] * X[j[ok]]).sum(1)
    return .55 if k['a'] == 0 else float(np.quantile(c(k), 1 - (c(ARMS['ATT0']) > .55).mean()))
def subjects(arm):
    idf = np.log((Z['base'] + 1) / (Z['df'] + 1)).astype(np.float32); Q = _queries(); pool = np.flatnonzero((Z['field'] > 0) & (Z['n'] >= 4)); f = Z['field'][pool]; B, TF = _tfidf(); rare = B.multiply(((Z['df'] <= 50) * 1.)[None]).tocsr(); fs = np.random.default_rng(3).permutation(f)
    src = Z['source']; out = np.full((len(Q), 8, 10), -1, np.float32); shuf = out.copy(); small = np.zeros(len(pool), bool); g = np.random.default_rng(4); capped = out.copy()
    for u in range(1, 8): small[g.permutation(np.flatnonzero(f == u))[:1000]] = True
    if arm != 'TFIDF':
        k = ARMS[arm]; lim = _limit(k); X, w, st = L.articles(pool, k); en = np.r_[st[1:], len(w)]; at = {a: r for r, a in enumerate(pool)}; a_ = np.repeat(np.arange(len(st)), en - st); share = idf[w] / np.bincount(a_, idf[w], len(st))[a_]; share = share.astype(np.float32); own = L.STRICT[w]; X[own] = 0; XT = X.T.astype(np.float32); order = np.argsort(w, kind='stable'); ws = w[order]; print(arm, 'limit', round(lim, 3), len(pool), 'articles', len(w), 'words', flush=True)
    for r in range(0, len(Q), 25):
        q = Q[r:r + 25]
        if arm == 'TFIDF': S = (TF[q] @ TF[pool].T).toarray()
        else:
            S = np.zeros((len(q), len(pool)), np.float32)
            for m, i in enumerate(q):
                a = slice(st[at[i]], en[at[i]]); C = X[a] @ XT; C -= lim; C *= 1 / (1 - lim); np.maximum(C, 0, out=C); np.minimum(C, 1, out=C)
                for t in np.flatnonzero(own[a]): c = w[a][t]; C[t, order[np.searchsorted(ws, c, 'left'):np.searchsorted(ws, c, 'right')]] = 1
                S[m] = (share[a] @ np.maximum.reduceat(C, st, axis=1) + np.add.reduceat(C.max(0) * share, st)) / 2
        S[((rare[q] @ B[pool].T).toarray() >= 3) | ((TF[q] @ TF[pool].T).toarray() >= .35) | (src[q][:, None] == src[pool][None])] = -1
        for F_, tab, use in ((f, out, None), (fs, shuf, None), (f, capped, small)):
            for u in range(1, 8): z = S[:, (F_ == u) if use is None else (F_ == u) & use]; tab[r:r + 25, u] = -np.sort(-np.partition(z, -10, 1)[:, -10:], 1)
    np.savez_compressed(D / f'near-{arm}.npz', query=Q, field=Z['field'][Q], source=src[Q], top=out, shuffled=shuf, capped=capped); print(arm, f'{time.time() - L.t0:.0f} s')


def _vote(top, y, mix):
    """top: queries x subjects x 10 best likenesses -> right or not, share of the 10 that are right; only the subjects of the mix"""
    M = top[:, mix]; n, k, _ = M.shape; v = M.reshape(n, -1); lab = np.repeat(np.arange(k), 10); i = np.argsort(-v, 1, kind='stable')[:, :10]; val = np.take_along_axis(v, i, 1); l = lab[i]; ok = val > 0; c = np.stack([((l == u) & ok).sum(1) + 1e-3 * (val * (l == u) * ok).sum(1) for u in range(k)], 1); t = np.array([mix.index(a) for a in y]); return (c.argmax(1) == t) & (c.max(1) > 0), ((l == t[:, None]) & ok).mean(1)
def read():
    from itertools import combinations
    names = ['ATT0', 'ATT', 'ALIKE', 'ATT-X', 'ATT.5', 'TFIDF']; N = {n: np.load(D / f'near-{n}.npz') for n in names}; y = N['ATT']['field'].astype(int); src = N['ATT']['source']; ALL = list(range(1, 8)); g = np.random.default_rng(0); L.put('queries per subject', {NAMES[u]: int((y == u).sum()) for u in ALL})
    groups = [np.flatnonzero(y == u) for u in ALL]; draws = [np.concatenate([q[g.integers(0, len(q), len(q))] for q in groups]) for _ in range(2000)]
    def bal(v, idx, mix=ALL): return np.mean([v[idx][y[idx] == u].mean() for u in mix if (y[idx] == u).any()])
    def diff(d, use=None):
        """d: per query difference; -> mean over subjects, range"""
        use = np.arange(len(y)) if use is None else use; gr = [use[y[use] == u] for u in ALL]; gr = [q for q in gr if len(q)]; h = np.random.default_rng(1); r = [np.mean([d[q[h.integers(0, len(q), len(q))]].mean() for q in gr]) for _ in range(2000)]; return np.mean([d[q].mean() for q in gr]), *np.quantile(r, [.025, .975])
    def papers(d):
        h = np.random.default_rng(2); u, k = np.unique(src, return_inverse=True); s = np.stack([np.bincount(k, d * (y == v), len(u)) for v in ALL], 1); c = np.stack([np.bincount(k, (y == v) * 1., len(u)) for v in ALL], 1); r = []
        for _ in range(2000): z = h.integers(0, len(u), len(u)); a, b = s[z].sum(0), c[z].sum(0); r.append((a[b > 0] / b[b > 0]).mean())
        return np.quantile(r, [.025, .975])
    every = np.arange(len(y)); keep = {}
    for tab, title in (('top', 'WHOLE ARCHIVE (the bar)'), ('capped', 'at most 1,000 articles per subject'), ('shuffled', 'subjects dealt out at random: must be 1/7 = .143')):
        L.put(f'\n{title}')
        for n in names if tab != 'shuffled' else ['ATT0', 'ATT']:
            v, s = _vote(N[n][tab], y, ALL); keep[n, tab] = v * 1.; keep[n, tab, 's'] = s; L.put('  %-6s right subject %.3f | of the 10 nearest right %.3f | %s' % (n, bal(v, every), bal(s, every), ' '.join('%s %.2f' % (NAMES[u], v[y == u].mean()) for u in ALL)))
        if tab != 'shuffled':
            for a, b in (('ATT', 'ATT0'), ('ATT', 'ATT-X'), ('ATT', 'ALIKE'), ('ATT', 'TFIDF'), ('ATT-X', 'ATT0')): d = keep[a, tab] - keep[b, tab]; L.put('    %s minus %s: %+.4f (%+.4f to %+.4f), papers redrawn (%+.4f to %+.4f) | share of the 10: %+.4f (%+.4f to %+.4f) | won %d lost %d' % (a, b, *diff(d), *papers(d), *diff(keep[a, tab, 's'] - keep[b, tab, 's']), (d > 0).sum(), (d < 0).sum()))
    h = np.random.default_rng(5).permutation(len(y)); half = [np.sort(h[::2]), np.sort(h[1::2])]; a, b = bal(keep['ATT', 'top'], half[0]), bal(keep['ATT.5', 'top'], half[0]); L.put(f'\nLONGER STEP: on the choosing half step .3 {a:.4f}, step .5 {b:.4f}'); L.put('  on the other half: step .5 minus no attention %+.4f (%+.4f to %+.4f), step .5 minus step .3 %+.4f (%+.4f to %+.4f)' % (*diff(keep['ATT.5', 'top'] - keep['ATT0', 'top'], half[1]), *diff(keep['ATT.5', 'top'] - keep['ATT', 'top'], half[1])))
    L.put('\nHOW IT GROWS WITH THE MIX (mean over every draw of subjects; range: queries redrawn)')
    for tab in ('top', 'capped'):
        for k in (2, 4, 7):
            mixes = [list(m) for m in combinations(ALL, k)]; R = {n: np.zeros(len(y)) for n in names}; C = np.zeros(len(y))
            for m in mixes:
                i = np.flatnonzero(np.isin(y, m)); C[i] += 1
                for n in names: R[n][i] += _vote(N[n][tab][i], y[i], m)[0]
            R = {n: v / C for n, v in R.items()}; L.put('  %-6s %d subjects, %2d draws: %s | ATT minus ATT0 %+.4f (%+.4f to %+.4f), minus ATT-X %+.4f (%+.4f to %+.4f)' % (tab, k, len(mixes), ' '.join('%s %.3f' % (n, bal(v, every)) for n, v in R.items()), *diff(R['ATT'] - R['ATT0']), *diff(R['ATT'] - R['ATT-X']))); keep['mix', tab, k] = R['ATT'] - R['ATT0']
        L.put('    gain with all subjects minus gain with 2: %+.4f (%+.4f to %+.4f)' % diff(keep['mix', tab, 7] - keep['mix', tab, 2]))
    z = np.sort(N['TFIDF']['top'].reshape(len(y), -1), 1)[:, -10:].mean(1); few = np.zeros(len(y), bool)
    for q in groups: few[q[np.argsort(z[q], kind='stable')[:len(q) // 4]]] = True
    L.put('\nQUERIES THAT SHARE FEW WORDS WITH EVERYTHING (lowest quarter of every subject by TF-IDF to their 10 nearest)')
    for use, t in ((np.flatnonzero(few), 'few'), (np.flatnonzero(~few), 'others')): L.put('  %-6s %s | ATT minus ATT0 %+.4f (%+.4f to %+.4f), minus ATT-X %+.4f (%+.4f to %+.4f)' % (t, ' '.join('%s %.3f' % (n, bal(keep[n, 'top'], use)) for n in names), *diff(keep['ATT', 'top'] - keep['ATT0', 'top'], use), *diff(keep['ATT', 'top'] - keep['ATT-X', 'top'], use)))
    np.savez_compressed(D / 'per-query.npz', query=N['ATT']['query'], field=y, source=src, few=few, half=np.isin(every, half[1]), **{f'{n}|{t}': keep[n, t] for n in names for t in ('top', 'capped')}); _save('subjects')


def longer():
    bo = np.r_[0, np.cumsum(Z['body_n'])]; at = {i: n for n, i in enumerate(Z['body_i'].tolist())}; P = L.pseudowords(pairs=300, most=400); P = P[np.isin(P[:, 2], Z['body_i'])]; idf = np.log((Z['base'] + 1) / (Z['df'] + 1)); out = {}
    for name, body in (('headline and excerpt', False), ('and 30 words of the body', True)):
        X = np.zeros((len(P), E.shape[1]), np.float32)
        for r, (t, f, i, _) in enumerate(P):
            w = L.art(i)[0]; w = w[w != f]
            if body: n = at[i]; bw, bc = Z['body_w'][bo[n]:bo[n + 1]], Z['body_c'][bo[n]:bo[n + 1]]; v = np.argsort(-np.log1p(bc) * idf[bw])[:40]; w = np.r_[w, [x for x in bw[v] if x not in (t, f) and x not in w][:30]].astype(int)
            V = E[w].copy(); V[w == t] = T.unit(E[t] + E[f]); p = np.arange(len(w)); X[r] = T.unit(T.attend(V, w, p, np.zeros(len(w), int), S0['a'], S0['b'], centre=L.CENTRE)[w == t].mean(0))
        out[name] = L.right(P, X); L.put('%-26s right %.3f (%.3f to %.3f), %d examples; no fading with distance' % (name, *L.by_pair(P, out[name]), len(P)))
    a, b = out.values(); L.put('difference %+.3f (%+.3f to %+.3f)' % L.by_pair(P, b * 1. - a)); _save('longer')


if __name__ == '__main__': {k: v for k, v in globals().items() if callable(v)}[sys.argv[1]](*sys.argv[2:])
