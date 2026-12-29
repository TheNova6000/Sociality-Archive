"""Number 14: the learned judge, round 2. Plan: experiment log, number 14.   ex14.py <seed> <scale> <processors>
As ex11.py, with answers2.py (single link, exact agreement, path silhouette). HDBSCAN is read from the equal answers too, so it is never missing. Writes ex14-table.npz and ex14.json."""
import json, os, sys, time, traceback
import ex11 as O, answers2 as Q2, numpy as np
from multiprocessing import get_context
O.Q = Q2; Q2.fill = Q2.Q.fill
def one(job):
    r = O.one(job)
    if 'error' not in r: r['twins'] = {a: list(b) for a, b in Q2.TWINS.items()}; r['hdb'] = next(v for p, v in zip(r['names'], r['ar']) if 'hdbscan 0.01' in r['twins'][p])
    return r
def note(out, m, r, how, trees=''):
    p = m.predict(r['F']); j = int(np.argmax(p)); n = r['names'][j]; out.append(dict(how=how, part=r['part'], name=r['name'], i=r['i'], n=r['n'], d=r['d'], k=r['k'], chosen=n, groups=int(np.exp(r['F'][j, 0]) + .5), predicted=float(p[j]), ar=r['ar'][j], hdb=r['hdb'], best=max(r['ar']), sil=O.simple(r, 'sil'), path=O.simple(r, 'path'), **({'labels': r['answers'][n].tolist()} if r['part'] in 'BR' else {})))
if __name__ == '__main__':
    seed, scale, procs = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); R = []; full = scale >= 1; W = O.W
    if seed >= 9000: raise SystemExit('development only')
    m = max(2, int(round(150 * scale))); jobs = [('B', b, 0, seed, scale) for b in (O.A.DEV if full else ('blobs', 'ring', 'noisy', 'stretched'))] + [('R', b, 0, seed, scale) for b in (O.REAL if full else ('iris', 'wine'))] + [('E', k, i, seed, scale) for k in O.EMPTY for i in range(5 if full else 1)] + [('T', f, i, seed, scale) for i in range(m) for f in W.FAMILIES]; print(len(jobs), 'sets', flush=True)
    with get_context('fork' if os.name != 'nt' else 'spawn').Pool(procs) as pool:
        for r in pool.imap_unordered(one, jobs, chunksize=1):
            R.append(r)
            if 'error' in r: print('ERROR', r['part'], r['name'], r['i'], r['error'][-400:], flush=True)
            elif r['part'] != 'T' or len(R) % 100 == 0: print(r['part'], r['name'], r['n'], 'answers', len(r['ar']), 'best %.2f' % max(r['ar']), r['seconds'], 's', f'at {time.time() - t0:.0f} s', flush=True)
    G = sorted([r for r in R if 'error' not in r], key=lambda r: (r['part'], r['name'], r['i'])); T = [r for r in G if r['part'] == 'T']; out = []
    np.savez_compressed('ex14-table.npz', F=np.concatenate([r['F'] for r in G]).astype(np.float16), ar=np.concatenate([r['ar'] for r in G]).astype(np.float32), rows=np.array([len(r['ar']) for r in G]), sets=np.array([f"{r['part']}|{r['name']}|{r['i']}|{r['n']}|{r['d']}|{r['k']}" for r in G]), names=np.concatenate([r['names'] for r in G]), hdb=np.array([r['hdb'] for r in G]), columns=np.array(Q2.COLUMNS)); print('measured', len(G), f'at {time.time() - t0:.0f} s', flush=True)
    for f in W.FAMILIES:
        k = O.model([r for r in T if r['name'] != f]); [note(out, k, r, 'left out') for r in T if r['name'] == f]; v = [o for o in out if o['name'] == f]; print(f'left out {f:8s}', *(f'{h} {np.mean([o[h] for o in v]):.3f}' for h in ('ar', 'hdb', 'sil', 'path', 'best')), f'at {time.time() - t0:.0f} s', flush=True)
    k = O.model(T); [note(out, k, r, 'all') for r in G if r['part'] != 'T']; imp = sorted(zip(k.feature_importances_.tolist(), Q2.COLUMNS), reverse=True)[:25]
    json.dump(dict(records=out, important=imp, errors=[{h: r[h] for h in ('part', 'name', 'i', 'error')} for r in R if 'error' in r]), open('ex14.json', 'w'))
    for p in 'TBRE': v = [o for o in out if o['part'] == p]; print(p, len(v), *(f'{h} {np.mean([o[h] for o in v]):.3f}' for h in ('ar', 'hdb', 'sil', 'path', 'best')), flush=True)
    print('important', [(c, round(v, 3)) for v, c in imp[:14]], '| errors', sum('error' in r for r in R), f'| {time.time() - t0:.0f} s')
