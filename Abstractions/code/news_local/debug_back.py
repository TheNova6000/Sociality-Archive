"""Debugger for the BACK half of the news grouping: from the likeness of two articles to event cards.   debug_back.py [B1 B2 B3 B4 B5]
System looked at (EQUAL): likeness = equal mean of letters, words, first sentences, text; times e^(-hours/48); average link; one cut.
Data: five USED sets with AI labels. Whatever wins here is a lead, not proof. No language model, no internet, no database.

B1 waterfall: the first place where each true pair is lost and each wrong pair is let in
B2 perfect parts: one module made perfect with the labels, the rest real; then the reverse
B3 is the answer inside: which events are whole branches of the tree, and by which signs they can be told
B4 suspects: small integration mistakes, each measured
B5 repair trials. This list was fixed after reading B1 to B4 and before any trial was run; every trial is reported.
   T1 GAP          take the largest branch that forms at c or more AND stands at least g above its parent (g also 0)
   T2 SIZE CUT     the cut depends on the size of the new card: c + d*log2(size/2), d from -.06 to +.04 (B4: joins of two are less often right than larger ones)
   T3 SECOND PASS  after the cut, a left-over single article joins the finished card with the highest mean of its two best likenesses, if that is a or more
   T4 BITS SPLIT   after the cut, cards of four or more are split by bits (zoom.py, tested against shuffled copies)
   T5 LEARNED JOIN chance that a join is right, from eight readable signs (logistic regression on the learning sets), then the branches with the highest expected F1
   T6 SIZE + GAP   T1 and T2 together
   Judge: everything is chosen by the mean F1 of four sets (three neighbouring cuts averaged) and read on the fifth, all five left out in turn.
   A trial is called a lead only if it is higher together, on at least 4 of 5 sets, and the 95% interval over redrawn events lies above 0.
Writes results/debug/back.json and back.txt."""
import json, sys, time, warnings
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform

A = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(A / 'Abstractor/code/ex30'), str(A / 'Abstractor/code/recursive'), str(A.parent / 'pipeline/process')]
import look102 as K
from events import group_online
warnings.filterwarnings('ignore')

SETS = ('old', 'mid', 'fresh', 'learn1', 'clean3')
CUTS = np.round(np.arange(.10, .72, .02), 2)              # the same steps as look104
EXPECTED = dict(old=.716, mid=.747, fresh=.654, learn1=.698, clean3=.704)
OUT, LINES, T0 = {}, [], time.time()


# ---------- printing ----------
def say(*parts):
    line = ' '.join(str(p) for p in parts); print(line, flush=True); LINES.append(line)

def table(title, head, rows):
    """a small table with aligned columns"""
    show = lambda x: f'{x:.3f}' if isinstance(x, (float, np.floating)) else str(x)
    rows = [[show(x) for x in r] for r in rows]; wide = [max(len(r[k]) for r in [head] + rows) for k in range(len(head))]
    say(''); say(title)
    for r in [head] + rows: say('  ' + '  '.join(x.ljust(w) if k == 0 else x.rjust(w) for k, (x, w) in enumerate(zip(r, wide))))


# ---------- the system ----------
def full(n, i, j, v):
    """list of pairs -> square table"""
    M = np.zeros((n, n), np.float32); M[i, j] = v; return np.maximum(M, M.T)

def likeness(s):
    """-> likeness before time, time factor, both as square tables (as in look104)"""
    S = K.S[s]; C = S['C']; both = C['both'] > .5; put = lambda v: full(S['n'], S['i'], S['j'], v)
    W = put(C['letters'] + C['words'] + C['lead'] + C['text'] * both) / (3 + put(both * 1.))
    return W, np.exp(-abs(S['h'][:, None] - S['h'][None]) / 48).astype(np.float32)

def tree(M, link='average'):
    D = 1 - M; np.fill_diagonal(D, 0); return linkage(squareform((D + D.T) / 2, checks=False), link)

def f1(c): return 2 * c[0] / max(c[1] + c[2], 1e-9)

def count(s, g): return K.count(s, np.asarray(g))         # right pairs, joined pairs, true pairs

def scores(groups):
    """{set: groups} -> F1 per set and together (pairs of all sets added)"""
    c = {s: count(s, groups[s]) for s in groups}; return [f1(c[s]) for s in groups] + [f1(sum(c.values()))]

def smooth_best(m):
    """place of the best value, mean of three neighbours (as in look104)"""
    return int(((m[:-2] + m[1:-1] + m[2:]) / 3).argmax()) + 1

def leave_one_out(F):
    """F[s] = F1 at every cut -> {s: place of the cut chosen on the other sets}"""
    return {s: smooth_best(np.mean([F[q] for q in F if q != s], 0)) for s in F}

def honest(trees):
    """{set: tree} -> groups with the cut chosen on the other four sets, and the cuts"""
    G = {s: [K.cut(t, c) for c in CUTS] for s, t in trees.items()}; F = {s: np.array([f1(count(s, g)) for g in G[s]]) for s in G}
    k = leave_one_out(F); return {s: G[s][k[s]] for s in G}, {s: float(CUTS[k[s]]) for s in G}

def nodes(t):
    """tree -> members of every node (0..n-1 single articles, then the joins), likeness at which it formed (single: 1), parent"""
    n = len(t) + 1; mem = [[a] for a in range(n)]; up = np.full(2 * n - 1, -1)
    for k, (a, b) in enumerate(t[:, :2].astype(int)): mem.append(mem[a] + mem[b]); up[a] = up[b] = n + k
    return mem, np.r_[np.ones(n), 1 - t[:, 2]], up


# ---------- tools with labels or with choice ----------
def best_branches(t, worth):
    """dynamic programming: the set of branches that covers every article once with the largest total worth. Ties: the larger branch"""
    n = len(t) + 1; best = np.array(worth, float); whole = np.ones(2 * n - 1, bool)
    for k, (a, b) in enumerate(t[:, :2].astype(int)):
        z = best[a] + best[b]
        if z > best[n + k] + 1e-12: best[n + k] = z; whole[n + k] = False
    return take(t, whole)

