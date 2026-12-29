"""look108, step 1, on the laptop: articles as word lists in order, and vectors for our own words. Card C71.   attention_prepare.py read | own
read  words of headline and excerpt in their order, with place and kind (0 thing or describing word, 1 name, 2 number, 3 action: tagger of Bay's lab); rarity and
      the name rule only from articles published before 2026-12-24 14:00 UTC; the subject of the page from the parts of its web address (sport, film, ...); for the
      learned arm the words of the body, only of early articles that are in no labelled set.
own   vectors for words GloVe does not know: which words stand near each other in our early headlines, excerpts and first sentences (window 8, nearer counts more)
      and in the same text -> positive pointwise mutual information -> truncated SVD -> a linear map into the GloVe space, learned on the words both know.
      The kind of map and its strength are chosen on shared words left out of the learning. No event labels.
Writes results/look108/words.npz and own.npz. They hold words, so they stay on this laptop."""
import collections, re, sys, time
from pathlib import Path
from urllib.parse import urlparse
import numpy as np

A = Path(__file__).resolve().parents[2]
D = A / 'results/look108'
SETS = ('old', 'mid', 'fresh', 'learn1', 'clean3')
KIND = {'PROPN': 1, 'NUM': 2, 'VERB': 3}
FIELDS = {'sport': 'sports sport cricket nfl football international-sports nba wwe sports-news cricket-news tennis badminton hockey ipl',
          'film': 'entertainment bollywood movies cinema hollywood tv tollywood music movie-reviews telugu-cinema web-series',
          'business': 'business markets india-business economy market companies industry stock-market-news personal-finance money',
          'tech': 'technology tech-news tech science sci-tech mobiles gadgets-news',
          'stars': 'astrology horoscope',
          'life': 'life-style lifestyle health parenting food travel fashion'}
FIELD_OF = {p: k for k, v in enumerate(FIELDS.values(), 1) for p in v.split()}
CIVIC = set('city cities national states india world international telangana andhra-pradesh karnataka tamil-nadu kerala delhi india-news us-news world-news us europe americas middle-east'.split())
t0 = time.time()
say = lambda *a: print(*a, f'{time.time() - t0:.0f} s', flush=True)


def field(url):
    """1 to 6 by a telling part of the address, 7 for general news, 0 unknown"""
    p = [x.lower() for x in urlparse(url).path.split('/') if x][:-1]
    hit = {FIELD_OF[x] for x in p if x in FIELD_OF}
    return hit.pop() if len(hit) == 1 else 0 if hit else 7 if CIVIC & set(p) else 0


