"""EX31: one-way suggestions on a large public news stream. Card C73.   ex31.py <seed> <scale> <processors>   (Kaggle)
scale 1: the one real run. scale below 1: a trial on the earliest share of the LEARNING part only, treated as if it were everything; the test part is thrown away before anything is
counted or printed. No language model, no neural network. Nothing of the news is printed or saved: only row numbers, story numbers, days, groups and scores.

FIXED BEFORE ANY SCORE (arms, split, bar: card C73; the rules of the system: look109.py, here in ex31_suggest.py, unchanged)
Split   articles in order of their day; T = day of the middle article. A story that begins before T is for learning, its articles from T on are left out; stories that begin on T or later
        are the test. The learning stories are cut into 4 stretches by the day they begin, about equal in articles; they take the place of the "other sets" of look109: expected counts,
        lifts, strengths and cut for a stretch always come from the other stretches. The test is read once, with everything learned on all four.
Voices  the data has no excerpt, our own news has one of up to 300 letters: excerpt = the first 300 letters of the text. letters, words: title + excerpt; lead: title + first two sentences
        (at most 600 letters); text: whole text. Word rules and formulas of groups_prepare.py. Rarity only from the learning part.
        ONE CHANGE, for a reason: groups_prepare.py drops words the base never had. The learning part IS the base, so it would never lose a word, but the test would lose its new names, and
        the cut would be learned on other likenesses than it is used on. So unseen words are kept as the rarest ones. A text word found in only one article is dropped in both parts.
ATT     attention a .3, b 2, tau 3, centre, one step, on title + excerpt; vectors: glove-small.npz only (no own vectors for words GloVe lacks: those match only themselves).
        Limit of the matching and centre from the learning part, as in look108.py. Is a word a name? From the learning part; for words it never had, from what the tagger says in the test
        articles themselves (no labels).
Time    the factor e^(-hours / x) is chosen for arm E on the four stretches from x = 24, 48, 96, 192, 384 or no factor (best mean F1, three neighbouring cuts), then used by all arms.
ADDED at the owner's word before any score, described only, no second chance for the bar (rules in ex31_new.py): NEW = groups by the matching of the vectors after attention alone (title,
        first two sentences, 30 most telling words of the text, moved at their places in the running text), NEW0 = the same not moved, NEW-X = moved by another article, E+NEW = mean of the four
        voices and NEW. Same time factor; cut from the four stretches. If the three tables would take over 25 minutes, 20 words instead of 30 (measured on one piece, no labels, printed).
Bar     PG - E, F1 over pairs of the test part: 95% interval (stories redrawn 1,000 times) above 0 AND better in 3 of 4 equal stretches of the test time.
Side    without the largest story; B-cubed; copies counted once (same title, letter case aside, or same text: only the first counts); E+G - E; PG - BACK; PG - PG without ATT; place of PG
        among 20 shuffled copies."""
import collections, glob, json, os, re, sys, time, traceback
import numpy as np
from concurrent.futures import ProcessPoolExecutor, as_completed
from multiprocessing import get_context
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS as STOP, CountVectorizer, TfidfVectorizer
from sklearn.preprocessing import normalize
import att_tagger, ex31_attention as T, ex31_new as N, ex31_suggest as S, stream

HOURS = (24, 48, 96, 192, 384, None)
TEST = 'test'
NEW_ARMS = {'NEW': ('NEW', (), ()), 'NEW0': ('NEW0', (), ()), 'NEW-X': ('NEW-X', (), ()), 'E+NEW': ('E+NEW', (), ())}
TELLING, MINUTES = (30, 20), 25
t0 = time.time()
BAG = {}                # what the helper processes read; filled before they start
SECONDS = {}


def say(*a):
    print(*a, f'| {time.time() - t0:.0f} s', flush=True)


def spread(work, tasks, procs):
    """work(task) for every task, in several processes that share BAG; yields (task, result) as they come"""
    if procs < 2 or len(tasks) < 2:
        for x in tasks:
            yield x, work(x)
        return
    with ProcessPoolExecutor(min(procs, len(tasks)), mp_context=get_context('fork')) as p:
        F = {p.submit(work, x): x for x in tasks}
        for f in as_completed(F):
            yield F.pop(f), f.result()


