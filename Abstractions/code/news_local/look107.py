"""look107, the voices: weights for each voice, learned from how often a voice is right. Card C71.   look107.py check | fit | after | read
Base: results/base2 (menus out, exact numbers). Five USED sets, so every gain is a lead, not proof. No language model, no neural network.

FIXED BEFORE ANY SCORE WAS SEEN (only EQUAL .7226 on the repaired base was known). All arms are reported.
A voice's SCORE is its cosine times the time factor e^(-hours/48), so time enters every arm in the same way. A LIKELY pair: some voice's cosine is .10 or more.
In learning, every set counts the same, and an event of m articles counts like m - 1 pairs, not m(m-1)/2, so no big event can take over.
  E   equal mean of letters, words, lead and text (text only where both articles have it)
  N   the same without letters; without words; without lead; without text
  W   weighted mean of the same voices; weights not negative, sum 1. Learned by logistic loss on likely pairs: chance of a true pair =
      logistic(slope x (weighted mean - level)). Punished for leaving equal weights: strength x sum (4w - 1)^2; the strength (.0003, .003, .03, .3)
      has the smallest loss on learning sets left out in turn. F1 of groups is not used.
  V   evidence: scores are cut in 10 classes holding equal shares of the true pairs; evidence of a class = log(share of the true pairs in it /
      share of the wrong likely pairs in it), made never falling (pool adjacent violators), straight lines between the middles of the classes.
      Sum over the voices (missing text says nothing), one shrink factor and one starting level by logistic regression -> a chance.
  V+  V with four states of a pair (both have text or not; both have an excerpt or not): each state has its own curves, pulled towards the common
      curve as if 50 more true and 500 more wrong pairs had been seen; and the state itself is evidence.
  R   E, but a pair is lifted to just over the cut (cut + .02) when one voice's score is over the level above which that voice ALONE is right
      in 90% of the likely pairs (lowest such level with 20 pairs or more above it).
  control: V learned with labels shuffled among likely pairs of like mean likeness (20 classes per set), three draws. It knows how alike true pairs
      are on the whole, but not which voice is right when the voices disagree.
JUDGING: a set is read with a rule and a cut that never saw it. The cut is chosen on the other four sets (best mean of three neighbouring cuts), where each of
the four is grouped by a rule learned on the remaining three. Groups: average link, one cut. Cuts: E, N, W, R .10 to .70 by .02; chances .04 to .80 by .02.
AFTERWARDS (added after the table was seen, so not arms, only to understand it): the control had also lost the rule "a big event counts like m - 1 pairs",
because dealt labels have no events. So V and W are learned once more with every pair counting the same (V plain, W plain): V plain against the control is the
fair comparison. And the last lines count what R lifts, and give every arm its best cut on each set (with labels, a ceiling)."""
import json, sys, time
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
import base2

OUT = base2.A / 'results/look107'
VOICES, SETS = base2.VOICES, base2.SETS
CHANCE = np.round(np.arange(.04, .81, .02), 2)
STRENGTHS = (.0003, .003, .03, .3)
CLASSES, SURE, LEAST = 10, .9, 20
NAMES = {'E': 'E equal', 'N letters': 'without letters', 'N words': 'without words', 'N lead': 'without lead', 'N text': 'without text',
         'W': 'W learned weights', 'V': 'V evidence', 'V+': 'V+ evidence + state', 'R': 'R voice overrules',
         'V plain': 'afterwards: V plain', 'W plain': 'afterwards: W plain',
         'C1': 'control: shuffled 1', 'C2': 'control: shuffled 2', 'C3': 'control: shuffled 3'}
t0 = time.time()


# ---------- the pairs of one set ----------
def prepare(d):
    """Adds X (scores of the four voices), has (which voices can speak), likely, weight (for learning), state."""
    d['X'] = np.column_stack([d[v] * d['t'] for v in VOICES]).astype(np.float32)
    d['has'] = np.ones_like(d['X'])
    d['has'][:, 3] = d['both_text']
    d['likely'] = np.flatnonzero(np.maximum.reduce([d[v] for v in VOICES]) >= .10)
    size = np.bincount(d['y'])[d['y'][d['i']]]
    d['weight'] = np.where(d['same'], 2 / np.maximum(size, 1), 1.).astype(np.float64)
    e = d['has_excerpt']
    d['state'] = 2 * d['both_text'].astype(int) + (e[d['i']] & e[d['j']])
    return d