def read():
    import groups_prepare as G, bay_tagger as B
    from bay_prepare import INSIDE, LIGHT, STOP, one
    ids, W, P, K, L = {}, [], [], [], []
    vote = collections.defaultdict(lambda: [0, 0]); df = collections.Counter()

    def concepts(text):
        """word, place, kind of every occurrence: the words of match_prepare.py"""
        w = B.tokens(text); out = []
        for p, (a, t) in enumerate(zip(w, G.tag.tag(w) if w else [])):
            c = one(a)
            if c in STOP or len(c) < 2 and not c.isdigit(): continue
            if t in INSIDE or t == 'VERB' and c not in LIGHT and len(c) > 2: out.append((c, p, 2 if any(x.isdigit() for x in c) else KIND.get(t, 0)))
        return out
    for i, r in enumerate(G.R):
        q = concepts(f"{r['title']} . {r['excerpt'] or ''}")
        for c, p, k in q: W.append(ids.setdefault(c, len(ids))); P.append(min(p, 65535)); K.append(k)
        L.append(len(q))
        if G.early[i]:
            seen = {}
            for c, p, k in q: seen[c] = seen.get(c, False) or k in (1, 2)
            for c, x in seen.items(): df[c] += 1; vote[c][x] += 1
    say(len(G.R), 'articles read,', len(ids), 'words')
    words = list(ids); out = {}; labelled = set()
    for s in SETS:
        r, y = G.rows(s); out[s] = np.array(r); out[s + '_y'] = np.unique(y, return_inverse=True)[1]; labelled |= set(r)
        q = np.load(A / f'results/groups/{s}.npz'); assert (q['y'] == out[s + '_y']).all(), s
    # lines for the own vectors: first sentences of early articles, in the same word form
    lead, lead_n = [], []
    for u in G.urls:
        i = G.at[u]
        if not G.early[i] or not G.F[u]['lead']: continue
        q = [one(x) for x in B.tokens(G.F[u]['lead'][:1200])]; q = [ids[x] for x in q if x in ids and x not in STOP]; lead += q; lead_n.append(len(q))
    body_i, body_w, body_c, body_n = [], [], [], []
    for u in G.urls:
        i = G.at[u]
        if not G.early[i] or i in labelled: continue
        c = collections.Counter()
        for w, n in G.F[u]['words'].items():
            w = one(w)
            if w in ids and w not in STOP: c[ids[w]] += n
        body_i.append(i); body_n.append(len(c)); body_w += c.keys(); body_c += c.values()
    np.savez_compressed(D / 'words.npz', words=np.array(words), w=np.array(W, np.int32), p=np.array(P, np.uint16), k=np.array(K, np.uint8), n=np.array(L, np.uint16),
                        early=G.early, df=np.array([df[c] for c in words]), named=np.array([vote[c][1] for c in words]), base=G.M,
                        field=np.array([field(r['url']) for r in G.R], np.uint8), source=np.array([r['source'] for r in G.R]),
                        lead=np.array(lead, np.int32), lead_n=np.array(lead_n, np.int32), body_i=np.array(body_i), body_n=np.array(body_n), body_w=np.array(body_w, np.int32), body_c=np.array(body_c, np.float32), **out)
    say('fields', np.bincount([field(r['url']) for r in G.R]).tolist(), '| bodies', len(body_i))


def glove():
    Z = np.load(A / 'results/glove/kaggle-glove-small.npz'); V = Z['vectors'].astype(np.float32)
    return {x: i for i, x in enumerate(Z['words'].tolist())}, V / np.linalg.norm(V, axis=1, keepdims=True)


def ppmi_svd(lines, n, rank, window=8, together=.1, power=.75):
    """lines of word numbers -> one vector per word (0 where never seen)"""
    from scipy.sparse import coo_matrix, csr_matrix, diags
    from sklearn.utils.extmath import randomized_svd
    flat = np.concatenate(lines); line = np.repeat(np.arange(len(lines)), [len(x) for x in lines]); C = csr_matrix((n, n), dtype=np.float32)
    for d in range(1, window + 1):
        ok = line[d:] == line[:-d]; a, b = flat[:-d][ok], flat[d:][ok]; C = C + coo_matrix((np.full(len(a), 1 / d, np.float32), (a, b)), (n, n)).tocsr()
    if together: X = csr_matrix((np.ones(len(flat), np.float32), (line, flat)), (len(lines), n)); X.data[:] = 1; C = C + together * (X.T @ X)
    C = C + C.T; C.setdiag(0); C.eliminate_zeros(); C = C.tocoo(); r = np.asarray(C.sum(1)).ravel(); q = r ** power; q /= q.sum()
    v = np.log(np.maximum(C.data / (r[C.row] * q[C.col]), 1e-12)); k = v > 0; M = csr_matrix((v[k].astype(np.float32), (C.row[k], C.col[k])), (n, n))
    U, S, _ = randomized_svd(M, rank, random_state=0); return U * np.sqrt(S)


