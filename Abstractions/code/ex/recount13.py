"""EX13 against its threshold, written before the result was fetched. Threshold: alone at least .10 above HDBSCAN 1% on the fresh draws (F); or, as one more proposer, the best possible answer on EX11's draws (A) rises by at least .01.   recount13.py <ex13.json>
Where labels were saved the scores are counted again."""
import json, sys, numpy as np, panel, worlds as W
from sklearn.metrics import adjusted_rand_score as AR
R = json.load(open(sys.argv[1]))['records']; bad = [r for r in R if 'error' in r]; R = [r for r in R if 'error' not in r]; J = {(r['name'], r['i']): r for r in json.load(open('results/ex/kaggle-ex11.json'))['records'] if r['part'] == 'T'}; g = np.random.default_rng(0)
ci = lambda d: '%.3f (%.3f to %.3f)' % (np.mean(d), *np.quantile(np.array(d)[g.integers(0, len(d), (9999, len(d)))].mean(1), [.025, .975]))
print(len(R), 'sets, errors', len(bad)); seen = off = 0
for r in R:
    if 'labels' not in r or r['part'] == 'B': continue
    y = W.make(r['name'], np.random.default_rng([8601 if r['part'] == 'A' else int(sys.argv[2]) if len(sys.argv) > 2 else 8701, r['i'], W.FAMILIES.index(r['name'])]))[1] if r['part'] in 'AF' else np.unique(panel.load(r['name'], 8101)[1], return_inverse=True)[1] + 1 if r['part'] == 'R' else None
    if y is None: continue
    for m, l in r['labels'].items():
        if len(l) == len(y): seen += 1; off += abs(AR(y[y > 0], np.array(l)[y > 0]) - r['ar'][m]) > 1e-3
print('scores counted again from labels', seen, 'different', off)
for p, t in (('A', "EX11's draws"), ('F', 'fresh draws'), ('B', '32 sets'), ('R', '9 real sets'), ('E', '35 empty sets')):
    V = [r for r in R if r['part'] == p]
    if V: print(f'\n{t}, {len(V)}:', ' | '.join(f"{m} {ci([r['ar'][m] for r in V])} solved {sum(r['ar'][m] >= .95 for r in V)}" for m in ('knob', 'touch', 'hdb', 'ks')), '| best cut %.3f' % np.mean([r['best'] for r in V]))
F = [r for r in R if r['part'] == 'F']; A = [r for r in R if r['part'] == 'A' and (r['name'], r['i']) in J]
print('\nTHRESHOLD (a) alone, fresh draws, minus HDBSCAN, at least .10:', {m: ci([r['ar'][m] - r['ar']['hdb'] for r in F]) for m in ('knob', 'touch')})
old = np.array([J[r['name'], r['i']]['best'] for r in A])
for t, new in (('one more answer: knob', [r['ar']['knob'] for r in A]), ('one more answer: touch', [r['ar']['touch'] for r in A]), ('all cuts of the tree of pieces', [r['best'] for r in A])): print('THRESHOLD (b) best possible, rise, at least .01:', t, ci(np.maximum(old, new) - old))
print('\nfamily (fresh): knob touch hdb ks best | pieces and groups said by knob, true groups (medians)')
for f in W.FAMILIES:
    V = [r for r in F if r['name'] == f]
    if V: print(f'{f:8s}', *('%.2f' % np.mean([r['ar'][m] for r in V]) for m in ('knob', 'touch', 'hdb', 'ks')), '%.2f' % np.mean([r['best'] for r in V]), '|', *(int(np.median(v)) for v in ([r['info']['knob']['pieces'] for r in V], [r['said']['knob'] for r in V], [max(r['k']) for r in V])), '| rise in best on EX11 draws %.3f' % np.mean([max(0, r['best'] - J[f, r['i']]['best']) for r in A if r['name'] == f]))
for p in 'BR': print('\n' + '\n'.join(f"{r['name']:16s} true {r['k']} said {r['said']} | " + ' '.join(f'{m} {v:.2f}' for m, v in r['ar'].items()) + f" best cut {r['best']:.2f}" for r in R if r['part'] == p))
