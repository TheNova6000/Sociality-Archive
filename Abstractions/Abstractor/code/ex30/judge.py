"""The climb with a judge: groups are joined while a learned rule says "these two are one event". Card C65.   Self-check: judge.py
D: n, i, j (likely pairs of articles), p (chance of each pair), text, lead (likeness; text = -1 where one side has none), h (hours), paper, words (list of arrays of word numbers), idf, kind (0 word, 1 name, 2 number), y (events, only for learning).
Every clue concerns only the two groups and their nearest rivals, so strangers elsewhere in the window do not matter."""
import heapq, numpy as np
from collections import Counter
from scipy.special import betaln
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
K = 5; LOW = .06
CLUES = ['mean chance', 'highest', 'lowest', 'share over half', 'text', 'text known', 'first sentences', 'shared names', 'shared numbers', 'shared words', 'names against', 'numbers against', 'words against', 'bits saved', 'smaller', 'larger', 'hours', 'one paper', 'rival']; GROUPS = {'conflict': ('names against', 'numbers against', 'words against'), 'bits': ('bits saved',), 'rival': ('rival',), 'core': ('shared names', 'shared numbers', 'shared words')}
class Climb:
    def __init__(s, D):
        s.D = D; n = D['n']; s.m = {a: [a] for a in range(n)}; s.w = {a: Counter(D['words'][a].tolist()) for a in range(n)}; s.L = {a: {} for a in range(n)}; s.t = {a: (D['h'][a], D['h'][a]) for a in range(n)}; s.papers = {a: {D['paper'][a]} for a in range(n)}; s.new = n; s.p0 = np.clip(np.exp(-D['idf']), 1e-6, .5)
        for i, j, p, t, l in zip(D['i'].tolist(), D['j'].tolist(), D['p'].tolist(), D['text'].tolist(), D['lead'].tolist()): v = (p, p, 1, float(p > .5), max(t, 0), float(t >= 0), l); s.L[i][j] = v; s.L[j][i] = v        # sum, highest, pairs seen, over half, text, text known, first sentences
        s.none = {}
    def absent(s, m):
        if m not in s.none: s.none[m] = -(betaln(K * s.p0, m + K * (1 - s.p0)) - betaln(K * s.p0, K * (1 - s.p0)))
        return s.none[m]
    def saved(s, a, b):
        """bits saved by describing the two groups as one"""
        A, B = s.w[a], s.w[b]; m, k = len(s.m[a]), len(s.m[b]); u = np.fromiter(A.keys() | B.keys(), int); x = np.array([A[q] for q in u]); z = np.array([B[q] for q in u]); p = s.p0[u]; base = betaln(K * p, K * (1 - p)); f = lambda c, q: -(betaln(c + K * p, q - c + K * (1 - p)) - base); gone = s.absent(m) + s.absent(k) - s.absent(m + k); return float((gone.sum() - gone[u].sum() + (f(x, m) + f(z, k) - f(x + z, m + k)).sum()) / np.log(2))
    def mean(s, a, b): return s.L[a][b][0] / (len(s.m[a]) * len(s.m[b]))
    def clues(s, a, b):
        D = s.D; q = s.L[a][b]; na, nb = len(s.m[a]), len(s.m[b]); pairs = na * nb; core = [{w for w, c in s.w[g].items() if 2 * c >= n} for g, n in ((a, na), (b, nb))]; both = core[0] & core[1]; against = [[w for w in core[0] if w not in s.w[b]], [w for w in core[1] if w not in s.w[a]]]; idf, kind = D['idf'], D['kind']; take = lambda W, k: sum(idf[w] for w in W if kind[w] == k); con = [min(take(against[0], k), take(against[1], k)) for k in (1, 2, 0)]; other = max([s.mean(a, c) for c in s.L[a] if c != b] + [s.mean(b, c) for c in s.L[b] if c != a] + [0]); (a0, a1), (b0, b1) = s.t[a], s.t[b]; mean = q[0] / pairs
        return [mean, q[1], float(q[2] == pairs), q[3] / pairs, q[4] / max(q[5], 1), q[5] / pairs, q[6] / pairs, take(both, 1) / 10, take(both, 2) / 10, take(both, 0) / 10, con[0] / 10, con[1] / 10, con[2] / 10, s.saved(a, b) / (10 * min(na, nb)), np.log(min(na, nb)), np.log(max(na, nb)), max(a0 - b1, b0 - a1, 0) / 24, float(len(s.papers[a] & s.papers[b]) > 0), mean - other]
    def join(s, a, b):
        c = s.new; s.new += 1; s.m[c] = s.m.pop(a) + s.m.pop(b); s.w[c] = s.w.pop(a) + s.w.pop(b); (a0, a1), (b0, b1) = s.t.pop(a), s.t.pop(b); s.t[c] = min(a0, b0), max(a1, b1); s.papers[c] = s.papers.pop(a) | s.papers.pop(b); A, B = s.L.pop(a), s.L.pop(b); A.pop(b, 0); B.pop(a, 0); s.L[c] = {}
        for o in A.keys() | B.keys():
            x, y = A.get(o), B.get(o); v = x if y is None else y if x is None else (x[0] + y[0], max(x[1], y[1])) + tuple(u + w for u, w in zip(x[2:], y[2:])); s.L[c][o] = v; s.L[o].pop(a, 0); s.L[o].pop(b, 0); s.L[o][c] = v
        return c