# ---------- split ----------
def split(day, story):
    """-> rows of the learning part, their stretch (0 to 3), rows of the test part, number left out"""
    order = np.argsort(day, kind='stable')
    T_ = day[order[len(day) // 2]]
    begin = {}
    for a in order:
        begin.setdefault(int(story[a]), int(day[a]))
    early = np.array([begin[int(s)] < T_ for s in story])
    learn, test = [a for a in order if early[a] and day[a] < T_], [a for a in order if not early[a]]
    size = collections.Counter(int(story[a]) for a in learn)
    part, done = {}, 0
    for s in sorted(size, key=lambda s: (begin[s], s)):
        part[s] = min(3, int(4 * (done + size[s] / 2) / len(learn)))
        done += size[s]
    return np.array(learn), np.array([part[int(story[a])] for a in learn]), np.array(test, int), len(day) - len(learn) - len(test)


def copies(title, text):
    """True for every article that has the title or the text of an earlier one"""
    seen, out = set(), []
    for a, b in zip(title, text):
        k = {('title', ' '.join(a.lower().split())), ('text', b)} - {('title', ''), ('text', '')}
        out.append(bool(k & seen))
        seen |= k
    return np.array(out)


# ---------- voices ----------
excerpt = lambda t: t if len(t) <= 300 else t[:300].rsplit(' ', 1)[0]
first_two = lambda t: ' '.join(re.split(r'(?<=[.!?])\s+', t)[:2])[:600]
word_rule = lambda t: [T.one(w) for w in re.findall(r"[A-Za-z0-9]+(?:'s)?", t) if w.lower() not in STOP and len(w) > 1]
VOICE = {'letters': (TfidfVectorizer(analyzer='char_wb', ngram_range=(3, 5)).build_analyzer(), 1), 'words': (word_rule, 1),
         'lead': (TfidfVectorizer(stop_words='english').build_analyzer(), 1), 'text': (TfidfVectorizer(stop_words='english').build_analyzer(), 2)}


def rows_of(docs, base, analyzer, least, fit_docs=None, fit_base=None):
    """TF-IDF rows of docs, rarity from base. Unseen words count as rarest. fit_docs, fit_base: the texts whose pieces are counted (letters: titles only)."""
    fit_docs, fit_base = fit_docs or docs, fit_base or base
    V = CountVectorizer(analyzer=analyzer, dtype=np.float32).fit(fit_base + fit_docs)
    df = np.asarray((V.transform(fit_base) > 0).sum(0)).ravel()
    X = V.transform(docs).tocsr()
    here = np.asarray((X > 0).sum(0)).ravel()
    X = X[:, np.maximum(df, here) >= least]
    df = df[np.maximum(df, here) >= least]
    X.data = 1 + np.log(X.data)
    return normalize(X.multiply(np.log((1 + len(fit_base)) / (1 + df)) + 1).tocsr()).astype(np.float32)


def upper(n, block):
    """upper half as one row, from a function that gives rows lo to hi"""
    out, at = np.zeros(n * (n - 1) // 2, np.float32), 0
    for lo in range(0, n, 400):
        M = block(lo, min(lo + 400, n))
        for r in range(len(M)):
            k = n - lo - r - 1
            out[at:at + k] = M[r, lo + r + 1:]
            at += k
    return out


def voice(task):
    s, v = task
    d, b = BAG['docs'][s], BAG['docs']['base']
    analyzer, least = VOICE[v]
    X = rows_of(d[v], b[v], analyzer, least, *((d['title'], b['title']) if v == 'letters' else ()))
    Y = X.T.tocsr()
    return np.clip(upper(len(d[v]), lambda lo, hi: (X[lo:hi] @ Y).toarray()), 0, 1)


def documents(rows, index):
    t = [' '.join((rows[a]['title'] or '').split()) for a in index]
    x = [' '.join((rows[a]['text'] or '').split()) for a in index]
    e = [excerpt(b) for b in x]
    return dict(title=t, letters=[f'{a} {b}' for a, b in zip(t, e)], words=[f'{a}. {b}' for a, b in zip(t, e)], lead=[f'{a}. {first_two(b)}' for a, b in zip(t, x)], text=x)


def tagged(task):
    s, lo, hi = task
    return [T.concepts(BAG['tagger'], x) for x in BAG['docs'][s]['words'][lo:hi]]


def matched(task):
    s, k, parts = task
    return BAG['match'][s].part(k, parts)


def read_running(task):
    s, lo, hi = task
    d = BAG['docs'][s]
    return [N.running(d['title'][a], first_two(d['text'][a]), d['text'][a]) for a in range(lo, hi)]


def move_words(task):
    s, lo, hi = task
    r = BAG['run']
    W, P, L = r['W'][s], r['P'][s], r['L'][s]
    n, far = len(W), max(1, len(W) // 3)
    return {k: np.concatenate([N.move(r['E'], r['centre'], W[a], P[a], L[a], (W[(a + far) % n], P[(a + far) % n]) if k == 'NEW-X' else None, 0 if k == 'NEW0' else T.A)
                               for a in range(lo, hi)]) for k in N.KINDS}


def match_new(task):
    s, k, lo, hi = task
    return BAG['new'][s, k].part(lo, hi)


def new_tables(parts, sets, procs):
    """{(set, kind): likeness of all pairs by the vectors after attention}"""
    t = time.time()
    learn, cuts = [s for s in sets if s != TEST], lambda s, m: [(s, lo, min(lo + m, len(parts[s]))) for lo in range(0, len(parts[s]), m)]
    C = {s: {} for s in sets}
    for (s, lo, _), x in spread(read_running, [q for s in sets for q in cuts(s, 250)], procs):
        C[s][lo] = x
    C = {s: [y for lo in sorted(x) for y in x[lo]] for s, x in C.items()}
    ids = {}
    W = {s: [np.array([ids.setdefault(c, len(ids)) for c in w], int) for w, _, _ in C[s]] for s in sets}
    P = {s: [np.array(p, int) for _, p, _ in C[s]] for s in sets}
    count = lambda names: np.bincount(np.concatenate([np.unique(w) for s in names for w in W[s]]), minlength=len(ids))
    df = count(learn)
    here = {s: count([s]) for s in sets}
    M = sum(len(W[s]) for s in learn)
    idf = np.maximum(np.log((M + 1) / (df + 1)), 1e-6)
    Z = np.load(find_glove())
    at, vectors, E = {w: i for i, w in enumerate(Z['words'].tolist())}, Z['vectors'].astype(np.float32), np.zeros((len(ids), 100), np.float32)
    for w, k in ids.items():
        if w in at:
            E[k] = vectors[at[w]]
    E = T.unit(E).astype(np.float32)
    known = np.abs(E).sum(1) > 0
    n_ = np.bincount(np.concatenate([w for s in learn for w in W[s]]), minlength=len(ids)) * known
    centre = (n_ @ E / n_.sum()).astype(np.float32)
    for most in TELLING:
        L = {s: [N.choose(w, c[2], idf, np.maximum(df, here[s]) >= 2, most) for w, c in zip(W[s], C[s])] for s in sets}
        BAG['run'] = dict(W=W, P=P, L=L, E=E, centre=centre)
        X = {(s, k): {} for s in sets for k in N.KINDS}
        for (s, lo, _), x in spread(move_words, [q for s in sets for q in cuts(s, 100)], procs):
            for k in N.KINDS:
                X[s, k][lo] = x[k]
        X = {q: np.concatenate([x[lo] for lo in sorted(x)]) for q, x in X.items()}
        art = {s: np.repeat(np.arange(len(L[s])), [len(x) for x in L[s]]) for s in sets}
        w = {s: np.concatenate(L[s]) for s in sets}
        shift = np.cumsum([0] + [len(L[s]) for s in learn])
        limit, over = N.limits({k: np.concatenate([X[s, k] for s in learn]) for k in N.KINDS}, np.concatenate([art[s] + b for s, b in zip(learn, shift)]), np.concatenate([w[s] for s in learn]))
        share = {s: idf[w[s]] / np.bincount(art[s], idf[w[s]], len(L[s]))[art[s]] for s in sets}
        BAG['new'] = {(s, k): N.Match(X[s, k], art[s], w[s], share[s], len(L[s]), limit[k]) for s in sets for k in N.KINDS}
        tasks = sorted(((s, k, lo, hi) for s in sets for k in N.KINDS for lo, hi in N.pieces(art[s], len(L[s]))), key=lambda q: (-len(parts[q[0]]), q[2]))
        big = max(sets, key=lambda s: len(parts[s]))
        u = time.time()
        match_new(next(q for q in tasks if q[0] == big))
        u = time.time() - u                                          # the longest piece; the later ones of a set are shorter, half as long on the whole
        size = {s: len(parts[s]) / len(parts[big]) for s in sets}
        minutes = sum(u * size[q[0]] / 2 for q in tasks) * 1.4 / max(procs, 1) / 60
        say(f'  NEW: {most} telling words, {np.mean([len(x) for s in sets for x in L[s]]):.0f} words an article; limits ' + ', '.join(f'{k} {v:.3f}' for k, v in limit.items()) + f'; share of random pairs over them {over:.4f}; matching will take about {minutes:.1f} minutes')
        if minutes <= MINUTES:
            break
    bare = {s: float(np.bincount(art[s], share[s] * ~known[w[s]], len(L[s])).mean()) for s in sets}
    a = {k: float(np.mean(np.concatenate([(X[s, k] * X[s, 'NEW0']).sum(1)[known[w[s]]] for s in learn]))) for k in N.KINDS}
    say('  NEW: share of the weight in words without a vector, by set', {s: round(v, 3) for s, v in bare.items()}, '| likeness of a moved word to its unmoved vector', {k: round(v, 3) for k, v in a.items()})
    got = {}
    for (s, k, lo, hi), x in spread(match_new, tasks, procs):
        got.setdefault((s, k), []).append((lo, hi, x))
    out = {(s, k): N.fill(got.pop((s, k)), len(parts[s])) for s in sets for k in N.KINDS}
    BAG.pop('run'); BAG.pop('new')
    say(f'  NEW: tables ready in {time.time() - t:.0f} s')
    BAG['info new'] = dict(telling_words=most, limits=limit, over=over, weight_without_vector=bare, moved_like_unmoved=a, seconds=time.time() - t, expected_minutes=minutes)
    return out


def find_glove():
    f = glob.glob('/kaggle/input/**/glove-small.npz', recursive=True)
    if not f:
        raise SystemExit('glove-small.npz is not among the inputs')
    return f[0]


def tables(rows, parts, procs):
    """{set: d} for ex31_suggest. parts: {name: rows}; 'base' = all learning rows"""
    BAG['docs'] = {s: documents(rows, x) for s, x in parts.items()}
    sets = [s for s in parts if s != 'base']
    V = {}
    for (s, v), x in spread(voice, sorted(((s, v) for s in sets for v in VOICE), key=lambda q: (-len(parts[q[0]]), q[1] != 'text')), procs):
        V[s, v] = x
        say('  table', s, v)
    SECONDS['voices'] = time.time() - t0
    BAG['tagger'] = att_tagger.Tagger()
    C = {s: {} for s in sets}
    for (s, lo, hi), x in spread(tagged, [(s, lo, min(lo + 250, len(parts[s]))) for s in sets for lo in range(0, len(parts[s]), 250)], procs):
        C[s][lo] = x
    C = {s: [y for lo in sorted(x) for y in x[lo]] for s, x in C.items()}
    ids, learn = {}, [s for s in sets if s != TEST]
    W = {s: [np.array([ids.setdefault(c, len(ids)) for c, _, _ in a], int) for a in C[s]] for s in sets}
    P = {s: [np.array([p for _, p, _ in a], int) for a in C[s]] for s in sets}
    df, named = np.zeros(len(ids)), np.zeros(len(ids))
    for s in learn:
        for w, a in zip(W[s], C[s]):
            df[np.unique(w)] += 1
            named[np.unique(w[[x for _, _, x in a]] if len(a) else w)] += 1
    Z = np.load(find_glove())
    at, vectors = {w: i for i, w in enumerate(Z['words'].tolist())}, Z['vectors'].astype(np.float32)
    E = np.zeros((len(ids), vectors.shape[1]), np.float32)
    for w, k in ids.items():
        if w in at:
            E[k] = vectors[at[w]]
    E = T.unit(E).astype(np.float32)
    known = np.abs(E).sum(1) > 0
    # a word the learning part never had: name or number where the tagger mostly says so in the part itself (no labels)
    for s in sets:
        if s == TEST:
            n2, d2 = np.zeros(len(ids)), np.zeros(len(ids))
            for w, a in zip(W[s], C[s]):
                d2[np.unique(w)] += 1
                n2[np.unique(w[[x for _, _, x in a]] if len(a) else w)] += 1
            new = df == 0
            strict_new = new & (n2 > .5 * d2)
            break
    else:
        strict_new = np.zeros(len(ids), bool)
    strict = (named > .5 * np.maximum(df, 1e-9)) & (df > 0) | strict_new | ~known
    M = sum(len(W[s]) for s in learn)
    idf = np.log((M + 1) / (df + 1))
    flat = np.concatenate([w for s in learn for w in W[s]])
    centre = E[flat][known[flat]].mean(0)
    lw, lp = [w for s in learn for w in W[s]], [p for s in learn for p in P[s]]
    limit, over = T.level(lw, lp, E, strict, centre)
    say(f'words: {len(ids)}, GloVe knows {known.mean():.2f} of them and {known[flat].mean():.2f} of the places in the learning part; limit {limit:.3f}, share of random pairs over it {over:.4f}')
    BAG['match'] = {s: T.Match(*T.moved(W[s], P[s], E, centre), strict, np.maximum(idf, 1e-6), limit) for s in sets}
    parts_ = lambda s: max(1, len(parts[s]) // 250)
    got = {s: [] for s in sets}
    for (s, _, _), x in spread(matched, sorted(((s, k, parts_(s)) for s in sets for k in range(parts_(s))), key=lambda q: -len(parts[q[0]])), procs):
        got[s].append(x)
    for s in sets:
        n = len(parts[s])
        A = T.join(got.pop(s), n)
        V[s, 'ATT'] = np.clip(upper(n, lambda lo, hi: A[lo:hi]), 0, 1)
    SECONDS['attention'] = time.time() - t0
    say('  attention tables')
    V.update(new_tables(parts, sets, procs))
    SECONDS['new'] = time.time() - t0
    D = {}
    for s in sets:
        r, n = parts[s], len(parts[s])
        i, j = (x.astype(np.int32) for x in np.triu_indices(n, 1))
        y = np.unique([rows[a]['story'] for a in r], return_inverse=True)[1]
        h = np.array([rows[a]['date'] for a in r]) / 3.6e6
        same = y[i] == y[j]
        size = np.bincount(y)[y[i]]
        has = np.array([bool(x) for x in BAG['docs'][s]['text']])
        d = dict(n=n, i=i, j=j, y=y, same=same, true=int(same.sum()), gap=np.abs(h[i] - h[j]).astype(np.float32), weight=np.where(same, 2 / size, 1).astype(np.float32), mask={},
                 raw={v: V.pop((s, v)) for v in (*VOICE, 'ATT')}, new={k: V.pop((s, k)) for k in N.KINDS})
        if not has.all():
            d['mask']['text'] = has[i] & has[j]
        d['likely'] = np.flatnonzero(np.maximum.reduce([d['raw'][v] for v in VOICE]) >= .10)
        S.words(d, [np.unique(w) for w in W[s]], idf)
        D[s] = d
    BAG.pop('docs'); BAG.pop('match'); BAG.pop('tagger')
    return D


def with_time(d, x):
    """hints and judges with the time factor; the raw tables stay"""
    t = np.ones(len(d['gap']), np.float32) if x is None else np.exp(-d['gap'] / x)
    both = d['mask'].get('text')
    mean = lambda vs: sum(d['raw'][v] for v in vs) / (len(vs) if both is None or 'text' not in vs else len(vs) - 1 + both) * t
    k = 4 if both is None else 3 + both                       # voices that can speak
    E = mean(tuple(VOICE))
    return dict(judge=dict(J=mean(('lead', 'text')), B=mean(('letters', 'words')), E=E, **{v: r * t for v, r in d['new'].items()}, **{'E+NEW': (E * k + d['new']['NEW'] * t) / (k + 1)}), hint={v: r * t for v, r in d['raw'].items()})


def try_time(task):
    s, x = task
    d = BAG['D'][s]
    return S.curve(S.climb(d, with_time(d, x)['judge']['E']), d['true'])


def memory():
    try:
        import resource
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20
    except ImportError:
        return 0.


def run_arm(task):
    """one arm, or one shuffled copy of PG (task = its number)"""
    t = time.time()
    try:
        if isinstance(task, str):
            Y = S.System(BAG['D'], *(S.ARMS | NEW_ARMS)[task])
        else:
            Y = S.System(BAG['D'], *S.ARMS['PG'], seed=1 + task + 100 * BAG['seed'])
        out = Y.run(TEST)
        if task == 'PG':                    # with strengths 0 PG must be J exactly
            d = BAG['D'][TEST]
            a, b = S.climb(d, Y.row(TEST, (), 0), Y.on_groups, None, 0), S.climb(d, d['judge']['J'])
            assert (a['a'] == b['a']).all() and (a['b'] == b['b']).all() and (a['score'] == b['score']).all(), 'PG with strengths 0 is not J'
            out['with strengths 0 the same as J'] = True
        return dict(out, seconds=time.time() - t, memory=memory())
    except Exception:
        return dict(failed=traceback.format_exc()[-1500:], seconds=time.time() - t)


# ---------- scores ----------
def table(y, g):
    m = np.zeros((y.max() + 1, g.max() + 1), np.float32)
    np.add.at(m, (y, g), 1)
    two = lambda x: x * (x - 1) / 2
    return two(m).sum(1), np.triu(m @ m.T, 1), two(np.bincount(y))


def scores(P, W):
    """F1 for every row of story weights"""
    w = np.atleast_2d(W).astype(np.float64)
    r = w @ P[0]
    p = r + ((w @ P[1].astype(np.float64)) * w).sum(1)
    return 2 * r / np.maximum(p + w @ P[2], 1e-9)


def b_cubed(y, g):
    m = np.zeros((y.max() + 1, g.max() + 1))
    np.add.at(m, (y, g), 1)
    p, r = (m * m / np.maximum(m.sum(0), 1)).sum() / len(y), (m * m / np.maximum(m.sum(1), 1)[:, None]).sum() / len(y)
    return 2 * p * r / (p + r)


def report(R, d, day, copy, seed):
    y = d['y']
    G = {a: np.array(r['groups']) for a, r in R.items() if 'groups' in r}
    f1 = lambda g, k: S.F1(S.count(np.unique(y[k], return_inverse=True)[1], np.unique(g[k], return_inverse=True)[1]))
    every, big = np.ones(len(y), bool), y != np.bincount(y).argmax()
    stretch = np.array_split(np.argsort(day, kind='stable'), 4)
    g = np.random.default_rng(seed)
    n = y.max() + 1
    W = np.array([np.bincount(g.integers(0, n, n), minlength=n) for _ in range(1000)])
    B, out = {}, {}
    print(f"{'arm':16}{'F1':>7}{'P':>7}{'R':>7}  {'against E (95%)':26}{'4 stretches of the test time':>30}{'better':>8}{'no big':>8}{'B3':>7}{'no copies':>10}{'order':>7}{'ceiling':>8}  strengths, cut")
    for a, r in R.items():
        if a not in G or not isinstance(a, str):
            continue
        c = S.count(y, G[a])
        B[a] = scores(table(y, G[a]), W)
        lo, hi = np.quantile(B[a] - B['E'], [.025, .975]) if 'E' in B else (np.nan, np.nan)
        s4 = [f1(G[a], k) for k in stretch]
        out[a] = dict(F1=S.F1(c), P=c[0] / max(c[1], 1), R=c[0] / max(c[2], 1), against_E=[S.F1(c) - out['E']['F1'] if a != 'E' and 'E' in out else 0., float(lo), float(hi)], stretches=s4,
                      better=sum(p > q for p, q in zip(s4, out['E']['stretches'] if a != 'E' and 'E' in out else s4)), no_big=f1(G[a], big), b_cubed=b_cubed(y, G[a]), no_copies=f1(G[a], ~copy),
                      order=r.get('order'), ceiling=r['best'], pair_strength=r['pair_strength'], group_strength=r['group_strength'], cut=r['cut'])
        o = out[a]
        print(f"{a:16}{o['F1']:7.3f}{o['P']:7.3f}{o['R']:7.3f}  {'%+.3f (%+.3f to %+.3f)' % tuple(o['against_E']):26}{' '.join(f'{x:.3f}' for x in s4):>30}{o['better']:>6}/4{o['no_big']:8.3f}{o['b_cubed']:7.3f}{o['no_copies']:10.3f}{o['order']:7.3f}{o['ceiling']:8.3f}  {o['pair_strength']}/{o['group_strength']}/{o['cut']:.2f}")
    more = {}
    for a, b in (('PG', 'J'), ('PG', 'BACK'), ('PG', 'PG without ATT'), ('E+G', 'E'), ('G', 'J'), ('P', 'J'), ('NEW', 'NEW0'), ('NEW', 'NEW-X'), ('NEW', 'E'), ('E+NEW', 'E')):
        if a in B and b in B:
            more[f'{a} - {b}'] = [out[a]['F1'] - out[b]['F1'], *map(float, np.quantile(B[a] - B[b], [.025, .975]))]
            print('%s: %+.3f (%+.3f to %+.3f)' % (f'{a} - {b}', *more[f'{a} - {b}']))
    z = [S.F1(S.count(y, G[a])) for a in G if not isinstance(a, str)]
    if z and 'PG' in out:
        more['shuffled'] = z
        print(f"SHUFFLED: {len(z)} copies, mean {np.mean(z):.3f}, {min(z):.3f} to {max(z):.3f}; place of PG {1 + sum(x >= out['PG']['F1'] for x in z)} of {len(z) + 1}")
    if 'PG' in out and 'E' in out:
        more['bar passed'] = bool(out['PG']['against_E'][1] > 0 and out['PG']['better'] >= 3)
        print('BAR, PG - E: %+.3f (%+.3f to %+.3f), better in %d of 4 -> %s' % (*out['PG']['against_E'], out['PG']['better'], 'PASSED' if more['bar passed'] else 'NOT PASSED'))
    for a in out:
        print(f'  joins made by {a}: ' + '; '.join(f'{k} {v[0]} ({v[1]} mostly true), pairs right {v[2]} wrong {v[3]}' for k, v in R[a]['made'].items()))
    for a in ('G', 'PG', 'E+G', 'BACK'):
        if a in out:
            print(f'  hints on groups, {a}: ' + '; '.join(f'{h} up {v[0]} ({v[1]} right) down {v[2]} ({v[3]} right)' for h, v in R[a]['said'].items()))
    return out, more


def check():
    """the split, copies and scores on made-up numbers"""
    g = np.random.default_rng(0)
    story = np.repeat(np.arange(60), 10)
    day = (np.repeat(np.sort(g.integers(0, 100, 60)), 10) + g.integers(0, 30, 600)) * 86400000
    p = g.permutation(600)
    learn, part, test, left = split(day[p], story[p])
    a, b = set(story[p][learn].tolist()), set(story[p][test].tolist())
    T_ = np.sort(day)[300]
    assert not a & b and a | b == set(range(60)) and len(learn) + len(test) + left == 600 and day[p][learn].max() < T_ <= day[p][test].min()
    assert all(len(set(part[story[p][learn] == s])) == 1 for s in a) and set(part) == {0, 1, 2, 3}
    assert copies(['A b', 'a  B', 'c', '', ''], ['1', '2', '1', '4', '5']).tolist() == [False, True, True, False, False]
    M = g.random((937, 937))
    assert np.array_equal(upper(937, lambda lo, hi: M[lo:hi]), M[np.triu_indices(937, 1)].astype(np.float32))
    y, q = g.integers(0, 9, 80), g.integers(0, 12, 80)
    assert abs(scores(table(y, q), np.ones(y.max() + 1))[0] - S.F1(S.count(y, q))) < 1e-9 and b_cubed(y, y) == 1
    X = rows_of(['red fox', 'new fox', 'new fox'], ['red dog', 'red fox', 'cat'], str.split, 1)
    assert np.allclose(np.asarray(X.multiply(X).sum(1)).ravel(), 1) and (X[1] @ X[2].T)[0, 0] > .999
    print('split, copies, tables, scores: checks passed', flush=True)


def main(seed, scale, procs):
    check(); T.check(); N.check(); S.check()
    SECONDS['self-checks'] = time.time() - t0
    say('self-checks')
    rows = stream.load()
    day, story = np.array([r['date'] for r in rows]), np.array([r['story'] for r in rows])
    learn, part, test, left = split(day, story)
    number = np.arange(len(rows))
    trial = scale < 1
    if trial:
        keep = learn[:max(200, int(len(learn) * scale))]          # in order of time: the earliest share of the learning part
        rows, number = [rows[a] for a in keep], number[keep]
        del test, left, part, learn
        day, story = day[keep], story[keep]
        learn, part, test, left = split(day, story)
        print('TRIAL: everything below is made from the learning part only; its later stories play the test', flush=True)
    size = lambda a: np.unique(story[a], return_counts=True)[1]
    P = {f'learn{k + 1}': learn[part == k] for k in range(4)} | {TEST: test, 'base': learn}
    copy = {s: copies([rows[a]['title'] or '' for a in x], [rows[a]['text'] or '' for a in x]) for s, x in P.items()}
    info = {}
    for s, x in P.items():
        z = size(x)
        info[s] = dict(articles=len(x), stories=len(z), largest=int(z.max()), true_pairs=int((z * (z - 1) // 2).sum()), copies=int(copy[s].sum()), first_day=int(day[x].min() // 86400000), last_day=int(day[x].max() // 86400000))
        print(' ', s, info[s], flush=True)
    print('  articles of learning stories left out because they fall into the test time:', left, flush=True)
    SECONDS['loading'] = time.time() - t0
    D = tables(rows, P, procs)
    BAG.update(D=D, seed=seed)
    del rows
    C = {(s, x): c for (s, x), c in spread(try_time, [(s, x) for x in HOURS for s in D if s != TEST], procs)}
    best = {}
    for x in HOURS:
        m = np.mean([C[s, x] for s in D if s != TEST], 0)
        m = (m[:-2] + m[1:-1] + m[2:]) / 3
        best[x] = (float(m.max()), float(S.CUTS[int(m.argmax()) + 1]))
        print(f'  time factor {x} hours: E on the learning part {best[x][0]:.3f} at cut {best[x][1]:.2f}', flush=True)
    hours = max(HOURS, key=lambda x: best[x][0])
    say('time factor chosen:', hours)
    SECONDS['time factor'] = time.time() - t0
    for d in D.values():
        d.update(with_time(d, hours))
        del d['raw'], d['new'], d['gap']
    y, x = D[TEST]['y'], P[TEST]
    keep = dict(row=number[x], story=story[x], day=(day[x] // 86400000))
    R, tasks = {}, list(S.ARMS) + list(NEW_ARMS) + list(range(max(4, int(20 * scale)) if trial else 20))
    out = dict(seed=seed, scale=scale, trial=trial, sets=info, left_out=left, hours=hours, new=BAG['info new'], time_factors={str(k): v for k, v in best.items()})

    def save(**more):
        name = lambda a: a if isinstance(a, str) else f'SHUFFLED {a}'
        np.savez_compressed('ex31-groups.npz', **keep, **{name(a): np.array(r['groups'], np.int32) for a, r in R.items() if 'groups' in r})
        json.dump(dict(out, seconds=SECONDS, arms={name(a): {k: v for k, v in r.items() if k != 'groups'} for a, r in R.items()}, **more), open('ex31.json', 'w'), default=lambda x: x.tolist())
    try:
        for a, r in spread(run_arm, tasks, procs):
            R[a] = r
            say('  arm', a, 'FAILED ' + r['failed'] if 'failed' in r else 'ready', f"in {r['seconds']:.0f} s, memory {r.get('memory', 0):.1f} GB")
            save()
    except Exception as e:                  # a helper process was killed (memory): score what is there and say so
        say('  STOPPED EARLY', type(e).__name__)
    SECONDS['arms'] = time.time() - t0
    lost = [a for a in tasks if a not in R or 'failed' in R[a]]
    R = {a: R[a] for a in tasks if a in R}
    edge = [a for a, r in R.items() if 'groups' in r and not .13 < r['cut'] < .67]
    if edge:
        print('  NOTE: the cut lies at the end of the list for', edge, flush=True)
    result, more = report(R, D[TEST], day[x], copy[TEST], seed)
    SECONDS['all'] = time.time() - t0
    save(scores=result, more=more)
    say('done; seconds at the end of each part', {k: round(v) for k, v in SECONDS.items()})
    if lost:
        sys.exit(f'arms without a result: {lost}')


if __name__ == '__main__':
    main(int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]))