def gather(D, names, labels=None, plain=False):
    """The likely pairs of the learning sets in one table; every set has total weight 1."""
    part = []
    for s in names:
        d, k = D[s], D[s]['likely']
        same = d['same'][k] if labels is None else labels[s]
        w = d['weight'][k] if labels is None and not plain else np.ones(len(k))
        part.append((d['X'][k], d['has'][k], same, w / w.sum(), d['state'][k]))
    return [np.concatenate(x) for x in zip(*part)]


# ---------- W: learned weights ----------
def mean_of(X, has, w):
    return (X @ w) / np.maximum(has @ w, 1e-9)


def loss_w(z, X, has, same, weight, strength):
    w = np.exp(z[:4] - z[:4].max())
    w /= w.sum()
    a = np.exp(z[5]) * (mean_of(X, has, w) - z[4])
    return float((weight * np.logaddexp(0, np.where(same, -a, a))).sum() / weight.sum() + strength * ((4 * w - 1) ** 2).sum())


def fit_w(T, strength):
    X, has, same, weight, _ = T
    r = minimize(loss_w, np.r_[np.zeros(4), .25, np.log(20.)], (X, has, same, weight, strength), method='L-BFGS-B', bounds=[(-8, 8)] * 4 + [(0, 1), (0, 6)])
    w = np.exp(r.x[:4] - r.x[:4].max())
    return dict(w=w / w.sum(), z=r.x, loss=r.fun)


def rule_w(D, names, plain=False):
    """The strength is chosen by the plain loss on each learning set left out."""
    test = []
    for k in STRENGTHS:
        test.append(sum(loss_w(fit_w(gather(D, [q for q in names if q != s], plain=plain), k)['z'], *gather(D, [s], plain=plain)[:4], 0) for s in names))
    k = STRENGTHS[int(np.argmin(test))]
    return dict(fit_w(gather(D, names, plain=plain), k), strength=k)


# ---------- V: evidence ----------
def rising(v, w):
    """Pool adjacent violators: the nearest never-falling row."""
    out = []
    for x, m in zip(v, w):
        out.append([x, m, 1])
        while len(out) > 1 and out[-2][0] > out[-1][0]:
            b, a = out.pop(), out.pop()
            out.append([(a[0] * a[1] + b[0] * b[1]) / (a[1] + b[1]), a[1] + b[1], a[2] + b[2]])
    return np.concatenate([[x] * n for x, _, n in out])


def shares(x, same, weight, edges):
    """Effective numbers of true and of wrong pairs in every class of scores."""
    k = np.searchsorted(edges, x, 'right')
    true, wrong = (np.bincount(k[m], weight[m], len(edges) + 1) for m in (same, ~same))
    return true * same.sum() / max(true.sum(), 1e-12), wrong * (~same).sum() / max(wrong.sum(), 1e-12)


def curve(x, same, weight, common=None):
    """Points of the curve (score, evidence). With common: same classes, pulled towards the common shares."""
    if common is None:
        o = np.argsort(x[same])
        c = np.cumsum(weight[same][o])
        edges = np.unique(x[same][o][np.searchsorted(c, c[-1] * np.arange(1, CLASSES) / CLASSES)])
        a, b = shares(x, same, weight, edges)
        middle = np.array([np.median(x[same & (np.searchsorted(edges, x, 'right') == k)]) if a[k] > 0 else edges[min(k, len(edges) - 1)] for k in range(len(edges) + 1)])
        a, b = a + .5, b + .5
    else:
        edges, middle = common['edges'], common['at']
        a, b = shares(x, same, weight, edges)
        a, b = a + 50 * common['true'], b + 500 * common['wrong']
    e = rising(np.log(a / a.sum()) - np.log(b / b.sum()), a + b)
    return dict(edges=edges, at=np.maximum.accumulate(middle), evidence=e, true=a / a.sum(), wrong=b / b.sum())


def add_up(rule, X, has, state):
    total = np.zeros(len(X))
    for q in np.unique(state) if rule['states'] else [None]:
        m = slice(None) if q is None else state == q
        C = rule['curves'] if q is None else rule['states'][q]['curves']
        total[m] += sum(np.interp(X[m, v], C[v]['at'], C[v]['evidence']) * has[m, v] for v in range(4)) + (0 if q is None else rule['states'][q]['itself'])
    return total