def climb(D, rule, use=None, keep=False, bar=.5):
    """rule(clues) -> chance that the two groups are one event. -> groups, and with keep the proposals (clues, right or wrong)"""
    s = Climb(D); H = [(-v[0], a, b) for a in s.L for b, v in s.L[a].items() if a < b and v[0] >= LOW]; heapq.heapify(H); seen = []
    while H:
        v, a, b = heapq.heappop(H)
        if a not in s.m or b not in s.m: continue
        x = s.clues(a, b); yes = rule(x) >= bar
        if keep: Y = D['y']; A, B = Counter(Y[s.m[a]].tolist()), Counter(Y[s.m[b]].tolist()); share = sum(A[e] * B[e] for e in A) / (len(s.m[a]) * len(s.m[b])); seen.append((x, share > .5, len(s.m[a]) * len(s.m[b])))
        if not yes: continue
        c = s.join(a, b)
        for o in s.L[c]:
            m = s.mean(c, o)
            if m >= LOW: heapq.heappush(H, (-m, min(c, o), max(c, o)))
    g = np.empty(D['n'], int)
    for k, m in enumerate(s.m.values()): g[m] = k
    return (g, seen) if keep else g
def fit(P, use):
    X = np.array([x for x, _, _ in P])[:, use]; y = np.array([r for _, r, _ in P]); w = np.sqrt([z for _, _, z in P]); m = make_pipeline(StandardScaler(), LogisticRegression(C=.1, max_iter=3000)).fit(X, y, logisticregression__sample_weight=w); mu, sd, co, b = m[0].mean_, m[0].scale_, m[1].coef_[0], m[1].intercept_[0]; f = lambda x: 1 / (1 + np.exp(-np.clip(((np.array(x)[use] - mu) / sd) @ co + b, -30, 30))); f.weights = dict(zip(np.array(CLUES)[use].tolist(), co.round(2).tolist())); return f
def learn(sets, use=None, rounds=3):
    """climb, write down every proposal, learn, climb again with the rule learned"""
    use = np.arange(len(CLUES)) if use is None else np.array(use); P = []; rule = lambda x: x[0] / .6      # first round: a plain bar on the mean chance (.3)
    for _ in range(rounds):
        for D in sets: P += climb(D, rule, keep=True)[1]
        rule = fit(P, use)
    return rule
without = lambda *g: [k for k, c in enumerate(CLUES) if not any(c in GROUPS[x] for x in g)]
if __name__ == '__main__':
    import sys; sys.path[:0] = ['Abstractor/code/recursive', '../recursive']; import zoom as Z, recursive as R
    def made(seed):
        g = np.random.default_rng(seed); q = [Z.room(np.random.default_rng(seed * 100 + r), 4, 2, (1, 4)) for r in range(12)]; B = np.vstack([x[0] for x in q]); y = np.concatenate([x[3] + 100 * r for r, x in enumerate(q)]); idf = -np.log(q[0][1]); S = R.match(B, idf); i, j = np.triu_indices(len(B), 1); k = S[i, j] > .08; i, j = i[k], j[k]; v = S[i, j] + g.normal(0, .08, k.sum()); return dict(n=len(B), i=i, j=j, p=1 / (1 + np.exp(-(v - .3) * 14)), text=np.where(g.random(k.sum()) < .6, v, -1), lead=v, h=y % 7 * 3. + g.random(len(B)), paper=g.integers(0, 9, len(B)), words=[np.flatnonzero(b) for b in B], idf=idf, kind=(np.arange(B.shape[1]) % 3 == 0) * 1, y=np.unique(y, return_inverse=True)[1])
    L = [made(s) for s in (1, 2, 3)]; T = made(9); s = Climb(T); a, b = int(T['i'][0]), int(T['j'][0]); bit = lambda W, m: -(betaln(np.array([W[q] for q in range(len(T['idf']))]) + K * s.p0, m - np.array([W[q] for q in range(len(T['idf']))]) + K * (1 - s.p0)) - betaln(K * s.p0, K * (1 - s.p0))).sum() / np.log(2); slow = bit(s.w[a], 1) + bit(s.w[b], 1) - bit(s.w[a] + s.w[b], 2); assert abs(s.saved(a, b) - slow) < 1e-6
    before = {(a, o): v for o, v in s.L[a].items()}; others = [o for o in s.L[a] if o != b]; c = s.join(a, b); o = others[0]; exp = before[a, o][0] + (T['p'][((T['i'] == min(b, o)) & (T['j'] == max(b, o)))].sum()); assert abs(s.L[c][o][0] - exp) < 1e-9
    rule = learn(L); g = climb(T, rule); base = max(R.f1(R.cut(R.tree(np.where(np.eye(T['n']) > 0, 1, (lambda M: M + M.T)(np.bincount(T['i'] * T['n'] + T['j'], T['p'], T['n'] ** 2).reshape(T['n'], -1)))), c), T['y']) for c in np.arange(.05, .95, .05)); f = R.f1(g, T['y']); two = dict(T, n=T['n'] * 2, i=np.r_[T['i'], T['i'] + T['n']], j=np.r_[T['j'], T['j'] + T['n']], **{k: np.r_[T[k], T[k]] for k in ('p', 'text', 'lead', 'h', 'paper')}, words=T['words'] * 2, y=np.r_[T['y'], T['y'] + 999]); g2 = climb(two, rule)[:T['n']]; same = R.f1(g2, g); print('made-up news: %d articles, judge of groups %.3f, best cut of the pair tree seen with labels %.3f; unrelated articles added: same groups %.3f' % (T['n'], f, base, same)); print(rule.weights); assert same > .999 and f > base - .03
