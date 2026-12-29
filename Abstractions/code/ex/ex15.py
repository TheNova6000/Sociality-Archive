"""EX15: first "one group or several?", then the judge. Plan: experiment log, EX15; card C35.   ex15.py <seed> <scale> <processors>
Beside it on the same sets: EX14's judge (one forest, "one" among the answers). Both 200 trees. Writes ex15-table.npz and ex15.json."""
import json, os, sys, time
import ex14 as V, numpy as np, worlds2
from multiprocessing import get_context
from scipy.spatial.distance import pdist
from sklearn.ensemble import ExtraTreesClassifier
from dip import dip
O, Q2, W = V.O, V.Q2, V.O.W; C = Q2.COLUMNS.index; PAY = .8; STEPS = np.arange(.02, .99, .02)
SET = ('left1', 'left2', 'dens', 'log n', 'log d', 'dimension', 'third longest edge', 'density spread', 'best sil', 'best dunn', 'best dip', 'best agree', 'best path', 'agree_fam'); TOP = ('gap_min', 'dip_min', 'hon', 'cross', 'silmin', 'agree_fam', 'path', 'bicf'); GATE = list(SET) + [a + q for q in TOP for a in ('max ', 'max2 ')] + ['dip of distances']
made, INDEX = W.make, W.FAMILIES
def make(f, r): return worlds2.make(f, r) if f in worlds2.NEW else made(f, r)
class Names(tuple):                                                    # the new families get their own numbers for the draws; the ten keep theirs
    def index(self, f): return 50 + worlds2.NEW.index(f) if f in worlds2.NEW else tuple.index(self, f)
W.make, W.FAMILIES = make, Names(INDEX); measured = Q2.measure; LAST = {}
def measure(X, P, *rest):
    s = np.random.default_rng(0).choice(len(X), min(len(X), 900), replace=False); LAST['d'] = dip(np.quantile(pdist(X[s]), (np.arange(4000) + .5) / 4000)); return measured(X, P, *rest)
Q2.measure = measure

def one(job):
    r = V.one(job)
    if 'error' not in r: r['gate'] = whole(r, LAST['d'])
    return r
def whole(r, d):
    """Measures of the whole set, from the table of its answers."""
    F = r['F']; o = r['names'].index('one'); rest = np.delete(F, o, 0); two = rest[np.round(np.exp(rest[:, 0].astype(float))) == 2]; v = [F[o, C(q)] for q in SET]
    for q in TOP: v += [rest[:, C(q)].max() if len(rest) else -9., two[:, C(q)].max() if len(two) else -9.]
    return np.nan_to_num(np.array(v + [d], float), nan=-9., posinf=1e6, neginf=-1e6)
several = lambda r: r['k'][0] > 1
def gate(rows): return ExtraTreesClassifier(400, min_samples_leaf=3, class_weight='balanced', n_jobs=-1, random_state=0).fit(np.array([r['gate'] for r in rows]), np.array([several(r) for r in rows]))
ask = lambda m, rows: m.predict_proba(np.array([r['gate'] for r in rows]))[:, 1]
def cutoff(rows):
    """Each training family left out in turn; the cut-off with the best pay (the middle one of equals)."""
    fam = np.array([r['name'] for r in rows]); y = np.array([several(r) for r in rows]); p = np.zeros(len(rows))
    for f in sorted(set(fam)): i = np.flatnonzero(fam == f); p[i] = ask(gate([r for r in rows if r['name'] != f]), [rows[j] for j in i])
    pay = np.array([np.where(p >= t, PAY * y, ~y).sum() for t in STEPS]); return float(np.median(STEPS[pay >= pay.max() - 1e-9]))
