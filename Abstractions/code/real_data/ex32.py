"""EX32: does attention help where many subjects are mixed? 209,527 HuffPost headlines, 32 subjects. Card C73, section EX32.   ex32.py <seed> <scale> <processors>   (Kaggle)
No language model, no neural network. Task: the subject of a headline (with its description) from its 10 nearest of the archive, matched word by word.

FIXED BEFORE ANY SCORE
Data      News Category Dataset v3 (Misra 2022, CC BY 4.0). Subjects under two names are joined as in the card: 42 become 32. Of the same headline only the first is kept.
          One headline in ten, by a fingerprint of its words, is for trials only: scale below 1 reads these, scale 1 reads only the others.
Archive   the same number of every subject: what the smallest leaves after 200 queries, at most 1,500. Queries: 200 to 300 per subject, never in the archive; 4 words or more.
Words     tokens, kinds and the rule for names as in look108 (att_tagger.py is the same tagger, rebuilt from its counts). Rarity, name rule, centre and limits come from the
          archive alone. Words GloVe does not know match only themselves and lend nothing to their neighbours. Unlike look110 there are no own vectors.
Same event  3 or more shared rare words (in 50 archive articles or fewer) or TF-IDF cosine .35 or more: not counted as neighbour. look110 also left out the same paper; here
          everything is one paper, so that cannot be done.
Arms      NONE; ATTENTION a .3, b 2, nearness 3, centre; STEP.5 the same with a .5; ALIKE all neighbours alike (b 0, no nearness); WRONG neighbours of another article;
          RARE TF-IDF only. The limit of the matching as in look108: the level that as many random pairs of unlike words pass as pass .55 without attention.
Extra line, not an arm: PLAIN = mean of the TF-IDF cosine and the cosine of the averaged word vectors.
Right     the subject with most votes among the 10 nearest (draw: the larger sum); share of right ones per subject, mean over subjects.
BAR       ATTENTION minus NONE and ATTENTION minus WRONG: both 95% intervals above 0, queries redrawn inside the subjects as in look110. With subjects redrawn too: shown beside it.
Growth    gain with all subjects minus gain with 2, 95% interval above 0. Mixes: the subjects are dealt into groups of 2, 4, 8, 16, sixty times, so every query is in sixty mixes.
Rival     ATTENTION minus ALIKE.
Control   subjects dealt out at random, ten times, must give chance.
Output    ex32.json (scores), ex32-queries.npz (per arm: queries x subjects x 10 best values, half precision; every score is read from these; 'dealt': the subject named under each dealing). No headlines, no words."""
import collections, glob, hashlib, json, multiprocessing as mp, os, re, sys, time
import numpy as np
from scipy.sparse import csr_matrix, diags
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS as STOP
from sklearn.preprocessing import normalize
import att_attention as T, att_tagger as B

JOIN = [('ARTS & CULTURE', 'ARTS', 'CULTURE & ARTS'), ('PARENTING', 'PARENTS'), ('STYLE & BEAUTY', 'STYLE'), ('WORLD NEWS', 'WORLDPOST', 'THE WORLDPOST'), ('WELLNESS', 'HEALTHY LIVING'), ('ENVIRONMENT', 'GREEN'), ('FOOD & DRINK', 'TASTE'), ('EDUCATION', 'COLLEGE')]
SAME = {x: q[0] for q in JOIN for x in q}
S0 = dict(a=.3, b=2, tau=3); ARMS = {'NONE': dict(a=0, b=0), 'ATTENTION': S0, 'STEP.5': dict(S0, a=.5), 'ALIKE': dict(a=.3, b=0), 'WRONG': dict(S0, control=True)}; NAMES = [*ARMS, 'RARE']; PAIRS = [('ATTENTION', 'NONE'), ('ATTENTION', 'WRONG'), ('ATTENTION', 'ALIKE'), ('STEP.5', 'NONE'), ('STEP.5', 'WRONG'), ('ALIKE', 'NONE'), ('WRONG', 'NONE'), ('ATTENTION', 'RARE'), ('ATTENTION', 'PLAIN')]
INSIDE = {'ADJ', 'NOUN', 'PROPN', 'NUM'}; KIND = {'PROPN': 1, 'NUM': 2, 'VERB': 3}
LIGHT = set('say says said saying tell tells told get gets got make makes made take takes took taken give gives gave given go goes went come comes came see seen seek seeks sought ask asks asked have has had do does did be been being'.split())
DEALS = 10; G = {}; t0 = time.time(); say = lambda *a: print(*a, f'| {time.time() - t0:.0f} s', flush=True)


