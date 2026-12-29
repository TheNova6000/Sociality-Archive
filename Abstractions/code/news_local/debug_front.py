"""Debugger for the FRONT half of the news grouping: from the raw article to the likeness of two articles.   debug_front.py
M1 input, M2 each voice alone, M3 how the voices are joined, M4 repair trials. Five USED sets, so every gain is a lead, not proof.
Opens the archive read-only (through groups_prepare). About two and a half minutes, 65 s of them groups_prepare itself. No language model. Writes results/debug/front.json and front.txt (numbers only).

M4, THE TRIALS. Fixed after reading M1 to M3 on these same sets and before any trial was run; all are reported.
  R1  menu text out: article text that begins like the text of 3 or more pages of the same paper is treated as not saved.
  R2  common scale: every voice is replaced by how rare its value is among random pairs, then the equal mean.
  R3  missing text guessed: for a pair without text the text voice is guessed from the other three by a straight line,
      learned without labels on the pairs that have text; so all pairs stand on one scale.
  R4  R1, and an empty excerpt is filled with the start of the article's own saved text (letters and words).
  R5  R1, and the repaired word rule (short stop list, whole numbers, single digits, unseen words kept) in words, first sentences and text.
  R6  R1, R3, R4 and R5 together.
Control for R1: the text of as many random other articles is taken away instead, three draws.
Tried already in M3c, one change at a time: the letter model fitted on headline + excerpt; rarity from all articles; no rounding.
"""
import collections, json, os, pickle, re, sys, tempfile, time, unicodedata
from datetime import datetime
from pathlib import Path
import numpy as np
from scipy.cluster.hierarchy import linkage
from scipy.spatial.distance import squareform
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS as STOP, CountVectorizer, TfidfVectorizer
from sklearn.preprocessing import normalize

A = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(A / 'Abstractor/code/ex30'), str(A.parent / 'pipeline/process')]
import look102 as K
SETS = ('old', 'mid', 'fresh', 'learn1', 'clean3')
VOICES = ('letters', 'words', 'lead', 'text')
CUTS = np.round(np.arange(.10, .72, .02), 2)
EXPECTED = (.716, .747, .654, .698, .704)
CUT = .22
NEWS_WORDS = {'amount', 'back', 'bill', 'bottom', 'call', 'cry', 'fire', 'fill', 'found', 'front', 'full', 'interest', 'mill', 'mine', 'move', 'show', 'side',
              'system', 'top', 'two', 'three', 'four', 'five', 'six', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'fifteen', 'twenty', 'forty', 'fifty', 'sixty', 'hundred', 'third', 'against', 'down', 'off', 'over'}
SHORT_STOP = STOP - NEWS_WORDS
t0 = time.time()
LINES, OUT = [], {}


def put(text=''):
    print(text, flush=True)
    LINES.append(str(text))


def table(name, head, rows):
    """Print a small table and keep it for the json file."""
    put(f'\n{name}')
    cells = [[f'{x:.3f}' if isinstance(x, (float, np.floating)) else str(x) for x in r] for r in [head] + rows]
    wide = [max(len(r[k]) for r in cells) for k in range(len(head))]
    for r in cells:
        put('  ' + '  '.join(x.ljust(w) if k == 0 else x.rjust(w) for k, (x, w) in enumerate(zip(r, wide))))
    OUT[name] = [dict(zip(head, [x.item() if hasattr(x, 'item') else x for x in r])) for r in rows]


# ---------- the word rules ----------
def singular(w):
    w = w[:-2] if w.endswith("'s") else w
    return w[:-1] if len(w) > 4 and w.endswith('s') and not w.endswith(('ss', 'us', 'is')) else w


def old_words(text):
    """The rule of groups_prepare.py."""
    return [singular(w.lower()) for w in re.findall(r"[A-Za-z0-9]+(?:'s)?", text) if w.lower() not in STOP and len(w) > 1]


def new_words(text):
    """The repaired rule: accents folded, U.S. and US kept, 1,324 one number, single digits kept, short stop list."""
    text = ''.join(c for c in unicodedata.normalize('NFKD', text) if not unicodedata.combining(c))
    text = re.sub(r'\b(?:[A-Z]\.){2,}', lambda m: m.group(0).replace('.', '') + ' ', text)
    text = re.sub(r'(?<=\d),(?=\d)', '', text)
    text = re.sub(r'\bUS\b', 'usa', re.sub(r'\bIT\b', 'infotech', text))
    words = re.findall(r"\d+(?:\.\d+)?|[A-Za-z]+(?:'s)?|[A-Za-z0-9]+", text)
    return [singular(w.lower()) for w in words if w.lower() not in SHORT_STOP and (len(w) > 1 or w.isdigit())]


def lost_words(text):
    """What the old rule throws away and the new one keeps, by kind."""
    found = re.findall(r'[A-Za-z]+', text)
    return {'news word on the stop list': {w.lower() for w in found if w.lower() in NEWS_WORDS} | {w for w in found if w in ('US', 'IT')},
            'single digit': set(re.findall(r'(?<![\d.,])\d(?![\d.,]*\d)', text)),
            'number split at comma or point': set(re.findall(r'\d+(?:[.,]\d+)+', text)),
            'word broken at an accent': {w.lower() for w in re.findall(r'\w+', text) if re.search(r'[^\W\d_]', w) and not w.isascii()},
            'dotted initials (U.S.)': set(re.findall(r'\b(?:[A-Z]\.){2,}', text))}


