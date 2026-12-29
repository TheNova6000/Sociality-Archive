"""look120: how good are bundles on many cases? Pairs, and per case.   case_score.py"""
import json, sys, numpy as np
sys.path.insert(0, 'pipeline/process'); import analyse, pieces as X
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
E = json.load(open('data/events.json', encoding='utf8'))['events']; A = X.Archive([a for e in E for a in e['articles']], 'data/word-vectors.npz')
MADE = [(c['name'], c['headlines'], np.array(c['bundles'])) for c in json.load(open('pipeline/tests/bundle_cases.json', encoding='utf8'))]
def rows(H): return [dict(words=[z for z in w if z not in X.GENERAL] or w) for w in (list(dict.fromkeys(X.cut(t))) for t in H)]
def tree(t, how='average'): F = np.clip(1 - t, 0, 1); np.fill_diagonal(F, 0); return linkage(squareform(F, checks=False), how)
def pairs(p, y): a, b = np.triu_indices(len(y), 1); s, t = p[a] == p[b], y[a] == y[b]; return (s & t).sum(), s.sum(), t.sum()
def f1(P, C): z = np.array([pairs(p, y) for p, (_, _, y) in zip(P, C)]).sum(0); return 2 * z[0] / max(z[1] + z[2], 1), z[0] / max(z[1], 1), z[0] / max(z[2], 1)
def bcubed(P, C):  # every headline counts once, so long stories do not decide alone
    p_, r_ = [], []
    for p, (_, _, y) in zip(P, C): S, T = p[:, None] == p, y[:, None] == y; p_ += (S & T).sum(1).tolist() and ((S & T).sum(1) / S.sum(1)).tolist(); r_ += ((S & T).sum(1) / T.sum(1)).tolist()
    a, b = np.mean(p_), np.mean(r_); return 2 * a * b / (a + b), a, b
if __name__ == '__main__':
    T = [tree(X.likeness(rows(H), A)) for _, H, _ in MADE]
    for l in (.30, .26, .22, .20, .18, .16, .14, .12, .10): P = [fcluster(t, 1 - l + 1e-9, 'distance') for t in T]; print(f'line {l:.2f} pairs F1 %.3f (right %.2f found %.2f)' % f1(P, MADE), '| B3 %.3f (%.2f, %.2f)' % bcubed(P, MADE), '| exact', sum(pairs(p, c[2])[0] == pairs(p, c[2])[1] == pairs(p, c[2])[2] for p, c in zip(P, MADE)), 'of', len(MADE))
    print(); P = [fcluster(t, 1 - X.BUNDLE + 1e-9, 'distance') for t in T]; [print(f'{c[0]:28} true {len(set(c[2]))} found {len(set(p))} F1 {f1([p], [c])[0]:.2f}') for p, c in zip(P, MADE)]