# ---------- reading ----------
def one(w): w = w.lower(); w = w[:-2] if w.endswith("'s") else w; return w[:-1] if len(w) > 4 and w.endswith('s') and not w.endswith(('ss', 'us', 'is')) else w
def concepts(text):
    """word, place, kind of every occurrence: the words of look92 and look108"""
    w = B.tokens(text); out = []
    for p, (a, t) in enumerate(zip(w, G['tagger'].tag(w) if w else [])):
        c = one(a)
        if c in STOP or len(c) < 2 and not c.isdigit(): continue
        if t in INSIDE or t == 'VERB' and c not in LIGHT and len(c) > 2: out.append((c, p, 2 if any(x.isdigit() for x in c) else KIND.get(t, 0)))
    return out
def spread(f, jobs):
    """the same work on every processor; the helpers see what is in G"""
    if G['cpu'] < 2 or 'fork' not in mp.get_all_start_methods(): return [f(j) for j in jobs]
    with mp.get_context('fork').Pool(G['cpu']) as p: return p.map(f, jobs, chunksize=1)
def read_part(j): return [concepts(x) for x in G['text'][j:j + 500]]
def pick(D, trial, seed):
    """-> rows of the archive, rows of the queries, names of subjects; the reading of words comes later, so rows are drawn with some to spare"""
    seen = set(); by = collections.defaultdict(list)
    for i, d in enumerate(D):
        k = ' '.join(re.findall('[a-z0-9]+', d['headline'].lower()))
        if not k or k in seen: continue
        seen.add(k)
        if (int(hashlib.sha1(k.encode()).hexdigest()[:8], 16) % 10 == 0) == trial: by[SAME.get(d['category'], d['category'])].append(i)
    g = np.random.default_rng(seed); return {s: g.permutation(by[s]) for s in sorted(by)}


# ---------- numbers ----------
def art(i): s = slice(G['o'][i], G['o'][i + 1]); return G['w'][s], G['p'][s], G['k'][s]
def moved_part(q):
    """moved vectors of the different words of the articles q (look108: articles)"""
    X, W, n = [], [], []; k = dict(G['arm']); control = k.pop('control', False); E = G['E']
    for i in q:
        w, p, kd = art(i); V = E[w]; other = None
        if control: j = art(G['partner'][i]); other = (E[j[0]], *j)
        V = T.attend(V, w, p, kd, other=other, centre=G['centre'], **k); u, inv = np.unique(w, return_inverse=True); M = np.zeros((len(u), V.shape[1]), np.float32); np.add.at(M, inv, V); X.append(T.unit(M)); W.append(u); n.append(len(u))
    return np.concatenate(X).astype(np.float32), np.concatenate(W), np.array(n)
def moved(rows, arm):
    G['arm'] = arm; z = spread(moved_part, [rows[j:j + 400] for j in range(0, len(rows), 400)]); n = np.concatenate([x[2] for x in z]); return np.concatenate([x[0] for x in z]), np.concatenate([x[1] for x in z]), np.r_[0, np.cumsum(n)]
def level(arm, over=None):
    """share of random pairs of unlike words over .55, or the level that this share passes"""
    X, w, st = moved(G['some'], arm); a = np.repeat(np.arange(len(st) - 1), np.diff(st)); f = np.flatnonzero(~G['strict'][w]); q = np.random.default_rng(13); i, j = q.choice(f, 1000000), q.choice(f, 1000000); ok = (w[i] != w[j]) & (a[i] != a[j]); c = (X[i[ok]] * X[j[ok]]).sum(1); return (c > .55).mean() if over is None else float(np.quantile(c, 1 - over))
