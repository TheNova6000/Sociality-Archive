"""EX35: one machine, many translators. Card C78.   ex35.py <seed> <scale> <processors>   (Kaggle, internet)
A TRANSLATOR turns items of one kind of data into points of length 1 in one space (its voices side by side) and names the luck that fits: 'counted' or 'measured'.
The MACHINE knows nothing about the kind: Ward tree; a split is kept if it beats 19 copies made by luck; then on inside both halves. scale below 1: small made-up data of every kind, nothing real is read."""
import ast, csv, glob, importlib.util, io, json, multiprocessing as mp, os, re, sys, time, urllib.request, zipfile
import numpy as np
from scipy.cluster.hierarchy import linkage, to_tree
from scipy.sparse import issparse
from sklearn.cluster import HDBSCAN, KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import adjusted_rand_score, silhouette_score

COPIES, SMALL = 19, 6; t0 = time.time(); say = lambda *a: print(*a, f'| {time.time() - t0:.0f} s', flush=True)
unit = lambda X: X / np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-9)


# ---------- the machine ----------
def join(V): return np.hstack([unit(v) for v in V]) / np.sqrt(len(V))
def squared(Z): n = (Z * Z).sum(1); D = n[:, None] + n[None] - 2 * Z @ Z.T; i, j = np.triu_indices(len(Z), 1); return np.sqrt(np.maximum(D[i, j], 0))
def top(Z):
    """share of the spread that the highest split of the Ward tree takes, and its two halves"""
    T = linkage(squared(Z), 'ward'); n = len(Z); total = ((Z - Z.mean(0)) ** 2).sum(); half = np.zeros(n, bool); stack = [int(T[-1, 0])]
    while stack:
        a = stack.pop()
        if a < n: half[a] = True
        else: stack += [int(T[a - n, 0]), int(T[a - n, 1])]
    return T[-1, 2] ** 2 / 2 / max(total, 1e-12), half
def lucky(V, luck, g):
    """a copy without groups: counted = every column dealt anew among the items; measured = one bell curve with the same directions and spreads"""
    if luck == 'counted': return [np.take_along_axis(v, g.random(v.shape).argsort(0), 0) for v in V]
    X = np.hstack(V); m = X.mean(0); s, d = np.linalg.svd(X - m, full_matrices=False)[1:]; Y = m + (g.normal(size=(len(X), len(s))) * s / np.sqrt(len(X) - 1)) @ d; return np.split(Y, np.cumsum([v.shape[1] for v in V])[:-1], 1)
def machine(V, luck, seed):
    """-> kept nodes (arrays of items), finest groups"""
    g = np.random.default_rng(seed); n = len(V[0]); nodes, label, stack = [], np.zeros(n, int), [np.arange(n)]; k = 0
    while stack:
        q = stack.pop(); ok = False
        if len(q) >= SMALL:
            W = [v[q][:, v[q].std(0) > 0] for v in V]; W = [w for w in W if w.shape[1]]
            if W:
                real, half = top(join(W)); ok = all(real > top(join(lucky(W, luck, g)))[0] for _ in range(COPIES))
        if ok: nodes += [q[half], q[~half]]; stack += [q[half], q[~half]]
        else: label[q] = k; k += 1
    return nodes, label


# ---------- translators ----------
def words(texts, **k): return TfidfVectorizer(sublinear_tf=True, min_df=2, max_features=4000, **k).fit_transform(texts).toarray().astype(np.float32)
split_names = lambda t: [w.lower() for x in re.findall(r'[A-Za-z]+', t) for w in re.findall(r'[A-Z]?[a-z]{2,}|[A-Z]{2,}', x)]
norm = lambda X: ((X - X.mean(0)) / np.maximum(X.std(0), 1e-9)).astype(np.float32)
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=180).read()
def from_text(titles): return [words(titles, analyzer='char_wb', ngram_range=(3, 5)), words(titles, stop_words='english')], 'counted'
def from_code(F): return [words([f['names'] for f in F], analyzer=split_names), words([f['calls'] for f in F], analyzer=str.split), words([f['names'] for f in F], analyzer='char_wb', ngram_range=(3, 4))], 'counted'
def from_pictures(X):
    P = X.reshape(len(X), 8, 8); B = (P + np.roll(P, 1, 1) + np.roll(P, -1, 1) + np.roll(P, 1, 2) + np.roll(P, -1, 2)) / 5; return [X - X.mean(0), norm(np.hstack([P.sum(1), P.sum(2)])), (B - B.mean(0)).reshape(len(X), -1)], 'measured'