def fit_v(T, by_state):
    X, has, same, weight, state = T
    ok = [has[:, v] > 0 for v in range(4)]
    rule = dict(curves=[curve(X[m, v], same[m], weight[m]) for v, m in enumerate(ok)], states={})
    if by_state:
        a, b = shares(state, same, weight, np.arange(1, 4))
        for q in range(4):
            m = [o & (state == q) for o in ok]
            rule['states'][q] = dict(itself=float(np.log((a[q] + 1) / (a.sum() + 4)) - np.log((b[q] + 1) / (b.sum() + 4))),
                                     curves=[curve(X[m[v], v], same[m[v]], weight[m[v]], rule['curves'][v]) for v in range(4)])
    e = add_up(rule, X, has, state)
    loss = lambda z: float((weight * np.logaddexp(0, np.where(same, -1, 1) * (z[0] * e + z[1]))).sum() / weight.sum())
    rule['shrink'], rule['start'] = minimize(loss, [.5, -3.], method='L-BFGS-B', bounds=[(.01, 3), (-15, 5)]).x
    return rule


def chance(rule, d):
    return expit(rule['shrink'] * add_up(rule, d['X'], d['has'], d['state']) + rule['start']).astype(np.float32)


def shuffled(D, seed):
    """Labels of the likely pairs dealt anew among pairs of like mean likeness."""
    g, out = np.random.default_rng(seed), {}
    for s, d in D.items():
        k = d['likely']
        m = base2.equal(d)[k]
        same = d['same'][k].copy()
        c = np.searchsorted(np.quantile(m, np.r_[np.arange(.5, 1, .1), np.linspace(.91, .995, 14)]), m)
        for q in np.unique(c):
            w = np.flatnonzero(c == q)
            same[w] = same[g.permutation(w)]
        out[s] = same
    return out


# ---------- R: a voice may overrule ----------
def fit_r(T):
    X, has, same, weight, _ = T
    level = []
    for v in range(4):
        o = np.argsort(-X[:, v])
        share = np.cumsum(same[o]) / np.arange(1, len(o) + 1)
        ok = np.flatnonzero((share >= SURE) & (np.arange(1, len(o) + 1) >= LEAST))
        level.append(float(X[o[ok[-1]], v]) if len(ok) else np.inf)
    return np.array(level)


# ---------- judging ----------
def grouped(row, cuts, lift=None):
    """{cut: groups}. lift: the pairs a voice is sure of; they are put just over each cut before the tree is built."""
    if lift is None:
        t = base2.tree(row)
        return {float(c): base2.cut(t, c) for c in cuts}
    return {float(c): base2.cut(base2.tree(np.where(lift, np.maximum(row, c + .02), row)), c) for c in cuts}


def honest(D, learn, score, cuts):
    """learn(names) -> rule; score(rule, d) -> row, or (row, lifted pairs). Returns groups, cut and order for every set left out."""
    F = base2.f1
    rules, curves, out = {}, {}, {}

    def get(names):
        if names not in rules:
            rules[names] = learn(names)
        return rules[names]

    for s in SETS:
        others = tuple(q for q in SETS if q != s)
        for q in others:
            three = tuple(x for x in others if x != q)
            r = score(get(three), D[q])
            G = grouped(*((r[0], cuts, r[1]) if isinstance(r, tuple) else (r, cuts)))
            curves[s, q] = [F(base2.count(D[q]['y'], G[float(c)])) for c in cuts]
        r = score(get(others), D[s])
        row, lift = r if isinstance(r, tuple) else (r, None)
        c = base2.choose([curves[s, q] for q in others], cuts)
        G = grouped(row, cuts, lift)
        out[s] = dict(groups=G[c], cut=c, best=max(F(base2.count(D[s]['y'], g)) for g in G.values()), row=row if lift is None else np.where(lift, np.maximum(row, c + .02), row))
    return out, {s: get(tuple(q for q in SETS if q != s)) for s in SETS}


def precision_of_order(value, same):
    """Average precision; equal values count as one step."""
    o = np.argsort(-value, kind='stable')
    v, s = value[o], same[o]
    end = np.r_[np.flatnonzero(np.diff(v)), len(v) - 1]
    right = np.cumsum(s)[end]
    return float((np.diff(np.r_[0, right]) * right / (end + 1)).sum() / max(s.sum(), 1))