def shares(w, st): a = np.repeat(np.arange(len(st) - 1), np.diff(st)); return (G['idf'][w] / np.maximum(np.bincount(a, G['idf'][w], len(st) - 1)[a], 1e-9)).astype(np.float32)
def likeness(q):
    """queries q (numbers among the queries) against the whole archive: every word its best partner, both ways"""
    S = np.zeros((len(q), len(G['ast']) - 1), np.float32); lim = G['limit']; ws, order = G['aws'], G['aorder']; st = G['ast'][:-1]
    for m, r in enumerate(q):
        s = slice(G['qst'][r], G['qst'][r + 1]); w = G['qw'][s]; C = G['qX'][s] @ G['aX'].T; C -= lim; C *= 1 / (1 - lim); np.clip(C, 0, 1, out=C)
        for t in np.flatnonzero(G['strict'][w]): C[t, order[np.searchsorted(ws, w[t], 'left'):np.searchsorted(ws, w[t], 'right')]] = 1
        S[m] = (G['qs'][s] @ np.maximum.reduceat(C, st, axis=1) + np.add.reduceat(C.max(0) * G['as'], st)) / 2
    return S
def top_part(q):
    """10 best values of every subject for the queries q; for the control the subject named under each dealing"""
    tf = (G['TFq'][q] @ G['TFa'].T).toarray(); S = likeness(q) if G['name'] in ARMS else tf.copy() if G['name'] == 'RARE' else (tf + np.clip(G['Mq'][q] @ G['Ma'].T, 0, 1)) / 2
    S[(tf >= .35) | ((G['rare'][q] @ G['Ba'].T).toarray() >= 3)] = -1; k = len(G['subjects']); best = lambda f: np.stack([-np.sort(-np.partition(S[:, f == u], -10, 1)[:, -10:], 1) for u in range(k)], 1).astype(np.float16); return best(G['fa']), np.stack([vote(best(f), G['y'][q])[0] for f in G['dealt']], 1) if G['name'] in ('NONE', 'ATTENTION') else None


# ---------- reading the scores ----------
def vote(top, y):
    """top: queries x subjects x 10 values, y: number of the true subject -> named subject (-1 none), share of the 10 that are right"""
    n, k, _ = top.shape; v = top.reshape(n, -1).astype(np.float32); i = np.argsort(-v, 1, kind='stable')[:, :10]; val = np.take_along_axis(v, i, 1); l = i // 10; ok = val > 0; c = np.zeros((n, k), np.float64); r = np.repeat(np.arange(n), 10); np.add.at(c, (r, l.ravel()), (ok * (1 + 1e-3 * val)).ravel()); return np.where(c.max(1) > 0, c.argmax(1), -1), ((l == y[:, None]) & ok).mean(1)
def mix_part(job):
    k, d = job; tops, y = G['tops'], G['y']; g = np.random.default_rng([k, d]); p = g.permutation(tops['NONE'].shape[1]); out = {n: np.full(len(y), np.nan) for n in tops}
    for a in range(0, len(p) - k + 1, k):
        m = np.sort(p[a:a + k]); i = np.flatnonzero(np.isin(y, m)); t = np.searchsorted(m, y[i])
        for n in tops: out[n][i] = vote(tops[n][i][:, m], t)[0] == t
    return out
def ranges(d, y, seed=1, n=2000):
    """d: per query; mean over subjects, 95% with queries redrawn, 95% with subjects and queries redrawn"""
    g = np.random.default_rng(seed); k = y.max() + 1; R = np.stack([(lambda q: q[g.integers(0, len(q), (n, len(q)))].mean(1))(d[y == u]) for u in range(k)], 1); m = np.mean([d[y == u].mean() for u in range(k)]); z = R[np.arange(n)[:, None], g.integers(0, k, (n, k))].mean(1); return [float(x) for x in (m, *np.quantile(R.mean(1), [.025, .975]), *np.quantile(z, [.025, .975]))]
show = lambda r: '%+.4f (%+.4f to %+.4f; subjects redrawn too %+.4f to %+.4f)' % tuple(r)