def take(t, whole):
    """walk down from the root; stop at the first branch marked whole -> groups"""
    n = len(t) + 1; own = np.zeros(n, int); mem = nodes(t)[0]; stack = [2 * n - 2]; g = 0
    while stack:
        x = stack.pop()
        if x < n or whole[x]: own[mem[x]] = g; g += 1
        else: stack += [int(t[x - n, 0]), int(t[x - n, 1])]
    return own

def pair_table(t, y):
    """for every node: true pairs inside, all pairs inside"""
    n = len(t) + 1; right = np.zeros(2 * n - 1); size = np.r_[np.ones(n), t[:, 3]]; has = [{int(v): 1} for v in y]
    for k, (a, b) in enumerate(t[:, :2].astype(int)):
        small, big = (has[a], has[b]) if len(has[a]) < len(has[b]) else (has[b], has[a])
        right[n + k] = right[a] + right[b] + sum(v * big.get(e, 0) for e, v in small.items()); big = dict(big)
        for e, v in small.items(): big[e] = big.get(e, 0) + v
        has.append(big); has[a] = has[b] = None
    return right, size * (size - 1) / 2

def best_f1_branches(trees, truth):
    """branches with the highest F1 over pairs of all given sets together: maximise 2*right - F*joined, raise F until it stands still"""
    P = {s: pair_table(trees[s], truth[s]) for s in trees}; T = sum((np.bincount(y) * (np.bincount(y) - 1) / 2).sum() for y in truth.values()); F = 0.
    while True:
        G = {s: best_branches(trees[s], 2 * P[s][0] - F * P[s][1]) for s in trees}; r = j = 0
        for s, g in G.items():
            m = np.zeros((truth[s].max() + 1, g.max() + 1)); np.add.at(m, (truth[s], g), 1); z = m.sum(0); r += (m * (m - 1) / 2).sum(); j += (z * (z - 1) / 2).sum()
        new = 2 * r / (j + T)
        if new <= F + 1e-12: return G, new
        F = new

def join_on(M, start, cut):
    """average link that starts from given groups and joins while the mean likeness is at least cut"""
    H = np.eye(start.max() + 1, dtype=np.float64)[start]; S = H.T @ M @ H; z = H.sum(0); own = start.copy(); R = S / np.outer(z, z); np.fill_diagonal(R, -1)
    while len(R) > 1:
        a, b = divmod(int(R.argmax()), len(R))
        if R[a, b] < cut - 1e-9: break
        S[a] += S[b]; S[:, a] += S[:, b]; z[a] += z[b]; z[b] = 1e18; S[b] = S[:, b] = 0; own[own == b] = a
        R[a] = R[:, a] = S[a] / (z * z[a]); R[b] = R[:, b] = -1; R[a, a] = -1
    return np.unique(own, return_inverse=True)[1]

def inside_events(M, y, cut):
    """average link where only articles of one event may meet"""
    own = np.zeros(len(y), int); g = 0
    for e in range(y.max() + 1):
        m = np.flatnonzero(y == e); p = K.cut(tree(M[np.ix_(m, m)].copy()), cut) if len(m) > 1 else np.zeros(1, int); own[m] = p + g; g += p.max() + 1
    return own

def auc(good, bad):
    """chance that a good one has the higher value; .5 = useless"""
    from scipy.stats import rankdata
    if not len(good) or not len(bad): return np.nan
    r = rankdata(np.r_[good, bad]); return (r[:len(good)].sum() - len(good) * (len(good) + 1) / 2) / (len(good) * len(bad))


# ---------- self-checks on made-up data ----------
def partitions(t, x=None):
    """all ways to cover a small tree with whole branches (for the check)"""
    n = len(t) + 1; x = 2 * n - 2 if x is None else x
    if x < n: return [[x]]
    a, b = t[x - n, :2].astype(int); return [[x]] + [p + q for p in partitions(t, a) for q in partitions(t, b)]

def self_check():
    g = np.random.default_rng(0)
    for trial in range(25):
        n = 9; y = g.integers(0, 4, n); y = np.unique(y, return_inverse=True)[1]; M = g.uniform(0, .5, (n, n)) + .3 * (y[:, None] == y); M = ((M + M.T) / 2).astype(np.float32); t = tree(M.copy()); mem, h, up = nodes(t)
        same = lambda p: 2 * sum(sum(y[a] == y[b] for k, a in enumerate(mem[x]) for b in mem[x][:k]) for x in p) / max(sum(len(mem[x]) * (len(mem[x]) - 1) / 2 for x in p) + sum(y[a] == y[b] for a in range(n) for b in range(a)), 1)
        G, F = best_f1_branches({'x': t}, {'x': y}); assert abs(F - max(same(p) for p in partitions(t))) < 1e-9, 'dynamic programming'
        R, J = pair_table(t, y); assert all(R[x] == sum(y[a] == y[b] for k, a in enumerate(mem[x]) for b in mem[x][:k]) for x in range(2 * n - 1)), 'pair table'
        for c in (.3, .4, .5): assert K.ladder_same(join_on(M, np.arange(n), c), K.cut(t, c)), 'join_on is not average link'
        p = inside_events(M, y, .4); assert all(len(set(y[p == a])) == 1 for a in range(p.max() + 1)), 'inside_events mixes'
        for k, x in enumerate(range(n, 2 * n - 1)):
            l, r = t[k, :2].astype(int); assert abs(h[x] - M[np.ix_(mem[l], mem[r])].mean()) < 1e-5 and up[l] == x, 'nodes'
    assert auc([2, 3], [0, 1]) == 1 and auc([1], [1]) == .5
    say('self-checks passed: branch choice against brute force, pair table, average link from groups, event-only link, nodes, AUC')

def same_groups(a, b): return len(set(zip(a.tolist(), b.tolist()))) == a.max() + 1 == b.max() + 1
K.ladder_same = same_groups

def load():
    """five sets, tables, trees; EQUAL must come out as recorded"""
    K.load({s: dict(np.load(A / f'results/groups/{s}.npz')) for s in SETS}); D = {}
    for s in SETS: W, f = likeness(s); M = W * f; D[s] = dict(W=W, f=f, M=M, t=tree(M.copy()), y=K.S[s]['y'], h=K.S[s]['h'], paper=K.S[s]['paper'], n=K.S[s]['n'])
    G, c = honest({s: D[s]['t'] for s in SETS}); F = scores(G)
    for s in SETS: D[s]['g'], D[s]['cut'] = G[s], c[s]; assert abs(f1(count(s, G[s])) - EXPECTED[s]) < 6e-4, ('EQUAL is not reproduced', s, F)
    assert abs(F[-1] - .700) < 6e-4, F; say('EQUAL reproduced:', ' '.join('%s %.3f' % z for z in zip(SETS + ('together',), F)), '| cuts', c); return D


