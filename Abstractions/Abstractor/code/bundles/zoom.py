"""Zooming in: split a room again by what is rare INSIDE it, as long as that saves bits and beats shuffled copies. Card C59, idea ../../ZOOM-IN.md.   Self-check: zoom.py
weights: -log p(word given room), p held by the whole archive with strength K; a word counts as present as far as its best partner in the article is.
bits of a room: length of its word table (beta-binomial per word). saving of a split: bits(room) - bits(parts) - n log2(parts). Of all steps of the tree the one that saves most; real if above 0 and above 95% of the best savings of copies with words exchanged inside the room."""
import numpy as np, recursive as R
from scipy.special import betaln
K = 5
def weights(B, p, C=None, kind='new', name=None, rng=None):
    if kind == 'old': return -np.log(p)
    n = B.sum(0) if C is None else np.stack([C[:, b].max(1) if b.any() else np.zeros(len(C)) for b in B]).sum(0); w = -np.log((n + K * p) / (len(B) + K))
    if kind == 'swap': o = np.argsort(p, kind='stable'); v = w.copy(); [v.__setitem__(o[a:a + 10], w[rng.permutation(o[a:a + 10])]) for a in range(0, len(o), 10)]; return v
    return w * (1 + name) if kind == 'names' else w
def savings(B, p, t):
    """-> bits saved when the tree is stopped after each merge (parts from n-1 down to 2)"""
    n = len(B); N = np.vstack([B.astype(np.float64), np.zeros((n - 1, B.shape[1]))]); m = np.r_[np.ones(n), t[:, 3]]
    for i, (a, b) in enumerate(t[:, :2].astype(int)): N[n + i] = N[a] + N[b]
    base = betaln(K * p, K * (1 - p)); bits = np.concatenate([-(betaln(q + K * p, z[:, None] - q + K * (1 - p)) - base).sum(1) for q, z in ((N[i:i + 256], m[i:i + 256]) for i in range(0, 2 * n - 1, 256))]) / np.log(2); step = bits[n:] - bits[t[:, 0].astype(int)] - bits[t[:, 1].astype(int)]; parts = bits[:n].sum() + np.cumsum(step); k = n - 1 - np.arange(n - 1); return (bits[-1] - parts - n * np.log2(np.maximum(k, 1)))[:-1]
def stop(t, i):
    """groups after merge i"""
    n = len(t) + 1; own = np.arange(2 * n - 1)
    for a in range(i, -1, -1): own[t[a, :2].astype(int)] = own[n + a]
    return R.tidy(own[:n])
def split(B, p, C=None, kind='new', rule='tested', name=None, copies=40, seed=0):
    """one room -> (groups or None, bits saved, 95% of the copies, tree)"""
    u = B.any(0); B, p = B[:, u], np.clip(p[u], 1e-6, .5); C = None if C is None else C[np.ix_(u, u)]; name = None if name is None else name[u]; g = np.random.default_rng(seed); make = lambda X: R.tree(R.match(X, weights(X, p, C, kind, name, np.random.default_rng(seed + 1)), C)); t = make(B); s = savings(B, p, t); i = int(s.argmax())
    if rule == 'untested': return (stop(t, i) if s[i] > 0 else None), float(s[i]), 0., t
    X = [R.shuffle(B, g) for _ in range(copies)]; T = [make(x) for x in X]
    if rule == 'joins': c = R.height(t, T); y = None if c is None else R.cut(t, c); return (None if y is None or y.max() == 0 else y), 0., 0., t
    bar = float(np.quantile([savings(x, p, q).max() for x, q in zip(X, T)], .95)); return (stop(t, i) if s[i] > max(bar, 0) else None), float(s[i]), bar, t
def zoom(B, p, C=None, most=6, smallest=4, seed=0, **kw):
    """the whole ladder below one room -> list of groupings, one per rung (rung 0 = the room); stops when nothing real is left"""
    out = [np.zeros(len(B), int)]; open_ = {0}
    for d in range(most):
        y = out[-1].copy(); new, nxt = np.zeros(len(B), int), set(); m = 0
        for a in range(y.max() + 1):
            i = np.flatnonzero(y == a); q = split(B[i], p, C, seed=seed + 1000 * d + a, **kw)[0] if a in open_ and len(i) >= smallest else None
            if q is None: new[i] = m; m += 1
            else: new[i] = q + m; nxt |= set(range(m, m + q.max() + 1)); m += q.max() + 1
        if not nxt: break
        out.append(new); open_ = nxt
    return out
def room(g, stories=5, events=3, size=(1, 3), clear=.7, voc=3000):
    """a made-up room: all share words of a kind; every story its own words, present with chance `clear`; every event its own"""
    pr = 1 / np.arange(1, voc + 1) ** .8; pr /= pr.sum(); rare = lambda n: g.integers(voc // 4, voc, n).tolist(); kind = g.integers(20, 150, 4).tolist(); W, S, E = [], [], []; e = 0
    for s in range(stories):
        about = rare(5)
        for _ in range(events):
            fact = rare(6)
            for _ in range(g.integers(size[0], size[1] + 1)): W.append({w for w in kind if g.random() < .8} | {w for w in about if g.random() < clear} | {w for w in fact if g.random() < .8} | set(g.choice(voc, 8, False, pr).tolist())); S.append(s); E.append(e)
            e += 1
    B = np.zeros((len(W), voc), bool)
    for i, w in enumerate(W): B[i, list(w)] = True
    return B, np.clip(pr * 8, 1e-4, .5), np.array(S), np.array(E)
if __name__ == '__main__':
    g = np.random.default_rng(1); B, p, S, E = room(g); t = R.tree(R.match(B, weights(B, p))); s = savings(B, p, t); L = lambda b: -(betaln(b.sum(0) + K * p, len(b) - b.sum(0) + K * (1 - p)) - betaln(K * p, K * (1 - p))).sum() / np.log(2)
    for i in (0, 5, len(s) - 1): y = stop(t, i); k = y.max() + 1; assert k == len(B) - 1 - i and abs(s[i] - (L(B) - sum(L(B[y == a]) for a in range(k)) - len(B) * np.log2(k))) < 1e-6
    f = []; e = []
    for _ in range(6): B, p, S, E = room(g); Z = zoom(B, p, copies=20); f.append(R.f1(Z[min(1, len(Z) - 1)], S)); e.append(len(Z) - 1)
    wrong = sum(split(R.shuffle(room(g, 12, 1, (1, 1))[0], g), p, copies=20)[0] is not None for _ in range(20)); one = sum(split(room(g, 1, 1, (8, 8))[0], p, copies=20)[0] is not None for _ in range(10)); print('made-up rooms: stories after the first split %.2f, rungs %s | chance news split %d of 20, one event split %d of 10' % (np.mean(f), e, wrong, one)); assert np.mean(f) > .9 and wrong <= 4 and one <= 1
