"""look90, step 1, on the laptop: which different concepts carry the same information? Learned from our own surest groups. Card C54.   same_info_prepare.py
After Shinyama and Sekine 2002 (paraphrases from papers reporting one event). 1 The archive WITHOUT the labelled articles is grouped by the recipe with a strict cut, .34. 2 In every group with two or more papers: concepts that one article has and another lacks, against the reverse. 3 x and y are one abstract concept if they stand in for each other in 3 or more events, 5 times more than by chance, and at least as often apart as together in one article.
Strength t = events where they stand in for each other / root of (events with x left over x events with y left over). Likeness INFO = soft cosine, a'(I + T)b, scaled to 1 for an article with itself. Settings fixed before any score.
Prints the pairs found (they stay here). Writes code/same_info/info_numbers.py: numbers per pair of articles, hours, events."""
import base64, collections, io, json, lzma, sqlite3, sys, time
from datetime import datetime
import numpy as np
import news_prepare as N, clean, events, pairs_prepare as PP, bay_tagger as B
from bay_prepare import concepts
from scipy.sparse import csr_matrix, diags, identity
from sklearn.preprocessing import normalize
sys.path[:0] = [str(N.CODE / 'news'), str(N.CODE / 'news_compare')]; import compared_numbers, whole_archive as W
CUT, EVENTS, LIFT, APART = .34, 3, 5, .5
if __name__ == '__main__':
    t0 = time.time(); db = sqlite3.connect(f"file:{(N.MAIN / 'data/archive.db').as_posix()}?mode=ro", uri=True); db.row_factory = sqlite3.Row; R = [r for r in clean.clean([dict(r) for r in db.execute('SELECT * FROM articles')]) if not r['reason'] and r['published']]; db.close(); at = {r['url']: i for i, r in enumerate(R)}; T = B.load(); C, Q = [], []
    for r in R: a, b = concepts(T, r['title']); c, d = concepts(T, r['excerpt']); C.append(a | c); Q.append(b | d)
    f = collections.Counter(p for q in Q for p in q); C = [c | {p for p in q if f[p] >= 3} for c, q in zip(C, Q)]; lab = {at[r['url']] for p, _ in PP.SETS.values() for r in json.loads(p.read_text('utf-8')) if r['url'] in at}; free = np.array([i for i in range(len(R)) if i not in lab]); h = np.array([datetime.fromisoformat(r['published']).timestamp() / 3600 for r in R]); X = events.make_vectorizer('letters').fit([r['title'] for r in R]).transform([f"{r['title']} {r['excerpt'] or ''}" for r in R]).astype(np.float32).tocsr(); g = W.group([(X[free], np.ones(len(free), bool))], h[free], CUT); print(len(R), 'articles,', len(free), 'free of labels,', g.max() + 1, 'groups', f'{time.time() - t0:.0f} s', flush=True)
    G = collections.defaultdict(list)
    for i, k in zip(free, g): G[k].append(i)
    G = [m for m in G.values() if len({R[i]['source'] for i in m}) > 1 and len(m) <= 12]; left, apart, together = collections.Counter(), collections.Counter(), collections.Counter()
    for m in G:
        l, p = set(), set()
        for a in range(len(m)):
            for b in range(a):
                x, y = C[m[a]] - C[m[b]], C[m[b]] - C[m[a]]
                if R[m[a]]['source'] != R[m[b]]['source'] and len(x) <= 40 and len(y) <= 40: l |= x | y; p |= {(min(u, v), max(u, v)) for u in x for v in y if not (set(u.strip('>').split()) & set(v.strip('>').split()))}
        for u in l: left[u] += 1
        for q in p: apart[q] += 1
        for q in p:
            if any(q[0] in C[i] and q[1] in C[i] for i in m): together[q] += 1
    n = len(G); keep = {q: c for q, c in apart.items() if c >= EVENTS and c * n / (left[q[0]] * left[q[1]]) >= LIFT and (c - together[q]) / c >= APART}; print(n, 'events told by two or more papers;', len(keep), 'pairs of concepts that stand in for each other', f'{time.time() - t0:.0f} s', flush=True)
    for q, c in sorted(keep.items(), key=lambda v: -v[1] / np.sqrt(left[v[0][0]] * left[v[0][1]]))[:45]: print(f'  {q[0]} = {q[1]} ({c})', end=';')
    print(); (N.CODE.parent / 'results/same-info/pairs.json').write_text(json.dumps([[a, b, c / float(np.sqrt(left[a] * left[b]))] for (a, b), c in keep.items()]), encoding='utf-8'); inv = collections.Counter(x for c in C for x in c); ids = {c: k for k, c in enumerate(inv)}; M = csr_matrix((np.ones(sum(map(len, C))), ([i for i, c in enumerate(C) for _ in c], [ids[x] for c in C for x in c])), (len(C), len(ids))); M = normalize(M @ diags(np.log(len(C) / np.array([inv[c] for c in inv])))).tocsr(); k = [(ids[a], ids[b], c / np.sqrt(left[a] * left[b])) for (a, b), c in keep.items()]; a, b, v = map(np.array, zip(*k)); S = identity(len(ids)) + csr_matrix((np.r_[v, v], (np.r_[a, b], np.r_[b, a])), (len(ids),) * 2); out = {}; Z = np.load(io.BytesIO(lzma.decompress(base64.b85decode(compared_numbers.DATA)))); touched = 0
    for s, (p, key) in PP.SETS.items():
        L = sorted((r for r in json.loads(p.read_text('utf-8')) if r['url'] in at), key=lambda r: R[at[r['url']]]['published']); r = np.array([at[q['url']] for q in L]); assert len(r) == len(Z[s + '_y']); i, j = np.triu_indices(len(r), 1); c = (M[r] @ M[r].T).toarray(); e = (M[r] @ S @ M[r].T).toarray(); d = np.sqrt(np.maximum(np.diag(e), 1e-9)); e = e / d[:, None] / d[None]; print(s, 'pairs whose likeness changes by .02 or more:', int((abs(e - c)[i, j] >= .02).sum()))
        for name, v in (('CONCEPTS', c[i, j]), ('INFO', e[i, j])): q = np.flatnonzero(v >= .04); u = np.diff(q, prepend=0); out[f'{s}_{name}_i'] = u.astype(np.uint16 if u.max() < 65536 else np.int32); out[f'{s}_{name}_v'] = np.rint(np.clip(v[q], 0, 1) * 250).astype(np.uint8)
    for x in Z.files:
        if x.endswith(('_h', '_y')) or 'LETTERS' in x: out[x] = Z[x]
    t = N.pack(**out); (N.CODE / 'same_info').mkdir(exist_ok=True); (N.CODE / 'same_info' / 'info_numbers.py').write_text(f"DATA = r'''{t}'''\n", encoding='ascii'); print('size', len(t) // 1024, 'KB', f'{time.time() - t0:.0f} s')