def check():
    """on made-up data; stops the program when something is wrong"""
    g = np.random.default_rng(1); d = 50; k = 6; tag = G['tagger']; assert ' '.join(tag.tag('The court in Texas ruled on Monday that 12 Blorvex workers can strike again , quickly and unhappily'.split())) == 'DET NOUN ADP PROPN VERB ADP PROPN SCONJ NUM NOUN NOUN AUX VERB ADV PUNCT ADV CCONJ ADV', 'tagger'
    mean = T.unit(g.normal(size=(2, d))); near = lambda t: T.unit(t + .8 * T.unit(g.normal(size=(40, d)))); P = [near(mean[0]), near(mean[1])]; glued = T.unit(mean.sum(0)); right = other = 0
    for t in range(300): X = np.vstack([glued[None], P[t % 2][g.choice(40, 5, False)]]); w = np.arange(6); f = lambda Y: (Y[0] @ mean[0] > Y[0] @ mean[1]) == (t % 2 == 0); right += f(T.attend(X, w, w, w * 0, .3, 2, 3)); Y = P[g.integers(2)][:5]; other += f(T.attend(X, w, w, w * 0, .3, 2, 3, other=(Y, w[:5] + 9, w[:5], w[:5] * 0)))
    A = T.weights(X, w, w, w * 0, X, w, w, w * 0, 'ALL', 2, 3); assert right > 285 and 105 < other < 195 and np.allclose(A.sum(1), 1) and np.array_equal(T.attend(X, w, w, w * 0, 0, 0), X) and np.allclose(T.attend(X[:1], w[:1], w[:1], w[:1], .3, 2, 3), X[:1]), ('attention', right, other)
    keep = dict(G); voc = 600; E = T.unit(g.normal(size=(voc, d)) + 2 * g.normal(size=(k, d))[np.arange(voc) % k]).astype(np.float32); strict = g.random(voc) < .3; E[g.random(voc) < .1] = 0; strict |= abs(E).sum(1) == 0; y = np.arange(240) % k; rows = [g.permutation(np.r_[g.choice(np.flatnonzero(np.arange(voc) % k == u), 5, False), g.choice(voc, 5, False)]) for u in y]
    G.update(E=E, strict=strict, idf=(g.random(voc) * 5 + .5).astype(np.float32), centre=None, w=np.concatenate(rows), p=np.concatenate([np.arange(10)] * 240), k=np.zeros(2400, int), o=np.arange(0, 2401, 10), cpu=1); X, w, st = moved(np.arange(240), S0); s = shares(w, st); n = 180; c = st[n]
    G.update(limit=.5, aX=np.where(strict[w[:c]][:, None], 0, X[:c]), ast=st[:n + 1], aorder=np.argsort(w[:c], kind='stable'), aws=np.sort(w[:c]), qX=np.where(strict[w[c:]][:, None], 0, X[c:]), qw=w[c:], qst=st[n:] - c, qs=s[c:]); G['as'] = s[:c]; S = likeness(np.arange(60)); whole = T.match(X, w, strict[w], s, st[:-1], .5); assert abs(S - whole[n:, :n]).max() < 1e-5, 'matching'
    for lab, low, high in ((y[:n], .7, 1), (g.permutation(y[:n]), 0, .4)): top = np.stack([-np.sort(-S[:, lab == u], 1)[:, :10] for u in range(k)], 1); hit = (vote(top, y[n:])[0] == y[n:]).mean(); assert low <= hit <= high, ('vote', hit)
    m = np.full((2, 3, 10), -1.); m[0, 1, :4] = .5; m[0, 2, :3] = .9; m[1, 0, :2] = .2; m[1, 2, :2] = .3; assert vote(m, np.array([1, 2]))[0].tolist() == [1, 2] and np.allclose(vote(m, np.array([1, 2]))[1], [.4, .2]) and vote(m[:1] * 0 - 1, np.array([0]))[0][0] == -1
    r = ranges(np.r_[np.ones(50), np.zeros(50)], np.repeat([0, 1], 50)); assert r[0] == .5 and r[1] == r[2] == .5 and r[3] == 0 and r[4] == 1; G['tops'] = {'NONE': top.astype(np.float16)}; G['y'] = y[n:]; z = mix_part((2, 0))['NONE']; assert not np.isnan(z).any(); G['tops'] = {'NONE': top}; assert (mix_part((k, 0))['NONE'] == (vote(top, y[n:])[0] == y[n:])).all(); G.clear(); G.update(keep); say('self-checks passed')


