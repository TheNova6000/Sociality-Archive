"""The ladder of tests-new/PLAN.md.   ladder.py <seed> <scale> <processors>   (scale below 1: few sets, for checking the program)
Writes ladder.json (every data set), and one example of every step as cases/*.csv."""
import ast, csv, glob, json, multiprocessing as mp, os, sys, sysconfig, time
import numpy as np
from scipy.cluster.hierarchy import linkage
from abstractor import distances, find_levels, join, lucky_deal, text_table, translate_code, translate_numbers

STEPS = ['0 nothing', '1 easy', '2 medium', '3 hard', '4 very hard', '5 not a tree']
t0 = time.time()


def groups(step, random):
    """-> the known levels, coarse to fine"""
    if step == 0: return []
    if step == 1: return [np.repeat(np.arange(4), 45)]
    if step == 2: fine = np.repeat(np.arange(9), 20); return [fine // 3, fine]
    if step == 5: pair = random.permutation(np.tile(np.arange(16), 12)); return [pair // 4, pair % 4]
    fine = np.repeat(np.arange(18), 12 if step == 3 else random.integers(5, 31, 18)); return [fine // 9, fine // 3, fine]


def numbers(step, random):
    """centres are added level by level; two neighbours of one level lie (on average) the given distance apart"""
    levels, d = groups(step, random), 20
    X = random.normal(size=(len(levels[0]) if levels else 180, d))
    for y, far in zip(levels, {1: [10], 2: [16, 8], 3: [24, 12, 6], 4: [16, 8, 4], 5: [10, 10]}.get(step, [])):
        C = random.normal(size=(y.max() + 1, d)); X += (C / np.linalg.norm(C, axis=1, keepdims=True) * far / np.sqrt(2))[y]
    if step == 4: X = np.hstack([X, random.normal(size=(len(X), 40))])
    return X, levels


def words(step, random):
    """every group has 12 words of its own; the common list has 60"""
    levels = groups(step, random); n = len(levels[0]) if levels else 180
    own = {1: [8], 2: [4, 5], 3: [3, 3, 3], 4: [2, 2, 2], 5: [4, 4]}.get(step, []); texts = []
    name = lambda *a: 'w' + ''.join(chr(97 + int(c)) for v in a for c in f'{v:02d}')
    for i in range(n):
        t = [name(0, w) for w in random.choice(60, 12 - sum(own), False)]
        for k, (y, m) in enumerate(zip(levels, own)): t += [name(k + 1, y[i], w) for w in random.choice(12, m, False)]
        texts.append(' '.join(random.permutation(t)))
    return texts, levels


def library(random):
    """functions of Python's own library, from packages with several files"""
    root, F = sysconfig.get_paths()['stdlib'], []
    for p in sorted(glob.glob(root + '/*/**/*.py', recursive=True)):
        r = os.path.relpath(p, root).split(os.sep)
        if any(x in ('site-packages', 'dist-packages', 'test', 'tests', 'idlelib', 'lib2to3', 'encodings', 'turtledemo', 'pydoc_data', '__pycache__') or x.startswith(('config-', 'lib-')) for x in r): continue
        try: tree = ast.parse(open(p, encoding='utf8').read())
        except (SyntaxError, UnicodeDecodeError): continue
        for f in ast.walk(tree):
            if isinstance(f, ast.FunctionDef) and f.end_lineno - f.lineno >= 8:
                b = list(ast.walk(f)); F.append((r[0], '/'.join(r), [(x.id if isinstance(x, ast.Name) else x.attr, x in called) for called in [{c.func for c in b if isinstance(c, ast.Call)}] for x in b if isinstance(x, (ast.Name, ast.Attribute))] + [(f.name, False)]))
    by = {}; [by.setdefault(f[1], []).append(f) for f in F]; keep = [k for k in by if len(by[k]) >= 8]; many = {k.split('/')[0] for k in keep if sum(q.split('/')[0] == k.split('/')[0] for q in keep) >= 2}; pick = []
    for k in random.permutation([k for k in keep if k.split('/')[0] in many]):
        if len(pick) < 500: pick += [by[k][i] for i in random.permutation(len(by[k]))[:20]]
    return translate_code([f[2] for f in pick]), [np.unique([f[j] for f in pick], return_inverse=True)[1] for j in (0, 1)]


# ---------- scores ----------
def fit(nodes, y):
    """F of the best group of the tree for every known group, weighed by size; the whole set counts as a group"""
    n = len(y); M = np.vstack([np.ones(n)] + [np.isin(np.arange(n), q) for q in nodes]).astype(float); Y = np.eye(y.max() + 1)[y]
    return float((2 * (M @ Y) / (M.sum(1)[:, None] + Y.sum(0))).max(0) @ Y.sum(0) / n)
def pieces(nodes, y):
    """share of groups in the tree that are not (F .8) a union of whole finest known groups"""
    bad = 0
    for q in nodes: inside = np.bincount(y[q], minlength=y.max() + 1); size = np.bincount(y); whole = size[inside > size / 2].sum(); hit = inside[inside > size / 2].sum(); bad += 2 * hit / max(len(q) + whole, 1) < .8
    return bad / len(nodes) if nodes else 0.
def full_tree(Z):
    n = len(Z); T = linkage(distances(Z), 'ward'); part = {i: [i] for i in range(n)}
    for k, (a, b, _, _) in enumerate(T): part[n + k] = part[int(a)] + part[int(b)]
    return [np.array(part[k]) for k in range(n, 2 * n - 1)]
def score(voices, luck, levels, seed):
    from sklearn.cluster import HDBSCAN, KMeans
    from sklearn.metrics import adjusted_rand_score as rand, silhouette_score
    R = find_levels(voices, luck, seed); nodes = [q for q, _ in R.nodes]; out = dict(items=len(R.finest), groups=len(nodes), finest=int(R.finest.max()) + 1)
    if not levels: return dict(out, climbed=not nodes)
    Z = join(voices); km = max((KMeans(k, n_init=3, random_state=0).fit_predict(Z) for k in range(2, 31)), key=lambda q: silhouette_score(Z, q)); hd = HDBSCAN(min_cluster_size=5, copy=True).fit_predict(Z.astype(float)); hd = np.where(hd < 0, hd.max() + 1 + np.arange(len(hd)), hd)
    f = [fit(nodes, y) for y in levels]; whole = full_tree(Z); near = distances(Z); D = np.full((len(Z),) * 2, np.inf); i, j = np.triu_indices(len(Z), 1); D[i, j] = D[j, i] = near
    return dict(out, fit=f, fit_full_tree=[fit(whole, y) for y in levels], climbed=min(f) >= .9, pieces=pieces(nodes, levels[-1]), neighbour=float((levels[-1][D.argmin(1)] == levels[-1]).mean()), rand=dict(abstractor=rand(levels[-1], R.finest), kmeans=rand(levels[-1], km), hdbscan=rand(levels[-1], hd)))
def one(job):
    form, step, k, seed = job; random = np.random.default_rng([seed, step, k, form == 'words'])
    if form == 'real':
        if step == 3: (v, luck), levels = library(random)
        else: from sklearn import datasets as d; b = [d.load_iris, d.load_wine, d.load_breast_cancer][step](); (v, luck), levels = translate_numbers(b.data), [b.target]
        return dict(form=form, name=['iris', 'wine', 'breast cancer', 'python library'][step], known=[int(y.max()) + 1 for y in levels], **score(v, luck, levels, seed))
    data, levels = (numbers if form == 'numbers' else words)(step, random)
    if k == 0:
        with open(f'cases/{STEPS[step].replace(" ", "-")}-{form}.csv', 'w', newline='', encoding='utf8') as f:
            w = csv.writer(f); L = [f'known_{a}' for a in ('A', 'B')][:len(levels)] if step == 5 else [f'known_level_{a + 1}' for a in range(len(levels))]; w.writerow(L + ([f'x{c + 1}' for c in range(data.shape[1])] if form == 'numbers' else ['text']))
            for i in range(len(data)): w.writerow([int(y[i]) for y in levels] + ([f'{x:.3f}' for x in data[i]] if form == 'numbers' else [data[i]]))
    if form == 'numbers': v, luck = translate_numbers(data)
    else: table, bags = text_table(data, token_pattern=r'\S+'), [t.split() for t in data]; translate = lambda b: [table([' '.join(x) for x in b])]; v, luck = translate(bags), lucky_deal(bags, translate)      # whole words only: the letters of the made-up words would give the group away
    return dict(form=form, step=STEPS[step], set=k, **score(v, luck, levels, seed + k))


if __name__ == '__main__':
    seed, scale, cpu = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); os.makedirs('cases', exist_ok=True); sets = 40 if scale >= 1 else 2
    jobs = [(form, s, k, seed) for s in range(6) for form in ('numbers', 'words') for k in range(sets)] + [('real', s, 0, seed) for s in range(4)]; R = []
    if cpu > 1:
        with mp.get_context('fork').Pool(cpu) as p:
            for r in p.imap(one, jobs): R.append(r)
    else: R = [one(j) for j in jobs]
    json.dump(R, open('ladder.json', 'w')); print('done', len(R), 'data sets', f'{time.time() - t0:.0f} s')
