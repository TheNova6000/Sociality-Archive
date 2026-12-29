"""The most a second look could gain (card C107): saved groups of EX33, labels used, nothing chosen.   ceiling.py
All cuts come from one tree, so the groups at .22 lie inside those at a looser cut. A perfect judge joins two .22 groups in one looser group only if most of both is the same event."""
import numpy as np
from newsbits import pairs
O = np.load('../../results/ex33/kaggle-ex33.npz'); y = O['ENGLISH|y']; g = lambda c: np.unique(O['ENGLISH|cut ' + c], return_inverse=True)[1]; v = g('0.22'); size = np.bincount(y); assert (v == np.unique(O['ENGLISH|EQUAL'], return_inverse=True)[1]).all()
major = np.array([np.bincount(y[v == b]).argmax() for b in range(v.max() + 1)]); torn = lambda z: ' '.join(f'{np.mean([len(set(z[y == e])) > 1 for e in range(len(size)) if lo <= size[e] <= hi]):4.0%}' for lo, hi in ((2, 2), (3, 3), (4, 5), (6, 9), (10, 19), (20, 9999)))
print('way                     prec  rec   F1   B3 | torn, events of 2, 3, 4-5, 6-9, 10-19, 20+ | joins asked: right / wrong'); show = lambda n, z, t='': print(f'{n:22}', *(f'{x:.3f}' for x in pairs(z, y)), '|', torn(z), '|', t)
show('app, .22', v)
for c in ('0.20', '0.18', '0.16', '0.14', '0.12', '0.10', '0.08'):
    w = g(c); parent = np.array([w[v == b][0] for b in range(v.max() + 1)]); assert (parent[v] == w).all(); show('everything at ' + c, w)
    show('perfect judge to ' + c, np.unique(np.c_[w, major[v]], axis=0, return_inverse=True)[1].ravel(), '%d / %d pairs of stories' % (sum((major[i] == major[j]) for p in range(w.max() + 1) for m in [np.flatnonzero(parent == p)] for a, i in enumerate(m) for j in m[a + 1:]), sum((major[i] != major[j]) for p in range(w.max() + 1) for m in [np.flatnonzero(parent == p)] for a, i in enumerate(m) for j in m[a + 1:])))

print('\nwhat became of the torn events (app, .22)'); alone = np.bincount(v)[v] == 1; Oc = [(c, g('%.2f' % c)) for c in np.arange(.20, .07, -.02)]; h = np.sort(O['ENGLISH|hours'])
for lo, hi in ((2, 2), (3, 3), (4, 5), (6, 9)):
    ev = [np.flatnonzero(y == e) for e in range(len(size)) if lo <= size[e] <= hi and len(set(v[y == e])) > 1]; k = dict(alone=0, own=0, mixed=0); near = far = 0; gaps = []
    for m in ev:
        big = np.bincount(v[m]).argmax()
        for i in m:
            if v[i] == big and (v[m] == big).sum() > 1: continue                      # sits in the main piece
            others = np.flatnonzero(v == v[i]); k['alone' if len(others) == 1 else 'mixed' if (y[others] != y[i]).any() else 'own'] += 1
        whole = [c for c, w in Oc if len(set(w[m])) == 1]; near += bool(whole) and max(whole) >= .139; far += not whole; gaps.append(np.ptp(h[m]))
    print(f'{lo}-{hi}: {len(ev)} torn events | articles outside the main piece: alone {k["alone"]}, in a story of their own {k["own"]}, INSIDE A STORY OF ANOTHER EVENT {k["mixed"]} | whole again by .14: {near}, not even at .08: {far} | hours between first and last, middle value {np.median(gaps):.0f}')