# ---------- B1 ----------
NEAR = .03
LOST = ['likeness too low before time', 'pushed under by time', 'joined elsewhere first', 'averaged away, groups had grown', 'just under the cut (within .03)']
def pair_facts(D, s):
    """all pairs that are true or joined, with everything the waterfall needs"""
    d = D[s]; a, b = np.triu_indices(d['n'], 1); true = d['y'][a] == d['y'][b]; got = d['g'][a] == d['g'][b]; k = true | got; a, b = a[k], b[k]; return a, b, true[k], got[k], d['W'][a, b], d['M'][a, b]

def lost_where(D, s):
    """missed true pairs -> index into LOST, mean likeness of the two groups, is there a chain of good pairs inside the event"""
    d = D[s]; a, b, true, got, W, M = pair_facts(D, s); m = true & ~got; a, b, W, M = a[m], b[m], W[m], M[m]; c = d['cut'] - 1e-9; g = d['g']; mixed = np.array([len(set(d['y'][g == x])) > 1 for x in range(g.max() + 1)])
    mean = np.array([d['M'][np.ix_(g == g[x], g == g[z])].mean() for x, z in zip(a, b)]) if len(a) else np.zeros(0)
    why = np.where(W < c, 0, np.where(M < c, 1, np.where(mean >= c - NEAR, 4, np.where(mixed[g[a]] | mixed[g[b]], 2, 3)))); chain = chains(d['M'], d['y'], c); return a, why, W, M, mean, chain[a] == chain[b]

def chains(M, y, c):
    """inside every event: articles linked through pairs of at least c"""
    from scipy.sparse.csgraph import connected_components
    return connected_components((M >= c) & (y[:, None] == y[None]), False)[1]

def wrong_by(y, g):
    """for every group of g: pairs inside that are not together in y"""
    m = np.zeros((g.max() + 1, y.max() + 1)); np.add.at(m, (g, y), 1); z = m.sum(1); return z * (z - 1) / 2 - (m * (m - 1) / 2).sum(1)

