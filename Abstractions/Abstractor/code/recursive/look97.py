"""look97: does the same rule, used again, find stories? Card C58.   look97.py <0> <scale> <processors>   (Kaggle, internet for HLGD)
Our three sets as word numbers with their event labels (the cut of round 1 comes from the other two sets). Story labels are not here. Writes look97.json: groupings only."""
import base64, collections, io, json, lzma, re, sys, time, traceback, urllib.request, zipfile, numpy as np, recursive as R
from multiprocessing import get_context
SETS = ('old', 'mid', 'fresh'); COARSE = np.round(np.arange(.04, .72, .02), 2); A1 = np.round(np.arange(.16, .5, .04), 2); G = {}
def counts(p, y): i, j = np.triu_indices(len(y), 1); a, b = p[i] == p[j], y[i] == y[j]; return np.array([(a & b).sum(), a.sum(), b.sum()], float)
f1 = lambda c: 2 * c[0] / max(c[1] + c[2], 1)
def copy(q): s, seed = q; B, idf, C = G[s]; return R.match(R.shuffle(B, np.random.default_rng(seed)), idf, C)
fade = lambda K, h: np.where(np.eye(len(K), dtype=bool), 1, K * np.exp(-abs(h[:, None] - h[None]) / 48))
def stories(K, null, g):
    """all arms from the events g. Every arm: groups at its label-free cut, and at all cuts for the reader"""
    out = dict(EVENTS=dict(groups=g.tolist())); t = R.tree(K); c = R.height(t, [R.tree(x) for x in null]); out['PLAIN'] = dict(cut=c, groups=(np.arange(len(K)) if c is None else R.cut(t, c)).tolist(), all=[R.cut(t, x).tolist() for x in COARSE])
    for a, how, fix in (('REC', 'best', True), ('BAG', 'bag', True), ('RAW', 'best', False)):
        r = R.climb(K, null, g, how, fix); one = r[0]; out[a] = dict(cut=one['cut'], groups=(g if one['groups'] is None else one['groups']).tolist(), all=[R.cut(one['tree'], x)[g].tolist() for x in COARSE], rounds=[dict(cut=q['cut'], things=int(q['before'].max()) + 1, groups=None if q['groups'] is None else q['groups'].tolist()) for q in r])
    return out
def two(K, null, h):
    """events by two rounds with time: strict groups first, then groups against groups"""
    t = R.tree(fade(K, h)); out = {}
    for a in A1:
        g = R.cut(t, a); L, _ = R.fair(R.lift(K, g), [R.lift(x, g) for x in null]); k = g.max() + 1; d = np.array([[abs(h[g == p][:, None] - h[g == q][None]).min() for q in range(k)] for p in range(k)]) if k < 80 else gap(h, g); L = L * np.exp(-d / 48); np.fill_diagonal(L, 1); u = R.tree(L)
        for b in COARSE: out[float(a), float(b)] = R.cut(u, b)[g]
    return out
def gap(h, g): D = abs(h[:, None] - h[None]); k = g.max() + 1; m = np.stack([D[:, g == a].min(1) for a in range(k)], 1); return np.stack([m[g == a].min(0) for a in range(k)])
def hlgd():
    z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen('https://github.com/tingofurro/headline_grouping/releases/download/0.1/hlgd_classification_0.1.zip', timeout=120).read())); rows = [r for s in ('train', 'dev', 'test') for r in json.loads(z.read(next(n for n in z.namelist() if n.endswith(s + '.json'))))]; key = sorted({(r['date_' + c][:10], r['headline_' + c]) for r in rows for c in 'ab'}); at = {k: i for i, k in enumerate(key)}; st = np.empty(len(key), object)
    for r in rows:
        for c in 'ab': st[at[r['date_' + c][:10], r['headline_' + c]]] = str(r['timeline_id'])
    from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS as STOP
    one = lambda w: w[:-1] if len(w) > 4 and w.endswith('s') and not w.endswith(('ss', 'us', 'is')) else w; W = [{one(w) for w in re.findall(r'[a-z]+|\d+', k[1].lower()) if w not in STOP and (len(w) > 1 or w.isdigit())} for k in key]; df = collections.Counter(w for x in W for w in x); voc = {w: i for i, w in enumerate(sorted(w for w, c in df.items() if c > 1))}; B = np.zeros((len(W), len(voc)), bool)
    for i, x in enumerate(W): B[i, [voc[w] for w in x if w in voc]] = True
    return B, np.array([np.log(len(W) / df[w]) for w in voc]), np.array([np.datetime64(k[0]).astype(int) for k in key]) * 24., np.unique(st.astype(str), return_inverse=True)[1]
if __name__ == '__main__':
    import rec_numbers
    t0 = time.time(); scale = float(sys.argv[2]); copies = max(4, int(40 * scale)); Z = np.load(io.BytesIO(lzma.decompress(base64.b85decode(rec_numbers.DATA)))); H, Y = {}, {}; out = dict(scale=scale, sets={}, coarse=COARSE.tolist())
    for s in SETS:
        n = Z[s + '_n'].astype(int); idf = Z[s + '_idf'].astype(float); B = np.zeros((len(n), len(idf)), bool); B[np.repeat(np.arange(len(n)), n), Z[s + '_w'].astype(int)] = True; C = np.eye(len(idf), dtype=np.float32); a, b = Z[s + '_a'].astype(int), Z[s + '_b'].astype(int); C[a, b] = C[b, a] = Z[s + '_v'] / 250; G[s] = B, idf, C; H[s], Y[s] = Z[s + '_h'].astype(float), Z[s + '_y'].astype(int)
    try: B, idf, H['hlgd'], st = hlgd(); G['hlgd'] = B, idf, None
    except Exception: traceback.print_exc(); st = None
    K = {s: R.match(*G[s]) for s in G}; T = {s: R.tree(fade(K[s], H[s])) for s in G}
    with get_context('fork').Pool(int(sys.argv[3])) as p: N = {s: p.map(copy, [(s, 1000 + c) for c in range(copies if s != 'hlgd' else max(4, copies // 2))], chunksize=1) for s in G}
    print('copies made', f'{time.time() - t0:.0f} s', flush=True); one = {s: {float(c): R.cut(T[s], c) for c in COARSE} for s in G}; C1 = {s: {c: counts(g, Y[s]) for c, g in one[s].items()} for s in SETS}; W2 = {s: two(K[s], N[s], H[s]) for s in SETS}; C2 = {s: {c: counts(g, Y[s]) for c, g in W2[s].items()} for s in SETS}; print('events in two rounds', f'{time.time() - t0:.0f} s', flush=True)
    for s in G:
        o = [x for x in SETS if x != s] if s in SETS else ['old', 'mid']; best = lambda C: max(C[o[0]], key=lambda c: f1(C[o[0]][c] + C[o[1]][c])); c = best(C1); r = dict(cut=c, one=one[s][c].tolist(), arms=stories(K[s], N[s], one[s][c]))
        if s in SETS: d = best(C2); r |= dict(y=Y[s].tolist(), true=int(C1[s][c][2]), two=W2[s][d].tolist(), two_cut=d)
        else: r['story'] = st.tolist()
        out['sets'][s] = r; print(s, 'cut', c, 'events', int(one[s][c].max()) + 1, 'climb', [(q['cut'], q['things']) for q in r['arms']['REC']['rounds']], 'plain cut', r['arms']['PLAIN']['cut'], f'{time.time() - t0:.0f} s', flush=True)
    json.dump(out, open('look97.json', 'w')); print('done', f'{time.time() - t0:.0f} s')
