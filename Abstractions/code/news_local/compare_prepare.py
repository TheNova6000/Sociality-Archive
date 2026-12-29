"""look85, step 1, on the laptop: our three labelled sets compared in published ways. Card C49.   compare_prepare.py
All from headline and excerpt unless said. Settings are fixed here, before any score: none is chosen by a result.
LETTERS = the recipe of EX27. EXPANDED = relevance model (Lavrenko et al. 2002), simple form: half the article, half the mean of its 10 closest articles of the whole archive within 48 hours, closer ones weighing more. BM25 = words, k1 1.2, b .75, made symmetric and scaled by each article's score with itself. WORDS = cosine of whole words, rarity from headline and excerpt. FIELDS = title and excerpt compared apart, then averaged (Miranda et al. 2018). NAMES = LETTERS halved when both have capitalised names and share none (after Kumaran and Allan 2005). TEXT = mean of LETTERS and article text where both have it. TEXT+ = the same with EXPANDED.
Leaves the laptop: numbers per pair (under .06 = 0, steps of .004), hours, events. Writes code/news_compare/compared_numbers.py."""
import json, re, sqlite3
from datetime import datetime
import numpy as np
import news_prepare as N, clean, events, textdata, pairs_prepare as PP
from scipy.sparse import csr_matrix, diags, vstack
from sklearn.feature_extraction import DictVectorizer
from sklearn.feature_extraction.text import CountVectorizer, ENGLISH_STOP_WORDS, TfidfTransformer
from sklearn.preprocessing import normalize
K, HALF, REACH = 10, .5, 48
def expand(X, h, rows):
    """rows: places in X. -> the rows, each mixed with its closest articles"""
    out = []
    for a in range(0, len(rows), 100):
        r = rows[a:a + 100]; S = (X[r] @ X.T).toarray(); S[abs(h[r][:, None] - h[None]) > REACH] = 0; S[np.arange(len(r)), r] = 0; top = np.argpartition(-S, K, 1)[:, :K]; w = np.take_along_axis(S, top, 1); w = np.where(w >= .1, w, 0); W = csr_matrix((w.ravel(), (np.repeat(np.arange(len(r)), K), top.ravel())), (len(r), X.shape[0])); s = np.asarray(W.sum(1)).ravel(); M = normalize(diags(1 / np.maximum(s, 1e-9)) @ W @ X); out.append(HALF * X[r] + (1 - HALF) * diags((s > 0).astype(float)) @ M)
    return normalize(vstack(out).tocsr())
def bm25(texts, rows, k1=1.2, b=.75):
    C = CountVectorizer(stop_words='english').fit_transform(texts).tocsr().astype(float); n = C.shape[0]; df = np.bincount(C.indices, minlength=C.shape[1]); idf = np.log(1 + (n - df + .5) / (df + .5)); L = np.asarray(C.sum(1)).ravel(); D = C[rows].copy(); norm = k1 * (1 - b + b * L[rows] / L.mean()); D.data = D.data * (k1 + 1) / (D.data + np.repeat(norm, np.diff(D.indptr))); Q = (C[rows] > 0).astype(float) @ diags(idf); S = (Q @ D.T).toarray(); me = np.maximum(np.diag(S), 1e-9); return np.clip((S / me[:, None] + S.T / me[None]) / 2, 0, 1)
COMMON = {w.lower() for w in 'Telangana Hyderabad India Indian Government Govt State Minister Chief CM Police Court High Assembly Congress BJP BRS December Monday Tuesday Wednesday Thursday Friday Saturday Sunday'.split()} | set(ENGLISH_STOP_WORDS)
def names(t): return {w.lower() for s in re.split(r'(?<=[.!?:|])\s+', t) for w in re.findall(r"[A-Z][A-Za-z'-]{2,}", s)[0:] if w.lower() not in COMMON}
if __name__ == '__main__':
    A = N.CODE.parent; db = sqlite3.connect(f"file:{(N.MAIN / 'data/archive.db').as_posix()}?mode=ro", uri=True); db.row_factory = sqlite3.Row; every = [r for r in clean.clean([dict(r) for r in db.execute('SELECT * FROM articles')]) if not r['reason'] and r['published']]; db.close(); at = {r['url']: i for i, r in enumerate(every)}; h = np.array([datetime.fromisoformat(r['published']).timestamp() / 3600 for r in every]); full = [f"{r['title']} {r['excerpt']}" for r in every]; title = [r['title'] for r in every]; ex = [r['excerpt'] or '' for r in every]; X = events.make_vectorizer('letters').fit(title).transform(full).tocsr(); V = events.make_vectorizer('words').fit(full).transform(full).tocsr(); v = events.make_vectorizer('letters').fit(title + ex); XT, XE = v.transform(title).tocsr(), v.transform(ex).tocsr()
    F = {**textdata.load(at), **textdata.load(at, A / 'results/news-text/text.db')}; urls = list(F); M = TfidfTransformer(sublinear_tf=True).fit_transform(DictVectorizer(dtype=np.float32).fit_transform({w: c for w, c in F[u]['words'].items() if w not in ENGLISH_STOP_WORDS} for u in urls)).tocsr(); has = {u: k for k, u in enumerate(urls)}; out = {}
    for s, (f, key) in PP.SETS.items():
        L = sorted((r for r in json.loads(f.read_text('utf-8')) if r['url'] in at), key=lambda r: every[at[r['url']]]['published']); r = np.array([at[q['url']] for q in L]); n = len(r); i, j = np.triu_indices(n, 1); c = lambda Z: (Z @ Z.T).toarray(); T = {'LETTERS': c(X[r])}; E = expand(X, h, r); T['EXPANDED'] = c(E); T['BM25'] = bm25(full, r); T['WORDS'] = c(V[r]); t, e = c(XT[r]), c(XE[r]); k = np.array([bool(ex[q].strip()) for q in r]); T['FIELDS'] = np.where(k[:, None] & k[None], (t + e) / 2, t); q = [names(full[a]) for a in r]; T['NAMES'] = T['LETTERS'] * np.array([[.5 if a and b and not a & b else 1 for b in q] for a in q])
        w = np.array([has.get(every[a]['url'], -1) for a in r]); kt = w >= 0; Z = np.zeros((n, n)); Z[np.ix_(kt, kt)] = c(M[w[kt]]); both = kt[:, None] & kt[None]
        for a, b in (('TEXT', 'LETTERS'), ('TEXT+', 'EXPANDED')): T[a] = np.where(both, (T[b] + Z) / 2, T[b])
        for a, S in T.items(): p = S[i, j]; at_ = np.flatnonzero(p >= .06); out[f'{s}_{a}_i'] = np.diff(at_, prepend=0).astype(np.uint16 if np.diff(at_, prepend=0).max() < 65536 else np.int32); out[f'{s}_{a}_v'] = np.rint(np.clip(p[at_], 0, 1) * 250).astype(np.uint8)
        y = np.unique([q_[key] for q_ in L], return_inverse=True)[1]; out[f'{s}_h'] = np.round(h[r] - h[r].min(), 2).astype(np.float32); out[f'{s}_y'] = y.astype(np.int16); print(s, n, 'with text', int(kt.sum()), 'pairs kept', {a: len(out[f'{s}_{a}_i']) for a in T}, flush=True)
    z = N.pack(**out); print('size', len(z) // 1024, 'KB'); (N.CODE / 'news_compare' / 'compared_numbers.py').write_text(f"DATA = r'''{z}'''\n", encoding='ascii')
