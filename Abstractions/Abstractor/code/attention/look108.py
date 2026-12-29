"""look108: do words find their right meaning by looking at the words around them, and does that help to find events? Card C71.   look108.py meaning | leak | heads | likeness <scratch> | events <scratch> | why <scratch>
No language model, no pretrained network: GloVe (counts), own vectors (counts), attention.py (a rule). Needs results/look108/words.npz and own.npz (attention_prepare.py).

MEANING (no event labels). Pseudowords: two unlike words are glued into one point, the mean of their vectors (after Schuetze); in every article the true one is known.
  right = the moved point is nearer to the true word than to the false one (without attention both are equally near: .50).
  first = of all 10,000 words that are not in the article, the true word is the nearest to the moved point. A step that is too long loses it.
  150 pairs of words choose the settings (b, tau, centre, a), 150 other pairs give the numbers. Control: look at another article.
  Real words: two articles with the same word, from pages on the same subject or not (subject from the web address, not from the text); is the moved word more alike in
  the first case? AUC .50 = no difference. Pairs that share a name or more than three words are left out, so that one event told twice does not count.
HEADS (no event labels). The same two tests for each head, for heads joined, for more steps, for glued NAMES, and for the learned matrix.
EVENTS. Ten settings, written down before any score. Step 2 fixed a .3, b 2, tau 3, centre; step 3 fixed the head ALL (the best on the choosing words).
  limit of the matching: without attention .55 as in look92; with attention the level that as many random pairs of unlike words pass as pass .55 without. No labels.
  1 ATT0       matching of the words as they are: look92's MATCH, rarity from the frozen base
  2 ATT        one step of attention, then the matching
  3 ATT-2      two steps
  4 ATT-X      CONTROL: one step, looking at another article of the same set
  5 ATT-S      as 2, and the same word, names too, counts one half plus up to one half by how far its surroundings agree beyond chance
  6 ATT-L      as 2, with the learned matrix (THE LEARNED ARM)
  7 to 10      EQUAL + 1, + 2, + 4, + 5: one more voice with the same weight. EQUAL (repaired base, results/base2) is the reference.
  All times exp(-hours apart / 48). Average link; each set left out once, the cut from the other four (rule of look104). Range: events redrawn 300 times.
"""
import json, sys, time
from pathlib import Path
import numpy as np
import attention as T
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'recursive'))

A = Path(__file__).resolve().parents[3]; D = A / 'results/look108'
t0 = time.time(); LINES = []
def put(*a): x = ' '.join(map(str, a)); print(x, flush=True); LINES.append(x)
def save(name): put(f'{time.time() - t0:.0f} s'); (D / f'{name}.txt').write_text('\n'.join(LINES), encoding='utf-8')
Z = {k: v for k, v in np.load(D / 'words.npz').items()}; O = np.load(D / 'own.npz'); E = O['E'].astype(np.float32); E = T.unit(E); WORDS = Z['words'].tolist(); AT = {w: i for i, w in enumerate(WORDS)}
o = np.r_[0, np.cumsum(Z['n'].astype(int))]; ART = np.repeat(np.arange(len(Z['n'])), Z['n']); NAMED = Z['named'] > .5 * Z['df']; STRICT = NAMED | (O['src'] != 1); CENTRE = E[Z['w']][O['src'][Z['w']] > 0].mean(0)
def art(i): s = slice(o[i], o[i + 1]); return Z['w'][s], Z['p'][s], Z['k'][s].astype(int)
MIXED = 'court bench party strike house bill run star match plant bank cell case press goal score book record cabinet seat pitch draft trial charge capital share stock title order shot stage release launch power leader board force raise rally race play point hit deal club draw key reserve drive track rate crash drop test screen interest chip field stand hold turn'.split()