# ---------- faults of one article ----------
def first_two(text):
    return ' '.join(re.split(r'(?<=[.!?])\s+', text or '')[:2])


def headline_share(title, words):
    """Share of the longer headline words that the saved article text holds."""
    long = {w.lower() for w in re.findall(r'[^\W_]+', title) if len(w) > 3}
    return len(long & {p for w in words for p in re.findall(r'[^\W_]+', w)}) / len(long) if long else 1.


def faults(r):
    """Names of the input faults of one article."""
    out, e, f = [], r['excerpt'] or '', r['f']
    words = lambda t: set(re.findall(r'\w+', t.lower()))
    hours = (datetime.fromisoformat(r['seen']) - datetime.fromisoformat(r['pub'])).total_seconds() / 3600
    add = lambda name, yes: out.append(name) if yes else None
    add('no excerpt', not e)
    add('no excerpt, though article text is saved', not e and f)
    add('excerpt only repeats the headline', e and len(words(e) - words(r['title'])) <= 2)
    add('excerpt cut off in the middle', len(e) >= 290 and e[-1] not in '.!?"\'')
    add('markup or entity left in headline or excerpt', re.search(r'&#?\w{2,8};|</?[a-zA-Z]+[ >/]', r['title'] + ' ' + e))
    add('"live" or "updates" in the headline', re.search(r'\blive\b(?=\W*(updates|blog|$|!|:))|live updates', r['title'], re.I))
    add('same excerpt on 3 or more articles', r['same_excerpt'] >= 3)
    add('time later than first seen', hours < -.1)
    add('time over 24 h before first seen', hours > 24)
    add('time is midnight UTC or midnight India', r['pub'][11:19] in ('00:00:00', '18:30:00'))
    add('no article text saved', not f)
    if f:
        add('text begins like 3 or more other pages (menu text)', r['same_start'] >= 3)
        add('text holds under 20% of the headline words', headline_share(r['title'], f['words']) < .2)
        add('text holds under 20% of the headline words, not menu text', r['same_start'] < 3 and headline_share(r['title'], f['words']) < .2)
        add('text under 400 letters', f['length'] < 400)
        s = first_two(f['lead'])
        add('first two sentences run past the saved 300 letters', len(s) >= len(f['lead']) - 1 and f['length'] > 300)
        add('first two sentences stop at an initial or short form', re.search(r'(\b[A-Z]|\b(Rs|Dr|Mr|Mrs|No|St|Lt|Col|Smt|Sri))\.( |$)', s))
    return out


# ---------- vectors ----------
def rows_of(docs, base, analyzer, least=1, unseen=False):
    """TF-IDF rows. Rarity from the base only. unseen=True: a word the base never had counts as rarest instead of being dropped."""
    X = CountVectorizer(analyzer=analyzer).fit_transform(docs).tocsr().astype(np.float32)
    df = np.asarray((X[base] > 0).sum(0)).ravel()
    X = X[:, np.ones(len(df), bool) if unseen else df >= least]
    df = df if unseen else df[df >= least]
    X.data = 1 + np.log(X.data)
    return normalize(X.multiply(np.log((1 + base.sum()) / (1 + df)) + 1).tocsr()).astype(np.float32)


def cosine(X):
    return np.asarray((X @ X.T).todense(), np.float32)


