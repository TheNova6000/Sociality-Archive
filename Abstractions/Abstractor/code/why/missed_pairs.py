"""The true pairs that neither matching nor letters rank high (look92 likenesses, as many strangers let in as true pairs). Lists them for reading. Run from Abstractions/code/news_local with that folder first on the path.   missed_pairs.py"""
import base64, collections, io, json, lzma, os, sqlite3, sys, numpy as np
sys.path[:0] = [os.getcwd(), '../match']
import match_numbers, news_prepare as N, pairs_prepare as PP
Z = np.load(io.BytesIO(lzma.decompress(base64.b85decode(match_numbers.DATA)))); db = sqlite3.connect(f"file:{(N.MAIN / 'data/archive.db').as_posix()}?mode=ro", uri=True); db.row_factory = sqlite3.Row; A = {}; E, V = [], {a: [] for a in ('MATCHP', 'LETTERS')}
for s, (f, key) in PP.SETS.items():
    y, h = Z[s + '_y'].astype(int), Z[s + '_h'].astype(float); i, j = np.triu_indices(len(y), 1); u = [r['url'] for r in json.loads(f.read_text('utf-8'))]; R = {r['url']: r for a in range(0, len(u), 400) for r in db.execute(f"SELECT url, title, excerpt, source, published FROM articles WHERE url IN ({','.join('?' * len(u[a:a + 400]))})", u[a:a + 400])}; L = sorted((r for r in R.values() if r['published']), key=lambda r: r['published']); q = json.loads(f.read_text('utf-8')); order = sorted((r for r in q if r['url'] in R), key=lambda r: R[r['url']]['published']); assert len(order) == len(y), (s, len(order), len(y)); A[s] = [R[r['url']] for r in order]; E += [(s, a, b, abs(h[a] - h[b]), y[a] == y[b]) for a, b in zip(i, j)]
    for a in V: v = np.zeros(len(i)); v[np.cumsum(Z[f'{s}_{a}_i'].astype(np.int64))] = Z[f'{s}_{a}_v'] / 250; V[a].append(v * np.exp(-abs(h[i] - h[j]) / 48))
e = np.array([x[4] for x in E]); V = {a: np.concatenate(v) for a, v in V.items()}; low = np.logical_and.reduce([v <= np.sort(v[~e])[-int(e.sum())] for v in V.values()]); M = [E[k] for k in np.flatnonzero(e & low)]; ev = collections.defaultdict(list)
for s, a, b, d, _ in M: ev[s, int(Z[s + '_y'][a])].append((a, b, d))
print(len(M), 'pairs in', len(ev), 'events; hours apart: median %.1f' % np.median([m[3] for m in M]), '| an excerpt is missing on one side at least:', sum(not (A[s][a]['excerpt'] or '').strip() or not (A[s][b]['excerpt'] or '').strip() for s, a, b, _, _ in M), '| over 24 h apart', sum(m[3] > 24 for m in M))
for (s, k), p in sorted(ev.items(), key=lambda x: -len(x[1])):
    size = int((Z[s + '_y'] == k).sum()); print(f'## {s} event of {size}, missed pairs {len(p)}'); 
    for a in sorted({q for x in p for q in x[:2]}): r = A[s][a]; print(f"   {r['title'][:105]}{' | ' + (r['excerpt'] or '')[:70] if len(p) < 3 else ''}{'' if (r['excerpt'] or '').strip() else ' [no excerpt]'}")
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
bare = lambda s, a: not (A[s][a]['excerpt'] or '').strip(); seen = [E[k] for k in np.flatnonzero(e & ~low)]; print('## counts: excerpt missing on a side: missed pairs %.0f%%, found pairs %.0f%%' % tuple(100 * np.mean([bare(s, a) or bare(s, b) for s, a, b, _, _ in X]) for X in (M, seen))); chain = 0
for s in PP.SETS: a = [x[1] for x in seen if x[0] == s]; b = [x[2] for x in seen if x[0] == s]; c = connected_components(coo_matrix((np.ones(len(a)), (a, b)), (len(A[s]),) * 2), False)[1]; chain += sum(c[x[1]] == c[x[2]] for x in M if x[0] == s)
print('missed pairs that hang together through other found pairs of their event:', chain, 'of', len(M))
