"""look102, step 1, on the laptop: every set as numbers for the judge of groups. Card C65.   groups_prepare.py [set ...]
FROZEN BASE: word rarities, the letter model and the body map come only from articles published before 2026-12-24 14:00 UTC, the start of the clean test.
Per likely pair (letters, words, text, first sentences or body map of .10 or more, map .55): letters, words, names, numbers, glove, text, first sentences, both have text, same paper, map. Per article: word numbers with rarity and kind (0 word, 1 name, 2 number), hours, paper number, event.
BODY MAP: ridge from the words of headline and excerpt to 200 directions of the words of the body, their mean taken away; learned without labels on our own articles with saved text, five folds, no article is mapped by a model that has seen its body. An article is its own body where text is saved, else the mapped headline.
Label corrections of the audit that I share are made here in memory (old: 4, mid: 1, fresh: 1); the label files stay.
Writes results/groups/<set>.npz; nothing with words."""
import collections, json, re, sqlite3, sys, time
from datetime import datetime
import numpy as np
import news_prepare as N, clean, events, textdata, pairs_prepare as PP, bay_tagger as B
from bay_prepare import one
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction import DictVectorizer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS as STOP, TfidfTransformer, TfidfVectorizer
from sklearn.linear_model import Ridge
from sklearn.preprocessing import normalize
START = '2026-12-24T14:00'; A = N.CODE.parent; SAME = {'old': [(26, 386), (22, 74), (184, 204), (9, 127)], 'mid': [(73, 80)], 'fresh': [(198, 230)]}; t0 = time.time(); say = lambda *a: print(*a, f'{time.time() - t0:.0f} s', flush=True)
db = sqlite3.connect(f"file:{(N.MAIN / 'data/archive.db').as_posix()}?mode=ro", uri=True); db.row_factory = sqlite3.Row; raw = {r['url']: dict(r) for r in db.execute('SELECT * FROM articles')}; db.close(); raw |= {r['url']: r for r in json.loads((A / 'results/news-server/articles-2026-12-24.json').read_text('utf-8')) if r['url'] not in raw}; R = [r for r in clean.clean(list(raw.values())) if not r['reason'] and r['published'] and r['published'] < '2026-12-25']; R.sort(key=lambda r: r['published']); at = {r['url']: i for i, r in enumerate(R)}; early = np.array([r['published'] < START for r in R]); full = [f"{r['title']}. {r['excerpt'] or ''}" for r in R]
W = [[one(w) for w in re.findall(r"[A-Za-z0-9]+(?:'s)?", t) if w.lower() not in STOP and len(w) > 1] for t in full]; df = collections.Counter(c for w, e in zip(W, early) if e for c in set(w)); M = int(early.sum()); idf = lambda c: float(np.log((M + 1) / (df[c] + 1))); say(len(R), 'articles, base', M)
base = [full[i] for i in np.flatnonzero(early)]; let = events.make_vectorizer('letters').fit([R[i]['title'] for i in np.flatnonzero(early)]); wv = TfidfVectorizer(tokenizer=lambda t: [one(w) for w in re.findall(r"[A-Za-z0-9]+(?:'s)?", t) if w.lower() not in STOP and len(w) > 1], lowercase=False, token_pattern=None, sublinear_tf=True).fit(base); lv = TfidfVectorizer(stop_words='english', sublinear_tf=True).fit(base); F = {}
for p in (None, 'news-text/text.db', 'news-text2/text2.db', 'news-server/text3.db'):
    if p is None: F |= textdata.load(at)
    elif (A / 'results' / p).exists(): F |= textdata.load(at, A / 'results' / p)
F = {u: f for u, f in F.items() if f['words']}; urls = sorted(F, key=at.get); has = {u: k for k, u in enumerate(urls)}; old = np.array([early[at[u]] for u in urls]); dv = DictVectorizer(dtype=np.float32); X = dv.fit_transform({w: c for w, c in F[u]['words'].items() if w not in STOP} for u in urls).tocsr(); X = X[:, np.asarray((X[old] > 0).sum(0)).ravel() >= 2]; TX = normalize(TfidfTransformer(sublinear_tf=True).fit(X[old]).transform(X)); say(len(urls), 'with text, of them in the base', int(old.sum()))
sv = TruncatedSVD(200, random_state=0).fit(TX[old]); body = normalize(sv.transform(TX)); body = normalize(body - body[old].mean(0)); head = wv.transform([full[at[u]] for u in urls]); fold = np.random.default_rng(65).integers(0, 5, len(urls)); model = {k: Ridge(alpha=3., solver='sparse_cg').fit(head[old & (fold != k)], body[old & (fold != k)]) for k in range(5)}; every = Ridge(alpha=3., solver='sparse_cg').fit(head[old], body[old]); q = np.flatnonzero(old)[:1500]; g = np.vstack([model[fold[k]].predict(head[k]) for k in q]); own = (normalize(g) @ body[q].T); say('body map: a headline finds its own body first among %d: %.0f%%, in the first ten %.0f%%' % (len(q), 100 * np.mean(own.argmax(1) == np.arange(len(q))), 100 * np.mean((own >= np.diag(own)[:, None]).sum(1) <= 10)))
Z = np.load(A / 'results/glove/kaggle-glove-small.npz'); gl = {x: i for i, x in enumerate(Z['words'].tolist())}; G = Z['vectors'].astype(np.float32); G /= np.linalg.norm(G, axis=1, keepdims=True)
def gmean(i): w = [c for c in set(W[i]) if c in gl]; return np.mean([G[gl[c]] * (.001 / (.001 + df[c] / M)) for c in w], 0) if w else np.zeros(G.shape[1], np.float32)
centre = np.mean([gmean(i) for i in np.random.default_rng(0).choice(np.flatnonzero(early), 4000, False)], 0); tag = B.load(); papers = {s: k for k, s in enumerate(sorted({r['source'] for r in R}))}; vote = collections.defaultdict(lambda: [0, 0])
for i in np.random.default_rng(1).choice(np.flatnonzero(early), 9000, False):
    w = B.tokens(full[i])
    for x, t in zip(w, tag.tag(w) if w else []): vote[one(x)][t == 'PROPN'] += 1