def main(seed, scale, cpu):
    G['cpu'] = cpu; G['tagger'] = B.Tagger(); check(); find = lambda p: sorted(glob.glob(os.environ.get('EX32_INPUT', '/kaggle/input') + '/**/' + p, recursive=True)); D = [json.loads(l) for l in open(find('News_Category_Dataset_v3.json')[0], encoding='utf8') if l.strip()]; Z = np.load((find('glove-small.npz') or find('*glove-small.npz'))[0]); gl = {x: i for i, x in enumerate(Z['words'].tolist())}; V = Z['vectors'].astype(np.float32); V /= np.linalg.norm(V, axis=1, keepdims=True)
    trial = scale < 1; by = pick(D, trial, seed); subjects = G['subjects'] = list(by); K = len(subjects); say(len(D), 'lines', K, 'subjects;', 'TRIAL articles' if trial else 'REAL articles', sum(map(len, by.values())), '| smallest', min((len(v), s) for s, v in by.items())); low, high = (20, 30) if trial else (200, 300)
    rows = np.concatenate([v[:2200] for v in by.values()]); sub = np.repeat(np.arange(K), [min(len(v), 2200) for v in by.values()]); G['text'] = [f"{D[i]['headline']} . {D[i]['short_description'] or ''}" for i in rows]; R = [x for z in spread(read_part, range(0, len(rows), 500)) for x in z]; del G['text']; del D; ok = np.array([len(x) >= 4 for x in R]); say(len(rows), 'articles read;', int((~ok).sum()), 'with fewer than 4 words left out')
    left = np.bincount(sub[ok], minlength=K); per = min(1500, int(left.min()) - low); assert per >= 20, (per, 'too few articles'); arch, quer = [], []
    for u in range(K): q = np.flatnonzero(ok & (sub == u)); arch.append(q[:per]); quer.append(q[per:per + high])
    use = np.concatenate(arch + quer); n = per * K; G['fa'] = np.repeat(np.arange(K), per); y = np.repeat(np.arange(K), [len(q) for q in quer]); R = [R[i] for i in use]; ids = {}; G['w'] = np.array([ids.setdefault(c, len(ids)) for x in R for c, _, _ in x]); G['p'] = np.array([p for x in R for _, p, _ in x]); G['k'] = np.array([k for x in R for _, _, k in x]); G['o'] = np.r_[0, np.cumsum([len(x) for x in R])]; del R; say('archive', n, f'({per} per subject), queries', len(y), 'words', len(ids))
    J = len(ids); a = np.repeat(np.arange(len(use)), np.diff(G['o'])); BB = csr_matrix((np.ones(len(a), np.float32), (a, G['w'])), (len(use), J)); BB.sum_duplicates(); BB.data[:] = 1; nm = csr_matrix((np.isin(G['k'], (1, 2)) * 1., (a, G['w'])), (len(use), J)); nm.data = np.minimum(nm.data, 1); df = np.asarray(BB[:n].sum(0)).ravel(); named = np.asarray(nm[:n].sum(0)).ravel() > .5 * df; words = list(ids); known = np.array([w in gl for w in words]); G['E'] = np.zeros((J, V.shape[1]), np.float32); G['E'][known] = V[[gl[w] for w in words if w in gl]]
    G['strict'] = named | ~known; G['idf'] = np.log((n + 1) / (df + 1)).astype(np.float32); inside = G['w'][:G['o'][n]]; G['centre'] = G['E'][inside][known[inside]].mean(0); info = dict(words=J, without_vector=int((~known).sum()), share_of_occurrences_without_vector=float((~known[G['w']]).mean()), only_themselves=float(G['strict'][G['w']].mean()), words_per_article=len(G['w']) / len(use)); say(info)
    TF = normalize(BB @ diags(G['idf'])).tocsr(); G['TFa'], G['TFq'] = TF[:n], TF[n:]; G['Ba'] = BB[:n].tocsr(); G['rare'] = BB[n:].multiply(((df <= 50) * 1.)[None]).tocsr(); M = TF @ G['E']; M = normalize(M - M[:n].mean(0)).astype(np.float32); G['Ma'], G['Mq'] = M[:n], M[n:]
    g = np.random.default_rng(seed + 1); G['dealt'] = [g.permutation(G['fa']) for _ in range(DEALS)]; G['y'] = y; G['partner'] = (np.arange(len(use)) + g.integers(1, len(use), len(use))) % len(use); long = np.flatnonzero(np.diff(G['o'])[:n] >= 6); G['some'] = g.permutation(long)[:1500]; over = level(ARMS['NONE']); tops, dealt, limits = {}, {}, {}; jobs = [np.arange(j, min(j + 20, len(y))) for j in range(0, len(y), 20)]
    for name in NAMES + ['PLAIN']:
        G['name'] = name
        if name in ARMS:
            limits[name] = G['limit'] = .55 if name == 'NONE' else level(ARMS[name], over); X, w, st = moved(np.arange(len(use)), ARMS[name]); X[G['strict'][w]] = 0; s = shares(w, st); c = st[n]; G.update(aX=X[:c], ast=st[:n + 1], aorder=np.argsort(w[:c], kind='stable'), aws=np.sort(w[:c]), qX=X[c:], qw=w[c:], qst=st[n:] - c, qs=s[c:]); G['as'] = s[:c]; del X
        t1 = time.time(); z = spread(top_part, jobs); tops[name] = np.concatenate([x[0] for x in z]); say(name, f'limit {limits.get(name, 0):.3f}, scored in {time.time() - t1:.0f} s')
        if name in ARMS: pairs = float(len(G['qw'])) * len(G['aX']); say(f'   {(time.time() - t1) * min(cpu, len(jobs)) / pairs * 1e9:.1f} ns of one processor for each pair of words, {pairs / 1e9:.1f} thousand million pairs')
        if z[0][1] is not None: dealt[name] = np.concatenate([x[1] for x in z])
        np.savez_compressed('ex32-queries.npz', subject=y, subjects=np.array(subjects), row=use[n:], **tops, **{f'{q} dealt': v.astype(np.int8) for q, v in dealt.items()})
    say('queries saved'); report(tops, dealt, y, subjects, dict(seed=seed, scale=scale, per_subject=per, queries=np.bincount(y).tolist(), limits=limits, over=float(over), **info))