def load():
    """Everything the modules need: rows with their faults, and the voices as they are and in repaired forms."""
    keep = os.environ.get('DEBUG_FRONT_CACHE')  # a scratch folder, for the developer only
    keep = keep and Path(keep) / 'front.pkl'
    if keep and keep.exists():
        return pickle.load(open(keep, 'rb'))
    import groups_prepare as G
    R, F, early = G.R, G.F, G.early
    where = {s: G.rows(s) for s in SETS}
    start = {u: f['lead'][:60] for u, f in F.items()}
    source = {r['url']: r['source'] for r in R}
    starts = collections.Counter((source[u], x) for u, x in start.items())
    excerpts = collections.Counter((r['source'], r['excerpt']) for r in R if r['excerpt'])
    menu = {u for u, x in start.items() if starts[source[u], x] >= 3}

    def row(a):
        r, u = R[a], R[a]['url']
        f = F.get(u)
        return dict(url=u, source=r['source'], title=r['title'], excerpt=r['excerpt'] or '', pub=r['published'], seen=r['first_seen'],
                    f=f and {k: f[k] for k in ('length', 'lead', 'words')}, same_excerpt=excerpts[r['source'], r['excerpt']], same_start=starts[source[u], start.get(u)],
                    unseen={c for c in G.W[a] if G.df[c] == 0})
    D = {s: dict(rows=[row(a) for a in r], y=np.unique(y, return_inverse=True)[1]) for s, (r, y) in where.items()}

    good = {u: f for u, f in F.items() if u not in menu}
    lead = lambda r, F: first_two(F[r['url']]['lead'] if r['url'] in F and F[r['url']]['lead'] else r['excerpt'])
    filled = lambda r: r['excerpt'] or (good[r['url']]['lead'] if r['url'] in good else '')
    head = [f"{r['title']}. {r['excerpt'] or ''}" for r in R]
    fill = [f"{r['title']}. {filled(r)}" for r in R]
    lead_old = [f"{r['title']}. {lead(r, F)}" for r in R]
    lead_new = [f"{r['title']}. {lead(r, good)}" for r in R]
    letters = TfidfVectorizer(analyzer='char_wb', ngram_range=(3, 5)).build_analyzer()
    every = np.ones(len(R), bool)
    V = {'letters': None, 'words': rows_of(head, early, old_words), 'lead': None, 'text': None,
         'letters, fitted on headline + excerpt': rows_of(head, early, letters),
         'letters, empty excerpt filled': None,
         'words, rarity from all articles': rows_of(head, every, old_words),
         'words, empty excerpt filled': rows_of(fill, early, old_words),
         'words, new rule': rows_of(head, early, new_words, unseen=True),
         'words, filled and new rule': rows_of(fill, early, new_words, unseen=True),
         'words, old rule but unseen words kept': rows_of(head, early, old_words, unseen=True),
         'lead, new rule': rows_of(lead_new, early, new_words, unseen=True),
         'lead, no menu text': None, 'lead, no saved text': None}
    V['letters'] = G.let.transform([f"{r['title']} {r['excerpt'] or ''}" for r in R])
    V['letters, empty excerpt filled'] = G.let.transform([f"{r['title']} {filled(r)}" for r in R])
    V['lead'] = G.lv.transform(lead_old)
    V['lead, no menu text'] = G.lv.transform(lead_new)
    V['lead, no saved text'] = G.lv.transform([f"{r['title']}. {first_two(r['excerpt'])}" for r in R])
    urls = G.urls
    parts = lambda f: [q for w, n in f['words'].items() for q in new_words(w) for _ in range(min(n, 50))]
    text_new = rows_of([parts(F[u]) for u in urls], G.old, lambda x: x, unseen=True)
    for s, (r, y) in where.items():
        S = D[s]['S'] = {k: cosine(x[r]) for k, x in V.items() if x is not None}
        w = np.array([G.has.get(R[a]['url'], -1) for a in r])
        clean_text = np.array([R[a]['url'] in good for a in r])
        n = len(r)
        for name, X, have in (('text', G.TX, w >= 0), ('text, new rule', text_new, (w >= 0) & clean_text)):
            T = np.zeros((n, n), np.float32)
            T[np.ix_(have, have)] = cosine(X[w[have]])
            S[name], D[s]['has ' + name] = T, have
    if keep:
        pickle.dump(D, open(keep, 'wb'), protocol=5)
    return D


# ---------- the judge ----------
def fade(h):
    return np.exp(-abs(h[:, None] - h[None]) / 48).astype(np.float32)


def groups(M):
    D = 1 - np.clip((M + M.T) / 2, 0, 1)
    np.fill_diagonal(D, 0)
    t = linkage(squareform(D, checks=False), 'average')
    return {float(c): K.cut(t, c) for c in CUTS}


def choose(curves):
    """The cut with the best mean of three neighbouring cuts."""
    m = np.mean(curves, 0)
    return float(CUTS[int(((m[:-2] + m[1:-1] + m[2:]) / 3).argmax()) + 1])


