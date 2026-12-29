"""Card C84, step 1c: larger attention steps on the four used events.   step1c.py <seed> <scale> <processors>"""
import json, sys
import numpy as np
import engine as E, step1b as B
from numbers_dev import load
if __name__ == '__main__':
    M = load(); V, soft, c, ev = M['V'], M['soft'], M['centre'], M['events']; R = {}; small = float(sys.argv[2]) < 1
    for a in ((.3, .9) if small else (.3, .5, .7, .9)):
        for steps in ((1,) if small else (1, 2)):
            g = np.random.default_rng(int(sys.argv[1])); own, same, S = [], [], [(e, np.array(d['vector'])[np.array(r)], np.array(o)) for e, d in enumerate(ev) for r, o in zip(d['rows'], d['order'])]; z = lambda n: np.zeros(n, int)
            for e, ids, o in S:
                x = E.T.attend(V[ids], ids, o, z(len(ids)), a, 2., 3., steps=steps, centre=c); own.append(x); other = [q for q in S if q[0] != e]; _, q, p = other[g.integers(len(other))]; y = E.T.attend(V[ids], ids, o, z(len(ids)), a, 2., 3., steps=steps, other=(V[q], q, p, z(len(q))), centre=c); same += (x * y).sum(1)[soft[ids]].tolist()
            level = float(np.median(same)); at = 0; sc = dict(ATT=[], MEANING=[]); k = []
            for d in ev:
                rows = [np.array(r) for r in d['rows']]; o = own[at:at + len(rows)]; at += len(rows); W = E.weights(rows, d['article'], np.array(d['p'])); s = soft[np.array(d['vector'])]; I = [i for i, x in enumerate(d['answers']) if x != 'x']; sc['ATT'].append(E.said(rows, W, None, s, o)[I]); sc['MEANING'].append(B.meaning(rows, W, None, o, s, level)[I]); k.append(np.array([d['answers'][i] != 'n' for i in I]))
            for arm, v in sc.items():
                out = [v[e] >= E.line(np.concatenate(v[:e] + v[e + 1:]), np.concatenate(k[:e] + k[e + 1:])) for e in range(len(v))]; R[f'{arm} a{a} x{steps}'] = dict(order=float(np.mean([E.auc(x, y) for x, y in zip(v, k)])), line=E.line(np.concatenate(v), np.concatenate(k)), left_out=float(E.balanced(np.concatenate(out), np.concatenate(k))), level=level)
    json.dump(R, open('step1c.json', 'w')); [print(n, {q: round(x, 3) for q, x in r.items()}) for n, r in R.items()]
