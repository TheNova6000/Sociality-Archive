"""Does recount18.py refuse what it must refuse? Made-up picks on real saved tables.   test18.py <folder with the trial files>"""
import copy, json, subprocess, sys, numpy as np
import ex18
D = sys.argv[1]; H = ex18.H; T = {}; g = np.random.default_rng(0)
for p in ('ex15-table', 'ex16-table', 'ex18m-0', 'ex18m-1'):
    Z = np.load(f'{D}/{p}.npz'); at = np.r_[0, np.cumsum(Z['rows'])]; v, a = Z['ar'], Z['names']
    for i, s in enumerate(Z['sets']):
        q = s.split('|')
        if q[0] == 'T' and int(q[2]) < 60: T[q[1], int(q[2])] = (a[at[i]:at[i + 1]].tolist(), v[at[i]:at[i + 1]].tolist())
one = next(v for k, v in T.items() if k[0] == 'drops')
for i in range(60): T['drops', i] = one
np.savez(f'{D}/fake.npz', sets=np.array([f'T|drops|{i}' for i in range(60)]), rows=np.full(60, len(one[0])), names=np.array(one[0] * 60), ar=np.array(one[1] * 60, np.float32))
def rec(f, i):
    n, v = T[f, i]; r = dict(name=f, i=i, k=[1 + i % 4], number=3, hdb=0., best=max(v))
    for h in H: j = int(g.integers(len(v))); r.update({h: v[j], h + '_chosen': n[j], h + '_groups': int(g.integers(1, 6))})
    return r
J = []
for half, W in enumerate((ex18.PAIRS, [(f,) for f in ex18.TAB] + [('drops',)])):
    allsets = [dict(name=f) for f in (*ex18.SHAPES, *ex18.TAB, *ex18.worlds4.NEW, 'drops')]
    J.append(dict(half=half, scale=1., trees=100, finished=True, records=[rec(f, i) for w in W for f in w for i in range(60)], used={'+'.join(w) + ' ' + h: [0, sorted(r['name'] for r in ex18.practice(allsets, h, w))] for w in W for h in H}))
def run(A): [json.dump(j, open(f'{D}/t{i}.json', 'w')) for i, j in enumerate(A)]; q = subprocess.run([sys.executable, 'code/ex/recount18.py', f'{D}/t0.json', f'{D}/t1.json', *(f'{D}/{p}.npz' for p in ('ex15-table', 'ex16-table', 'ex18m-0', 'ex18m-1', 'fake'))], capture_output=True, text=True); assert not q.returncode, q.stderr; return q.stdout
def spoil(k):
    A = copy.deepcopy(J)
    if k == 'wrong pick': A[0]['records'][5]['D'] += .1
    if k == 'missing set': A[1]['records'].pop()
    if k == 'saw the look-alike': A[0]['used']['tails+scene E'][1].append('lone')
    if k == 'not finished': A[1]['finished'] = False
    if k == 'small scale': A[0]['scale'] = .1
    return A
o = run(J); print(o[-900:]); assert 'TO THE LONG RUN' in o and 'NOT VALID' not in o
for k in ('wrong pick', 'missing set', 'saw the look-alike', 'not finished', 'small scale'): o = run(spoil(k)); assert 'NOT VALID' in o and 'TO THE LONG RUN' not in o, k; print('refused:', k, '|', o.strip().split('\n')[-1])