def count(s, g):
    """Right pairs, joined pairs, true pairs. The same numbers as K.count, faster."""
    y, pairs = K.S[s]['y'], lambda x: int((x * (x - 1) // 2).sum())
    return np.array([pairs(np.unique(y * (g.max() + 1) + g, return_counts=True)[1]), pairs(np.bincount(g)), K.S[s]['true']])


def judge(likes):
    """likes: {set: table}. Every set gets the cut chosen on the other four."""
    G = {s: groups(likes[s]) for s in SETS}
    C = {s: [count(s, G[s][float(c)]) for c in CUTS] for s in SETS}
    curve = {s: [K.f1(c) for c in C[s]] for s in SETS}
    cut = {s: choose([curve[q] for q in SETS if q != s]) for s in SETS}
    got = {s: count(s, G[s][cut[s]]) for s in SETS}
    return dict(each=[float(K.f1(got[s])) for s in SETS], all=float(K.f1(sum(got.values()))), cut=cut, groups={s: G[s][cut[s]] for s in SETS}, count=sum(got.values()),
                best=float(K.f1(sum(C[s][int(np.argmax(curve[s]))] for s in SETS))))


def resample(y, g):
    """What a redraw of the events needs: right pairs per event, joined pairs between events, true pairs per event."""
    m = np.zeros((y.max() + 1, g.max() + 1), np.float32)
    np.add.at(m, (y, g), 1)
    two = lambda x: x * (x - 1) / 2
    return two(m).sum(1), np.triu(m @ m.T, 1), two(np.bincount(y))


def interval(D, a, b, draws=200):
    """95% interval of F1(a) - F1(b), events drawn anew."""
    P = [{s: resample(D[s]['y'], x['groups'][s]) for s in SETS} for x in (a, b)]
    g, out = np.random.default_rng(104), []
    for _ in range(draws):
        w = {s: np.bincount(g.integers(0, len(P[0][s][0]), len(P[0][s][0])), minlength=len(P[0][s][0])).astype(np.float32) for s in SETS}
        f = []
        for p in P:
            c = sum(np.array([w[s] @ p[s][0], w[s] @ p[s][0] + w[s] @ p[s][1] @ w[s], w[s] @ p[s][2]]) for s in SETS)
            f.append(K.f1(c))
        out.append(f[0] - f[1])
    return np.quantile(out, [.025, .975])


def ap(value, same):
    """Average precision: how well the order puts true pairs first. Equal values count as one step."""
    o = np.argsort(-value, kind='stable')
    v, s = value[o], same[o]
    end = np.r_[np.flatnonzero(np.diff(v)), len(v) - 1]
    right = np.cumsum(s)[end]
    return float((np.diff(np.r_[0, right]) * right / (end + 1)).sum() / max(s.sum(), 1))


def nearest_rank(M, y):
    """For every article with a partner: the place of its nearest partner (ties count against it)."""
    M = M.copy()
    np.fill_diagonal(M, -1)
    same = y[:, None] == y[None]
    np.fill_diagonal(same, False)
    best = np.where(same, M, -1).max(1)
    return (1 + ((M >= best[:, None]) & ~same).sum(1) - (best <= -1))[same.any(1)]


def near(M, k):
    """Table: b is among the k nearest of a, or a among those of b. Zero likeness is never near."""
    M = M.copy()
    np.fill_diagonal(M, 0)
    top = np.argpartition(-M, k, 1)[:, :k]
    N = np.zeros(M.shape, bool)
    N[np.arange(len(M))[:, None], top] = True
    N &= M > 0
    return N | N.T


def scale(value, strangers):
    """Common scale: how rare is this value among strangers? 0 = ordinary, 1 = one in a million or rarer."""
    above = 1 - np.searchsorted(strangers, value, 'left') / (len(strangers) + 1)
    return (-np.log10(np.maximum(above, 1e-6)) / 6).astype(np.float32)


def mean_voice(D, s, use=VOICES, has='has text', only_likely=False):
    """Equal mean of the voices; the last one counts only where both articles have text."""
    S, h = D[s]['S'], D[s][has]
    both = h[:, None] & h[None]
    V = [S[k] for k in use]
    if only_likely:
        ok = np.maximum.reduce(V) >= .10
        V = [np.where(ok, np.rint(np.clip(v, 0, 1) * 250) / 250, 0) for v in V]
    return (sum(V[:3]) + V[3] * both) / (3 + both)


def flat(D, get):
    """The upper half of a table, all five sets in one row."""
    return np.concatenate([get(s)[np.triu_indices(len(D[s]['y']), 1)] for s in SETS])


# ---------- self-check ----------
def selfcheck():
    from sklearn.metrics import average_precision_score
    g = np.random.default_rng(0)
    v, s = np.round(g.random(500), 2), g.random(500) < .1
    assert abs(ap(v, s) - average_precision_score(s, v)) < 1e-9
    M = np.array([[0, .9, .1, .2], [.9, 0, .3, .1], [.1, .3, 0, .8], [.2, .1, .8, 0]])
    assert nearest_rank(M, np.array([0, 0, 1, 1])).tolist() == [1, 1, 1, 1] and nearest_rank(M, np.array([0, 1, 0, 1])).tolist() == [3, 3, 3, 3]
    assert near(M, 1).sum() == 4 and near(M, 1)[0, 1] and not near(M, 1)[0, 2]
    x = scale(np.array([0., .5, 2.]), np.sort(g.random(999)))
    assert x[0] == 0 and abs(x[1] * 6 - .301) < .05 and abs(x[2] * 6 - 3) < .01
    y = np.repeat(np.arange(6), 5)
    p = groups((y[:, None] == y[None]) * .9)[.3]
    assert ((p[:, None] == p[None]) == (y[:, None] == y[None])).all()
    q = g.integers(0, 4, 30)
    r = resample(y, q)
    i, j = np.triu_indices(30, 1)
    assert r[0].sum() == ((y[i] == y[j]) & (q[i] == q[j])).sum() and r[0].sum() + r[1].sum() == (q[i] == q[j]).sum()
    docs = ['fire kills five', 'fire in mill', 'court order court', 'zebra court']
    b = np.array([1, 1, 1, 0], bool)
    want = TfidfVectorizer(sublinear_tf=True).fit(docs[:3]).transform(docs).toarray()
    assert np.allclose(np.sort(rows_of(docs, b, str.split).toarray()), np.sort(want), atol=1e-6)
    assert rows_of(docs, b, str.split, unseen=True).shape[1] == want.shape[1] + 1
    assert new_words("US bill: 1,324 killed, 5 hurt in café fire, U.S. says") == ['usa', 'bill', '1324', 'killed', '5', 'hurt', 'cafe', 'fire', 'usa', 'says']
    assert old_words('US bill: 1,324 killed, 5 hurt in fire') == ['324', 'killed', 'hurt']
    ok = dict(title='Court orders demolition of illegal tower', excerpt='The judge gave the builder two weeks to act.', pub='2026-12-22T05:10:09+00:00', seen='2026-12-22T06:00:00+00:00', same_excerpt=1, same_start=1,
              f=dict(length=900, lead='The court ordered the demolition of the tower. It is illegal. More follows here for the reader.', words=dict.fromkeys('the court orders demolition of illegal tower'.split(), 1)))
    assert faults(ok) == [], faults(ok)
    plant = {'text holds under 20% of the headline words': dict(f=dict(ok['f'], words={'cricket': 3})), 'text begins like 3 or more other pages (menu text)': dict(same_start=4), 'time later than first seen': dict(pub='2026-12-22T09:00:00+00:00'),
             'markup or entity left in headline or excerpt': dict(excerpt='Tom &amp; Jerry were there again on Monday night'), 'no excerpt': dict(excerpt=''), 'time over 24 h before first seen': dict(pub='2026-12-20T09:00:00+00:00')}
    for name, change in plant.items():
        assert name in faults(ok | change), name
    put(f'self-check passed; {len(plant)} planted faults all found, none in the sound article')


# ---------- M1 ----------
def outcome(D, E):
    """Per pair of all sets: true, joined by EQUAL."""
    same = flat(D, lambda s: D[s]['y'][:, None] == D[s]['y'][None])
    joined = flat(D, lambda s: E['groups'][s][:, None] == E['groups'][s][None])
    return same, joined


def cost(name, mask, same, joined, articles):
    t, w = same & mask, joined & ~same & mask
    miss = (t & ~joined).sum()
    return [name, articles, int(t.sum()), int(miss), float(miss / max(t.sum(), 1)), int(w.sum())]


def m1(D, same, joined):
    HEAD = ['fault', 'articles', 'true pairs', 'missed', 'miss rate', 'wrong joins']
    L = {s: [faults(r) for r in D[s]['rows']] for s in SETS}
    names = [n for n, _ in collections.Counter(x for s in SETS for f in L[s] for x in f).most_common()]
    rows = [cost('(all articles)', same | True, same, joined, sum(len(L[s]) for s in SETS))]
    for n in names:
        has = {s: np.array([n in f for f in L[s]]) for s in SETS}
        rows.append(cost(n, flat(D, lambda s: has[s][:, None] | has[s][None]), same, joined, int(sum(h.sum() for h in has.values()))))
    table('M1a faults of the input (a pair counts when one of its two articles has the fault)', HEAD, rows)
    menu = [(s, r['source'], y) for s in SETS for r, y in zip(D[s]['rows'], D[s]['y']) if r['same_start'] >= 3]
    put('  menu text by paper: %s | by set: %s | events touched: %d' % (dict(collections.Counter(p for _, p, _ in menu)), dict(collections.Counter(s for s, _, _ in menu)), len({(s, y) for s, _, y in menu})))
    text = lambda r: r['title'] + '. ' + r['excerpt']
    lost = {s: [lost_words(text(r)) | {'word the frozen base never saw': r['unseen']} for r in D[s]['rows']] for s in SETS}
    rows = []
    for n in lost['old'][0]:
        def shared(s):
            voc = {w: k for k, w in enumerate({w for x in lost[s] for w in x[n]})}
            B = np.zeros((len(lost[s]), len(voc) + 1), np.float32)
            for a, x in enumerate(lost[s]):
                B[a, [voc[w] for w in x[n]]] = 1
            return B @ B.T > 0
        m = flat(D, shared)
        rows.append(cost(n, m, same, joined, sum(bool(x[n]) for s in SETS for x in lost[s])) + [float((m & same).sum() / same.sum() / max((m & ~same).sum() / (~same).sum(), 1e-9))])
    table('M1b words thrown away (a pair counts when BOTH articles hold the same lost word)', HEAD + ['odds for one event'], rows)


# ---------- M2 ----------
def from_npz(Q, s, column):
    n = len(Q[s]['y'])
    M = np.zeros((n, n), np.float32)
    M[Q[s]['i'], Q[s]['j']] = Q[s]['C'][:, K.COL.index(column)] / 250
    return np.maximum(M, M.T)


def m2(D, Q, T, same, joined):
    """Voices faded by time, exactly as in the system."""
    get = {v: {s: D[s]['S'][v] * T[s] for s in SETS} for v in VOICES}
    get |= {c: {s: from_npz(Q, s, c) * T[s] for s in SETS} for c in ('names', 'numbers', 'map', 'glove')}
    get['MEAN'] = {s: mean_voice(D, s) * T[s] for s in SETS}
    rows, V = [], {}
    for v, M in get.items():
        rank = np.concatenate([nearest_rank(M[s], D[s]['y']) for s in SETS])
        V[v] = flat(D, lambda s: M[s])
        rows.append([v, ap(V[v], same), ap(flat(D, lambda s: M[s] / T[s]), same)] + [float((rank <= k).mean()) for k in (1, 3, 10)] + [judge(M)['all']])
    table('M2a each voice alone (share of articles with a partner whose partner is nearest, in 3, in 10)', ['voice', 'order AP', 'AP without time', 'nearest', 'in 3', 'in 10', 'groups F1'], rows)
    N = {v: {s: near(get[v][s], 10) for s in SETS} for v in VOICES + ('MEAN',)}
    any_ = {s: np.logical_or.reduce([N[v][s] for v in VOICES]) for s in SETS}
    size = sum(x.sum() for x in any_.values())
    k = next(k for k in range(10, 80) if sum(near(get['MEAN'][s], k).sum() for s in SETS) >= size)
    wide = flat(D, lambda s: near(get['MEAN'][s], k))
    a, m = flat(D, lambda s: any_[s]), flat(D, lambda s: N['MEAN'][s])
    n = int(same.sum())
    rows = [['near in at least one voice (10 nearest)', int((a & same).sum())], ['near in the mean (10 nearest)', int((m & same).sum())], ['near in a voice, not in the mean', int((a & ~m & same).sum())],
            [f'near in the mean, list made as long as the union ({k} nearest)', int((wide & same).sum())], ['near in a voice, not in that longer list', int((a & ~wide & same).sum())], ['near in no voice', int((~a & same).sum())]]
    table(f'M2b is the answer inside? of {n} true pairs', ['true pairs', 'number'], rows)
    share = float((V['MEAN'][~same] >= CUT).mean())
    level = {v: float(np.quantile(V[v][~same], 1 - share)) for v in VOICES}
    loud = np.logical_or.reduce([V[v] >= level[v] for v in VOICES])
    over, miss, wrong = V['MEAN'] >= CUT, same & ~joined, joined & ~same
    rows = [['the mean is over the cut: lost by the tree', int((miss & over).sum()), int((wrong & over).sum())],
            ['mean under the cut, a voice is over its own level', int((miss & ~over & loud).sum()), int((wrong & ~over & loud).sum())],
            ['no voice over its level', int((miss & ~over & ~loud).sum()), int((wrong & ~over & ~loud).sum())], ['all', int(miss.sum()), int(wrong.sum())]]
    table('M2c where the errors of the groups arise (levels let through as many strangers as the mean at .22: %s)' % ', '.join(f'{v} {x:.2f}' for v, x in level.items()), ['pair', 'true pairs missed', 'wrong pairs joined'], rows)
    table('M2d joining by "any voice over its level" instead of the mean', ['rule', 'right pairs', 'wrong pairs'], [['mean over .22', int((over & same).sum()), int((over & ~same).sum())], ['any voice over its level', int((loud & same).sum()), int((loud & ~same).sum())]])
    rough = np.sort(np.random.default_rng(0).permutation(np.flatnonzero(~same))[:1000000])
    Z = np.stack([scale(V[v], np.sort(V[v][rough])) for v in VOICES])
    table('M2e ceiling with the labels (cheating on purpose: best voice for a true pair, worst for a wrong one)', ['order', 'AP'],
          [['mean as it is', ap(V['MEAN'], same)], ['true pairs only get their best voice', ap(np.where(same, Z.max(0), Z.mean(0)), same)], ['the best voice for everybody, no labels', ap(Z.max(0), same)], ['mean on the common scale, no labels', ap(Z.mean(0), same)], ['best voice for true, worst for wrong', ap(np.where(same, Z.max(0), Z.min(0)), same)]])
    return V


# ---------- M3 ----------
def kinds(D):
    """Names and tables that sort the pairs."""
    both = {s: D[s]['has text'] for s in SETS}
    ex = {s: np.array([bool(r['excerpt']) for r in D[s]['rows']]) for s in SETS}
    size = {s: np.array([len(old_words(r['title'] + '. ' + r['excerpt'])) for r in D[s]['rows']]) for s in SETS}
    two = lambda x, s: x[s][:, None].astype(int) + x[s][None]
    t, e = flat(D, lambda s: two(both, s)), flat(D, lambda s: two(ex, s))
    low = flat(D, lambda s: np.minimum(size[s][:, None], size[s][None]))
    high = flat(D, lambda s: np.maximum(size[s][:, None], size[s][None]))
    return {'all pairs': t >= 0, 'both have text': t == 2, 'text missing': t < 2, 'both have an excerpt': e == 2, 'one has an excerpt': e == 1, 'none has an excerpt': e == 0,
            'both short (under 10 words)': high < 10, 'one short, one long': (low < 10) & (high >= 20), 'both long (20 or more)': low >= 20}


def best_cut(v, same):
    """The cut on single pairs with the best F1."""
    c = np.arange(.08, .7, .01)
    f = [2 * (same & (v >= x)).sum() / max((v >= x).sum() + same.sum(), 1) for x in c]
    return float(c[int(np.argmax(f))]), float(max(f))


def m3(D, V, T, E, same, joined):
    rows = []
    for v in VOICES + ('MEAN',):
        x = V[v] if v != 'text' else V[v][kinds(D)['both have text']]
        s = same if v != 'text' else same[kinds(D)['both have text']]
        rows.append([v, float(x[~s].mean()), float(np.quantile(x[~s], .999)), *[float(q) for q in np.quantile(x[s], [.25, .5, .75])], float(((x >= CUT) & s).sum() / s.sum()), int(((x >= CUT) & ~s).sum())])
    table('M3a scales of the voices (text: only where both have it)', ['voice', 'strangers mean', 'strangers 99.9%', 'true 25%', 'true 50%', 'true 75%', 'true over .22', 'strangers over .22'], rows)
    rows, m = [], V['MEAN']
    for n, k in kinds(D).items():
        c, f = best_cut(m[k], same[k])
        miss, wrong = (same & ~joined & k).sum(), (joined & ~same & k).sum()
        rows.append([n, int((same & k).sum()), float(np.median(m[k & same])), float(np.quantile(m[k & ~same], .999)), c, f, float(2 * (same & k & (m >= CUT)).sum() / ((k & (m >= CUT)).sum() + (same & k).sum())), int(miss), int(wrong)])
    table('M3b one cut for unlike kinds of pairs (single pairs; missed and wrong are of the groups)', ['kind', 'true pairs', 'true middle', 'strangers 99.9%', 'own best cut', 'F1 there', 'F1 at .22', 'missed', 'wrong'], rows)
    swap = lambda k, new: tuple(new if v == k else v for v in VOICES)
    tests = {'list cut .10 and rounding, as built': dict(only_likely=True), 'EQUAL (no list cut, no rounding)': {},
             'letters fitted on headline + excerpt': dict(use=swap('letters', 'letters, fitted on headline + excerpt')), 'words: rarity from all articles': dict(use=swap('words', 'words, rarity from all articles')),
             'words: unseen words kept': dict(use=swap('words', 'words, old rule but unseen words kept')), 'words: new rule': dict(use=swap('words', 'words, new rule')),
             'lead: menu text removed': dict(use=swap('lead', 'lead, no menu text')), 'text: new rule, no menu text': dict(use=swap('text', 'text, new rule'), has='has text, new rule')}
    rows, k = [], kinds(D)['both have text']
    for n, o in tests.items():
        M = {s: mean_voice(D, s, **o) * T[s] for s in SETS}
        x, r = flat(D, lambda s: M[s]), judge(M)
        rows.append([n, ap(x, same), ap(x[k], same[k]), ap(x[~k], same[~k]), r['all'], r['all'] - E['all'], r['best']])
    table('M3c one change at a time', ['change', 'AP', 'AP both text', 'AP text missing', 'groups F1', 'against EQUAL', 'F1 with best cut per set'], rows)


def fill_line(D, V_of, has):
    """Line text = a + b * mean of the other three, from pairs with text and some likeness. No labels."""
    x, z = [], []
    for s in SETS:
        k = np.triu(D[s][has][:, None] & D[s][has][None], 1)
        three = sum(V_of(s)[:3]) / 3
        k &= three >= .10
        x.append(three[k])
        z.append(V_of(s)[3][k])
    b, a = np.polyfit(np.concatenate(x), np.concatenate(z), 1)
    return float(a), float(b)


def with_guess(D, s, V, has, line):
    """Mean of four voices for every pair; where text is missing the line gives its value."""
    both, three = D[s][has][:, None] & D[s][has][None], sum(V[:3]) / 3
    guess = np.where(three >= .10, np.clip(line[0] + line[1] * three, 0, 1), three)
    return (3 * three + np.where(both, V[3], guess)) / 4


def rare_mean(D):
    """R2: every voice on the common scale of random pairs, then the equal mean."""
    g, edge = np.random.default_rng(0), {}
    for v in VOICES:
        x = np.concatenate([(D[s]['S'][v] if v != 'text' else D[s]['S'][v][np.ix_(D[s]['has text'], D[s]['has text'])])[np.triu_indices(len(D[s]['y']) if v != 'text' else int(D[s]['has text'].sum()), 1)] for s in SETS])
        edge[v] = np.sort(g.choice(x, min(len(x), 1000000), False))
    out = {}
    for s in SETS:
        both = D[s]['has text'][:, None] & D[s]['has text'][None]
        Z = [scale(D[s]['S'][v], edge[v]) for v in VOICES]
        out[s] = (sum(Z[:3]) + Z[3] * both) / (3 + both)
    return out


def without_text(D, s, gone):
    """The equal mean when some articles lose their text (their first sentences fall back too)."""
    V = [D[s]['S'][v] for v in VOICES]
    both = D[s]['has text'] & ~gone
    both = both[:, None] & both[None]
    lead = np.where(gone[:, None] | gone[None], D[s]['S']['lead, no saved text'], V[2])
    return (V[0] + V[1] + lead + V[3] * both) / (3 + both)


def who_carries(D, T, base):
    """Looked at AFTER the trials: which papers' pages carry the gain of R1?"""
    rows = []
    for name, papers in (('thehindu, france24: menu text or a video notice', ('thehindu', 'france24')), ('livemint, independent: a notice before the real text', ('livemint', 'independent')), ('telanganatoday, skysports: false alarm, real text', ('telanganatoday', 'skysports'))):
        M, n = {}, 0
        for s in SETS:
            gone = np.array([r['same_start'] >= 3 and r['source'] in papers for r in D[s]['rows']]) & D[s]['has text']
            M[s], n = without_text(D, s, gone) * T[s], n + int(gone.sum())
        r = judge(M)
        rows.append([name, n, r['all'], r['all'] - base['all'], int(r['count'][2] - r['count'][0]), int(r['count'][1] - r['count'][0])])
    table('M4b who carries R1 (looked at afterwards, not a trial)', ['pages taken out', 'articles', 'together', 'to not rounded', 'missed', 'wrong'], rows)


def show_trials(D, T, E, same):
    """M4: the list in the docstring, all of them, the same honest judge."""
    text, new = 'has text', 'has text, new rule'
    use = {'R1': ('letters', 'words', 'lead, no menu text', 'text'), 'R4': ('letters, empty excerpt filled', 'words, empty excerpt filled', 'lead, no menu text', 'text'),
           'R5': ('letters', 'words, new rule', 'lead, new rule', 'text, new rule'), 'R6': ('letters, empty excerpt filled', 'words, filled and new rule', 'lead, new rule', 'text, new rule')}
    voices = lambda names: lambda s: [D[s]['S'][v] for v in names]
    line, line6 = fill_line(D, voices(VOICES), text), fill_line(D, voices(use['R6']), new)
    put('\nR3 line: text = %.3f + %.2f * mean of the other three; R6: %.3f + %.2f' % (line + line6))
    L = {'EQUAL, not rounded': {s: mean_voice(D, s) for s in SETS}, 'R1 menu text out': {s: mean_voice(D, s, use['R1'], new) for s in SETS}, 'R2 common scale': rare_mean(D),
         'R3 missing text guessed': {s: with_guess(D, s, voices(VOICES)(s), text, line) for s in SETS}, 'R4 R1 + empty excerpts filled': {s: mean_voice(D, s, use['R4'], new) for s in SETS},
         'R5 R1 + new word rule': {s: mean_voice(D, s, use['R5'], new) for s in SETS}, 'R6 R1 + R3 + R4 + R5': {s: with_guess(D, s, voices(use['R6'])(s), new, line6) for s in SETS}}
    g = np.random.default_rng(1)
    for k in range(3):
        gone = {}
        for s in SETS:
            sound, n = np.flatnonzero(D[s][new]), int((D[s][text] & ~D[s][new]).sum())
            gone[s] = np.zeros(len(D[s]['y']), bool)
            gone[s][g.choice(sound, n, False)] = True
        L[f'control {k + 1}: random texts out'] = {s: without_text(D, s, gone[s]) for s in SETS}
    base, rows = None, [['EQUAL as saved', '', *E['each'], E['all'], '', '', '', E['best'], int(E['count'][2] - E['count'][0]), int(E['count'][1] - E['count'][0])]]
    for n, M in L.items():
        M = {s: (M[s] * T[s]).astype(np.float32) for s in SETS}
        r = judge(M)
        base = base or r
        lo, hi = interval(D, r, base) if r is not base else (0., 0.)
        rows.append([n, ap(flat(D, lambda s: M[s]), same), *r['each'], r['all'], r['all'] - E['all'], r['all'] - base['all'], f'{lo:+.3f} to {hi:+.3f}', r['best'], int(r['count'][2] - r['count'][0]), int(r['count'][1] - r['count'][0])])
    table('M4 repair trials (cut from the other four sets; range = 95% against EQUAL not rounded)', ['trial', 'AP', *SETS, 'together', 'to saved', 'to not rounded', 'range', 'best cut', 'missed', 'wrong'], rows)
    who_carries(D, T, base)


def main():
    put('FRONT DEBUGGER, five used sets: gains are leads, not proof')
    selfcheck()
    D = load()
    put(f'loaded, {time.time() - t0:.0f} s')
    Q = {s: dict(np.load(A / f'results/groups/{s}.npz')) for s in SETS}
    K.load(Q)
    for s in SETS:
        assert (D[s]['y'] == Q[s]['y']).all(), s
    T = {s: fade(Q[s]['h'].astype(np.float64)) for s in SETS}
    saved = {}
    for s in SETS:
        both = from_npz(Q, s, 'both')
        saved[s] = sum(from_npz(Q, s, v) for v in VOICES[:3]) + from_npz(Q, s, 'text') * both
        saved[s] = saved[s] / (3 + both) * T[s]
        put('  %s: largest gap between the saved numbers and mine %s' % (s, ', '.join('%s %.4f' % (v, abs(np.triu(np.where(from_npz(Q, s, v) > 0, from_npz(Q, s, v) - D[s]['S'][v], 0), 1)).max()) for v in VOICES)))
        k = both.any(1)
        put(f"  {s}: {int(D[s]['has text'].sum())} articles have text now, {int((D[s]['has text'] & ~k).sum())} of them had none when the numbers were saved")
    E = judge(saved)
    assert all((count(s, E['groups'][s]) == K.count(s, E['groups'][s])).all() for s in SETS)
    put('EQUAL again: together %.3f | %s | cuts %s' % (E['all'], ' '.join(f'{x:.3f}' for x in E['each']), list(E['cut'].values())))
    assert abs(E['all'] - .700) < .0006 and np.allclose(E['each'], EXPECTED, atol=.0006), 'EQUAL does not come out as known: stop'
    now = judge({s: mean_voice(D, s) * T[s] for s in SETS})
    put('EQUAL with the text saved until today, not rounded: together %.3f. M1 to M3 describe this one.' % now['all'])
    same, joined = outcome(D, now)
    m1(D, same, joined)
    V = m2(D, Q, T, same, joined)
    m3(D, V, T, now, same, joined)
    show_trials(D, T, E, same)
    out = A / 'results/debug'
    out.mkdir(exist_ok=True)
    put(f'\ndone in {time.time() - t0:.0f} s')
    (out / 'front.txt').write_text('\n'.join(LINES) + '\n', encoding='utf-8')
    (out / 'front.json').write_text(json.dumps(OUT, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
