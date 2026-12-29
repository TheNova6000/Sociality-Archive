"""EX17: does the judge choose better with repeatability and the weighted silhouette among its measures? Card C36, 6b.   ex17.py <seed> <scale> <processors>
No new sets: those of EX15 and EX16 are made again from their numbers, and only the new measures are computed; everything else is read from the saved tables. So old and new judge see the same sets and the same answers.
Every kind of shape and table is left out in turn. Writes ex17-table.npz (new measures) and ex17.json. Scale 1: everything. Below 1, a small test: only the 15 kinds, 150 x scale sets of each; the first argument is then the block (0, 1, ...), and blocks share no sets.
The small test has a third judge, blank: the same new columns, their rows shuffled over the whole table, so they say nothing. Extra columns alone cost something when practice is small (card C36, 6e); new against blank shows whether the measures themselves help or mislead."""
import glob, json, os, sys, time, traceback
import ex16 as E, choosing, numpy as np, worlds, worlds2, worlds3
from multiprocessing import get_context
M, O, Q2 = E.M, E.O, E.Q2
SHAPES, TABLES = int(os.environ.get('SHAPES_SEED', 8901)), int(os.environ.get('TABLES_SEED', 8902))             # the seeds of EX15 and EX16
PRACTISE = {'1': True, '0': False}.get(os.environ.get('PRACTISE'), False)      # tables among the practice sets? False by EX16's verdict (2026-12-23); the environment is only for trials
NEW = ['repeat', 'repeat least', 'rank repeat', 'fsil', 'rank fsil', 'best repeat', 'best fsil']
index = lambda f: 60 + worlds3.TABLES.index(f) if f in worlds3.TABLES else 50 + worlds2.NEW.index(f) if f in worlds2.NEW else worlds.FAMILIES.index(f)

def data(part, name, i):
    if part == 'T': W = worlds3 if name in worlds3.TABLES else worlds2 if name in worlds2.NEW else worlds; return E.shapes(name, np.random.default_rng([SHAPES, i, index(name)]))[0] if W is not worlds3 else worlds3.make(name, np.random.default_rng([TABLES, i, index(name)]))[0]
    if part == 'B': return O.A.load(name)[0]
    if part == 'E': return O.empty(name, np.random.default_rng([8101 + i, sum(map(ord, 'empty:' + name))]))
    return O.panel.load(name, 8101)[0]

def sizes(p): c = np.bincount(p); return np.log([len(c), c.min() / len(p), np.exp(c.max() / len(p))])      # number of groups, smallest, largest: the first three measures of the table. The number alone cannot tell other data apart (card C36, 6e)
def one(job):
    part, name, i, names, k = job; t = time.time()
    try:
        X = O.Q.scaled(data(part, name, i)); P = Q2.propose(X)[0]; P = {a: P[c] for c, v in Q2.TWINS.items() for a in v}; got = [a for a in names if a in P]; off = [a for a, q in zip(names, k) if a in P and np.abs(sizes(P[a]) - q).max() > 2e-2]; wobble = sum(a.startswith('spectral') for a in off); moved = len(off) - wobble      # spectral answers differ between computers on the same data (card C36, 6e): counted apart
        a, b = choosing.repeat(X, {h: P[h] for h in got}), choosing.fsil(X, {h: P[h] for h in got}); F = np.zeros((len(names), len(NEW))); real = np.array([h != 'one' for h in got]); at = [names.index(h) for h in got]
        rank = lambda v: np.array([(v[real] < q).mean() if real.any() else 0. for q in v]); top = lambda v: v[real].max() if real.any() else 0.
        F[at] = np.c_[a, rank(a[:, 0]), b, rank(b), np.full(len(got), top(a[:, 0])), np.full(len(got), top(b))]; return dict(part=part, name=name, i=i, n=len(X), F=F, missing=len(names) - len(got), moved=moved, wobble=wobble, answers={h: P[h].tolist() for h in got} if part == 'R' else {}, seconds=round(time.time() - t, 1))
    except Exception: return dict(part=part, name=name, i=i, error=traceback.format_exc())