def pseudowords(seed=108, pairs=300, most=12, names=False):
    """-> list of (true word, false word, article), pair number"""
    g = np.random.default_rng(seed); df = Z['df']; ok = np.flatnonzero((df >= 30) & (df <= 1500) & ~STRICT) if not names else np.flatnonzero((df >= 15) & (df <= 1500) & NAMED & (O['src'] > 0) & ~np.array([any(x.isdigit() for x in w) for w in WORDS])); g.shuffle(ok); C = E[ok] @ E[ok].T; free = list(range(len(ok))); out = []; where = {}
    order = np.argsort(Z['w'], kind='stable'); ws = Z['w'][order]
    for n in range(pairs):
        u = free.pop(0); v = next(x for x in free if C[u, x] < .2); free.remove(v)
        for a, b in ((ok[u], ok[v]), (ok[v], ok[u])):
            q = np.unique(ART[order[np.searchsorted(ws, a, 'left'):np.searchsorted(ws, a, 'right')]]); q = [i for i in g.permutation(q) if o[i + 1] - o[i] >= 4][:most]; out += [(a, b, i, n) for i in q]
    return np.array(out)


def moved(P, a, b, tau, heads=('ALL',), centre=True, steps=1, control=False, Q=None, seed=5):
    """the moved point of the glued word in every example"""
    g = np.random.default_rng(seed); out = np.zeros((len(P), E.shape[1]), np.float32); full = np.flatnonzero(Z['n'] >= 6)
    for r, (t, f, i, _) in enumerate(P):
        w, p, k = art(i); w = np.where(w == f, t, w); X = E[w].copy(); X[w == t] = T.unit(E[t] + E[f]); other = None
        if control: q = art(g.choice(full)); keep = (q[0] != t) & (q[0] != f); other = (E[q[0][keep]], q[0][keep], q[1][keep], q[2][keep])
        x = T.attend(X, w, p, k, a, b, tau, heads, steps, other, Q, CENTRE if centre else None); out[r] = T.unit(x[w == t].mean(0))
    return out
VOC = np.flatnonzero((Z['df'] >= 5) & (O['src'] > 0))
def right(P, X): d = (X * (E[P[:, 0]] - E[P[:, 1]])).sum(1); return np.where(abs(d) < 1e-6, .5, d > 0)
def first(P, X):
    out = np.zeros(len(P))
    for r in range(0, len(P), 500):
        S = X[r:r + 500] @ E[VOC].T; own = (X[r:r + 500] * E[P[r:r + 500, 0]]).sum(1)
        for q, i in enumerate(P[r:r + 500, 2]): S[q, np.isin(VOC, art(i)[0]) | (VOC == P[r + q, 0])] = -1
        out[r:r + 500] = own > S.max(1)
    return out
def by_pair(P, v):
    """mean over pairs of words, 95% by redrawing the pairs"""
    n = np.unique(P[:, 3], return_inverse=True)[1]; m = np.bincount(n, v) / np.bincount(n); g = np.random.default_rng(0); r = [m[g.integers(0, len(m), len(m))].mean() for _ in range(1000)]; return m.mean(), *np.quantile(r, [.025, .975])


def auc(pos, neg): from scipy.stats import rankdata; r = rankdata(np.r_[pos, neg]); return (r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))
def real(words, s, most=60, control=False, seed=3):
    """AUC of 'same subject' by the likeness of the moved word, per word"""
    g = np.random.default_rng(seed); order = np.argsort(Z['w'], kind='stable'); ws = Z['w'][order]; out = {}; full = np.flatnonzero(Z['n'] >= 6)
    for x in words:
        if x not in AT or STRICT[AT[x]]: continue
        c = AT[x]; q = np.unique(ART[order[np.searchsorted(ws, c, 'left'):np.searchsorted(ws, c, 'right')]]); f = Z['field'][q]; q = np.concatenate([g.permutation(q[f == y])[:most] for y in range(1, 8) if (f == y).sum() >= 8] or [[]]).astype(int); f = Z['field'][q]
        if len(set(f)) < 2: continue
        V = []
        for i in q:
            w, p, k = art(i); X = E[w]; other = None
            if control: j = art(g.choice(full)); keep = j[0] != c; other = (E[j[0][keep]], j[0][keep], j[1][keep], j[2][keep])
            V.append(T.unit(T.attend(X, w, p, k, other=other, **s)[w == c].mean(0)))
        V = np.array(V); S = V @ V.T; a, b = np.triu_indices(len(q), 1); W = [set(art(i)[0].tolist()) for i in q]; ok = np.array([len(z := W[i] & W[j]) < 4 and not any(NAMED[y] for y in z) for i, j in zip(a, b)]); a, b = a[ok], b[ok]; same = f[a] == f[b]
        if same.sum() > 20 and (~same).sum() > 20: out[x] = (auc(S[a, b][same], S[a, b][~same]), S[a, b][same].mean(), S[a, b][~same].mean())
    return out


