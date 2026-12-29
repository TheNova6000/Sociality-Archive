"""Answers too close: do cures from the papers part words that MEAN the same from words that only go together?   too_close.py   (seconds; a look, no claim)
The pairs were written by the session (an AI), not by a person: 32 that say the same in a headline, 32 that only stand near.
raw         the vectors as they are
centred     the mean word taken away                         top-k   also the k strongest common directions taken away (Mu and Viswanath)
round       every direction gets the same spread (whitening): the straight-line relative of what SIGReg does in H-JEPA
mutual      cosine less the mean cosine to the 10 nearest of each word (CSLS): a word that is near to everybody is near to nobody"""
from pathlib import Path
import numpy as np
SAME = 'truce ceasefire|killed slain|blast explosion|arrested detained|blames accuses|fire blaze|debate discussion|employee worker|probe inquiry|jailed imprisoned|begins starts|ends finishes|talks negotiations|hurt injured|quits resigns|film movie|doctor physician|cops police|protest demonstration|rally march|big large|slams criticises|hikes raises|win victory|storm cyclone|car vehicle|flat apartment|polls elections|kid child|firm company|verdict ruling|crash collision'
NEARBY = 'father wife|early later|victim woman|father friend|end year|injury knee|approved proposal|event world|win lose|rise fall|bail jail|cut game|hour night|draw match|son daughter|buy sell|north south|doctor hospital|police court|minister party|goal player|bat ball|train station|bank loan|actor film|rain flood|teacher school|king queen|murder police|vote party|army war|price market'
z = np.load(Path(__file__).resolve().parents[3] / 'data/word-vectors.npz'); at = {str(w): i for i, w in enumerate(z['words'])}; V = z['vectors'].astype(float); unit = lambda X: X / (np.linalg.norm(X, axis=1, keepdims=True) + 1e-9)


def forms():
    yield 'raw', unit(V)
    C = V - V.mean(0); yield 'centred', unit(C); U, s, D = np.linalg.svd(C, full_matrices=False)
    for k in (1, 3, 10): yield f'top-{k}', unit(C - C @ D[:k].T @ D[:k])
    yield 'round', unit(C @ D.T / s)


pairs = lambda t: [tuple(p.split()) for p in t.split('|') if all(w in at for w in p.split())]; S, N = pairs(SAME), pairs(NEARBY); print(len(S), 'same,', len(N), 'only near')
auc = lambda a, b: float(np.mean([(x > y) + .5 * (x == y) for x in a for y in b])); common = slice(0, 30000)
print(f"{'':16}{'same, middle':>13}{'near, middle':>13}{'told apart':>12}   (1 = always right, .5 = by chance)")
for name, X in forms():
    f = lambda P: np.array([X[at[a]] @ X[at[b]] for a, b in P]); s, n = f(S), f(N); print(f'{name:16}{np.median(s):13.2f}{np.median(n):13.2f}{auc(s, n):12.2f}')
    if name in ('raw', 'round', 'top-3'):
        r = {w: np.sort(X[common] @ X[at[w]])[-11:-1].mean() for P in (S, N) for p in P for w in p}; g = lambda P: np.array([2 * X[at[a]] @ X[at[b]] - r[a] - r[b] for a, b in P]); s, n = g(S), g(N); print(f"{name + ' mutual':16}{np.median(s):13.2f}{np.median(n):13.2f}{auc(s, n):12.2f}")
    if name in ('raw', 'top-10', 'round'):
        r = {w: np.sort(X[common] @ X[at[w]])[-11:-1].mean() for P in (S, N) for p in P for w in p}; g = lambda P: [(2 * X[at[a]] @ X[at[b]] - r[a] - r[b], a, b) for a, b in P]; s, n = g(S), g(N); line = sorted(x for x, *_ in n)[-2]; print(f"{'':16}strict line {line:.2f} (one of {len(N)} near pairs above it): keeps {sum(x > line for x, *_ in s)} of {len(S)} same pairs:", ', '.join(f'{a}/{b}' for x, a, b in sorted(s, reverse=True) if x > line)[:260])
