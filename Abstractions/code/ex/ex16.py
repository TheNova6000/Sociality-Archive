"""EX16: does practice on made-up tables carry over to a kind of table never seen? Card C37.   ex16.py <seed> <scale> <processors>
Measures 5 x 150 new tables (worlds3.py). The shapes are not measured again: EX15's saved table is read (Kaggle input, or results/ex here).
Judges, all with 200 trees and the same settings: shapes only; shapes + the other four kinds of table; the same but with no more sets than shapes only (90 per shape family + 600 tables).
Every shape family is also left out, with and without tables. Writes ex16-table.npz, ex16.json."""
import glob, json, os, sys, time
import ex15 as M, numpy as np, worlds, worlds3
from multiprocessing import get_context
O, V, Q2 = M.O, M.V, M.Q2
TWO = False                                                            # the base judge: False = EX14's (one forest), True = EX15's (first "one or several?"). Set when EX15 is closed, before the run
shapes = O.W.make
class Names(tuple):
    def index(self, f): return 60 + worlds3.TABLES.index(f) if f in worlds3.TABLES else tuple.index(self, f)
O.W.make = lambda f, r: worlds3.make(f, r) if f in worlds3.TABLES else shapes(f, r); O.W.FAMILIES = Names(M.INDEX)

def saved(path):
    """The rows of a saved table, as if they had just been measured."""
    Z = np.load(path); Z = {k: Z[k] for k in Z.files}; at = np.r_[0, np.cumsum(Z['rows'])]; assert Z['columns'].tolist() == list(Q2.COLUMNS); out = []
    for i, s in enumerate(Z['sets']):
        part, name, no, n, d, k = s.split('|'); j = slice(at[i], at[i + 1]); out.append(dict(part=part, name=name, i=int(no), n=int(n), d=int(d), k=json.loads(k), names=Z['names'][j].tolist(), F=Z['F'][j].astype(np.float32), ar=Z['ar'][j].astype(float).tolist(), hdb=float(Z['hdb'][i]), **({'gate': Z['gate'][i]} if 'gate' in Z else {})))
    return out
def fit(rows): return M.fit(rows) if TWO else O.model(rows, 200)
def pick(m, r):
    if not TWO: return int(np.argmax(m.predict(r['F'])))
    _, judge, g, t = m; o = r['names'].index('one'); p = judge.predict(r['F']); p[o] = -9; return int(np.argmax(p)) if len(p) > 1 and M.ask(g, [r])[0] >= t else o
def note(out, r, how, **judges):
    a = dict(how=how, part=r['part'], name=r['name'], i=r['i'], n=r['n'], d=r['d'], k=r['k'], hdb=r['hdb'], sil=O.simple(r, 'sil'), best=max(r['ar']))
    for h, m in judges.items(): j = pick(m, r); a[h] = r['ar'][j]; a[h + '_chosen'] = r['names'][j]; a[h + '_groups'] = int(np.exp(float(r['F'][j, 0])) + .5)
    out.append(a)

if __name__ == '__main__':
    seed, scale, procs = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); R = []; full = scale >= 1
    if seed >= 9000: raise SystemExit('development only')
    f = (glob.glob('/kaggle/input/**/ex15-table.npz', recursive=True) or [os.environ.get('SHAPES', 'results/ex/kaggle-ex15-table.npz')])[0]; S = saved(f); print('shapes read', len(S), f'at {time.time() - t0:.0f} s', flush=True)      # first, so a missing file stops the run at once
    m = max(3, int(round(150 * scale))); jobs = [('T', f, i, seed, 1) for i in range(m) for f in worlds3.TABLES]
    with get_context('fork' if os.name != 'nt' else 'spawn').Pool(procs) as pool:
        for r in pool.imap_unordered(M.one, jobs, chunksize=1):
            R.append(r)
            if 'error' in r: print('ERROR', r['name'], r['i'], r['error'][-400:], flush=True)
            elif len(R) % 50 == 0 or not full: print(r['name'], r['n'], r['d'], 'answers', len(r['ar']), 'best %.2f' % max(r['ar']), r['seconds'], 's', f'at {time.time() - t0:.0f} s', flush=True)
    G = sorted([r for r in R if 'error' not in r], key=lambda r: (r['name'], r['i'])); out = []
    np.savez_compressed('ex16-table.npz', F=np.concatenate([r['F'] for r in G]).astype(np.float16), ar=np.concatenate([r['ar'] for r in G]).astype(np.float32), rows=np.array([len(r['ar']) for r in G]), sets=np.array([f"{r['part']}|{r['name']}|{r['i']}|{r['n']}|{r['d']}|{r['k']}" for r in G]), names=np.concatenate([r['names'] for r in G]), hdb=np.array([r['hdb'] for r in G]), columns=np.array(Q2.COLUMNS), gate=np.array([r['gate'] for r in G]), gate_columns=np.array(M.GATE)); print('measured', len(G), f'at {time.time() - t0:.0f} s', flush=True)
    G = saved('ex16-table.npz')                                        # both kinds go through the same rounding
    X = [r for r in S if r['part'] == 'T' and r['name'] in M.INDEX]; few = [r for r in X if r['i'] < 90 * min(scale, 1) or r['i'] < 2]
    def save(): json.dump(dict(two=TWO, records=out, errors=[{h: r[h] for h in ('name', 'i', 'error')} for r in R if 'error' in r]), open('ex16.json', 'w'))
    def say(t, how): v = [o for o in out if o['name'] == t and o['how'] == how]; print(f'{t:9s}', len(v), *(f'{h} {np.mean([o[h] for o in v]):.3f}' for h in ('shapes', 'both', 'same', 'sil', 'hdb', 'best') if h in v[0]), f'at {time.time() - t0:.0f} s', flush=True); save()
    A = fit(X)
    for f in worlds3.TABLES:
        T = [r for r in G if r['name'] != f]; J = dict(shapes=A, both=fit(X + T), same=fit(few + T)); [note(out, r, 'table left out', **J) for r in G if r['name'] == f]; say(f, 'table left out')
    B = fit(X + G)
    for r in S:
        if r['part'] != 'T' or r['name'] not in M.INDEX: note(out, r, 'other', shapes=A, both=B)
    save(); del A, B
    for f in M.INDEX:
        L = [r for r in X if r['name'] != f]; J = dict(shapes=fit(L), both=fit(L + G)); [note(out, r, 'shape left out', **J) for r in X if r['name'] == f]; say(f, 'shape left out')
    print('done', len(out), 'errors', sum('error' in r for r in R), f'{time.time() - t0:.0f} s')
