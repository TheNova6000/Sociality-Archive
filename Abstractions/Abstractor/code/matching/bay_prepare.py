"""look88, step 1, on the laptop: three modules of the owner's Bay's lab, filled with news. Card C53.   bay_prepare.py
1 Concept reader: their count-based tagger; concepts = nouns, names, numbers and describing words inside noun phrases, verbs as actions, and neighbouring pairs inside a phrase seen in 3 or more articles.
2 Fact support: of all concepts two articles share, how many articles of the archive hold them ALL (n)? surprise = log(N/n) / log(N/2). SUPPORT = root of (surprise x cosine of concepts), so one shared odd word is not enough.
3 Forgetting by a power law is applied on Kaggle. Settings fixed here before any score. Leaves the laptop: numbers per pair, hours, events. Writes code/bay_memory/bay_numbers.py."""
import base64, collections, io, json, lzma, sqlite3, sys, time, numpy as np
import news_prepare as N, clean, pairs_prepare as PP, bay_tagger as B
from scipy.sparse import csr_matrix, diags
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS as STOP
from sklearn.preprocessing import normalize
sys.path.insert(0, str(N.CODE / 'news_compare')); import compared_numbers
INSIDE = {'ADJ', 'NOUN', 'PROPN', 'NUM'}; LIGHT = set('say says said saying tell tells told get gets got make makes made take takes took taken give gives gave given go goes went come comes came see seen seek seeks sought ask asks asked have has had do does did be been being'.split())
def one(w): w = w.lower(); w = w[:-2] if w.endswith("'s") else w; return w[:-1] if len(w) > 4 and w.endswith('s') and not w.endswith(('ss', 'us', 'is')) else w
def concepts(T, text):
    w = B.tokens(text); g = T.tag(w) if w else []; units, pairs, last = set(), set(), None
    for a, t in zip(w, g):
        c = one(a)
        if t in INSIDE and c not in STOP and (len(c) > 1 or c.isdigit()):
            units.add(c)
            if last: pairs.add(last + ' ' + c)
            last = c
        else:
            last = None
            if t == 'VERB' and c not in STOP and c not in LIGHT and len(c) > 2: units.add('>' + c)
    return units, pairs
def surprise(rows, C, inv, n):
    out = np.zeros((len(rows), len(rows))); L = np.log(n / 2)
    for a in range(len(rows)):
        for b in range(a + 1, len(rows)):
            s = C[rows[a]] & C[rows[b]]
            if s:
                q = sorted((inv[c] for c in s), key=len); m = q[0] if len(q) == 1 else set.intersection(*q); out[a, b] = max(np.log(n / max(len(m), 2)) / L, 0)
    return out
if __name__ == '__main__':
    t0 = time.time(); db = sqlite3.connect(f"file:{(N.MAIN / 'data/archive.db').as_posix()}?mode=ro", uri=True); db.row_factory = sqlite3.Row; every = [r for r in clean.clean([dict(r) for r in db.execute('SELECT * FROM articles')]) if not r['reason'] and r['published']]; db.close(); at = {r['url']: i for i, r in enumerate(every)}; T = B.load(); C, Q = [], []
    for r in every: a, b = concepts(T, r['title']); c, d = concepts(T, r['excerpt']); C.append(a | c); Q.append(b | d)
    f = collections.Counter(p for q in Q for p in q); C = [c | {p for p in q if f[p] >= 3} for c, q in zip(C, Q)]; inv = collections.defaultdict(set)
    for i, c in enumerate(C):
        for x in c: inv[x].add(i)
    ids = {c: k for k, c in enumerate(inv)}; n = len(C); print(n, 'articles', len(ids), 'concepts', f'{time.time() - t0:.0f} s', flush=True); M = csr_matrix((np.ones(sum(map(len, C))), ([i for i, c in enumerate(C) for _ in c], [ids[x] for c in C for x in c])), (n, len(ids))); M = normalize(M @ diags(np.log(n / np.array([len(inv[c]) for c in inv])))).tocsr(); out = {}; Z = np.load(io.BytesIO(lzma.decompress(base64.b85decode(compared_numbers.DATA))))
    for s, (p, key) in PP.SETS.items():
        L = sorted((r for r in json.loads(p.read_text('utf-8')) if r['url'] in at), key=lambda r: every[at[r['url']]]['published']); r = np.array([at[q['url']] for q in L]); assert len(r) == len(Z[s + '_y']); i, j = np.triu_indices(len(r), 1); c = (M[r] @ M[r].T).toarray()[i, j]; u = surprise(r, C, inv, n)[i, j]
        for a, v in (('CONCEPTS', c), ('SUPPORT', np.sqrt(u * c))): k = np.flatnonzero(v >= .04); d = np.diff(k, prepend=0); out[f'{s}_{a}_i'] = d.astype(np.uint16 if d.max() < 65536 else np.int32); out[f'{s}_{a}_v'] = np.rint(np.clip(v[k], 0, 1) * 250).astype(np.uint8)
        print(s, len(r), 'pairs sharing a concept', int((c > 0).sum()), f'{time.time() - t0:.0f} s', flush=True)
    for k in Z.files:
        if k.endswith(('_h', '_y')) or 'LETTERS' in k: out[k] = Z[k]
    t = N.pack(**out); (N.CODE / 'bay_memory' / 'bay_numbers.py').write_text(f"DATA = r'''{t}'''\n", encoding='ascii'); print('size', len(t) // 1024, 'KB')