def choose():
    P = pseudowords(); return P[P[:, 3] < 150], P[P[:, 3] >= 150]


def meaning():
    dev, test = choose(); put(f'pseudowords: {len(dev)} examples to choose, {len(test)} to test'); best = {}
    for centre in (False, True):
        for b in (0, 2, 5, 10):
            for tau in (3, 8, 20, np.inf):
                v = right(dev, moved(dev, .5, b, tau, centre=centre)).mean(); best[centre, b, tau] = v
            put(f'  choose: centre {centre} b {b:2d} | tau 3, 8, 20, none:', ' '.join(f'{best[centre, b, t]:.3f}' for t in (3, 8, 20, np.inf)))
    c, b, tau = max(best, key=best.get); c0, b0, tau0 = max((k for k in best if not k[0]), key=best.get); put(f'chosen: centre {c}, b {b}, tau {tau}; best without centre: b {b0}, tau {tau0}')
    step = {}
    for a in (0, .1, .2, .3, .4, .5, .6, .7, .8, .9): X = moved(dev, a, b, tau, centre=c); step[a] = first(dev, X).mean(); put(f'  choose: a {a:.1f} true word first {step[a]:.3f} | nearer to the true than to the false {right(dev, X).mean():.3f}')
    a = max(step, key=step.get); S = dict(a=a, b=b, tau=tau, centre=c); json.dump({**S, 'tau': None if tau == np.inf else tau}, open(D / 'settings.json', 'w')); put('SETTINGS', S)
    for name, k in (('no attention', dict(a=0, b=b, tau=tau)), ('attention', S), ('attention, plain formula', dict(a=a, b=b0, tau=tau0, centre=False)), ('every word looked at alike (b 0, no nearness)', dict(a=a, b=0, tau=np.inf, centre=c)), ('CONTROL: another article', dict(S, control=True))):
        X = moved(test, **k); put('TEST %-46s right %.3f (%.3f to %.3f) | first %.3f (%.3f to %.3f)' % (name, *by_pair(test, right(test, X)), *by_pair(test, first(test, X))))
    s = dict(S, centre=CENTRE if c else None); plain = [w for w in WORDS if not STRICT[AT[w]] and Z['df'][AT[w]] >= 40 and w not in MIXED]; M = real(MIXED, s); N = real(plain, s); X = real(MIXED, s, control=True); Y = real(MIXED, dict(s, a=1.))
    m = lambda R, j=0: np.mean([v[j] for v in R.values()])
    put(f'REAL WORDS, same subject or not: {len(M)} words of several meanings: AUC {m(M):.3f} (likeness {m(M, 1):.3f} same, {m(M, 2):.3f} other subject), above .5 for {sum(v[0] > .5 for v in M.values())} | other article {m(X):.3f} | surroundings alone {m(Y):.3f} | {len(N)} other words: {m(N):.3f}'); put('  ' + ', '.join(f'{w} {v[0]:.2f}' for w, v in sorted(M.items(), key=lambda q: -q[1][0]))); save('meaning')


def settings(): s = json.load(open(D / 'settings.json')); return dict(s, tau=np.inf if s['tau'] is None else s['tau'])
def learned():
    """THE LEARNED ARM: one matrix; a word of a headline learns to look for the words of its own body. 809 early articles, none of them in a labelled set."""
    bo = np.r_[0, np.cumsum(Z['body_n'])]; idf = np.log((Z['base'] + 1) / (Z['df'] + 1)); X, G, a = [], [], []
    for n, i in enumerate(Z['body_i']):
        bw, bc = Z['body_w'][bo[n]:bo[n + 1]], Z['body_c'][bo[n]:bo[n + 1]]; have = O['src'][bw] > 0; bw, bc = bw[have], (np.log1p(bc[have]) * idf[bw[have]])
        if len(bw) < 30: continue
        R = (E[bw] - CENTRE) * bc[:, None]; whole = R.sum(0)
        for c in np.unique(art(i)[0]):
            if O['src'][c]: X.append(E[c]); G.append(T.unit(whole - R[bw == c].sum(0))); a.append(n)
    X, G, a = np.array(X), np.array(G), np.array(a); hold = a % 5 == 0; best = None
    for lam in (.01, .1, 1, 10):
        q = T.queries(X[~hold], G[~hold], lam); c = (T.unit(X[hold] @ q) * G[hold]).sum(1).mean(); best = max(best or (-1, 0), (c, lam))
    base = (T.unit(np.tile(G[~hold].mean(0), (hold.sum(), 1))) * G[hold]).sum(1).mean(); put(f'learned matrix: {len(X)} words of {len(set(a))} articles; likeness to the own body on articles left out {best[0]:.3f} (the same answer for every word {base:.3f}, the word itself {(T.unit(X[hold] - CENTRE) * G[hold]).sum(1).mean():.3f}), strength {best[1]}'); return T.queries(X, G, best[1])