# ---------- checks ----------
def made_up(seed, n=6000):
    """Four voices: 0 good, 1 pure noise, 2 weak, 3 good but often silent."""
    g = np.random.default_rng(seed)
    same = g.random(n) < .1
    X = np.clip(np.column_stack([.2 + .25 * same + .07 * g.standard_normal(n), .25 + .1 * g.standard_normal(n), .2 + .05 * same + .1 * g.standard_normal(n), .2 + .25 * same + .07 * g.standard_normal(n)]), 0, 1)
    has = np.ones_like(X)
    has[:, 3] = g.random(n) < .5
    X[:, 3] *= has[:, 3]
    return [X, has, same, np.full(n, 1 / n), g.integers(0, 4, n)]


def check():
    T = made_up(1)
    r = fit_w(T, .0003)
    start = loss_w(np.r_[np.zeros(4), .25, np.log(20.)], *T[:4], .0003)
    assert r['loss'] < start * .8 and r['w'][0] > .3 and r['w'][3] > .3 and r['w'][1] < .03, r
    assert abs(fit_w(T, 1e4)['w'] - .25).max() < .01, 'strong shrinking must give equal weights'
    v = fit_v(T, False)
    span = [np.ptp(c['evidence']) for c in v['curves']]
    assert span[0] > 3 and span[3] > 3 and span[1] < .5, span
    assert all((np.diff(c['evidence']) >= -1e-12).all() for c in v['curves'])
    U = made_up(2)
    e = [precision_of_order(x, U[2]) for x in (mean_of(U[0], U[1], np.full(4, .25)), mean_of(U[0], U[1], r['w']), add_up(v, U[0], U[1], U[4]), add_up(fit_v(T, True), U[0], U[1], U[4]))]
    assert min(e[1:]) > e[0] + .02 and abs(e[2] - e[3]) < .02, e
    assert rising([1, 3, 2, 4], [1, 1, 1, 1]).tolist() == [1, 2.5, 2.5, 4]
    x = np.r_[np.linspace(.9, .5, 50), np.linspace(.49, .1, 200)]
    level = fit_r([np.column_stack([x] * 4), None, np.arange(250) < 50, None, None])
    assert ((level > .47) & (level < .5)).all(), level
    g = np.random.default_rng(3)
    y = {s: np.repeat(np.arange(60), 5) for s in 'ab'}
    def noisy(p): return {s: np.where(g.random(300) < .15, g.integers(0, 60, 300), v) for s, v in p.items()}
    inside = sum(lo <= 0 <= hi for lo, hi in (interval(noisy(y), noisy(y), y, 500) for _ in range(20)))
    assert inside >= 17, ('two equal arms: 0 inside the interval in', inside, 'of 20')
    assert interval(y, noisy(y), y, 500)[0] > 0
    assert np.allclose(interval(y, y, y, 100), 0)
    print('self-checks passed: weights', np.round(r['w'], 2), '| height of the curves', np.round(span, 1), '| order: equal %.3f, W %.3f, V %.3f, V+ %.3f' % tuple(e), '| 0 inside for equal arms %d of 20' % inside)


# ---------- the numbers ----------
def table(y, g):
    m = np.zeros((y.max() + 1, g.max() + 1), np.float32)
    np.add.at(m, (y, g), 1)
    two = lambda x: x * (x - 1) / 2
    return two(m).sum(1), np.triu(m @ m.T, 1), two(np.bincount(y))


def scores(P, W):
    """F1 for every row of event weights. P, W: {set: ...}."""
    c = 0
    for s in P:
        w = np.atleast_2d(W[s]).astype(np.float32)
        r = w @ P[s][0]
        c = c + np.array([r, r + ((w @ P[s][1]) * w).sum(1), w @ P[s][2]])
    return 2 * c[0] / (c[1] + c[2])


def draws(Y, times):
    g = np.random.default_rng(107)
    return {s: np.array([np.bincount(g.integers(0, n, n), minlength=n) for _ in range(times)]) for s, n in ((s, y.max() + 1) for s, y in Y.items())}


def interval(a, b, Y, times=1000):
    """95% interval of F1(a) - F1(b), events drawn anew."""
    W = draws(Y, times)
    return np.quantile(scores({s: table(Y[s], a[s]) for s in Y}, W) - scores({s: table(Y[s], b[s]) for s in Y}, W), [.025, .975])


