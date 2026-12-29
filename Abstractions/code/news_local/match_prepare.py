"""look92, step 1, on the laptop: articles as sets of word vectors, matched word with word. Card C56.   match_prepare.py
Words = concepts of Bay's tagger (nouns, names, numbers, describing words, verbs), no pairs of words. Importance = rarity in the archive, adding up to 1 in each article. Likeness of two words: GloVe directions; names, numbers and words GloVe does not know match only themselves; learned pairs (C54) count .9.
Every word takes its best partner in the other article; worth (likeness - .55) / .45, nothing below .55 (99% of random pairs are under .46). Score = mean of both directions. EXACT = the same with only equal words. AVERAGE = cosine of the weighted mean vectors. Fixed before any score. Writes code/match/match_numbers.py: numbers only."""
import base64, collections, io, json, lzma, sqlite3, sys, time, numpy as np
import news_prepare as N, clean, pairs_prepare as PP, bay_tagger as B
from bay_prepare import INSIDE, LIGHT, STOP, one
sys.path.insert(0, str(N.CODE / 'news_compare')); import compared_numbers
LIMIT, PAIR = .55, .9
def words(T, text):
    w = B.tokens(text); out = {}
    for a, t in zip(w, T.tag(w) if w else []):
        c = one(a)
        if c in STOP or len(c) < 2 and not c.isdigit(): continue
        if t in INSIDE or t == 'VERB' and c not in LIGHT and len(c) > 2: out[c] = out.get(c, False) or t == 'PROPN' or any(x.isdigit() for x in c)
    return out
t0 = time.time(); A = N.CODE.parent; db = sqlite3.connect(f"file:{(N.MAIN / 'data/archive.db').as_posix()}?mode=ro", uri=True); db.row_factory = sqlite3.Row; R = [r for r in clean.clean([dict(r) for r in db.execute('SELECT * FROM articles')]) if not r['reason'] and r['published']]; db.close(); at = {r['url']: i for i, r in enumerate(R)}; T = B.load(); W = [words(T, f"{r['title']} . {r['excerpt'] or ''}") for r in R]; df = collections.Counter(c for w in W for c in w); name = collections.Counter(c for w in W for c, x in w.items() if x); Z = np.load(A / 'results/glove/kaggle-glove-small.npz'); gl = {x: i for i, x in enumerate(Z['words'].tolist())}; V = Z['vectors'].astype(np.float32); V = V / np.linalg.norm(V, axis=1, keepdims=True); L2 = {}
for a, b, _ in json.loads((A / 'results/same-info/pairs.json').read_text('utf-8')):
    a, b = a.strip('>'), b.strip('>')
    if ' ' not in a + b: L2.setdefault(a, set()).add(b); L2.setdefault(b, set()).add(a)
strict = {c for c in df if name[c] > .5 * df[c] or c not in gl}; print(len(R), 'articles', len(df), 'words, matched by meaning:', len(df) - len(strict), '| single learned pairs', sum(map(len, L2.values())) // 2, f'{time.time() - t0:.0f} s', flush=True); out = {}; Q = np.load(io.BytesIO(lzma.decompress(base64.b85decode(compared_numbers.DATA))))
for s, (f, key) in PP.SETS.items():
    q = sorted((r for r in json.loads(f.read_text('utf-8')) if r['url'] in at), key=lambda r: R[at[r['url']]]['published']); r = [at[x['url']] for x in q]; n = len(r); assert n == len(Q[s + '_y']); voc = sorted({c for a in r for c in W[a]}); k = {c: i for i, c in enumerate(voc)}; M = np.zeros((n, len(voc)), np.float32)
    for i, a in enumerate(r):
        for c in W[a]: M[i, k[c]] = np.log(len(R) / df[c])
    M /= np.maximum(M.sum(1, keepdims=True), 1e-9); known = np.array([c not in strict for c in voc]); E = np.zeros((len(voc), V.shape[1]), np.float32); E[known] = V[[gl[c] for c in voc if c not in strict]]; C = E @ E.T; C = np.clip((C - LIMIT) / (1 - LIMIT), 0, 1); np.fill_diagonal(C, 1); CP = C.copy()
    for a in voc:
        for b in L2.get(a, ()):
            if b in k: CP[k[a], k[b]] = max(CP[k[a], k[b]], (PAIR - LIMIT) / (1 - LIMIT))
    has = M > 0; i, j = np.triu_indices(n, 1); S = {}
    for x, c in (('EXACT', np.eye(len(voc), dtype=np.float32)), ('MATCH', C), ('MATCHP', CP)): best = np.stack([c[:, has[b]].max(1) if has[b].any() else np.zeros(len(voc)) for b in range(n)], 1); D = M @ best; S[x] = ((D + D.T) / 2)[i, j]
    F = np.zeros((len(voc), V.shape[1]), np.float32); g = [x for x, c in enumerate(voc) if c in gl]; F[g] = V[[gl[voc[x]] for x in g]]; m = M @ F; m -= m.mean(0); m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9); S['AVERAGE'] = (m @ m.T)[i, j]
    for x, v in S.items(): p = np.flatnonzero(v >= (.3 if x == 'AVERAGE' else .06)); u = np.diff(p, prepend=0); out[f'{s}_{x}_i'] = u.astype(np.uint16 if u.max() < 65536 else np.int32); out[f'{s}_{x}_v'] = np.rint(np.clip(v[p], 0, 1) * 250).astype(np.uint8)
    print(s, n, 'pairs kept', {x: len(out[f'{s}_{x}_i']) for x in S}, f'{time.time() - t0:.0f} s', flush=True)
for x in Q.files:
    if x.endswith(('_h', '_y')) or 'LETTERS' in x: out[x] = Q[x]
t = N.pack(**out); (N.CODE / 'match' / 'match_numbers.py').write_text(f"DATA = r'''{t}'''\n", encoding='ascii'); print('size', len(t) // 1024, 'KB')