PLANS = {'ALL': ('ALL',), 'NEAR': ('NEAR',), 'WHAT': ('WHAT',), 'NAME': ('NAME',), 'ACTION': ('ACTION',), 'ALL+NEAR': ('ALL', 'NEAR'), 'WHAT+ACTION+NAME': ('WHAT', 'ACTION', 'NAME'), 'ALL+NEAR+ACTION+NAME': ('ALL', 'NEAR', 'ACTION', 'NAME')}
def heads():
    dev, test = choose(); P2 = pseudowords(names=True, pairs=200); S = settings(); Q = learned(); np.save(D / 'query.npy', Q); far = dict(S, tau=20); res = {}
    q = {b: right(dev, moved(dev, .5, b, S['tau'], Q=Q)).mean() for b in (2, 5, 10, 20)}; bq = max(q, key=q.get); put('learned matrix, choose b:', {k: round(v, 3) for k, v in q.items()})
    rows = [(n, dict(S, heads=h)) for n, h in PLANS.items()] + [('ALL, two steps', dict(S, steps=2)), ('ALL, two steps of half length', dict(S, a=S['a'] / 2, steps=2)), ('ALL, five steps', dict(S, steps=5)), ('WHAT+ACTION+NAME, two steps', dict(S, heads=PLANS['WHAT+ACTION+NAME'], steps=2)), ('LEARNED queries', dict(S, b=bq, Q=Q)), ('CONTROL: another article', dict(S, control=True))]
    g = np.random.default_rng(4); some = g.choice(np.flatnonzero((Z['n'] >= 10) & (Z['n'] <= 60)), 300, False)
    def wash(k):
        k = {x: v for x, v in k.items() if x not in ('centre', 'control')}; V = [T.attend(E[art(i)[0]], *art(i), centre=CENTRE, **k) for i in some]; own = lambda X, w: (lambda C, m: C[m].mean())(X @ X.T, (w[:, None] != w[None]) & (abs(X).sum(1) > 0)[:, None] & (abs(X).sum(1) > 0)[None]); return np.mean([own(v, art(i)[0]) for v, i in zip(V, some)]), np.mean([(a @ b.T).mean() for a, b in zip(V, V[1:])])
    put('%-32s %-14s %-22s %-14s %-22s %s' % ('heads', 'words: choose', 'words: test (95%)', 'first', 'names: test (95%)', 'likeness of unlike words, same / other article'))
    put('%-32s %-14s %-22s %-14s %-22s %.3f / %.3f' % ('no attention', '.500', '.500', '%.3f' % first(test, moved(test, 0, 0, 1)).mean(), '.500', *wash(dict(a=0, b=0))))
    for n, k in rows:
        X = moved(test, **k); y = by_pair(test, right(test, X)); z = by_pair(P2, right(P2, moved(P2, **k))); d = right(dev, moved(dev, **k)).mean(); w = wash(k); res[n] = d; put('%-32s %-14.3f %.3f (%.3f to %.3f) %-14.3f %.3f (%.3f to %.3f) %.3f / %.3f' % (n, d, *y, first(test, X).mean(), *z, *w))
    json.dump(dict(bq=bq, dev=res), open(D / 'heads.json', 'w'))
    put('\nEXAMPLES: nearest words before and after'); voc = np.flatnonzero((Z['df'] >= 20) & (O['src'] > 0)); order = np.argsort(Z['w'], kind='stable'); ws = Z['w'][order]
    near = lambda x, not_: ', '.join(WORDS[j] for j in voc[np.argsort(-(x - CENTRE * 0) @ E[voc].T)] if j not in not_)
    for x in ('court', 'stalin', 'star', 'strike', 'match', 'crash', 'chip', 'house'):
        c = AT[x]; q = np.unique(ART[order[np.searchsorted(ws, c, 'left'):np.searchsorted(ws, c, 'right')]]); put(f'  {x}: before:', ', '.join(near(E[c], {c}).split(', ')[:6]))
        for f, name in ((1, 'sport'), (2, 'film'), (3, 'business'), (7, 'general')):
            r = [i for i in q if Z['field'][i] == f and Z['n'][i] >= 6]
            for i in g.permutation(r)[:2]:
                w, p, k = art(i); X = E[w]; r_ = np.flatnonzero(w == c)[0]; W = T.weights(X, w, p, k, X, w, p, k, 'ALL', S['b'], S['tau'])[r_]; top = np.argsort(-W)[:4]; v = T.attend(X, w, p, k, .5, S['b'], S['tau'], centre=CENTRE)[r_]; put(f'     {name}: looks at', ', '.join(f'{WORDS[w[t]]} {W[t]:.2f}' for t in top), '| after:', ', '.join(near(v, {c, *w.tolist()}).split(', ')[:6]))
    save('heads')