say('name list from 9,000 articles of the base')
def rows(s):
    if s in PP.SETS:
        f, key = PP.SETS[s]; L = sorted((r for r in json.loads(f.read_text('utf-8')) if r['url'] in at), key=lambda r: R[at[r['url']]]['published']); y = [r[key] for r in L]
        for a, b in SAME[s]: y = [y[a] if v == y[b] else v for v in y]
        return [at[r['url']] for r in L], y
    L = [r for r in json.loads((A / f'results/news-{s}/labels.json').read_text('utf-8')) if r['url'] in at]; return [at[r['url']] for r in L], [r['event'] for r in L]
def make(s):
    r, y = rows(s); n = len(r); cos = lambda Q: np.asarray((Q @ Q.T).todense(), np.float32); S = [cos(let.transform([f"{R[a]['title']} {R[a]['excerpt'] or ''}" for a in r])), cos(wv.transform([full[a] for a in r]))]; w = np.array([has.get(R[a]['url'], -1) for a in r]); kt = w >= 0; T = np.zeros((n, n), np.float32); T[np.ix_(kt, kt)] = cos(TX[w[kt]]); both = kt[:, None] & kt[None]; first = lambda u, x: ' '.join(re.split(r'(?<=[.!?])\s+', (F[u]['lead'] if u in F and F[u]['lead'] else x or ''))[:2]); Le = cos(lv.transform([f"{R[a]['title']}. {first(R[a]['url'], R[a]['excerpt'])}" for a in r])); V = normalize(np.vstack([body[k] if k >= 0 else every.predict(wv.transform([full[a]]))[0] for a, k in zip(r, w)])); mp = np.clip(V @ V.T, 0, 1).astype(np.float32); i, j = np.triu_indices(n, 1); k = (S[0][i, j] >= .10) | (S[1][i, j] >= .10) | (T[i, j] >= .10) | (Le[i, j] >= .10) | (mp[i, j] >= .55); i, j = i[k], j[k]
    voc = sorted({c for a in r for c in W[a]}); at_ = {c: q for q, c in enumerate(voc)}; kind = np.array([2 if any(x.isdigit() for x in c) else 1 if vote[c][1] > vote[c][0] else 0 for c in voc], np.uint8); I = np.array([idf(c) for c in voc], np.float32); sets = [np.array(sorted({at_[c] for c in W[a]}), np.uint16) for a in r]; nm, nu = ([{q for q in x.tolist() if kind[q] == z} for x in sets] for z in (1, 2)); g = np.array([gmean(a) for a in r]) - centre; g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9); h = np.array([datetime.fromisoformat(R[a]['published']).timestamp() / 3600 for a in r]); pa = np.array([papers[R[a]['source']] for a in r], np.uint8); y = np.unique(y, return_inverse=True)[1]
    C = np.column_stack([S[0][i, j], S[1][i, j], [min(sum(I[q] for q in nm[a] & nm[b]) / 30, 1) for a, b in zip(i, j)], [len(nu[a] & nu[b]) / min(len(nu[a]), len(nu[b])) if nu[a] and nu[b] else 0 for a, b in zip(i, j)], np.clip((g[i] * g[j]).sum(1), 0, 1), T[i, j], Le[i, j], both[i, j], pa[i] == pa[j], mp[i, j]]); (A / 'results/groups').mkdir(exist_ok=True)
    np.savez_compressed(A / f'results/groups/{s}.npz', i=i.astype(np.uint16), j=j.astype(np.uint16), C=np.rint(np.clip(C, 0, 1) * 250).astype(np.uint8), len=np.array([len(x) for x in sets], np.uint8), words=np.concatenate(sets), idf=I, kind=kind, h=(h - h.min()).astype(np.float32), paper=pa, y=y.astype(np.int16)); e = y[i] == y[j]; a, b = np.triu_indices(n, 1); say(s, n, 'articles', int(kt.sum()), 'with text; likely pairs', len(i), 'hold', int(e.sum()), 'of', int((y[a] == y[b]).sum()), 'true pairs')
if __name__ == '__main__':
    for s in sys.argv[1:] or ('old', 'mid', 'fresh', 'learn1'): make(s)
