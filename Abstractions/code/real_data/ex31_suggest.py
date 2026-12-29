"""The suggestion system of look109.py, copied for the public news (EX31, card C73). Only the paths are gone and the tables are lighter; the rules are the same.
climb(): average link that asks the hints when two groups are about to join. System: one arm, everything learned without the set it is read on. check(): self-checks."""
import numpy as np
from collections import Counter
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.optimize import minimize
from scipy.sparse import csr_matrix
from scipy.special import expit

CUTS = np.round(np.arange(.10, .72, .02), 2)
STRENGTHS = (0, .25, .5, 1)
FLOOR = .08
PAIR_Q, JOIN_Q = (.5, .75, .9, .95, .975, .99), (.1, .25, .5, .75, .9)
WORDY = ('letters', 'words', 'ATT')
ARMS = {'E': ('E', (), ()), 'J': ('J', (), ()), 'P': ('J', WORDY, ()), 'G': ('J', (), WORDY + ('CORE',)), 'PG': ('J', WORDY, WORDY + ('CORE',)),
        'PG without ATT': ('J', WORDY[:2], WORDY[:2] + ('CORE',)), 'E+G': ('E', (), WORDY + ('CORE',)), 'BACK': ('B', ('lead', 'text'), ('lead', 'text'))}


# ---------- counting ----------
pairs = lambda z: int((z.astype(np.int64) * (z.astype(np.int64) - 1) // 2).sum())
F1 = lambda c: 2 * c[0] / max(c[1] + c[2], 1e-9)
tree = lambda v: linkage(1 - np.clip(v.astype(np.float64), 0, 1), 'average')
cut = lambda t, c: np.unique(fcluster(t, 1 - c + 1e-9, 'distance'), return_inverse=True)[1]


def count(y, g):
    """right pairs, joined pairs, true pairs"""
    return np.array([pairs(np.unique(y.astype(np.int64) * (g.max() + 1) + g, return_counts=True)[1]), pairs(np.bincount(g)), pairs(np.bincount(y))])


def precision_of_order(value, same):
    """average precision; equal values count as one step"""
    o = np.argsort(-value, kind='stable')
    v, s = value[o], same[o]
    end = np.r_[np.flatnonzero(np.diff(v)), len(v) - 1]
    right = np.cumsum(s)[end]
    return float((np.diff(np.r_[0, right]) * right / (end + 1)).sum() / max(s.sum(), 1))


def words(d, W, idf):
    """article x rare word (in under 1% of the learning articles), 0 or 1; and the rarity of the words"""
    W = [w[idf[w] >= np.log(100)] for w in W]
    voc, col = np.unique(np.concatenate(W), return_inverse=True)
    d['A'] = csr_matrix((np.ones(len(col)), col, np.r_[0, np.cumsum([len(w) for w in W])]), (d['n'], max(len(voc), 1)))
    d['idf'] = idf[voc] if len(voc) else np.ones(1)


# ---------- lifts ----------
def logistic(x, y, w):
    """chance = expit(slope x + start); y may be a share"""
    loss = lambda z: float((w * (np.logaddexp(0, z[0] * x + z[1]) - y * (z[0] * x + z[1]))).sum() / w.sum())
    return minimize(loss, [20., -5.], method='L-BFGS-B', bounds=[(5, 100), (-40, 5)]).x


def lifts(values, y, w, expected, borders):
    """{hint: (borders, lift of each class)}; a hint with nothing to say (nan) does not count"""
    out = {}
    for h, v in values.items():
        ok = ~np.isnan(v)
        if ok.sum() < 20:
            out[h] = np.zeros(1), np.zeros(2)
            continue
        q = np.unique(np.quantile(v[ok], borders))
        b = np.searchsorted(q, v[ok], 'left')
        n = len(q) + 1
        out[h] = q, np.clip(np.log((np.bincount(b, (w * y)[ok], n) + 3) / (np.bincount(b, (w * expected)[ok], n) + 3)), -2, 2)
    return out


def push(F, values):
    """strongest raise + strongest lowering. values: {hint: row}"""
    up = down = 0.
    for h, v in values.items():
        x = np.where(np.isnan(v), 0, F[h][1][np.searchsorted(F[h][0], v, 'left')])
        up, down = np.maximum(up, x), np.minimum(down, x)
    return up + down


# ---------- the group step ----------
def climb(d, row, names=(), rule=None, strength=0, pool=None, seed=0, stop=CUTS[0]):
    """Joins from the best downwards. Returns a table of joins: a, b (articles that stand for the groups), score with hint, mean likeness, sizes, true pairs, hints."""
    n = d['n']
    best_of = np.zeros(n)
    near = np.flatnonzero(row >= FLOOR)
    np.maximum.at(best_of, d['i'][near], row[near])
    np.maximum.at(best_of, d['j'][near], row[near])
    sel = np.flatnonzero(best_of >= FLOOR)
    m = len(sel)
    pos = np.full(n, -1)
    pos[sel] = np.arange(m)
    keep = np.flatnonzero((pos[d['i']] >= 0) & (pos[d['j']] >= 0))
    pi, pj = pos[d['i'][keep]], pos[d['j'][keep]]

    def square(v, kind=np.float32):
        M = np.zeros((m, m), kind)
        M[pi, pj] = M[pj, pi] = v[keep]
        return M
    S = square(row, np.float64)
    real = [h for h in names if h != 'CORE']
    T = {h: square(d['hint'][h]) for h in real}
    C = {h: square(d['mask'][h]) for h in real if h in d['mask']}
    for h in C:
        T[h] *= C[h] > 0
    core = 'CORE' in names
    size, live = np.ones(m), np.ones(m, bool)
    member, event = [[a] for a in range(m)], [Counter([int(e)]) for e in d['y'][sel]]
    A, spread = d['A'][sel], np.zeros((m, m), np.float32) if core else None     # spread[g, h] = sum over the members of h of the share of g's core they hold
    label, has = np.arange(m), np.zeros(m, bool)
    g = np.random.default_rng(seed)

    def hints(k, c):
        out = {}
        for h in names:
            if h == 'CORE':
                x = np.where(has[k], spread[k, c] / size[c], np.nan)
                y = np.where(has[c], spread[c, k] / size[k], np.nan)
                out[h] = np.where(np.isnan(x), y, np.where(np.isnan(y), x, (x + y) / 2))
            elif h in C:
                out[h] = np.where(C[h][k, c] > 0, T[h][k, c] / np.maximum(C[h][k, c], 1), np.nan)
            else:
                out[h] = T[h][k, c] / (size[k] * size[c])
        return out

    def deal(like):
        return {h: v[pool_pick(pool, like, g)] for h, v in pool['hints'].items()} if h_any else {}
    h_any = pool is not None

    def score(k, c):
        like = S[k, c] / (size[k] * size[c])
        if not strength or not len(names):
            return np.where(like >= FLOOR, like, -1)
        ok = like >= FLOOR
        out = np.full(len(np.atleast_1d(c)), -1.)
        if ok.any():
            k2 = k if np.ndim(k) == 0 else k[ok]
            v = deal(like[ok]) if h_any else hints(k2, c[ok])
            out[ok] = like[ok] + strength * push(rule['lift'], v) / rule['slope']
        return out
    Q = np.full((m, m), -1.)
    del pi, pj, keep
    a, b = np.nonzero(np.triu(S >= FLOOR, 1))
    if len(a):
        Q[a, b] = Q[b, a] = score(a, b)
    partner = Q.argmax(1) if m else np.zeros(0, int)
    top = Q[np.arange(m), partner]
    J = dict(a=[], b=[], score=[], like=[], na=[], nb=[], true=[], hints=[])
    while m:
        k = int(top.argmax())
        if top[k] < stop:
            break
        o = int(partner[k])
        k, o = min(k, o), max(k, o)
        J['a'].append(int(sel[k])); J['b'].append(int(sel[o])); J['score'].append(float(Q[k, o])); J['like'].append(float(S[k, o] / (size[k] * size[o])))
        J['na'].append(int(size[k])); J['nb'].append(int(size[o])); J['true'].append(sum(v * event[k].get(e, 0) for e, v in event[o].items()))
        if len(names):
            J['hints'].append([float(x[0]) for x in hints(k, np.array([o])).values()])
        for M in (S, *T.values(), *C.values()):
            M[k] += M[o]
            M[:, k] = M[k]
        size[k] += size[o]; live[o] = False; member[k] += member[o]; event[k] = event[k] + event[o]; label[member[o]] = k
        if core:
            spread[:, k] += spread[:, o]
            held = np.asarray(A[member[k]].sum(0)).ravel()
            w = np.where(held > size[k] / 2, d['idf'], 0)
            has[k] = w.any()
            if has[k]:
                spread[k] = np.bincount(label, A @ (w / w.sum()), m)
        Q[o] = Q[:, o] = -1; top[o] = -1
        Q[k] = -1
        c = np.flatnonzero(live & (S[k] >= FLOOR * size[k] * size))
        c = c[c != k]
        if len(c):
            Q[k, c] = score(k, c)
        Q[:, k] = Q[k]
        partner[k] = Q[k].argmax(); top[k] = Q[k, partner[k]]
        lost = np.flatnonzero(live & ((partner == k) | (partner == o)))
        if len(lost):
            partner[lost] = Q[lost].argmax(1); top[lost] = Q[lost, partner[lost]]
        up = live & (Q[k] > top)
        top[up], partner[up] = Q[k][up], k
    out = {x: np.array(v) for x, v in J.items() if x != 'hints'}
    H = np.array(J['hints']).reshape(-1, len(names)) if len(names) else np.zeros((len(J['a']), 0))
    out['hints'] = {h: H[:, q] for q, h in enumerate(names)}
    return out


def pool_pick(pool, like, g):
    b = np.searchsorted(pool['borders'], like)
    lo, hi = pool['first'][b], pool['first'][b + 1]
    return pool['order'][lo + (g.random(len(b)) * (hi - lo)).astype(int)]


def make_pool(J, classes=10):
    """the joins of a set, sorted into classes of like conviction"""
    q = np.unique(np.quantile(J['like'], np.arange(1, classes) / classes))
    b = np.searchsorted(q, J['like'])
    n = np.bincount(b, minlength=len(q) + 1)
    if (n == 0).any():
        return make_pool(J, classes - 1) if classes > 1 else dict(borders=np.zeros(0), order=np.arange(len(b)), first=np.array([0, len(b)]), hints=J['hints'])
    return dict(borders=q, order=np.argsort(b, kind='stable'), first=np.r_[0, np.cumsum(n)], hints=J['hints'])


def upto(J, c):
    """number of joins made before the best score first falls under the cut"""
    low = np.flatnonzero(J['score'] < c)
    return low[0] if len(low) else len(J['score'])


def curve(J, true):
    """F1 at every cut, without building the groups"""
    r, p = np.r_[0, np.cumsum(J['true'])], np.r_[0, np.cumsum(J['na'] * J['nb'])]
    return [F1((r[k], p[k], true)) for k in (upto(J, c) for c in CUTS)]


def groups_of(J, n, c):
    root = np.arange(n)
    for a, b in zip(J['a'][:upto(J, c)], J['b'][:upto(J, c)]):
        root[root == b] = a
    return np.unique(root, return_inverse=True)[1]


# ---------- one arm, honest ----------
class System:
    def __init__(self, D, judge, on_pairs, on_groups, seed=None):
        self.D, self.judge, self.on_pairs, self.on_groups, self.seed, self.sets = D, judge, on_pairs, on_groups, seed, tuple(D)
        self.memory, self.value = {}, {}
        for k, (s, d) in enumerate(D.items()):
            q = d['likely']
            v = {h: np.where(d['mask'][h][q], d['hint'][h][q], np.nan) if h in d['mask'] else d['hint'][h][q] for h in on_pairs}
            if seed is not None:
                like = d['judge'][judge][q]
                g = np.random.default_rng(1000 * seed + k)
                b = np.searchsorted(np.quantile(like, np.r_[np.linspace(.1, .9, 9), .95, .975, .99, .995, .998]), like)
                p = np.arange(len(q))
                for x in np.unique(b):
                    w = np.flatnonzero(b == x)
                    p[w] = g.permutation(w)
                v = {h: x[p] for h, x in v.items()}
            self.value[s] = v

    def keep(self, key, make):
        if key not in self.memory:
            self.memory[key] = make()
        return self.memory[key]

    def calibrated(self, L):
        """slope and start of the judge on pairs, every set the same weight"""
        def make():
            q = [self.D[s]['likely'] for s in L]
            w = [self.D[s]['weight'][k] for s, k in zip(L, q)]
            return logistic(np.concatenate([self.D[s]['judge'][self.judge][k] for s, k in zip(L, q)]), np.concatenate([self.D[s]['same'][k] for s, k in zip(L, q)]).astype(float), np.concatenate([x / x.sum() for x in w]))
        return self.keep(('cal', L), make)

    def pair_rule(self, L):
        def make():
            y, w, e = [], [], []
            for s in L:
                d, k = self.D[s], self.D[s]['likely']
                z = self.calibrated(tuple(x for x in L if x != s) or L)
                p = expit(z[0] * d['judge'][self.judge][k] + z[1])
                y.append(d['same'][k].astype(float)); w.append(d['weight'][k]); e.append(p * (w[-1] * y[-1]).sum() / (w[-1] * p).sum())
            v = {h: np.concatenate([self.value[s][h] for s in L]) for h in self.on_pairs}
            return dict(slope=self.calibrated(L)[0], lift=lifts(v, *(np.concatenate(x) for x in (y, w, e)), PAIR_Q))
        return self.keep(('pair', L), make)

    def row(self, s, L, strength):
        """the likeness after the pair step; the judge's own row is never changed"""
        d = self.D[s]
        r = d['judge'][self.judge]
        if not strength:
            return r
        R = self.pair_rule(L)
        r = r.astype(np.float64)
        r[d['likely']] = np.clip(r[d['likely']] + strength * push(R['lift'], self.value[s]) / R['slope'], 0, 1)
        return r

    def joins(self, s, L, strength):
        """the judge's own joins down to .08, with what the group hints say there"""
        def make():
            J = climb(self.D[s], self.row(s, L, strength), self.on_groups, stop=FLOOR)
            if self.seed is not None and len(J['like']):
                J['pool'] = make_pool(J)
                g = np.random.default_rng(1000 * self.seed + 7)
                p = pool_pick(J['pool'], J['like'], g)
                J['hints'] = {h: v[p] for h, v in J['hints'].items()}
            return J
        return self.keep(('joins', s, L if strength else (), strength), make)

    def group_rule(self, L, strength, unseen):
        """L: learning sets; the pair rule of each comes from the others in L. unseen: a name for the memory"""
        def make():
            T = {s: self.joins(s, tuple(x for x in L if x != s), strength) for s in L}
            share = {s: J['true'] / (J['na'] * J['nb']) for s, J in T.items()}
            fit = lambda M: logistic(np.concatenate([T[x]['like'] for x in M]), np.concatenate([share[x] for x in M]), np.concatenate([np.full(len(share[x]), 1 / len(share[x])) for x in M]))
            e = []
            for s in L:
                z = fit([x for x in L if x != s])
                p = expit(z[0] * T[s]['like'] + z[1])
                e.append(p * share[s].sum() / p.sum())
            v = {h: np.concatenate([T[s]['hints'][h] for s in L]) for h in self.on_groups}
            y = np.concatenate([share[s] for s in L])
            return dict(slope=fit(L)[0], lift=lifts(v, y, np.ones(len(y)), np.concatenate(e), JOIN_Q))
        return self.keep(('group', L, strength), make)

    def pick(self, C):
        """C: {strength: [curve of each learning set]} -> strength, cut"""
        best = (-1,)
        for k, v in C.items():
            m = np.mean(v, 0)
            m = (m[:-2] + m[1:-1] + m[2:]) / 3
            if m.max() > best[0] + 1e-9:
                best = (m.max(), k, float(CUTS[int(m.argmax()) + 1]))
        return best[1], best[2]

    def tree(self, s, L, strength):
        """plain average link of the likeness after the pair step"""
        def make():
            J = climb(self.D[s], self.row(s, L, strength))
            return J
        return self.keep(('tree', s, L if strength else (), strength), make)

    def run(self, s):
        O = tuple(x for x in self.sets if x != s)
        less = lambda q: tuple(x for x in O if x != q)
        d = self.D[s]
        C = {k: [curve(self.tree(q, less(q), k), self.D[q]['true']) for q in O] for k in (STRENGTHS if self.on_pairs else (0,))}
        kp, cut = self.pick(C)
        row, kg, rule, J = self.row(s, O, kp), 0, None, None
        if self.on_groups:
            C = {0: C[kp]}
            for k in STRENGTHS[1:]:
                C[k] = [curve(climb(self.D[q], self.row(q, less(q), kp), self.on_groups, self.group_rule(less(q), kp, q), k, **self.dealt(q, less(q), kp)), self.D[q]['true']) for q in O]
            kg, cut = self.pick(C)
            rule = self.group_rule(O, kp, s)
        J = climb(d, row, self.on_groups, rule, kg, **(self.dealt(s, O, kp) if self.on_groups else {}))
        out = dict(groups=groups_of(J, d['n'], cut).tolist(), cut=cut, pair_strength=kp, group_strength=kg, best=max(curve(J, d['true'])), made=made(J, cut))
        plain = lambda R: R and dict(slope=float(R['slope']), lift={h: [q.round(3).tolist(), x.round(2).tolist()] for h, (q, x) in R['lift'].items()})
        out['pair_rule'] = plain(self.pair_rule(O)) if self.on_pairs else None
        out['group_rule'] = plain(rule)
        if self.seed is None:
            out['order'] = precision_of_order(row, d['same'])
            if self.on_groups:
                out['said'] = said(self.joins(s, O, kp), rule, kg, cut)
            if self.on_pairs:
                out['said_pairs'] = said_pairs(d, self.value[s], self.pair_rule(O))
        return out

    def dealt(self, s, L, strength):
        return {} if self.seed is None else dict(pool=self.joins(s, L, strength)['pool'], seed=1000 * self.seed + 77)

    def forget(self):
        self.memory = {k: v for k, v in self.memory.items() if k[0] in ('cal', 'pair')}


KINDS = ('1+1', '1+many', 'many+many')
def kind(J):
    return (J['na'] > 1).astype(int) + (J['nb'] > 1)


def made(J, cut):
    """joins really made, by size: joins, joins with mostly true pairs, right pairs, wrong pairs"""
    k = np.arange(len(J['a'])) < upto(J, cut)
    p = J['na'] * J['nb']
    return {n: [int((m := k & (kind(J) == q)).sum()), int((m & (J['true'] * 2 >= p)).sum()), int(J['true'][m].sum()), int((p - J['true'])[m].sum())] for q, n in enumerate(KINDS)}


def said(J, rule, strength, cut):
    """at the judge's own joins from .10 up: what each hint said (lift over .1 or under -.1), rightly or not; and which joins cross the cut"""
    ok = J['like'] >= CUTS[0]
    right = J['true'] * 2 >= J['na'] * J['nb']
    out = {}
    for h, v in J['hints'].items():
        x = push({h: rule['lift'][h]}, {h: v})
        out[h] = [int(m.sum()) for m in (ok & (x > .1), ok & (x > .1) & right, ok & (x < -.1), ok & (x < -.1) & ~right)]
    after = J['like'] + strength * push(rule['lift'], J['hints']) / rule['slope']
    for q, n in enumerate(KINDS):
        m = kind(J) == q
        up, down = m & (J['like'] < cut) & (after >= cut), m & (J['like'] >= cut) & (after < cut)
        out['over the cut ' + n] = [int(x.sum()) for x in (up, up & right, down, down & ~right)]
    return out


def said_pairs(d, values, rule):
    """the same for likely pairs with likeness .10 or more after the judge"""
    out, same = {}, d['same'][d['likely']]
    for h, v in values.items():
        x = push({h: rule['lift'][h]}, {h: v})
        out[h] = [int(m.sum()) for m in (x > .1, (x > .1) & same, x < -.1, (x < -.1) & ~same)]
    return out


# ---------- checks ----------
def made_up(seed, n=90, good=True):
    """Sets where judge and hint 'letters' each see the event through their own noise; 'words' is pure noise. Rare words: each event has its own."""
    g, D = np.random.default_rng(seed), {}
    for s in 'abcde':
        y = np.sort(g.integers(0, 28, n))
        i, j = np.triu_indices(n, 1)
        same = y[i] == y[j]
        see = lambda k: np.clip(.12 + k * same + .07 * g.standard_normal(len(i)), 0, 1)
        d = dict(n=n, i=i, j=j, y=y, same=same, true=int(same.sum()), likely=np.arange(len(i)), judge=dict(J=see(.13)), hint=dict(letters=see(.25 if good else 0), words=see(0)), mask={})
        d['weight'] = np.where(same, 2 / np.bincount(y)[y[i]], 1.)
        words(d, [np.unique(np.r_[y[a] * 2 if good else 90 + a, g.integers(200, 400, 5)]) for a in range(n)], np.full(400, 6.))
        D[s] = d
    return D


def total(D, system):
    out = {s: system.run(s) for s in D}
    return F1(sum(count(D[s]['y'], np.array(out[s]['groups'])) for s in D)), out


def check():
    D = made_up(1)
    for s, d in D.items():
        J = climb(d, d['judge']['J'])
        t = tree(d['judge']['J'])
        for c in CUTS:
            assert count(cut(t, c), groups_of(J, d['n'], c))[0] == pairs(np.bincount(cut(t, c))) == pairs(np.bincount(groups_of(J, d['n'], c)))
        assert np.allclose(curve(J, d['true']), [F1(count(d['y'], cut(t, c))) for c in CUTS])
    # one way: the pair step gives the same whether or not the group step has run; the tables stay as they were
    S = System(D, 'J', ('letters',), ('letters', 'CORE'))
    before = S.row('a', ('b', 'c', 'd', 'e'), .5).copy()
    raw = [D['a']['judge']['J'].copy(), D['a']['hint']['letters'].copy()]
    S.run('a')
    assert (S.row('a', ('b', 'c', 'd', 'e'), .5) == before).all() and (raw[0] == D['a']['judge']['J']).all() and (raw[1] == D['a']['hint']['letters']).all()
    # hint means and CORE inside the loop against a slow count
    d = D['b']
    J = climb(d, d['judge']['J'], ('letters', 'CORE'), stop=FLOOR)
    M = np.zeros((d['n'],) * 2); M[d['i'], d['j']] = M[d['j'], d['i']] = d['hint']['letters']
    A, group = d['A'].toarray() > 0, {a: [a] for a in range(d['n'])}
    for q, (a, b) in enumerate(zip(J['a'], J['b'])):
        x, y, v = group[a], group.pop(b), []
        assert abs(M[np.ix_(x, y)].mean() - J['hints']['letters'][q]) < 1e-6
        for p, r in ((x, y), (y, x)):
            w = d['idf'] * (A[p].mean(0) > .5)
            if len(p) > 1 and w.any():
                v.append((A[r] @ w).mean() / w.sum())
        assert np.isnan(J['hints']['CORE'][q]) if not v else abs(np.mean(v) - J['hints']['CORE'][q]) < 1e-6
        group[a] = x + y
    # a planted hint helps on pairs, on groups and in CORE; noise does not
    score = {}
    for name, hp, hg in (('judge', (), ()), ('good hint on pairs', ('letters',), ()), ('good hint on groups', (), ('letters',)), ('CORE', (), ('CORE',)), ('noise on both', ('words',), ('words',)), ('good and noise', ('letters', 'words'), ('letters', 'words'))):
        f, o = zip(*(total(made_up(k), System(made_up(k), 'J', hp, hg)) for k in (1, 2, 3)))
        force = [max(abs(x) for r, k in ((v['pair_rule'], v['pair_strength']), (v['group_rule'], v['group_strength'])) if r for h in r['lift'].values() for x in np.multiply(k, h[1])) if hp or hg else 0 for z in o for v in z.values()]
        score[name] = np.mean(f)
        print(f'  made-up {name:22} F1 {np.mean(f):.3f} | strongest push, strength x lift, mean over the sets {np.mean(force):.2f}')
        if name == 'noise on both':
            assert np.mean(force) < .3
    f = np.mean([total(made_up(k), System(made_up(k), 'J', ('letters',), ('letters',), seed=5))[0] for k in (1, 2, 3)])
    print(f'  made-up good hint, dealt out  F1 {f:.3f}')
    assert min(score['good hint on pairs'], score['good hint on groups'], score['CORE']) > score['judge'] + .03 and abs(score['noise on both'] - score['judge']) < .03 and abs(f - score['judge']) < .04
    # hints may lower: a wrong join the judge likes stays undone while a worse liked one goes on
    d = dict(n=4, i=np.array([0, 0, 0, 1, 1, 2]), j=np.array([1, 2, 3, 2, 3, 3]), y=np.array([0, 1, 2, 2]), mask={}, hint=dict(letters=np.array([0., 0, 0, 0, 0, 1])), A=csr_matrix((4, 1)), idf=np.ones(1))
    J = climb(d, np.array([.5, 0, 0, 0, 0, .4]), ('letters',), dict(slope=10., lift=dict(letters=(np.array([.5]), np.array([-2., 1.])))), 1, stop=.35)
    assert J['a'].tolist() == [2] and J['b'].tolist() == [3] and abs(J['score'][0] - .5) < 1e-9
    print('self-checks passed')