def reader(G, Y):
    """Share of cards of 2 or more with one event only; share of events of 2 or more shown on one card."""
    r = np.zeros(4)
    for s, p in G.items():
        m = np.zeros((Y[s].max() + 1, p.max() + 1))
        np.add.at(m, (Y[s], p), 1)
        z, e = m.sum(0), m.sum(1)
        r += [(z > 1).sum(), ((z > 1) & ((m > 0).sum(0) == 1)).sum(), (e > 1).sum(), ((e > 1) & ((m > 0).sum(1) == 1)).sum()]
    return r[1] / r[0], r[3] / r[2]


def fit(after=False):
    D = {s: prepare(d) for s, d in base2.load().items()}
    OUT.mkdir(exist_ok=True)
    out = json.load(open(OUT / 'look107.json')) if after else dict(sets={s: d['y'].tolist() for s, d in D.items()}, arms={}, rules={})
    same = np.concatenate([D[s]['same'] for s in SETS])
    none = lambda names: None
    evidence = lambda by, L=None: (lambda names: fit_v(gather(D, names, L), by))
    arms = {'E': (none, lambda r, d: base2.equal(d), base2.CUTS)}
    for v in VOICES:
        arms['N ' + v] = (none, lambda r, d, v=v: base2.equal(d, [x for x in VOICES if x != v]), base2.CUTS)
    arms['W'] = (lambda names: rule_w(D, names), lambda r, d: mean_of(d['X'], d['has'], r['w']), base2.CUTS)
    arms['V'] = (evidence(False), chance, CHANCE)
    arms['V+'] = (evidence(True), chance, CHANCE)
    for k in (1, 2, 3):
        arms[f'C{k}'] = (evidence(False, shuffled(D, k)), chance, CHANCE)
    arms['R'] = (lambda names: fit_r(gather(D, names)), lambda r, d: (base2.equal(d), (d['X'] >= r).any(1)), base2.CUTS)
    if after:
        arms = {'V plain': (lambda names: fit_v(gather(D, names, plain=True), False), chance, CHANCE),
                'W plain': (lambda names: rule_w(D, names, True), arms['W'][1], base2.CUTS)}
        r = {}
        for s in SETS:
            d, g = D[s], np.array(out['arms']['E'][s]['groups'])
            up = (d['X'] >= np.array(out['rules']['R'][s])).any(1)
            under = up & (base2.equal(d) < out['arms']['R'][s]['cut'])
            new = up & (g[d['i']] != g[d['j']])
            r[s] = [int(x) for x in (up.sum(), (up & d['same']).sum(), under.sum(), (under & d['same']).sum(), new.sum(), (new & d['same']).sum())]
        out['lifted'] = r
    plain = lambda x: x.tolist() if hasattr(x, 'tolist') else {str(k): plain(v) for k, v in x.items()} if isinstance(x, dict) else [plain(v) for v in x] if isinstance(x, (list, tuple)) else x
    for a, (learn, score, cuts) in arms.items():
        got, rules = honest(D, learn, score, cuts)
        out['arms'][a] = {s: dict(groups=x['groups'].tolist(), cut=x['cut'], best=x['best'], order=precision_of_order(x['row'], D[s]['same'])) for s, x in got.items()}
        out['arms'][a]['order'] = precision_of_order(np.concatenate([got[s]['row'] for s in SETS]), same)
        out['rules'][a] = plain(rules)
        print(a, f'{time.time() - t0:.0f} s', flush=True)
        json.dump(out, open(OUT / 'look107.json', 'w'))


