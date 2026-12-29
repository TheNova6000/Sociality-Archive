"""look118: do messages agree better with the readers than boxes? 11 used events, headlines.   two_levels_score.py [meaning]"""
import sys; sys.path.insert(0, 'Abstractions/code'); import two_levels as M2
if 'meaning' in sys.argv: M2.with_meaning()
from bundle_look import Y, U, A, f1, np, X
H = []; B = []; G = {(h, t): [] for h in (.6, .7, .8, .9) for t in (4, 5, 6, 8)}
for u, y in zip(U, Y):
    r = []
    for x in u[:len(y)]: w = list(dict.fromkeys(X.cut(x['text']))); r.append(dict(headline=x['title'], text=x['text'], words=[z for z in w if z not in X.GENERAL] or w))
    t = X.likeness(r, A); h = np.array([x['title'] for x in u[:len(y)]]); H.append(h); p = np.full(len(y), -1)
    for k, c in enumerate(M2.clusters(t, list(range(len(y))))): p[c] = k
    B.append(p)
    for (holds, top), out in G.items():
        M2.TOP = top; q = np.full(len(y), -1)
        for k, (m, _) in enumerate(M2.messages(r, t, holds)): q[m] = k
        out.append(q)
print('boxes            F1 %.3f right %.2f found %.2f' % f1(B, Y, H))
for k, v in G.items(): print('messages', k, 'F1 %.3f right %.2f found %.2f' % f1(v, Y, H))