def report(tops, dealt, y, subjects, info):
    K = len(subjects); named, hit, ten = {}, {}, {}; out = dict(info=info, subjects=subjects, arms={}, differences={}, mixes={}); bal = lambda v: float(np.mean([v[y == u].mean() for u in range(K)]))
    for n in tops: named[n], ten[n] = vote(tops[n], y); hit[n] = (named[n] == y) * 1.; out['arms'][n] = dict(right=bal(hit[n]), of_the_ten=bal(ten[n]), each=[float(hit[n][y == u].mean()) for u in range(K)]); print('  %-10s right subject %.4f | of the 10 nearest right %.4f%s' % (n, out['arms'][n]['right'], out['arms'][n]['of_the_ten'], '   (extra line, not an arm)' if n == 'PLAIN' else ''))
    out['chance'] = 1 / K; out['dealt'] = {}
    for n, v in dealt.items(): r = ranges((v == y[:, None]).mean(1), y); out['dealt'][n] = r; print(f'  CONTROL {n}, subjects dealt out at random {DEALS} times: {r[0]:.4f} ({r[1]:.4f} to {r[2]:.4f}), chance {1 / K:.4f}')
    for a, b in PAIRS: r, q = ranges(hit[a] - hit[b], y), ranges(ten[a] - ten[b], y); out['differences'][f'{a} minus {b}'] = dict(right=r, of_the_ten=q); print(f'  {a} minus {b}: {show(r)} | share of the 10 {q[0]:+.4f} ({q[1]:+.4f} to {q[2]:+.4f})')
    e = lambda q: out['differences'][q]['right']; out['bar'] = bool(e('ATTENTION minus NONE')[1] > 0 and e('ATTENTION minus WRONG')[1] > 0); out['bar_subjects_redrawn'] = bool(e('ATTENTION minus NONE')[3] > 0 and e('ATTENTION minus WRONG')[3] > 0); print('BAR', 'PASSED' if out['bar'] else 'NOT PASSED', '| the same with subjects redrawn:', 'yes' if out['bar_subjects_redrawn'] else 'no', flush=True)
    G['tops'], G['y'] = {n: tops[n] for n in NAMES}, y; sizes = [k for k in (2, 4, 8, 16) if k < K]; jobs = [(k, d) for k in sizes for d in range(60)]; z = spread(mix_part, jobs); H = {k: {n: np.nanmean([x[n] for x, j in zip(z, jobs) if j[0] == k], 0) for n in NAMES} for k in sizes}; H[K] = {n: hit[n] for n in NAMES}; print('MIXES')
    for k, v in H.items(): r = {b: ranges(v['ATTENTION'] - v[b], y) for b in ('NONE', 'WRONG', 'ALIKE')}; right = {n: bal(v[n]) for n in NAMES}; out['mixes'][k] = dict(right=right, **{'ATTENTION minus ' + b: q for b, q in r.items()}); print(f'  {k:2d} subjects:', ' '.join(f'{n} {x:.3f}' for n, x in right.items()), '| minus NONE', show(r['NONE']), f"= {r['NONE'][0] / (1 - right['NONE']):.3f} of its errors | minus ALIKE {r['ALIKE'][0]:+.4f}")
    d = lambda b: (H[K]['ATTENTION'] - H[K][b]) - (H[2]['ATTENTION'] - H[2][b]); out['growth'] = {b: ranges(d(b), y) for b in ('NONE', 'WRONG')}; print('GROWTH, gain with all minus gain with 2:', show(out['growth']['NONE']), '| shown' if out['growth']['NONE'][1] > 0 else '| not shown', '| against WRONG', show(out['growth']['WRONG']))
    s = np.sort(tops['RARE'].reshape(len(y), -1).astype(np.float32), 1)[:, -10:].mean(1); few = np.zeros(len(y), bool)
    for u in range(K): q = np.flatnonzero(y == u); few[q[np.argsort(s[q], kind='stable')[:len(q) // 4]]] = True
    out['few_words'] = {}
    for t, u in (('few shared words', few), ('the others', ~few)): r = {b: ranges((hit['ATTENTION'] - hit[b])[u], y[u]) for b in ('NONE', 'WRONG', 'ALIKE')}; right = {n: float(np.mean([hit[n][u & (y == v)].mean() for v in range(K)])) for n in NAMES}; out['few_words'][t] = dict(right=right, **r); print(f'  {t}:', ' '.join(f'{n} {x:.3f}' for n, x in right.items()), '| minus NONE', show(r['NONE']))
    print('SUBJECTS, sorted by gain: none, attention, gain; taken for'); each = np.array(out['arms']['ATTENTION']['each']) - np.array(out['arms']['NONE']['each']); C = np.zeros((K, K), int); np.add.at(C, (y[named['ATTENTION'] >= 0], named['ATTENTION'][named['ATTENTION'] >= 0]), 1); C0 = np.zeros((K, K), int); np.add.at(C0, (y[named['NONE'] >= 0], named['NONE'][named['NONE'] >= 0]), 1); out['mixed_up'] = dict(ATTENTION=C.tolist(), NONE=C0.tolist())
    for u in np.argsort(-each): c = C[u] / (y == u).sum(); c[u] = 0; print('  %-16s %.3f %.3f %+.3f; %s' % (subjects[u], out['arms']['NONE']['each'][u], out['arms']['ATTENTION']['each'][u], each[u], ', '.join(f'{subjects[v]} {c[v]:.2f}' for v in np.argsort(-c)[:3])))
    json.dump(out, open('ex32.json', 'w')); say('done')


if __name__ == '__main__': main(int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]))