SIZES = ('2', '3', '4-5', '6-9', '10+'); size_bin = lambda z: np.digitize(z, [3, 4, 6, 10])
def B1(D):
    L, X, tot = [], [], dict(true=0, low_but_joined=0, joined=0)
    for q, s in enumerate(SETS):
        d = D[s]; a, why, W, M, mean, ch = lost_where(D, s); z = np.bincount(d['y'])[d['y'][a]]; L += [(q, w, b, cc, n) for w, b, cc, n in zip(why, size_bin(z), ch, W >= d['cut'] - NEAR)]
        a, b, true, got, W, M = pair_facts(D, s); c = d['cut'] - 1e-9; w = got & ~true; z = np.bincount(d['g'])[d['g'][a[w]]]; X += [(q, 0 if m >= c else 1, k, 0) for m, k in zip(M[w], size_bin(z))]; tot['true'] += int(true.sum()); tot['joined'] += int((true & got).sum()); tot['low_but_joined'] += int((true & got & (M < c)).sum())
    L, X = np.array(L), np.array(X); n = len(L)
    say(''); say(f"B1 WATERFALL. True pairs {tot['true']}: joined {tot['joined']} (of them {tot['low_but_joined']} had a likeness under the cut and were rescued by the group), missed {n}. Wrong pairs joined: {len(X)}")
    table('Missed true pairs, first place of loss, by set', ['place', 'pairs', 'share', *SETS, 'chain of good pairs exists'], [[LOST[w], int((L[:, 1] == w).sum()), float((L[:, 1] == w).mean())] + [int(((L[:, 1] == w) & (L[:, 0] == q)).sum()) for q in range(5)] + [int(L[L[:, 1] == w, 3].sum())] for w in range(5)])
    say('  of the first row, within .03 of the cut:', int(L[L[:, 1] == 0, 4].sum()))
    table('The same by size of the true event', ['place', *SIZES], [[LOST[w]] + [int(((L[:, 1] == w) & (L[:, 2] == k)).sum()) for k in range(5)] for w in range(5)])
    IN = ['likeness itself too high', 'pulled in through others']; table('Wrong pairs, by set and by size of the card', ['place', 'pairs', 'share', *SETS, *('card ' + z for z in SIZES)], [[IN[w], int((X[:, 1] == w).sum()), float((X[:, 1] == w).mean())] + [int(((X[:, 1] == w) & (X[:, 0] == q)).sum()) for q in range(5)] + [int(((X[:, 1] == w) & (X[:, 2] == k)).sum()) for k in range(5)] for w in range(2)])
    high = sum(int(((D[s]['M'] >= D[s]['cut'] - 1e-9) & (D[s]['y'][:, None] != D[s]['y'][None])).sum()) // 2 for s in SETS); say(f'  all wrong pairs with likeness over the cut: {high}; the tree kept {high - int((X[:, 1] == 0).sum())} of them apart'); OUT['wrong_over_cut'] = high
    con = []
    for name, val in (('wrong pairs by card', lambda d: wrong_by(d['y'], d['g'])), ('missed pairs by event', lambda d: wrong_by(d['g'], d['y']))): v = np.sort(np.concatenate([val(D[s]) for s in SETS]))[::-1]; con.append([name, int(v.sum()), int((v > 0).sum()), *(float(v[:k].sum() / v.sum()) for k in (5, 10, 20, 50))])
    table('How concentrated are the errors?', ['', 'pairs', 'places with an error', 'worst 5', 'worst 10', 'worst 20', 'worst 50'], con)
    OUT['B1'] = dict(tot, concentration=con,  missed={LOST[w]: int((L[:, 1] == w).sum()) for w in range(5)}, wrong={IN[w]: int((X[:, 1] == w).sum()) for w in range(2)})


# ---------- B2 ----------
def B2(D):
    y = {s: D[s]['y'] for s in SETS}; same = {s: y[s][:, None] == y[s][None] for s in SETS}; c = {s: D[s]['cut'] for s in SETS}; R = []; base = scores({s: D[s]['g'] for s in SETS})
    add = lambda name, G: R.append([name, *scores(G), scores(G)[-1] - base[-1]]); link = lambda f: {s: K.cut(tree(f(s).astype(np.float32)), c[s]) for s in SETS}; M = lambda s: D[s]['M']; W = lambda s: D[s]['W']; fd = lambda s: D[s]['f']
    add('EQUAL, all real', {s: D[s]['g'] for s in SETS})
    add('perfect likeness (1 or 0), real time and cut', link(lambda s: same[s] * fd(s)))
    add('  only true pairs lifted to the cut or more', link(lambda s: np.where(same[s], np.maximum(W(s), .35), W(s)) * fd(s)))
    add('  only wrong pairs set to 0', link(lambda s: np.where(same[s], M(s), 0)))
    add('  perfect, but only for listed (likely) pairs', link(lambda s: (same[s] & (W(s) > 0)) * fd(s)))
    add('perfect time: no loss for true pairs', link(lambda s: np.where(same[s], W(s), M(s))))
    add('no time at all (cut chosen again)', honest({s: tree(W(s).copy()) for s in SETS})[0])
    add('perfect order: events first, then the rest', {s: join_on(M(s), inside_events(M(s), y[s], c[s]), c[s]) for s in SETS})
    fine = np.arange(.08, .5, .005); G = {}; use = {}
    for s in SETS: v = [K.cut(D[s]['t'], x) for x in fine]; k = int(np.argmax([f1(count(s, g)) for g in v])); G[s] = v[k]; use[s] = round(float(fine[k]), 3)
    add('best single cut per set', G); one = max(fine, key=lambda x: scores({s: K.cut(D[s]['t'], x) for s in SETS})[-1]); add(f'best single cut for all ({one:.3f})', {s: K.cut(D[s]['t'], one) for s in SETS})
    G, F = best_f1_branches({s: D[s]['t'] for s in SETS}, y); add('best cut per branch (dynamic programming)', G); D['branches'] = G
    add('perfect veto at every join, real cut', {s: inside_events(M(s), y[s], c[s]) for s in SETS})
    add('perfect decision at every join, no cut', {s: inside_events(M(s), y[s], 1e-6) for s in SETS})
    z = sum(count(s, G[s]) for s in SETS); say(''); say('  perfect branches: precision %.3f, recall %.3f' % (z[0] / z[1], z[0] / z[2])); table('B2 PERFECT PARTS, F1', ['this part perfect, rest real', *SETS, 'together', 'gain'], R); say('  best cuts per set', use, '| the first row of perfect likeness is near 1 by nature: it shows that time and cut alone lose nothing')
    Q = [['only likeness real: right pairs may meet only if likeness >= cut (no average)', *scores({s: chains(M(s), y[s], c[s] - 1e-9) for s in SETS})], ['only likeness and averaging real', *scores({s: inside_events(M(s), y[s], c[s]) for s in SETS})], ['only time real', *scores(link(lambda s: same[s] * fd(s)))], ['only the likely-pair list real', *scores(link(lambda s: same[s] & (W(s) > 0)))], ['only the tree real (perfect choice of branches)', *scores(G)], ['only the cut real (perfect likeness, no time)', *scores(link(lambda s: same[s]))]]
    table('The reverse: everything perfect, only this part real', ['part', *SETS, 'together'], Q); OUT['B2'] = dict(perfect=R, reverse=Q, best_cuts=use)


# ---------- B3 ----------
SIGNS = ['likeness at its join', 'weakest pair inside', 'gap to the parent', 'gap to the parent, share', 'gap to the children', 'size', 'spread of time', 'number of papers', 'papers per article', 'pairs of one paper', 'strongest pair to the outside', 'inside mean minus strongest outside', 'rare words shared by all', 'words shared by all']
def branch_signs(D, s):
    """a row of SIGNS for every branch of 2 to 60 articles that forms at .06 or more; none of them uses labels"""
    d = D[s]; S = K.S[s]; mem, h, up = nodes(d['t']); n = d['n']; M = d['M']; words = [set(w.tolist()) for w in S['words']]; idf = S['idf']; rows, who = [], []
    for x in range(n, 2 * n - 1):
        m = mem[x]
        if h[x] < .06 or len(m) > 60: continue
        kids = d['t'][x - n, :2].astype(int); par = h[up[x]] if up[x] >= 0 else 0; B = M[np.ix_(m, m)]; u = np.triu_indices(len(m), 1); out = M[m].copy(); out[:, m] = 0; far = out.max(); p = d['paper'][m]; common = set.intersection(*(words[a] for a in m)); inner = [h[k] for k in kids if k >= n]
        rows.append([h[x], B[u].min(), h[x] - par, 1 - par / h[x], (min(inner) if inner else 1) - h[x], len(m), np.ptp(d['h'][m]), len(set(p)), len(set(p)) / len(m), np.mean(p[u[0]] == p[u[1]]), far, B[u].mean() - far, sum(idf[w] for w in common), len(common)]); who.append(x)
    return np.array(who), np.array(rows, float)

def near_same(D, s):
    """for every event of two or more: highest overlap (shared / together) with a branch, and that branch"""
    d = D[s]; mem = nodes(d['t'])[0]; z = np.bincount(d['y']); best = {e: (0, -1) for e in np.flatnonzero(z > 1)}
    for x in range(d['n'], 2 * d['n'] - 1):
        c = np.bincount(d['y'][mem[x]])
        for e in np.flatnonzero(c > 0):
            if z[e] > 1: v = c[e] / (z[e] + len(mem[x]) - c[e]); best[e] = max(best[e], (v, x))
    return best

def B3(D):
    rows, H, fate, by_size = [], [], np.zeros((5, 4), int), np.zeros((5, 3), int); X, Y, G, E = [], [], [], []
    for q, s in enumerate(SETS):
        d = D[s]; b = near_same(D, s); mem, h, up = nodes(d['t']); z = np.bincount(d['y']); full_ = {e: x for e, (v, x) in b.items() if v == 1}; rows.append([s, len(b), len(full_), sum(v >= .8 for v, _ in b.values()), sum(count_whole(d, e) for e in b)])
        for e, x in full_.items(): H.append(h[x]); fate[q, 0 if h[x] >= d['cut'] and h[up[x]] < d['cut'] else 1 if h[x] < d['cut'] else 2] += 1
        fate[q, 3] = len(b) - len(full_)
        for e, (v, _) in b.items(): by_size[size_bin(z[e])] += [1, v == 1, v >= .8]
        who, R = branch_signs(D, s); good = np.isin(who, list(full_.values())); mix = np.array([len(set(d['y'][mem[x]])) > 1 for x in who]); X.append(R); Y.append(np.where(good, 1, np.where(mix, -1, 0))); G += [q] * len(who)
    rows.append(['together'] + [sum(r[k] for r in rows) for k in range(1, 5)]); table('B3 IS THE ANSWER INSIDE? events of two or more articles', ['set', 'events', 'exactly a branch', '80% the same or more', 'shown exactly by EQUAL'], rows)
    table('By size of the event', ['size', 'events', 'exactly a branch', '80%'], [[SIZES[k], *map(int, by_size[k])] for k in range(5)])
    table('What the one cut does to them', ['set', 'shown exactly', 'cut too strict (event forms below it)', 'cut too loose (already swallowed)', 'no such branch'], [[s, *map(int, fate[q])] for q, s in enumerate(SETS)] + [['together', *map(int, fate.sum(0))]])
    H = np.array(H); say('  likeness at which these branches form: 5%% %.2f, 25%% %.2f, half %.2f, 75%% %.2f, 95%% %.2f' % tuple(np.quantile(H, [.05, .25, .5, .75, .95])))
    X, Y, G = np.vstack(X), np.concatenate(Y), np.array(G); D['signs'] = X, Y, G; T = []
    for k, name in enumerate(SIGNS): v = matched_auc(X, Y, G, k); T.append([name, *v])
    T.sort(key=lambda r: -abs(r[1] - .5)); table(f'Signs of a good branch: AUC against wrong branches of like height (same set, same .04 step; {int((Y == 1).sum())} good, {int((Y == -1).sum())} mixed, {int((Y == 0).sum())} incomplete). Under .5 = lower is better', ['sign', 'against all wrong', 'against mixed', 'against incomplete', 'lowest set', 'highest set'], T)
    OUT['B3'] = dict(events=rows, by_size=by_size.tolist(), fate=fate.tolist(), heights=np.quantile(H, [.05, .25, .5, .75, .95]).tolist(), signs=T)

def count_whole(d, e):
    m = d['y'] == e; g = set(d['g'][m].tolist()); return len(g) == 1 and (d['g'] == g.pop()).sum() == m.sum()

def matched_auc(X, Y, G, k):
    """sign k: good against wrong branches, compared only inside one set and one step of height"""
    step = np.floor(X[:, 0] / .04).astype(int)
    def mean(ok, sets):
        a = b = 0
        for q in sets:
            for v in np.unique(step[G == q]):
                m = (G == q) & (step == v); u, w = X[m & (Y == 1), k], X[m & np.isin(Y, ok), k]
                if len(u) and len(w): z = len(u) * len(w); a += z * auc(u, w); b += z
        return a / max(b, 1)
    each = [mean((-1, 0), [q]) for q in range(5)]; return [mean((-1, 0), range(5)), mean((-1,), range(5)), mean((0,), range(5)), min(each), max(each)]


# ---------- B4 ----------
def B4(D):
    y = {s: D[s]['y'] for s in SETS}; R = []; base = scores({s: D[s]['g'] for s in SETS}); add = lambda name, G: R.append([name, *scores(G), scores(G)[-1] - base[-1]]); add('EQUAL', {s: D[s]['g'] for s in SETS}); g = np.random.default_rng(4)
    for v in (.03, .06, .10): add(f'pairs under the list threshold count as {v:.2f}, not 0', honest({s: tree(np.where(D[s]['W'] > 0, D[s]['W'], v).astype(np.float32) * D[s]['f']) for s in SETS})[0])
    J = []
    for r in range(8):
        G = {}
        for s in SETS: e = g.uniform(-.002, .002, D[s]['W'].shape).astype(np.float32); G[s] = K.cut(tree((D[s]['W'] + (e + e.T) / 2 * (D[s]['W'] > 0)) * D[s]['f']), D[s]['cut'])
        J.append(scores(G)[-1])
    say(''); say('B4 SUSPECTS'); say('  rounding to 1/250: 8 times with random noise of that size, F1 %.3f to %.3f' % (min(J), max(J)))
    check_online(D); add('live app way on the same table, with time', live(D, 'M')[0]); L, bars = live(D, 'W'); add('live app way on the table without time', L); say('  its thresholds', bars)
    ties = [scores(live(D, 'W', np.random.default_rng(r), 'time', bars)[0])[-1] for r in range(6)]; say('  live way, articles of the same minute in another order, 6 times: F1 %.3f to %.3f' % (min(ties), max(ties)))
    rand = [scores(live(D, 'W', np.random.default_rng(r), 'all', bars)[0])[-1] for r in range(6)]; say('  live way, all articles in random order, 6 times: F1 %.3f to %.3f' % (min(rand), max(rand)))
    add('live way, newest first', live(D, 'W', None, 'back', bars)[0]); table('Variants, cut chosen on the other four sets', ['variant', *SETS, 'together', 'against EQUAL'], R)
    OUT['B4'] = dict(variants=R, rounding=J, ties=ties, random_order=rand); by_size(D); same_minute(D); edges(D); cut_by_size(D); missing_text(D)

def online(M, h, bar):
    """group_online of the live app, the same rule computed for all open events at once (checked against the original)"""
    n = len(M); own = np.empty(n, int); L = np.zeros(n); last = np.full(n, -np.inf); k = 0
    for i in range(n):
        s = np.bincount(own[:i], M[i, :i], max(k, 1))[:k]; v = np.where(h[i] - last[:k] <= 72, s / np.sqrt(np.maximum(L[:k], 1e-12)), -1)
        if k and v.max() >= bar: e = k - 1 - int(v[::-1].argmax()); L[e] += 2 * s[e] + M[i, i]     # equal scores: the later event, as in the original
        else: e = k; k += 1; L[e] = M[i, i]
        own[i] = e; last[e] = h[i]
    return own

def live(D, key, rng=None, order='time', bars=None):
    """the live way on our table -> groups and thresholds; without given thresholds they are chosen on the other four sets"""
    G = {}; steps = CUTS if bars is None else None
    for s in SETS:
        d = D[s]; n = d['n']; o = np.lexsort((rng.random(n) if rng else np.arange(n), d['h'])); o = rng.permutation(n) if order == 'all' else o[::-1] if order == 'back' else o
        M = d[key].astype(float).copy(); np.fill_diagonal(M, 1); M = M[np.ix_(o, o)]; h = d['h'][o] if order == 'time' else np.zeros(n); G[s] = []
        for b in (steps if bars is None else [bars[s]]): p = np.empty(n, int); p[o] = online(M, h, b); G[s].append(p)
    if bars is not None: return {s: G[s][0] for s in SETS}, bars
    k = leave_one_out({s: np.array([f1(count(s, x)) for x in G[s]]) for s in SETS}); return {s: G[s][k[s]] for s in SETS}, {s: float(CUTS[k[s]]) for s in SETS}

def check_online(D):
    d = D['mid']; M = d['W'].astype(float).copy(); np.fill_diagonal(M, 1); when = [(datetime(2026, 1, 1) + timedelta(hours=float(x) * 4)).isoformat() for x in d['h']]     # hours times 4, so that the 72 hour rule is used
    for b in (.2, .3, .45): assert same_groups(online(M, d['h'] * 4., b), np.array(group_online(M, when, b))), 'online() differs from the live app'
    say('  fast copy of the live way gives the same groups as the live app code (set mid, 3 thresholds)')

def by_size(D):
    """large events: how many cards, how much is found, and does a late member miss the grown group?"""
    A_ = np.zeros((5, 5)); late = np.zeros((4, 2))
    for s in SETS:
        d = D[s]; z = np.bincount(d['y'])
        for e in np.flatnonzero(z > 1):
            m = np.flatnonzero(d['y'] == e); c = np.bincount(d['g'][m]); u = np.triu_indices(len(m), 1); A_[size_bin(z[e])] += [1, (c > 0).sum(), (c * (c - 1) / 2).sum(), len(u[0]), (d['M'][np.ix_(m, m)][u] >= d['cut']).sum()]
            if len(m) >= 4: late += [[v.sum(), len(v)] for v in np.array_split(d['g'][m] == c.argmax(), 4)]
    table('Large events', ['size', 'events', 'cards per event', 'share of pairs joined', 'share of pairs with likeness over the cut'], [[SIZES[k], int(r[0]), r[1] / r[0], r[2] / r[3], r[4] / r[3]] for k, r in enumerate(A_)]); say('  events of 4+: share of members on the main card, first to last quarter in time:', ' '.join('%.2f' % (a / b) for a, b in late)); OUT['B4'].update(by_size=A_.tolist(), late=late.tolist())

def same_minute(D):
    r = np.zeros((2, 4))
    for s in SETS: d = D[s]; a, b = np.triu_indices(d['n'], 1); m = (abs(d['h'][a] - d['h'][b]) < 1 / 60); t, j = d['y'][a] == d['y'][b], d['g'][a] == d['g'][b]; r += [[m.sum(), (t & m).sum(), (j & m).sum(), (t & j & m).sum()], [(~m).sum(), (t & ~m).sum(), (j & ~m).sum(), (t & j & ~m).sum()]]
    table('Articles of the same minute', ['pairs', 'all', 'true', 'joined', 'precision', 'recall'], [[k, int(v[0]), int(v[1]), int(v[2]), v[3] / v[2], v[3] / v[1]] for k, v in zip(('same minute', 'other'), r)]); OUT['B4']['same_minute'] = r.tolist()

def edges(D):
    r = np.zeros((2, 3))
    for s in SETS: d = D[s]; a, b = np.triu_indices(d['n'], 1); e = np.minimum(d['h'], d['h'].max() - d['h']) < .1 * d['h'].max(); m = e[a] | e[b]; t, j = d['y'][a] == d['y'][b], d['g'][a] == d['g'][b]; r += [[(t & k).sum(), (j & k).sum(), (t & j & k).sum()] for k in (m, ~m)]
    table('Edge of the window (first or last tenth of the time)', ['pairs', 'true', 'joined', 'precision', 'recall', 'F1'], [[k, int(v[0]), int(v[1]), v[2] / v[1], v[2] / v[0], 2 * v[2] / (v[0] + v[1])] for k, v in zip(('one article at the edge', 'both inside'), r)]); OUT['B4']['edges'] = r.tolist()

def cut_by_size(D):
    """joins of the real tree by size of the new group: share of right cross pairs at each height"""
    R = {}
    for s in SETS:
        d = D[s]; right, pairs = pair_table(d['t'], d['y']); n = d['n']
        for k, (a, b) in enumerate(d['t'][:, :2].astype(int)):
            x = n + k; v = 1 - d['t'][k, 2]
            if v >= .12: q = R.setdefault((min(int((v - .12) / .05), 5), int(size_bin(int(d['t'][k, 3])))), np.zeros(3)); q += [1, right[x] - right[a] - right[b], pairs[x] - pairs[a] - pairs[b]]
    cell = lambda q: '-' if q is None else '%.2f (%d)' % (q[1] / q[2], q[0]); table('One cut for all sizes? share of right pairs in the joins of the tree (number of joins); a join pays from about .35', ['likeness at the join', *('to size ' + z for z in SIZES)], [['%.2f to %.2f' % (.12 + .05 * h, .17 + .05 * h) if h < 5 else 'over .37'] + [cell(R.get((h, k))) for k in range(5)] for h in range(6)]); OUT['B4']['cut_by_size'] = {f'{a},{b}': v.tolist() for (a, b), v in R.items()}

def missing_text(D):
    """four clues where both have text, three where not: is the same likeness worth the same?"""
    r = []
    for name, want in (('both have text', True), ('text missing', False)):
        P = [(D[s]['M'][K.S[s]['i'], K.S[s]['j']], K.S[s]['same'], (K.S[s]['C']['both'] > .5) == want) for s in SETS]; m, t, k = map(np.concatenate, zip(*P)); m, t = m[k], t[k]; F = [2 * (t & (m >= c)).sum() / ((m >= c).sum() + t.sum()) for c in CUTS]; b = (m >= .20) & (m < .28); r.append([name, int(t.sum()), auc(m[t], m[~t]), max(F), float(CUTS[int(np.argmax(F))]), float(t[b].mean())])
    table('Text missing: single pairs, no groups', ['pairs', 'true', 'AUC', 'best F1 of single pairs', 'at cut', 'true share at likeness .20 to .28'], r); OUT['B4']['missing_text'] = r


# ---------- B5 ----------
LOW = np.round(np.arange(.14, .38, .02), 2)             # the same choices came out with .10 to .44
def pick(F):
    """F[s] = table (settings x cuts) of F1 -> {s: (setting, cut) chosen on the other sets}, cuts smoothed over three neighbours"""
    out = {}
    for s in F: m = np.mean([F[q] for q in F if q != s], 0); z = (m[:, :-2] + m[:, 1:-1] + m[:, 2:]) / 3; a, b = np.unravel_index(int(z.argmax()), z.shape); out[s] = (int(a), int(b) + 1)
    return out

def run_trial(D, settings, make):
    """make(s, setting, cut) -> groups. -> groups of the left-out sets, chosen values"""
    F = {s: np.array([[f1(count(s, make(s, a, c))) for c in LOW] for a in settings]) for s in SETS}; k = pick(F); return {s: make(s, settings[k[s][0]], LOW[k[s][1]]) for s in SETS}, {s: (settings[k[s][0]], float(LOW[k[s][1]])) for s in SETS}

def branch_rule(D, s, c, d=0., g=0.):
    """the largest branches with likeness >= c + d*log2(size/2) and at least g above the parent"""
    _, h, up, size = D[s]['nodes']; par = np.where(up >= 0, h[up], 0); ok = (h >= c + d * np.log2(np.maximum(size, 2) / 2) - 1e-6) & (h - par >= g); return take(D[s]['t'], ok)

def second_pass(D, s, a, c):
    M = D[s]['M']; p = K.cut(D[s]['t'], c); z = np.bincount(p); cards = np.flatnonzero(z > 1); alone = np.flatnonzero(z[p] == 1); out = p.copy()
    if not len(cards) or not len(alone): return p
    v = np.stack([np.sort(M[np.ix_(alone, p == x)], 1)[:, -2:].mean(1) for x in cards], 1); k = v.argmax(1); m = v.max(1) >= a; out[alone[m]] = cards[k[m]]; return np.unique(out, return_inverse=True)[1]

SPLIT = {}
def bits_split(D, s, c):
    import zoom
    S = K.S[s]; p = K.cut(D[s]['t'], c); out = p.copy(); new = p.max() + 1; prob = np.exp(-S['idf'])
    for x in np.flatnonzero(np.bincount(p) >= 4):
        m = np.flatnonzero(p == x); key = (s, tuple(m))
        if key not in SPLIT: B = np.zeros((len(m), len(prob)), bool); [B[r].__setitem__(S['words'][a], True) for r, a in enumerate(m)]; SPLIT[key] = zoom.zoom(B, prob, most=2, copies=20)[-1]
        q = SPLIT[key]; out[m[q > 0]] = new + q[q > 0]; new += q.max() + 1
    return np.unique(out, return_inverse=True)[1]

LEARN = [0, 1, 2, 4, 5, 8, 10, 11]                        # places in SIGNS
def joins(D, s):
    """every join of the tree: its signs, right cross pairs, all cross pairs"""
    who, X = branch_signs(D, s); t = D[s]['t']; n = D[s]['n']; right, pairs = pair_table(t, D[s]['y']); a, b = t[who - n, 0].astype(int), t[who - n, 1].astype(int); X = X[:, LEARN].copy(); X[:, 4] = np.log2(X[:, 4]); return who, X, right[who] - right[a] - right[b], pairs[who] - pairs[a] - pairs[b]

def learn(J, sets):
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    X = np.vstack([J[s][1] for s in sets]); r = np.concatenate([J[s][2] for s in sets]); z = np.concatenate([J[s][3] for s in sets]); w = np.sqrt(z) / z        # a join of many pairs counts more, but only by the root
    return make_pipeline(StandardScaler(), LogisticRegression(C=.3, max_iter=2000)).fit(np.vstack([X, X]), np.r_[np.ones(len(r)), np.zeros(len(r))], logisticregression__sample_weight=np.r_[r * w, (z - r) * w])

def expected_best(D, J, s, model, price):
    """branches with the highest expected 2*right - price*joined"""
    t, n = D[s]['t'], D[s]['n']; who, X, _, z = J[s]; q = np.zeros(2 * n - 1); q[who] = model.predict_proba(X)[:, 1] * z; size = np.r_[np.ones(n), t[:, 3]]; R = np.zeros(2 * n - 1)
    for k, (a, b) in enumerate(t[:, :2].astype(int)): R[n + k] = R[a] + R[b] + q[n + k]
    return best_branches(t, 2 * R - price * size * (size - 1) / 2)

def learned_join(D):
    """the price is chosen on the four learning sets, each judged by a model that has not seen it"""
    J = {s: joins(D, s) for s in SETS}; know = type('M', (), dict(predict_proba=lambda self, X: np.column_stack([1 - self.q, self.q])))()
    for s in SETS:                                          # check: with the true chances the method must reach the perfect branches
        know.q = J[s][2] / J[s][3]; P, F = best_f1_branches({s: D[s]['t']}, {s: D[s]['y']}); D[s]['known'] = f1(count(s, expected_best(D, J, s, know, F))), F
    say('  T5 with true chances instead of learned ones, and the perfect branches:', ' '.join('%s %.3f %.3f' % (s, *D[s]['known']) for s in SETS))
    prices = np.round(np.arange(.4, 1.5, .1), 1); G, use, W = {}, {}, []
    for s in SETS:
        four = [q for q in SETS if q != s]; F = np.array([[f1(count(q, expected_best(D, J, q, m, v))) for v in prices] for q in four for m in [learn(J, [x for x in four if x != q])]]); k = smooth_best(F.mean(0)); m = learn(J, four); G[s] = expected_best(D, J, s, m, prices[k]); use[s] = float(prices[k]); W.append(m[-1].coef_[0])
    say('  T5, weight of each sign (mean of five fits):', ', '.join('%s %+.2f' % (SIGNS[k], v) for k, v in zip(LEARN, np.mean(W, 0)))); return G, use

def reader(groups, truth):
    """cards of 2+, of them with one event only; events of 2+, of them on one card (others may be there too), and alone on it"""
    r = np.zeros(5)
    for s, p in groups.items():
        y = truth[s]; m = np.zeros((y.max() + 1, p.max() + 1)); np.add.at(m, (y, p), 1); z, e = m.sum(0), m.sum(1); r += [(z > 1).sum(), ((z > 1) & ((m > 0).sum(0) == 1)).sum(), (e > 1).sum(), ((e > 1) & ((m > 0).sum(1) == 1)).sum(), sum(z[m[x].argmax()] == e[x] == m[x].max() for x in np.flatnonzero(e > 1))]
    return [int(r[0]), r[1] / r[0], r[3] / r[2], r[4] / r[2]]

def redraw(G, H, truth, times=400):
    """95% interval of F1(G) - F1(H) when whole events are drawn again"""
    c2 = lambda n: n * (n - 1) / 2; g = np.random.default_rng(5); W = [{s: np.bincount(g.integers(0, y.max() + 1, y.max() + 1), minlength=y.max() + 1).astype(float) for s, y in truth.items()} for _ in range(times)]
    def sums(P):
        T = {}
        for s, p in P.items(): m = np.zeros((truth[s].max() + 1, p.max() + 1)); np.add.at(m, (truth[s], p), 1); m = m[:, m.sum(0) > 1]; T[s] = c2(m).sum(1), np.triu(m @ m.T, 1), c2(np.bincount(truth[s]))
        out = []
        for w in W: r = np.zeros(2); r += sum(np.array([2 * w[s] @ a, w[s] @ a + w[s] @ x @ w[s] + w[s] @ b]) for s, (a, x, b) in T.items()); out.append(r[0] / r[1])
        return np.array(out)
    one = {s: np.ones(y.max() + 1) for s, y in truth.items()}; keep = W; W = [one]; assert abs(sums(G)[0] - scores(G)[-1]) < 1e-9, 'redraw does not give F1'; W = keep
    if 'base' not in SPLIT: SPLIT['base'] = sums(H)
    return np.quantile(sums(G) - SPLIT['base'], [.025, .975])

def B5(D):
    y = {s: D[s]['y'] for s in SETS}; base = {s: D[s]['g'] for s in SETS}
    for s in SETS: mem, h, up = nodes(D[s]['t']); D[s]['nodes'] = mem, h, up, np.array([len(m) for m in mem]); assert same_groups(branch_rule(D, s, .22), K.cut(D[s]['t'], .22))
    gaps = [0., .02, .04, .06, .08, .10, .14]; slopes = [-.06, -.04, -.03, -.02, -.01, 0., .02, .04]
    T = {'EQUAL': (base, {s: D[s]['cut'] for s in SETS}), 'T1 GAP': run_trial(D, gaps, lambda s, g, c: branch_rule(D, s, c, 0., g)), 'T2 SIZE CUT': run_trial(D, slopes, lambda s, d, c: branch_rule(D, s, c, d)), 'T3 SECOND PASS': run_trial(D, [9., .20, .24, .28, .32, .36, .40], lambda s, a, c: second_pass(D, s, a, c)), 'T4 BITS SPLIT': run_trial(D, [0], lambda s, a, c: bits_split(D, s, c) if .12 <= c <= .30 else K.cut(D[s]['t'], c)), 'T5 LEARNED JOIN': learned_join(D), 'T6 SIZE + GAP': run_trial(D, [(d, g) for d in slopes for g in gaps[:6]], lambda s, a, c: branch_rule(D, s, c, *a))}
    R, Q = [], []; e = scores(base)
    for name, (G, use) in T.items(): f = scores(G); lo, hi = redraw(G, base, y); w = sum(a > b + 1e-9 for a, b in zip(f[:5], e)); c = sum(count(s, G[s]) for s in SETS); R.append([name, *f, f[-1] - e[-1], f'{lo:+.3f} to {hi:+.3f}', f'{w} of 5', c[0] / c[1], c[0] / c[2], 'LEAD' if f[-1] > e[-1] and w >= 4 and lo > 0 else '-']); Q.append([name, *reader(G, y)]); say('  chosen for', name, use)
    table('B5 REPAIR TRIALS, F1, chosen on four sets and read on the fifth', ['trial', *SETS, 'together', 'against EQUAL', '95%', 'better on', 'precision', 'recall', 'verdict'], R)
    head = ['trial', 'cards of 2+', 'one event only', 'events shown whole', 'whole and alone']; table('What a reader sees, by set: share of cards with one event only / share of events whole on one card', ['trial', *SETS], [[name, *('%.2f / %.2f' % tuple(reader({s: G[s]}, {s: y[s]})[1:3]) for s in SETS)] for name, (G, _) in T.items()]); table('What a reader sees (all five sets)', head, Q)
    P = {'EQUAL, cut %.2f' % c: {s: K.cut(D[s]['t'], c) for s in SETS} for c in (.18, .22, .26, .30, .34)}; table('For comparison, not a trial: EQUAL at fixed cuts', head + ['F1'], [[k, *reader(G, y), scores(G)[-1]] for k, G in P.items()]); OUT['B5'] = dict(trials=R, reader=Q, chosen={k: v[1] for k, v in T.items()})


if __name__ == '__main__':
    say('Five USED sets, AI labels: gains are leads, not proof.'); self_check(); D = load(); ask = sys.argv[1:] or ['B1', 'B2', 'B3', 'B4', 'B5']
    for name in ask: globals()[name](D); say(f'[{name} done, {time.time() - T0:.0f} s]')
    if len(sys.argv) == 1:
        to = A / 'results/debug'; to.mkdir(exist_ok=True); (to / 'back.txt').write_text('\n'.join(LINES), 'utf-8'); json.dump(OUT, open(to / 'back.json', 'w'), indent=1, default=lambda x: x.tolist() if hasattr(x, 'tolist') else str(x))