def read():
    J = json.load(open(OUT / 'look107.json'))
    Y = {s: np.array(y) for s, y in J['sets'].items()}
    G = {a: {s: np.array(J['arms'][a][s]['groups']) for s in SETS} for a in J['arms']}
    P = {a: {s: table(Y[s], g) for s, g in x.items()} for a, x in G.items()}
    small = {s: (np.arange(y.max() + 1) != np.bincount(y).argmax()).astype(float) for s, y in Y.items()}
    W = draws(Y, 1000)
    R = {a: scores(p, W) for a, p in P.items()}
    F = {a: {s: base2.f1(base2.count(Y[s], G[a][s])) for s in SETS} for a in G}
    lines = [f'look107: five USED sets, {sum(map(len, Y.values()))} articles, {sum(base2.pairs(np.bincount(y)) for y in Y.values())} true pairs; gains are leads, not proof',
             f"{'arm':22}{'F1':>6}  {'against E, 95%':24}{'better':>7}  " + ''.join(f'{s:>8}' for s in SETS) + f"{'no big':>8}{'P':>7}{'R':>7}{'order':>7}{'by set':>7}{'clean':>7}{'whole':>7}  cuts"]
    for a in NAMES:
        if a not in G:
            continue
        c = sum(base2.count(Y[s], G[a][s]) for s in SETS)
        lo, hi = np.quantile(R[a] - R['E'], [.025, .975])
        e = sum(base2.count(Y[s], G['E'][s]) for s in SETS)
        clean, whole = reader(G[a], Y)
        lines.append(f"{NAMES[a]:22}{base2.f1(c):6.3f}  {base2.f1(c) - base2.f1(e):+.3f} ({lo:+.3f} to {hi:+.3f}) {sum(F[a][s] > F['E'][s] for s in SETS):>5}/5  " + ''.join(f'{F[a][s]:8.3f}' for s in SETS)
                     + f"{scores(P[a], small)[0]:8.3f}{c[0] / c[1]:7.3f}{c[0] / c[2]:7.3f}{J['arms'][a]['order']:7.3f}{np.mean([J['arms'][a][s]['order'] for s in SETS]):7.3f}{clean:7.3f}{whole:7.3f}  " + ' '.join(f"{J['arms'][a][s]['cut']:.2f}" for s in SETS))
    for a, b in (('V', 'C1'), ('V', 'C2'), ('V', 'C3'), ('V plain', 'C1'), ('V plain', 'C2'), ('V plain', 'C3'), ('V+', 'V'), ('W', 'N letters')):
        if a in R and b in R:
            lines.append('%s against %s: %+.3f (95%%: %+.3f to %+.3f)' % (NAMES[a], NAMES[b], base2.f1(sum(base2.count(Y[s], G[a][s]) for s in SETS)) - base2.f1(sum(base2.count(Y[s], G[b][s]) for s in SETS)), *np.quantile(R[a] - R[b], [.025, .975])))
    lines += ['', 'Rules by set left out', 'W weights: letters words lead text | strength of the pull | level, slope']
    for s in SETS:
        r = J['rules']['W'][s]
        lines.append(f"  {s:7}" + ' '.join(f'{x:6.2f}' for x in r['w']) + f"  | {r['strength']} | {r['z'][4]:.2f}, {np.exp(r['z'][5]):.0f}")
    lines.append('R: level above which a voice alone is right in 90% (letters words lead text)')
    lines += [f'  {s:7}' + ' '.join(f'{x:6.2f}' for x in J['rules']['R'][s]) for s in SETS]
    for s, x in J.get('lifted', {}).items():
        lines.append('  %-7s pairs over a level %d (true %d); of them under the cut %d (true %d); not yet together in E %d (true %d)' % (s, *x))
    if 'W plain' in J['rules']:
        lines += ['W plain, weights'] + [f'  {s:7}' + ' '.join(f'{x:6.2f}' for x in J['rules']['W plain'][s]['w']) for s in SETS]
    lines.append('Mean over the sets of the best F1 at any cut (with labels): ' + ', '.join('%s %.3f' % (a, np.mean([J['arms'][a][s]['best'] for s in SETS])) for a in G))
    at = (.02, .05, .1, .15, .2, .3, .4, .5)
    for a in ('V', 'C1'):
        lines.append(f'{NAMES[a]}: evidence at score ' + ' '.join(f'{x:6.2f}' for x in at) + '   (shrink, start)')
        for v, name in enumerate(VOICES):
            for s in SETS:
                r = J['rules'][a][s]
                lines.append(f'  {name:8}{s:12}      ' + ' '.join(f"{x:6.2f}" for x in np.interp(at, r['curves'][v]['at'], r['curves'][v]['evidence'])) + (f"   {r['shrink']:.2f}, {r['start']:.2f}" if v == 0 else ''))
    lines.append('V+: evidence of the state itself (neither text nor both excerpts | excerpts only | text only | both)')
    lines += [f'  {s:7}' + ' '.join(f"{J['rules']['V+'][s]['states'][str(q)]['itself']:6.2f}" for q in range(4)) for s in SETS]
    (OUT / 'recount.txt').write_text('\n'.join(lines) + '\n', 'utf-8')
    print('\n'.join(lines))


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else ''
    if what in ('check', 'fit', 'after', 'read'):
        dict(check=check, fit=fit, after=lambda: fit(True), read=read)[what]()
        print(f'{time.time() - t0:.0f} s')
    else:
        sys.exit(__doc__)
