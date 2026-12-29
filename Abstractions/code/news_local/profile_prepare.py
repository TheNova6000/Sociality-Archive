"""look95, step 1, on the laptop: likeness as a PROFILE, not one number. Abstractor, card C57.   profile_prepare.py
Words are matched one by one as in look92 (match_prepare.py: same words, importance, limit, learned pairs). But the matched importance is not added up: it is kept apart in 17 directions.
KINDS (5): names, numbers, actions, things, describing words; matched and, apart, left over without a partner. REGIONS (12): neighbourhoods of the word space (k-means on the directions of our own words, no labels); words GloVe does not know go by kind only.
For pairs with a likeness of .06 or more. Writes Abstractor/code/profile/profile_numbers.py: numbers only."""
import io, contextlib, json, sys, numpy as np
import news_prepare as N
sys.path.insert(0, str(N.CODE / 'news_compare'))
import match_prepare as M      # makes the words, vectors and learned pairs (prints its own lines)
from sklearn.cluster import KMeans
KIND = {'PROPN': 0, 'NUM': 1, 'VERB': 2, 'NOUN': 3, 'ADJ': 4}
import collections; votes = collections.defaultdict(collections.Counter)
rows = {a for s, (f, k) in M.PP.SETS.items() for a in (M.at[r['url']] for r in json.loads(f.read_text('utf-8')) if r['url'] in M.at)}
for a in rows:
    r = M.R[a]; w = M.B.tokens(f"{r['title']} . {r['excerpt'] or ''}")
    for x, t in zip(w, M.T.tag(w) if w else []):
        if t in KIND: votes[M.one(x)][1 if any(q.isdigit() for q in x) else KIND[t]] += 1
known = [c for c in M.df if c not in M.strict and M.df[c] >= 3]; km = KMeans(12, n_init=3, random_state=0).fit(M.V[[M.gl[c] for c in known]]); region = {c: int(k) for c, k in zip(known, km.labels_)}; out = {}
for s, (f, key) in M.PP.SETS.items():
    q = sorted((r for r in json.loads(f.read_text('utf-8')) if r['url'] in M.at), key=lambda r: M.R[M.at[r['url']]]['published']); r = [M.at[x['url']] for x in q]; n = len(r); voc = sorted({c for a in r for c in M.W[a]}); k = {c: i for i, c in enumerate(voc)}; I = np.zeros((n, len(voc)), np.float32)
    for i, a in enumerate(r):
        for c in M.W[a]: I[i, k[c]] = np.log(len(M.R) / M.df[c])
    I /= np.maximum(I.sum(1, keepdims=True), 1e-9); ok = np.array([c not in M.strict for c in voc]); E = np.zeros((len(voc), M.V.shape[1]), np.float32); E[ok] = M.V[[M.gl[c] for c in voc if c not in M.strict]]; C = np.clip((E @ E.T - M.LIMIT) / (1 - M.LIMIT), 0, 1); np.fill_diagonal(C, 1)
    for a in voc:
        for b in M.L2.get(a, ()):
            if b in k: C[k[a], k[b]] = max(C[k[a], k[b]], (M.PAIR - M.LIMIT) / (1 - M.LIMIT))
    has = I > 0; best = np.stack([C[:, has[b]].max(1) if has[b].any() else np.zeros(len(voc)) for b in range(n)], 1); K = np.array([votes[c].most_common(1)[0][0] if votes[c] else 3 for c in voc]); G = np.array([region.get(c, -1) for c in voc]); i, j = np.triu_indices(n, 1); half = lambda m, b: (lambda D: ((D + D.T) / 2)[i, j])((I * m) @ b); F = [half(K == a, best) for a in range(5)] + [half(K == a, 1 - best) for a in range(5)] + [half(G == a, best) for a in range(12)]; F = np.stack(F, 1); S = F[:, :5].sum(1); keep = np.flatnonzero(S >= .06); d = np.diff(keep, prepend=0); out[s + '_i'] = d.astype(np.uint16 if d.max() < 65536 else np.int32); out[s + '_F'] = np.rint(np.clip(F[keep], 0, 1) * 250).astype(np.uint8); print(s, 'pairs', len(keep), 'mean matched by kind', F[keep, :5].mean(0).round(3), flush=True)
for x in M.Q.files:
    if x.endswith(('_h', '_y')) or 'LETTERS' in x: out[x] = M.Q[x]
t = N.pack(**out); (N.CODE.parent / 'Abstractor/code/profile/profile_numbers.py').write_text(f"DATA = r'''{t}'''\n", encoding='ascii'); print('size', len(t) // 1024, 'KB')