SETS = ('old', 'mid', 'fresh', 'learn1', 'clean3'); SCRATCH = Path(sys.argv[2]) if len(sys.argv) > 2 else None
def articles(rows, k, control=False, seed=11):
    """moved vectors of the different words of every article"""
    k = dict(k); control = k.pop("control", control); g = np.random.default_rng(seed); X, w_, start, n = [], [], [], 0
    for r, i in enumerate(rows):
        w, p, kd = art(i); V = E[w]; other = None
        if control: j = art(rows[(r + g.integers(1, len(rows))) % len(rows)]); other = (E[j[0]], *j)
        V = T.attend(V, w, p, kd, other=other, centre=CENTRE, **k); u, inv = np.unique(w, return_inverse=True); M = np.zeros((len(u), V.shape[1]), np.float32); np.add.at(M, inv, V); X.append(T.unit(M)); w_.append(u); start.append(n); n += len(u)
    return np.concatenate(X), np.concatenate(w_), np.array(start)
def likeness():
    """step 4a: the six likenesses of every set, to scratch"""
    S = {k: v for k, v in settings().items() if k != 'centre'}; Q = np.load(D / 'query.npy'); bq = json.load(open(D / 'heads.json'))['bq']; idf = np.log((Z['base'] + 1) / (Z['df'] + 1)).astype(np.float32)
    ARMS = {'ATT0': dict(a=0, b=0), 'ATT': S, 'ATT-2': dict(S, steps=2), 'ATT-X': dict(S, control=True), 'ATT-S': S, 'ATT-L': dict(S, b=bq, Q=Q)}; g = np.random.default_rng(12); early = g.choice(np.flatnonzero(Z['early'] & (Z['n'] >= 6)), 1500, False); level = {}
    def random_pairs(k):
        X, w, st = articles(early, k); a = np.repeat(np.arange(len(st)), np.diff(np.r_[st, len(w)])); f = np.flatnonzero(~STRICT[w]); q = np.random.default_rng(13); i, j = q.choice(f, 1000000), q.choice(f, 1000000); ok = (w[i] != w[j]) & (a[i] != a[j]); return (X[i[ok]] * X[j[ok]]).sum(1), (X, w, a)
    c0 = random_pairs(ARMS['ATT0'])[0]; over = (c0 > .55).mean()
    for n, k in ARMS.items(): level[n] = .55 if n == 'ATT0' else float(np.quantile(random_pairs(k)[0], 1 - over))
    X, w, _ = articles(early, dict(S), control=True); v = np.flatnonzero(abs(X).sum(1) > 0); v = v[np.argsort(w[v], kind='stable')]; s = w[v[1:]] == w[v[:-1]]; chance = float(np.median((X[v[1:]] * X[v[:-1]]).sum(1)[s])); put(f'share of random pairs of unlike words over .55 without attention {over:.4f}; limits', {k: round(x, 3) for k, x in level.items()}, f'| likeness of the same word after chance surroundings {chance:.3f}')
    for s in SETS:
        assert len(Z[s]) == len(Z[s + '_y'])
        for n, k in ARMS.items():
            X, w, st = articles(Z[s], k); share = idf[w]; a = np.repeat(np.arange(len(st)), np.diff(np.r_[st, len(w)])); share = share / np.bincount(a, share, len(st))[a]; M = T.match(X, w, STRICT[w], share.astype(np.float32), st, level[n], chance if n == 'ATT-S' else None); assert np.isfinite(M).all(); np.save(SCRATCH / f'{s}_{n}.npy', M[np.triu_indices(len(M), 1)])
        put(s, len(Z[s]), f'{time.time() - t0:.0f} s')
    save('likeness')


