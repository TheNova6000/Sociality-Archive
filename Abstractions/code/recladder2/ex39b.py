"""EX39b: the words part of EX39 again, with whole words only (the letters of the made-up words gave their group away), and the pictures with 12 draws of luck. Card C90.   ex39b.py <seed> <scale> <processors>"""
import json, multiprocessing as mp, sys, time
import numpy as np
import abstractor as A, ex37 as H, ladder as L, machine as M
t0 = time.time()
def bags(B): table = A.text_table([' '.join(b) for b in B], token_pattern=r'\S+'); f = lambda Q: [table([' '.join(b) for b in Q])]; return f(B), A.lucky_deal(B, f)
def safe(f):
    def g(i):
        try: return f(i)
        except ValueError: return [], None
    return g
def one(job):
    what, step, k, seed = job; r = {}
    if what == 'words': X, y = L.words(step, np.random.default_rng([seed, step, k, 5])); B = [t.split() for t in X]; make = lambda i: bags([B[j] for j in i]); n = len(B)
    else: from sklearn.datasets import load_digits; d = load_digits(); i = np.random.default_rng(35).choice(len(d.data), 1200, False); X, y = d.data[i], [d.target[i]]; make = lambda q: A.translate_pictures(X[q], 8); n = len(X)
    V, luck = make(np.arange(n))
    for name, t in (('once', None), ('anew', safe(make))): R = M.find_levels(V, luck, seed + k, translate=t); q = [a for a, _ in R.nodes]; r[name] = dict(groups=len(q), finest=int(R.finest.max()) + 1, fit=[L.fit(q, a) for a in y], pieces=L.pieces(q, y[-1]) if y else 0, rand=float(H.adjusted_rand_score(y[-1], R.finest)) if y else 0)
    return dict(what=what, name=step, set=k, **r)
if __name__ == '__main__':
    seed, real, cpu = int(sys.argv[1]), float(sys.argv[2]) >= 1, int(sys.argv[3]); jobs = [('pictures', 0, k, seed) for k in range(12 if real else 0)] + [('words', s, k, seed) for s in range(5) for k in range(40 if real else 1)]
    if cpu > 1:
        with mp.get_context('fork').Pool(cpu) as p: R = list(p.imap_unordered(one, jobs))
    else: R = [one(j) for j in jobs]
    json.dump(R, open('ex39b.json', 'w')); g = np.random.default_rng(1); f = lambda x: ', '.join(f'{v:.2f}' for v in x); print(f'{time.time() - t0:.0f} s')
    for s in range(5):
        q = [r for r in R if r['what'] == 'words' and r['name'] == s]
        if s == 0: print('empty, invented', [sum(r[v]['groups'] > 0 for r in q) for v in ('once', 'anew')], 'of', len(q)); continue
        d = np.array([r['anew']['fit'][-1] - r['once']['fit'][-1] for r in q]); b = d[g.integers(0, len(d), (4000, len(d)))].mean(1); print(f"words {s} climbed", *[sum(min(r[v]['fit']) >= .9 for r in q) for v in ('once', 'anew')], '| fit', *['(' + f(np.mean([r[v]['fit'] for r in q], 0)) + ')' for v in ('once', 'anew')], '| pieces', *[f"{np.mean([r[v]['pieces'] for r in q]):.0%}" for v in ('once', 'anew')], '| smallest %+.3f (%+.3f to %+.3f)' % (d.mean(), *np.quantile(b, [.025, .975])))
    for v in ('once', 'anew'): q = [r[v] for r in R if r['what'] == 'pictures']; q and print('pictures', v, 'fit by draw', [round(x['fit'][0], 2) for x in q], 'finest', [x['finest'] for x in q], 'pieces', f"{np.mean([x['pieces'] for x in q]):.0%}")
