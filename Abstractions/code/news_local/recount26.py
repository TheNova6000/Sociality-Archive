"""EX26 read by rules fixed before the run (log, EX26).   recount26.py <ex26.json> <ex26s.json>
Pairwise precision, recall, F1 as in the main project. Ranges: events drawn again 5,000 times, the same draw for every method."""
import json, sys, numpy as np
J, U = (json.load(open(f)) for f in sys.argv[1:3]); y = np.array(J['truth']); G = {a: [np.array(v) for v in b] for a, b in J['groups'].items()}; assert U['truth'] == J['truth']; G['UNCHANGED'] = [np.array(v) for v in U['groups']]; e = np.unique(y, return_inverse=True)[1]; m = e.max() + 1; size = np.bincount(e)
def table(p):      # pairs joined inside each event, and between each two events
    c = np.zeros((m, p.max() + 1)); np.add.at(c, (e, p), 1); return (c * (c - 1) / 2).sum(1), np.triu(c @ c.T, 1)
def f(t, w): r = (w * t[0]).sum(); wrong = w @ t[1] @ w; a = (w * size * (size - 1) / 2).sum(); return r / max(r + wrong, 1e-9) if r + wrong else 1., r / max(a, 1e-9), 2 * r / max(r + wrong + a, 1e-9)
one = np.ones(m); g = np.random.default_rng(0); W = [np.bincount(g.integers(0, m, m), minlength=m).astype(float) for _ in range(5000)]; T = {a: [table(np.unique(p, return_inverse=True)[1]) for p in b] for a, b in G.items()}; at = {a: np.mean([f(t, one) for t in b], 0) for a, b in T.items()}; B = {a: np.mean([[f(t, w)[2] for w in W] for t in b], 0) for a, b in T.items()}
known = {'live': .518, '012': .612, 'side': .671}; why = [w for w, bad in (('not at scale 1', J['scale'] < 1 or U['scale'] < 1), ('halves', len(J['inside']) != 20), ('practice sets', U['practice'] != 2250), ('known scores', any(abs(at[k][2] - v) > .001 for k, v in known.items()))) if bad]
if why: raise SystemExit('NOT VALID, no score shown: ' + ', '.join(why))
print(len(y), 'articles', m, 'events', int((size * (size - 1) / 2).sum()), 'true pairs', J['listed'], 'groupings listed')
for a in ('live', '012', 'side', 'JUDGE', 'TUNED', 'UNCHANGED', 'BEST'): q = np.quantile(B[a], [.025, .975]); print(f'  {a:10s} P %.3f R %.3f F1 %.3f (%.2f to %.2f) groups %.0f' % (*at[a], *q, np.mean([len(set(p.tolist())) for p in G[a]])))
print('chosen', J['chosen'], '| unchanged', U['chosen']); best = max(f(table(np.unique(np.array(v), return_inverse=True)[1]), one)[2] for v in U['all'].values()); print('best the unchanged system could have picked: F1 %.3f' % best)
I = J['inside']; print('inside the 555, other half of the stories: judge %.3f tuned %.3f live %.3f best %.3f | judge above tuned in %d of %d' % (*(np.mean([r[k] for r in I]) for k in ('judge', 'tuned', 'live', 'best')), sum(r['judge'] > r['tuned'] for r in I), len(I)))
def d(a, b): v = B[a] - B[b]; return at[a][2] - at[b][2], *np.quantile(v, [.025, .975])
D = {q: d(*q) for q in (('JUDGE', 'live'), ('JUDGE', '012'), ('JUDGE', 'side'), ('JUDGE', 'TUNED'), ('TUNED', 'live'), ('TUNED', '012'), ('012', 'live'), ('UNCHANGED', 'live'))}
for (a, b), v in D.items(): print(f'  {a} - {b}: %+.3f (%+.3f to %+.3f)' % v)
ok = lambda q: 'BETTER' if D[q][1] > 0 else 'WORSE' if D[q][2] < 0 else 'NOT SHOWN'
print('\nAGAINST THE LIVE APP:', ok(('JUDGE', 'live')), '| AGAINST 012:', ok(('JUDGE', '012')), '| AGAINST THE SIDE RECIPE:', ok(('JUDGE', 'side')), '| AGAINST PLAIN TUNING:', ok(('JUDGE', 'TUNED')), '| OUR SYSTEM ADDS SOMETHING:', 'yes' if D['JUDGE', 'side'][1] > 0 and D['JUDGE', 'TUNED'][1] > 0 else 'not shown', '| described only, marks P .80 and R .50:', 'met' if at['JUDGE'][0] >= .80 and at['JUDGE'][1] >= .50 else 'not met', '| UNCHANGED SYSTEM AGAINST THE LIVE APP:', ok(('UNCHANGED', 'live')))