ARMS4 = ('EQUAL', 'ATT0', 'ATT', 'ATT-2', 'ATT-X', 'ATT-S', 'ATT-L', 'EQUAL + ATT0', 'EQUAL + ATT', 'EQUAL + ATT-X', 'EQUAL + ATT-S'); CUTS = np.round(np.arange(.10, .72, .02), 2)
def events():
    from scipy.cluster.hierarchy import linkage, fcluster
    from sklearn.metrics import average_precision_score as AP
    B = {s: dict(np.load(A / f'results/base2/{s}.npz')) for s in SETS}; G, F, R, Y = {}, {}, {}, {}; c2 = lambda n: n * (n - 1) / 2; f1 = lambda c: 2 * c[0] / max(c[1] + c[2], 1e-9)
    for s in SETS:
        b = B[s]; assert [*json.load(open(A / f'results/base2/{s}-urls.json'))] and len(b['y']) == len(Z[s]); y = Y[s] = np.unique(b['y'], return_inverse=True)[1]; i, j = np.triu_indices(len(y), 1); same = y[i] == y[j]; assert (same == (Z[s + '_y'][i] == Z[s + '_y'][j])).all(), s
        t = np.exp(-abs(b['hours'][i] - b['hours'][j]) / 48); bt = b['both_text']; e = b['letters'] + b['words'] + b['lead'] + np.where(bt, b['text'], 0); k = 3 + bt; L = {n: np.load(SCRATCH / f'{s}_{n}.npy') for n in ('ATT0', 'ATT', 'ATT-2', 'ATT-X', 'ATT-S', 'ATT-L')}
        for n in ARMS4: v = (e / k if n == 'EQUAL' else L[n] if n in L else (e + L[n[8:]]) / (k + 1)) * t; tr = linkage(1 - np.clip(v, 0, 1), 'average'); G[n, s] = {float(c): np.unique(fcluster(tr, 1 - c + 1e-9, 'distance'), return_inverse=True)[1] for c in CUTS}; R[n, s] = v.astype(np.float32)
        put('groups', s, f'{time.time() - t0:.0f} s')
    def table(s, p): m = np.zeros((Y[s].max() + 1, p.max() + 1)); np.add.at(m, (Y[s], p), 1); return c2(m).sum(1), m, c2(np.bincount(Y[s]))
    def score(q, w): r = w @ q[0]; h = w @ q[1]; return np.array([r, r + (h @ h - (w ** 2) @ (q[1] ** 2).sum(1)) / 2, w @ q[2]])   # pairs of two events weigh w*w
    one = {s: np.ones(Y[s].max() + 1) for s in SETS}; F = {(n, s, c): score(table(s, p), one[s]) for (n, s), q in G.items() for c, p in q.items()}; P, cut, best = {}, {}, {}
    for n in ARMS4:
        for s in SETS: m = np.mean([[f1(F[n, q, float(c)]) for c in CUTS] for q in SETS if q != s], 0); cut[n, s] = float(CUTS[int(((m[:-2] + m[1:-1] + m[2:]) / 3).argmax()) + 1]); P[n, s] = table(s, G[n, s][cut[n, s]]); best[n, s] = max(f1(F[n, s, float(c)]) for c in CUTS)
    g = np.random.default_rng(108); W = [{s: np.bincount(g.integers(0, len(one[s]), len(one[s])), minlength=len(one[s])).astype(float) for s in SETS} for _ in range(300)]; tot = lambda n, w: f1(sum(score(P[n, s], w[s]) for s in SETS)); boot = {n: np.array([tot(n, w) for w in W]) for n in ARMS4}; out = {}
    put('%-14s %5s %5s %5s  %s  %s' % ('arm', 'P', 'R', 'F1', ' '.join('%6s' % s for s in SETS), '  AP   against EQUAL (95%)          against its form without attention (95%)'))
    for n in ARMS4:
        c = sum(score(P[n, s], one[s]) for s in SETS); ap = AP(np.concatenate([(lambda i, j: Y[s][i] == Y[s][j])(*np.triu_indices(len(Y[s]), 1)) for s in SETS]), np.concatenate([R[n, s] for s in SETS])); each = [f1(score(P[n, s], one[s])) for s in SETS]; ref = 'EQUAL + ATT0' if n.startswith('EQUAL + ') else 'ATT0' if n != 'EQUAL' else 'EQUAL'
        r = lambda q: '%+.3f (%+.3f to %+.3f)' % (tot(n, one) - tot(q, one), *np.quantile(boot[n] - boot[q], [.025, .975])); put('%-14s %.3f %.3f %.3f  %s  %.3f  %s  %s' % (n, c[0] / c[1], c[0] / c[2], f1(c), ' '.join('%6.3f' % x for x in each), ap, r('EQUAL'), r(ref)), '| cuts', [cut[n, s] for s in SETS]); out[n] = dict(P=c[0] / c[1], R=c[0] / c[2], F1=f1(c), each=each, AP=ap, cuts=[cut[n, s] for s in SETS], best=[best[n, s] for s in SETS])
    put('\nWHAT KIND OF PAIRS CHANGE (groups at the honest cuts)'); put('%-34s %s' % ('new against old', 'true won / lost: few shared words, many shared words | wrong joined / undone: same subject, other subject, unknown subject | wrong pairs that share a name: joined / undone'))
    for new, old in (('ATT', 'ATT0'), ('ATT-X', 'ATT0'), ('ATT-S', 'ATT0'), ('EQUAL + ATT0', 'EQUAL'), ('EQUAL + ATT', 'EQUAL'), ('EQUAL + ATT', 'EQUAL + ATT0'), ('EQUAL + ATT-S', 'EQUAL + ATT0')):
        z = np.zeros((2, 2), int); x = np.zeros((3, 2), int); nm = np.zeros(2, int)
        for s in SETS:
            i, j = np.triu_indices(len(Y[s]), 1); p, q = G[new, s][cut[new, s]], G[old, s][cut[old, s]]; a, b = p[i] == p[j], q[i] == q[j]; same = Y[s][i] == Y[s][j]; few = B[s]['words'] < .15; f = Z['field'][Z[s]]; sub = np.where((f[i] == 0) | (f[j] == 0), 2, (f[i] != f[j]) * 1)
            for d, m in enumerate((a & ~b, b & ~a)):
                z[0, d] += (m & same & few).sum(); z[1, d] += (m & same & ~few).sum()
                for u in range(3): x[u, d] += (m & ~same & (sub == u)).sum()
                nm[d] += sum(any(NAMED[c] for c in set(art(Z[s][i[t]])[0].tolist()) & set(art(Z[s][j[t]])[0].tolist())) for t in np.flatnonzero(m & ~same))
        put('%-34s %d/%d, %d/%d | %d/%d, %d/%d, %d/%d | %d/%d' % (f'{new} against {old}', *z.ravel(), *x.ravel(), *nm))
    json.dump(out, open(D / 'look108.json', 'w')); np.savez_compressed(D / 'groups.npz', **{f'{n}|{s}': G[n, s][cut[n, s]].astype(np.int16) for n in ARMS4 for s in SETS}); save('events')