def without(r): j = [i for i, n in enumerate(r['names']) if n != 'one']; return dict(F=r['F'][j], ar=[r['ar'][i] for i in j])
def fit(rows): return O.model(rows, 200), O.model([without(r) for r in rows if several(r)], 200), gate(rows), cutoff(rows)
def note(out, M, r, how):
    old, judge, g, t = M; V.note(out, old, r, how); o = out[-1]; o['old'] = o.pop('ar'); o['old_groups'] = o.pop('groups'); o['old_chosen'] = o.pop('chosen'); q = float(ask(g, [r])[0]); p = judge.predict(r['F']); p[r['names'].index('one')] = -9; j = r['names'].index('one') if q < t or len(p) == 1 else int(np.argmax(p))
    o.update(several=q, cutoff=t, chosen=r['names'][j], groups=int(np.exp(r['F'][j, 0]) + .5), ar=r['ar'][j], second=r['ar'][int(np.argmax(p))])
    if 'labels' in o: o['labels'] = r['answers'][r['names'][j]].tolist()

if __name__ == '__main__':
    seed, scale, procs = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); R = []; full = scale >= 1
    if seed >= 9000: raise SystemExit('development only')
    m = max(3, int(round(150 * scale))); jobs = [('B', b, 0, seed, scale) for b in (O.A.DEV if full else ('blobs', 'ring', 'noisy', 'stretched'))] + [('R', b, 0, seed, scale) for b in (O.REAL if full else ('iris', 'wine'))] + [('E', k, i, seed, scale) for k in O.EMPTY for i in range(5 if full else 1)] + [('T', f, i, seed, scale) for i in range(m) for f in INDEX] + [('T', f, i, seed, scale) for i in range(100 if full else m) for f in worlds2.NEW]; print(len(jobs), 'sets', flush=True)
    with get_context('fork' if os.name != 'nt' else 'spawn').Pool(procs) as pool:
        for r in pool.imap_unordered(one, jobs, chunksize=1):
            R.append(r)
            if 'error' in r: print('ERROR', r['part'], r['name'], r['i'], r['error'][-400:], flush=True)
            elif r['part'] != 'T' or len(R) % 100 == 0: print(r['part'], r['name'], r['n'], 'answers', len(r['ar']), 'best %.2f' % max(r['ar']), r['seconds'], 's', f'at {time.time() - t0:.0f} s', flush=True)
    G = sorted([r for r in R if 'error' not in r], key=lambda r: (r['part'], r['name'], r['i'])); T = [r for r in G if r['part'] == 'T' and r['name'] not in worlds2.NEW]; out = []
    np.savez_compressed('ex15-table.npz', F=np.concatenate([r['F'] for r in G]).astype(np.float16), ar=np.concatenate([r['ar'] for r in G]).astype(np.float32), rows=np.array([len(r['ar']) for r in G]), sets=np.array([f"{r['part']}|{r['name']}|{r['i']}|{r['n']}|{r['d']}|{r['k']}" for r in G]), names=np.concatenate([r['names'] for r in G]), hdb=np.array([r['hdb'] for r in G]), columns=np.array(Q2.COLUMNS), gate=np.array([r['gate'] for r in G]), gate_columns=np.array(GATE)); print('measured', len(G), f'at {time.time() - t0:.0f} s', flush=True)
    say = lambda t, v: print(f'{t:16s} {len(v):4d}', *(f'{h} {np.mean([o[h] for o in v]):.3f}' for h in ('ar', 'old', 'hdb', 'best')), 'cut-off %.2f' % np.mean([o['cutoff'] for o in v]), f'at {time.time() - t0:.0f} s', flush=True)
    for f in INDEX:
        M = fit([r for r in T if r['name'] != f]); [note(out, M, r, 'left out') for r in T if r['name'] == f]; say('left out ' + f, [o for o in out if o['name'] == f])
    M = fit(T); [note(out, M, r, 'new family' if r['part'] == 'T' else 'all') for r in G if r['part'] != 'T' or r['name'] in worlds2.NEW]
    json.dump(dict(records=out, gate_important=sorted(zip(M[2].feature_importances_.tolist(), GATE), reverse=True), cutoff=M[3], errors=[{h: r[h] for h in ('part', 'name', 'i', 'error')} for r in R if 'error' in r]), open('ex15.json', 'w'))
    for p in 'BRE': say(p, [o for o in out if o['part'] == p])
    for f in worlds2.NEW: say('new ' + f, [o for o in out if o['name'] == f])
    print('errors', sum('error' in r for r in R), f'| {time.time() - t0:.0f} s')