def own():
    Z = np.load(D / 'words.npz'); words = Z['words'].tolist(); df = Z['df']; gl, V = glove(); o = np.r_[0, np.cumsum(Z['n'].astype(int))]; early = Z['early']
    lines = [Z['w'][o[i]:o[i + 1]] for i in np.flatnonzero(early)] + np.split(Z['lead'], np.cumsum(Z['lead_n'])[:-1]); flat = np.concatenate(lines); c = np.bincount(flat, minlength=len(words))
    keep = np.flatnonzero(c >= 5); new = np.full(len(words), -1); new[keep] = np.arange(len(keep)); lines = [new[x] for x in lines]; lines = [x[x >= 0] for x in lines]; lines = [x for x in lines if len(x) > 1]
    say(len(lines), 'lines,', len(keep), 'words seen 5 times or more, GloVe knows', sum(words[i] in gl for i in keep))
    shared = np.array([k for k, i in enumerate(keep) if words[i] in gl and c[i] >= 20]); g = np.random.default_rng(108); g.shuffle(shared); test, learn = shared[:600], shared[600:]; T = V[[gl[words[keep[k]]] for k in shared]]; mean = T[600:].mean(0); every = T; best = None
    unit = lambda X: X / np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-9)
    for rank in (100, 200, 300):
        U = unit(ppmi_svd(lines, len(keep), rank)); X, Y = U[learn], T[600:]; wt = np.sqrt(np.minimum(c[keep[learn]], 400))[:, None]
        maps = {('ridge', lam): np.linalg.solve((X * wt).T @ X + lam * np.eye(rank) * wt.mean(), (X * wt).T @ (Y - mean)) for lam in (1, 10, 50)}
        a, _, b = np.linalg.svd((X * wt).T @ (Y - mean), full_matrices=False); maps['turn', 0] = a @ b
        for name, m in maps.items():
            P = unit(unit(U[test] @ m) * np.linalg.norm(Y - mean, axis=1).mean() + mean) if name[0] == 'turn' else unit(U[test] @ m + mean)
            Q = P - mean; S = unit(Q) @ unit(every - mean).T; own_ = S[np.arange(600), np.arange(600)][:, None]; rank_ = (S > own_).sum(1); q = (np.median(rank_), np.mean(rank_ < 10))
            say(f'  SVD {rank} {name}: own place among {len(every)} shared words, middle {q[0]:.0f}, in the first ten {q[1]:.2f}, cosine {np.mean(own_):.2f}')
            if best is None or q[1] > best[0]: best = (q[1], rank, name, U, m)
    _, rank, name, U, m = best; P = unit(U @ m + mean) if name[0] == 'ridge' else unit(unit(U @ m) * np.linalg.norm(T - mean, axis=1).mean() + mean); say('chosen', rank, name)
    E = np.zeros((len(words), V.shape[1]), np.float32); src = np.zeros(len(words), np.uint8)
    for i, x in enumerate(words):
        if x in gl: E[i] = V[gl[x]]; src[i] = 1
    for k, i in enumerate(keep):
        if src[i] == 0 and np.abs(U[k]).sum() > 0: E[i] = P[k]; src[i] = 2
    np.savez_compressed(D / 'own.npz', E=E.astype(np.float16), src=src, count=c); w = np.repeat(src[Z['w']], 1); say('of all occurrences: GloVe %.3f, own %.3f, no vector %.3f' % tuple(np.mean(w == x) for x in (1, 2, 0)), '| own vectors', int((src == 2).sum()))
    N = unit(E - mean); known = np.flatnonzero((src > 0) & (c >= 20)); at = {x: i for i, x in enumerate(words)}
    for x in 'hydraa revanth tollywood ghmc brs dharani stalin rohit rajinikanth lokesh bescom metro'.split() + [words[i] for i in np.flatnonzero(src == 2)[np.argsort(-c[src == 2])][:14]]:
        if x in at and src[at[x]]: s = N[known] @ N[at[x]]; print(f'  {x} ({"own" if src[at[x]] == 2 else "GloVe"}, {c[at[x]]}):', ', '.join(words[known[j]] for j in np.argsort(-s)[:9] if words[known[j]] != x))


if __name__ == '__main__':
    {'read': read, 'own': own}[sys.argv[1]]()
