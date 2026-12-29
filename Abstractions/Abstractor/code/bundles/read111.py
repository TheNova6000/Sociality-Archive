"""Reader of look111: marks B1 and B2 of card C82, and the bundles as a list for the owner."""
import json, sys, numpy as np
from collections import Counter
sys.path.insert(0, '../pipeline/process'); from bundles import words
E = json.load(open('../data/events.json', encoding='utf8'))['events']; N = sum(len(e['articles']) for e in E); W = lambda t: {w for w in words(t or '') if len(w) > 1 or w.isdigit()}
df = Counter(w for e in E for a in e['articles'] for w in W(a['title']) | W(a['excerpt'])); idf = lambda w: np.log((N + 1) / (df[w] + 1)); E.sort(key=lambda e: -len(e['articles'])); R = json.load(open('results/look111/kaggle-look111.json')); g = np.random.default_rng(1)
def fit(A, y):
    I = [i for i, a in enumerate(A) if a['excerpt']]; T = [W(A[i]['title']) for i in I]; X = [W(A[i]['excerpt']) for i in I]; n = len(I); S = np.zeros((n, n))
    for i in range(n):
        for j in range(i): out = T[i] | T[j]; a, b = X[i] - out, X[j] - out; S[i, j] = S[j, i] = sum(idf(w) for w in a & b) / max(sum(idf(w) for w in a | b), 1e-9)
    z = np.array(y)[I]; u = np.triu_indices(n, 1); d = lambda z: (lambda s: S[u][s].mean() - S[u][~s].mean() if 0 < s.sum() < len(s) else np.nan)(z[u[0]] == z[u[1]]); real = d(z)
    return (real, np.nan, 0) if np.isnan(real) else (real, (1 + sum(d(g.permutation(z)) >= real for _ in range(999))) / 1000, int((z[u[0]] == z[u[1]]).sum()))
B1, B2 = {}, {}
for arm in ('NEW', 'FREE', 'OLD'):
    C = [r for r in R if r['arm'] == arm and r['copy']]; B1[arm] = sum(len(r['rungs']) > 1 for r in C); print(f'\n{arm}: splits {B1[arm]} of {len(C)} shuffled copies'); k = 0
    for e in range(5): A = E[e]['articles']; r = [r for r in R if r['arm'] == arm and r['event'] == e and not r['copy']][0]['rungs']; y = r[-1]; s = sorted(Counter(y).values(), reverse=True); f = fit(A, y); k += f[1] < .05; print(f"  event {e} ({len(A)}): rungs {[max(x) + 1 for x in r]} sizes {s[:14]} | excerpts inside minus outside {f[0]:+.3f}, p {f[1]:.3f}, pairs {f[2]}")
    B2[arm] = k; print('  B1', 'passed' if B1[arm] <= 10 else 'NOT', '| B2', k, 'of 5', 'passed' if k >= 4 else 'NOT')
if len(sys.argv) > 1:
    for arm in sys.argv[1].split(','):
        for e in map(int, sys.argv[2].split(',')):
            A = E[e]['articles']; y = [r for r in R if r['arm'] == arm and r['event'] == e and not r['copy']][0]['rungs'][-1]; print(f'\n=== {arm}, event {e}')
            for b in sorted(set(y), key=lambda b: min(A[i]['published'] for i in range(len(A)) if y[i] == b)): print('--'); [print('  ', A[i]['published'][5:16], A[i]['title'][:105]) for i in sorted((i for i in range(len(A)) if y[i] == b), key=lambda i: A[i]['published'])[:9]]
