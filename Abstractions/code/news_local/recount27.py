"""EX27 read by rules fixed before the run (log, EX27).   recount27.py <ex27.json>
Deciding: FROZEN minus LIVE, pairwise F1, strict labels; events drawn again 5,000 times, the same draw for all. Everything else describes."""
import json, sys, numpy as np
sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
J = json.load(open(sys.argv[1]))
if J['scale'] < 1 or J['n'] != 563 or len(set(J['labels']['strict'])) != 420 or len(set(J['labels']['wide'])) != 416: raise SystemExit('NOT VALID, no score shown')
def table(e, m, p): c = np.zeros((m, p.max() + 1)); np.add.at(c, (e, p), 1); return (c * (c - 1) / 2).sum(1), np.triu(c @ c.T, 1)
def f(t, size, w): r = (w * t[0]).sum(); bad = w @ t[1] @ w; a = (w * size * (size - 1) / 2).sum(); return r / max(r + bad, 1e-9), r / max(a, 1e-9), 2 * r / max(r + bad + a, 1e-9)
def b3(e, p): S, K = e[:, None] == e[None], p[:, None] == p[None]; b = (S & K).sum(1); a, r = (b / K.sum(1)).mean(), (b / S.sum(1)).mean(); return 2 * a * r / (a + r)
keep = {}
for lab in ('strict', 'wide', 'first'):
    e = np.unique(J['labels'][lab], return_inverse=True)[1]; m = e.max() + 1; size = np.bincount(e); G = {k: np.unique(v, return_inverse=True)[1] for k, v in J['groups'].items()}; T = {k: table(e, m, p) for k, p in G.items()}; g = np.random.default_rng(0); W = [np.bincount(g.integers(0, m, m), minlength=m).astype(float) for _ in range(5000 if lab == 'strict' else 1000)]; B = {k: np.array([f(t, size, w)[2] for w in W]) for k, t in T.items()}; print(f'labels {lab}: {m} events, {int((size * (size - 1) / 2).sum())} true pairs')
    for k in G: q = np.quantile(B[k], [.025, .975]); print('  %-7s P %.3f R %.3f F1 %.3f (%.2f to %.2f) B-Cubed %.3f groups %d' % (k, *f(T[k], size, np.ones(m)), *q, b3(e, G[k]), len(set(G[k]))))
    for a, b in (('FROZEN', 'LIVE'), ('TEXT', 'LIVE'), ('012', 'LIVE'), ('TEXT', 'FROZEN')): v = f(T[a], size, np.ones(m))[2] - f(T[b], size, np.ones(m))[2], *np.quantile(B[a] - B[b], [.025, .975]); keep[lab, a, b] = v; print(f'    {a} - {b}: %+.3f (%+.3f to %+.3f)' % v)
    if lab == 'strict': prec = f(T['FROZEN'], size, np.ones(m))[0]
v = keep['strict', 'FROZEN', 'LIVE']; print('\narticles with text', J['with_text'], '| FROZEN AGAINST THE LIVE APP:', 'BETTER' if v[1] > 0 else 'WORSE' if v[2] < 0 else 'NOT SHOWN', '| same sign with the wide labels:', (keep['wide', 'FROZEN', 'LIVE'][0] > 0) == (v[0] > 0), '| precision of .80 for readers:', 'met' if prec >= .80 else 'NOT met (%.2f)' % prec)