def from_sensors(X, name): f = np.array([n.startswith('f') for n in name]); return [norm(X[:, ~f]), norm(X[:, f])], 'measured'
def from_traits(X): return [np.hstack([(X[:, [c]] == v) for c in range(X.shape[1]) for v in np.unique(X[:, c])]).astype(np.float32)], 'counted'


# ---------- data: -> voices, luck, {level: groups}, coarse to fine ----------
def news(g):
    z = zipfile.ZipFile(io.BytesIO(get('https://www.clarin.si/repository/xmlui/bitstream/handle/11356/1922/OG2021.zip?sequence=3&isAllowed=y'))); csv.field_size_limit(10 ** 9); R = [r for r in csv.DictReader(io.TextIOWrapper(z.open([x for x in z.namelist() if x.endswith('.csv') and not x.startswith('__')][0]), encoding='utf-8-sig')) if r['lang'].lower().startswith('en')]; by = {}
    for i, r in enumerate(R): by.setdefault(r['cluster_id'], []).append(i)
    pick = []
    for c in g.permutation(sorted(by)):
        if len(pick) + len(by[c]) <= 1200: pick += by[c]
    return *from_text([R[i]['title'] for i in pick]), {'event': [R[i]['cluster_id'] for i in pick]}
def code(g):
    F = []
    for lib in ('sklearn', 'scipy', 'pandas', 'networkx', 'matplotlib'):
        s = importlib.util.find_spec(lib)
        if not s: continue
        root = os.path.dirname(s.origin); L = []
        for p in sorted(glob.glob(root + '/**/*.py', recursive=True)):
            rel = os.path.relpath(p, root).split(os.sep)
            if len(rel) < 2 or any('test' in x or x.startswith(('_vendor', 'externals', '_lib')) for x in rel): continue
            try: tree = ast.parse(open(p, encoding='utf8').read())
            except (SyntaxError, UnicodeDecodeError): continue
            for f in ast.walk(tree):
                if isinstance(f, ast.FunctionDef) and f.end_lineno - f.lineno >= 8:
                    body = [x for x in ast.walk(f)]; names = [x.id for x in body if isinstance(x, ast.Name)] + [x.attr for x in body if isinstance(x, ast.Attribute)] + [x.arg for x in body if isinstance(x, ast.arg)] + [f.name]
                    calls = [(x.func.id if isinstance(x.func, ast.Name) else x.func.attr) for x in body if isinstance(x, ast.Call) and isinstance(x.func, (ast.Name, ast.Attribute))]; L.append(dict(lib=lib, package=f'{lib}/{rel[0]}', file=f'{lib}/' + '/'.join(rel), names=' '.join(names), calls=' '.join(calls)))
        by = {}; [by.setdefault(f['file'], []).append(f) for f in L]; pick = []
        for c in g.permutation(sorted(c for c in by if len(by[c]) >= 5)):
            if len(pick) < 240: pick += [by[c][i] for i in g.permutation(len(by[c]))[:20]]
        F += pick[:240]
    return *from_code(F), {k: [f[k] for f in F] for k in ('lib', 'package', 'file')}