if __name__ == '__main__':
    assert list(Q2.COLUMNS[:3]) == ['k', 'small', 'large']
    block, scale, procs = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); full = scale >= 1; R = []
    find = lambda n: (glob.glob(f'/kaggle/input/**/{n}-table.npz', recursive=True) or [os.environ.get(n.upper(), f'results/ex/kaggle-{n}-table.npz')])[0]
    S = E.saved(find('ex15')) + E.saved(find('ex16')); m = max(2, round(150 * scale)); S = [r for r in S if full or r['part'] == 'T' and r['name'] not in worlds2.NEW and block * m <= r['i'] < (block + 1) * m]; print('sets', len(S), flush=True)
    jobs = [(r['part'], r['name'], r['i'], r['names'], r['F'][:, :3].astype(float).tolist()) for r in S]; jobs.sort(key=lambda j: j[0] == 'T'); first = {tuple(j[:3]) for j in [j for j in jobs if j[0] == 'T'][::max(1, sum(j[0] == 'T' for j in jobs) // 40)][:40]}; jobs.sort(key=lambda j: tuple(j[:3]) not in first)      # 40 made-up sets of all kinds go first: only they can show a wrong seed
    at = {(r['part'], r['name'], r['i']): r for r in S}
    with get_context('fork' if os.name != 'nt' else 'spawn').Pool(procs) as pool:
        for r in pool.imap_unordered(one, jobs, chunksize=1):
            R.append(r)
            if len(R) == 40 and (q := sum(r.get('missing', 0) + r.get('moved', 0) for r in R) / sum(len(at[r['part'], r['name'], r['i']]['names']) for r in R)) > .2: raise SystemExit(f'{q:.0%} of the answers are not those of the saved tables: wrong seed or other data')
            if 'error' in r: print('ERROR', r['part'], r['name'], r['i'], r['error'][-400:], flush=True)
            elif len(R) % 50 == 0 or not full: print(r['name'], r['n'], 'missing', r['missing'], 'moved', r['moved'], r['seconds'], 's', f'at {time.time() - t0:.0f} s', flush=True)
    good = [r for r in R if 'error' not in r]; G = []
    for r in good: s = at[r['part'], r['name'], r['i']]; s['old'] = s['F']; s['F'] = np.hstack([s['F'], r['F'].astype(np.float32)]); s['missing'], s['moved'], s['wobble'] = r['missing'], r['moved'], r['wobble']; s['answers'] = r['answers']; G.append(s)
    G.sort(key=lambda r: (r['part'], r['name'], r['i'])); np.savez_compressed('ex17-table.npz', F=np.concatenate([r['F'][:, -len(NEW):] for r in G]).astype(np.float16), rows=np.array([len(r['ar']) for r in G]), sets=np.array([f"{r['part']}|{r['name']}|{r['i']}|{r['missing']}|{r['moved']}" for r in G]), columns=np.array(NEW)); print('measured', len(G), 'answers missing', sum(r['missing'] for r in G), 'moved', sum(r['moved'] for r in G), f'at {time.time() - t0:.0f} s', flush=True)
    new = np.concatenate([r['F'][:, -len(NEW):] for r in G]); new = new[np.random.default_rng(17).permutation(len(new))]; ends = np.cumsum([len(r['ar']) for r in G])
    for r, e in zip(G, ends): r['blank'] = np.hstack([r['old'], new[e - len(r['ar']):e]])
    X = [r for r in G if r['part'] == 'T' and r['name'] in worlds.FAMILIES]; Y = [r for r in G if r['part'] == 'T' and r['name'] in worlds3.TABLES]; practice = X + (Y if PRACTISE else []); out = []
    view = lambda rows, h: rows if h == 'new' else [{**r, 'F': r[h]} for r in rows]; H = ['old', 'new'] + ([] if full else ['blank']); train = lambda rows: {h: E.fit(view(rows, h)) for h in H}
    def note(r, judges, how):
        o = dict(how=how, part=r['part'], name=r['name'], i=r['i'], n=r['n'], d=r['d'], k=r['k'], hdb=r['hdb'], best=max(r['ar']), kind='table' if r['part'] == 'T' and r['name'] in worlds3.TABLES else 'shape')
        for h, w in judges.items(): j = E.pick(w, view([r], h)[0]); o[h] = r['ar'][j]; o[h + '_chosen'] = r['names'][j]; o.update({h + '_labels': r['answers'].get(r['names'][j])} if r['part'] == 'R' else {}); o[h + '_groups'] = int(np.exp(float(r['F'][j, 0])) + .5)
        out.append(o)
    def save(): json.dump(dict(scale=scale, block=block, finished=finished, two=E.TWO, changed=[sum(r['missing'] + r['moved'] for r in G), sum(len(r['ar']) for r in G)], wobble=sum(r['wobble'] for r in G), practise=PRACTISE, records=out, errors=[{h: r[h] for h in ('part', 'name', 'i', 'error')} for r in R if 'error' in r], important=imp), open('ex17.json', 'w'))
    imp = []; finished = False; whole = None                                                # tables left out while they are not practised on: the same judge five times, trained once
    for f in [*worlds.FAMILIES, *worlds3.TABLES]:
        L = [r for r in practice if r['name'] != f]; J = whole if whole and len(L) == len(practice) else train(L); whole = J if len(L) == len(practice) else whole; T = [r for r in X + Y if r['name'] == f]; [note(r, J, 'left out') for r in T]; v = [o for o in out if o['name'] == f]; print(f'left out {f:9s} {len(v)}', *(f'{h} {np.mean([o[h] for o in v]):.3f}' for h in (*H, 'hdb', 'best')), f'at {time.time() - t0:.0f} s', flush=True); save()
    J = whole or train(practice); [note(r, J, 'other') for r in G if r['part'] != 'T' or r['name'] in worlds2.NEW]; b = J['new'][0] if E.TWO else J['new']; imp = sorted(zip(b.feature_importances_.tolist(), list(Q2.COLUMNS) + NEW), reverse=True); finished = True; save()
    print('most used', [(c, round(v, 3)) for v, c in imp[:12]], '| errors', len(R) - len(good), f'| {time.time() - t0:.0f} s')
