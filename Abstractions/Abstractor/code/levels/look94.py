"""look94: does real news have levels? Plan: Abstractor/docs/PLAN-LEVELS-1.md.   look94.py <0> <scale> <processors>   (Kaggle)
Three labelled sets as word numbers. Climb upwards rung by rung, then look inside every real group. The labels are written out for the reader, never used here. Writes look94.json."""
import base64, io, json, lzma, sys, time, numpy as np, levels_numbers, rungs as R
from multiprocessing import get_context
if __name__ == '__main__':
    Z = np.load(io.BytesIO(lzma.decompress(base64.b85decode(levels_numbers.DATA)))); out = {}; t0 = time.time()
    with get_context('fork').Pool(int(sys.argv[3])) as p:
        run = lambda f, q: p.imap(f, q, chunksize=8)
        for s in ('old', 'mid', 'fresh'):
            n = Z[s + '_n'].astype(int); idf, h, y = Z[s + '_idf'], Z[s + '_h'].astype(float), Z[s + '_y'].astype(int); B = np.zeros((len(n), len(idf)), bool); B[np.repeat(np.arange(len(n)), n), Z[s + '_w'].astype(int)] = True; up = R.climb(B, idf, h, copies=400, test=100, run=run); print(s, 'rungs', [len(r['groups']) for r in up], 'wrong alarms', [r['false'] for r in up], f'{time.time() - t0:.0f} s', flush=True); down = [[d, g, v] for m in (up[0]['groups'] if up else []) for d, g, v in R.descend(B, idf, h, m, copies=400, run=run)]; print(s, 'found inside', len(down), f'{time.time() - t0:.0f} s', flush=True); out[s] = dict(y=y.tolist(), up=[dict(items=r['items'], false=r['false'], groups=[[int(a) for a in g] for g in r['groups']], parts=[[[int(a) for a in q] for q in g] for g in r['parts']], life=r['life']) for r in up], down=[[int(d), [int(a) for a in g], float(v)] for d, g, v in down])
    json.dump(dict(scale=float(sys.argv[2]), sets=out), open('look94.json', 'w')); print('done')