def pictures(g): d = __import__("sklearn.datasets").datasets.load_digits(); q = g.permutation(len(d.target))[:1200]; return *from_pictures(d.data[q]), {'digit': d.target[q].tolist()}
def movement(g):
    z = zipfile.ZipFile(io.BytesIO(get('https://archive.ics.uci.edu/static/public/240/human+activity+recognition+using+smartphones.zip'))); z = zipfile.ZipFile(io.BytesIO(z.read([x for x in z.namelist() if x.endswith('.zip')][0]))) if any(x.endswith('.zip') for x in z.namelist()) else z; n = lambda e: [x for x in z.namelist() if x.endswith(e) and '__MACOSX' not in x][0]; X = np.loadtxt(io.BytesIO(z.read(n('train/X_train.txt'))), dtype=np.float32); y = np.loadtxt(io.BytesIO(z.read(n('train/y_train.txt'))), dtype=int); s = np.loadtxt(io.BytesIO(z.read(n('train/subject_train.txt'))), dtype=int); name = [l.split()[1] for l in z.read(n('features.txt')).decode().splitlines() if l.strip()]; q = s == s.min(); return *from_sensors(X[q], name), {'moving or still': (y[q] <= 3).tolist(), 'activity': y[q].tolist()}
def animals(g): R = [l.split(',') for l in zipfile.ZipFile(io.BytesIO(get('https://archive.ics.uci.edu/static/public/111/zoo.zip'))).read('zoo.data').decode().splitlines() if l.strip()]; return *from_traits(np.array([r[1:-1] for r in R], int)), {'class': [int(r[-1]) for r in R]}
KINDS = dict(news=news, code=code, pictures=pictures, movement=movement, animals=animals)
def made(kind, g):
    y = np.repeat(np.arange(6), 15); big = y // 3
    if kind in ('news', 'code'): W = [[f'{chr(97 + a)}{chr(97 + b)}word{chr(97 + a)}' for b in range(8)] for a in range(8)]; t = [' '.join([*g.choice(W[a], 5, False), *g.choice(W[6 + b], 3, False)]) for a, b in zip(y, big)]; V = from_text(t) if kind == 'news' else from_code([dict(names=x, calls=x) for x in t])
    elif kind == 'animals': C = g.integers(0, 2, (6, 16)); X = np.where(g.random((90, 16)) < .06, 1 - C[y], C[y]); V = from_traits(X)
    else: d = 64 if kind == 'pictures' else 20; C = g.normal(size=(2, d)) * 6; c = C[np.arange(6) // 3] + g.normal(size=(6, d)) * 3; X = c[y] + g.normal(size=(90, d)); V = from_pictures(X) if kind == 'pictures' else from_sensors(X, ['f' if a % 2 else 't' for a in range(d)])
    return *V, {'large': big.tolist(), 'small': y.tolist()}


# ---------- scores ----------
def tree_f(nodes, y):
    """every known group with its best kept node, F, weighed by size (Larsen and Aone 1999); the whole set counts as a node"""
    n = len(y); M = np.zeros((len(nodes) + 1, n), np.float32); M[0] = 1
    for k, q in enumerate(nodes): M[k + 1, q] = 1
    Y = np.zeros((n, y.max() + 1), np.float32); Y[np.arange(n), y] = 1; size = Y.sum(0); F = 2 * (M @ Y) / (M.sum(1)[:, None] + size); return float((F.max(0) * size).sum() / n)
def one(job):
    kind, what, seed, real = job; g = np.random.default_rng([seed, len(kind), ord(kind[0])]); V, luck, L = (KINDS[kind](g) if real else made(kind, g)); L = {k: np.unique(np.array(v).astype(str), return_inverse=True)[1] for k, v in L.items()}
    if what != 'real':      # data without structure
        h = np.random.default_rng([seed, 99, what]); E = lucky(V, luck, h); q = h.permutation(len(V[0]))[:300]; return kind, what, len(machine([e[q] for e in E], luck, what)[0]) > 0
    nodes, leaf = machine(V, luck, seed); Z = join(V); sil = {k: KMeans(k, n_init=3, random_state=0).fit_predict(Z) for k in [*range(2, 21), 25, 30, 40, 60, 80, 120, 160, 200, 300, 400] if k < len(Z) - 1}; km = max(sil.values(), key=lambda q: silhouette_score(Z, q)); D = np.sqrt(np.maximum(2 - 2 * np.clip(Z @ Z.T, -1, 1), 0)).astype(float); np.fill_diagonal(D, 0); hd = HDBSCAN(min_cluster_size=5, metric='precomputed').fit_predict(D); hd = np.where(hd < 0, hd.max() + 1 + np.arange(len(hd)), hd)
    shuffled = machine([np.random.default_rng(seed + 5 + a).permutation(v) for a, v in enumerate(V)], luck, seed)[0]; out = dict(items=len(leaf), size=[v.shape[1] for v in V], luck=luck, nodes=len(nodes), finest=int(leaf.max()) + 1, kmeans=int(km.max()) + 1, hdbscan=len(set(hd.tolist())), levels={})
    for k, y in L.items(): r = [tree_f(nodes, g.permutation(y)) for _ in range(200)]; out['levels'][k] = dict(groups=int(y.max()) + 1, tree_f=tree_f(nodes, y), random=float(np.quantile(r, .975)), shuffled=tree_f(shuffled, y), ari=dict(machine=adjusted_rand_score(y, leaf), kmeans=adjusted_rand_score(y, km), hdbscan=adjusted_rand_score(y, hd)))
    return kind, what, (out, dict(leaf=leaf, **{f'level {k}': y for k, y in L.items()}, nodes=np.concatenate(nodes) if nodes else np.zeros(0, int), ends=np.cumsum([len(q) for q in nodes])))


def check():
    g = np.random.default_rng(0); y = np.repeat(np.arange(4), 25); X = g.normal(size=(4, 12))[y] * 5 + g.normal(size=(100, 12)); n, l = machine([norm(X)], 'measured', 1); assert adjusted_rand_score(y, l) > .9 and tree_f(n, y) > .95, 'planted groups'; a, h = top(norm(X)); Z = norm(X); b = sum(q.sum() * ((Z[q].mean(0) - Z.mean(0)) ** 2).sum() for q in (h, ~h)) / ((Z - Z.mean(0)) ** 2).sum(); assert abs(a - b) < 1e-3, 'share of the spread'
    assert sum(len(machine([g.normal(size=(60, 8))], 'measured', s)[0]) > 0 for s in range(20)) <= 4, 'invents'; assert abs(tree_f([], y) - .4) < 1e-6; say('self-checks passed')


if __name__ == '__main__':
    if float(sys.argv[2]) == .5:      # does everything load? sizes only, nothing is grouped or scored
        for k, f in KINDS.items():
            try: V, luck, L = f(np.random.default_rng([int(sys.argv[1]), len(k), ord(k[0])])); say(k, [v.shape for v in V], luck, {a: len(set(map(str, b))) for a, b in L.items()}, 'numbers fine:', all(np.isfinite(v).all() for v in V))
            except Exception as e: say(k, 'FAILED', type(e).__name__, str(e)[:200])
        sys.exit()
    seed, real, cpu = int(sys.argv[1]), float(sys.argv[2]) >= 1, int(sys.argv[3]); check(); jobs = [(k, w, seed, real) for k in KINDS for w in ('real', *range(20))]; R, S = {k: {'none': []} for k in KINDS}, {}
    with (mp.get_context('fork').Pool(cpu) if cpu > 1 else __import__('contextlib').nullcontext()) as p:
        for k, w, r in (p.imap_unordered(one, jobs) if cpu > 1 else map(one, jobs)):
            if w == 'real': R[k] |= r[0]; S |= {f'{k}|{a}': b for a, b in r[1].items()}; say(k, json.dumps(r[0]))
            else: R[k]['none'].append(bool(r))
    for k in R: print(k, 'finds a level in', sum(R[k]['none']), 'of', len(R[k]['none']), 'sets without structure')
    json.dump(dict(seed=seed, real=real, kinds=R), open('ex35.json', 'w')); np.savez_compressed('ex35.npz', **S); say('done')