def why():
    """afterwards, with the labels, not a setting: what the matching is made of, and what attention could change in it. Hard wrong pairs: mean of the voices .20 or more."""
    S = {k: v for k, v in settings().items() if k != 'centre'}; idf = np.log((Z['base'] + 1) / (Z['df'] + 1)); rows = {True: [], False: []}; agree = {True: [], False: []}; joined = np.zeros(4, int); G = np.load(D / 'groups.npz'); kinds = np.zeros((2, 3)); n = {True: 0, False: 0}
    import recursive as RC
    for s in SETS:
        b = dict(np.load(A / f'results/base2/{s}.npz')); y = b['y']; i, j = np.triu_indices(len(y), 1); t = np.exp(-abs(b['hours'][i] - b['hours'][j]) / 48); e = (b['letters'] + b['words'] + b['lead'] + np.where(b['both_text'], b['text'], 0)) / (3 + b['both_text']) * t; same = y[i] == y[j]; f = Z['field'][Z[s]]; p = G[f'EQUAL|{s}']; bad = (p[i] == p[j]) & ~same; joined += [(bad & (f[i] == f[j]) & (f[i] > 0)).sum(), (bad & (f[i] != f[j]) & (f[i] > 0) & (f[j] > 0)).sum(), (bad & ((f[i] == 0) | (f[j] == 0))).sum(), bad.sum()]
        X0, w, st = articles(Z[s], dict(a=0, b=0)); X1, _, _ = articles(Z[s], S); en = np.r_[st[1:], len(w)]
        if s == 'old':
            voc, wi = np.unique(w, return_inverse=True); H = np.zeros((len(st), len(voc)), bool); H[np.repeat(np.arange(len(st)), en - st), wi] = True; V = E[voc] * ~STRICT[voc][:, None]; C = np.clip((V @ V.T - .55) / .45, 0, 1); np.fill_diagonal(C, 1); gap = abs(RC.match(H, idf[voc], C.astype(np.float32))[i, j] - np.load(SCRATCH / 'old_ATT0.npy')).max(); put(f'real check on old: attention off against the old matching, largest gap {gap:.1e}'); assert gap < 1e-4
        g = np.random.default_rng(6); hard = np.flatnonzero(~same & (e >= .2)); true = np.flatnonzero(same)
        for m, q in ((True, true), (False, hard)):
            for x in q:
                u, v = i[x], j[x]; a, c = slice(st[u], en[u]), slice(st[v], en[v]); wa, wc = w[a], w[c]; sh = idf[wa] / idf[wa].sum(); eq = wa[:, None] == wc[None]; cs = np.clip((X0[a] @ X0[c].T - .55) / .45, 0, 1); cs[STRICT[wa]] = 0; cs[:, STRICT[wc]] = 0; has = eq.any(1); mean = np.where(has, 0, cs.max(1)); rows[m].append((sh[has & NAMED[wa]].sum(), sh[has & ~NAMED[wa]].sum(), (sh * mean).sum()))
                k = has & ~STRICT[wa]
                if k.any(): agree[m].append((np.average((X1[a] @ X1[c].T)[k][eq[k]], weights=sh[k])))
    for m, name in ((True, 'true pairs'), (False, 'hard wrong pairs')): r = np.mean(rows[m], 0); put(f'{name} ({len(rows[m])}): of the weight of an article, matched by the same name or number-word {r[0]:.3f}, the same other word {r[1]:.3f}, a like word {r[2]:.3f} | likeness of the same common word after attention {np.mean(agree[m]):.3f}')
    put(f'does the likeness of the same common word after attention tell true from hard wrong pairs? AUC {auc(np.array(agree[True]), np.array(agree[False])):.3f}'); put('wrong pairs joined by EQUAL: same subject %d, other subject %d, subject unknown %d, all %d' % tuple(joined)); save('why')


def leak():
    """own vectors were counted on the headlines of this test: the same test with GloVe words only (names: only names GloVe knows)"""
    _, test = choose(); P2 = pseudowords(names=True, pairs=200); S = settings(); own_ = O['src'] == 2; P3 = P2[~own_[P2[:, 0]] & ~own_[P2[:, 1]]]; a = [right(q, moved(q, **S)) for q in (test, P2, P3)]; E[own_] = 0; b = [right(q, moved(q, **S)) for q in (test, P3)]
    put('right with own vectors: words %.3f, names %.3f, names GloVe knows %.3f | GloVe only: words %.3f (%.3f to %.3f), names GloVe knows %.3f (%.3f to %.3f), %d examples' % (*[by_pair(q, x)[0] for q, x in zip((test, P2, P3), a)], *by_pair(test, b[0]), *by_pair(P3, b[1]), len(P3))); save('leak')


if __name__ == '__main__': {'leak': leak, 'meaning': meaning, 'heads': heads, 'likeness': likeness, 'events': events, 'why': why}[sys.argv[1]]()
