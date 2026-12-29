"""Words of like meaning count as one concept. Idea O19 (the owner, 2026-12-27): vectors beside the words.   meaning.py = self-check
Vectors: ../data/word-vectors.npz, 60,000 words of GloVe (a fixed table, no language model). A vector says "used in the same places", which is not always "means the same":
truce-ceasefire .92, but Monday-Tuesday .99, Iran-Iraq .77, father-wife over .7. All answers lie too close together. So:
    0. the ten strongest common directions are taken away (Mu and Viswanath 2018) and a word near to everybody counts as near to nobody (mutual); too_close.py: told apart .57 raw, .72 so.
       Two words meet only above a strict line that 31 of 32 merely related pairs stay under. Few meet; the vectors suggest, they do not force
    1. names, days, months and numbers never meet by vector: Sociality's own rule (pipeline/process/pieces.py, may_be_near)
    2. opposites never meet: a short list, to be read and extended by a person
    3. every two words of a concept must be near (complete linkage), so that no chain creeps from one meaning to another
Words with the same stem (kill, killed) and a name with its people (Iraq, Iraqi) do meet."""
import sys
from pathlib import Path
import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
sys.path.insert(1, str(Path(__file__).resolve().parents[3] / 'pipeline/process'))
import pieces

LINE = .40                                                                               # too_close.py, top-10 mutual
OPPOSITE = [set(p.split()) for p in ('win lose', 'won lost', 'winner loser', 'victory defeat', 'rise fall', 'rose fell', 'gain loss', 'increase decrease', 'up down', 'jail bail', 'guilty innocent', 'convict acquit', 'begin end', 'start end', 'open close', 'opening closing', 'accept reject',
            'approve reject', 'arrest release', 'buy sell', 'high low', 'highest lowest', 'man woman', 'men women', 'boy girl', 'son daughter', 'father mother', 'brother sister', 'husband wife', 'actor actress', 'king queen', 'allow ban', 'grant deny', 'support oppose', 'dead alive', 'killed injured',
            'dead injured', 'death injury', 'before after', 'old new', 'north south', 'east west', 'batsman bowler', 'attack defence', 'husband son', 'son father', 'son brother', 'father brother', 'wife daughter', 'mother daughter', 'police army', 'hour minute', 'day week', 'week month', 'month year')]
PEOPLE = {'i', 'n', 'an', 'ian', 'ese', 'ish'}


def opposite(a, b): s, t = pieces.stem(a), pieces.stem(b); return any(({a, b} == p) or ({s, t} == {pieces.stem(x) for x in p}) for p in OPPOSITE)


def one_name(a, b): a, b = sorted((a, b), key=len); return len(a) > 3 and b.startswith(a) and b[len(a):] in PEOPLE


def cure(archive):
    """the vectors with their common directions taken away, and how near each word is to its ten nearest"""
    if not hasattr(archive, 'cured'):
        C = archive.vectors - archive.vectors.mean(0); D = np.linalg.svd(C, full_matrices=False)[2][:10]; C = C - C @ D.T @ D; archive.cured, archive.crowd = C / (np.linalg.norm(C, axis=1, keepdims=True) + 1e-9), {}
    return archive.cured


def concepts(words, archive, line=LINE):
    """-> list of sets of words that count as one; words that stay alone are left out"""
    n = len(words); X = cure(archive); may = [i for i, w in enumerate(words) if archive.may_be_near(w)]; far = np.ones((n, n))
    if may:
        V = X[[archive.place[words[i]] for i in may]]
        for i in may:
            w = words[i]
            if w not in archive.crowd: archive.crowd[w] = float(np.sort(X[:30000] @ X[archive.place[w]])[-11:-1].mean())
        r = np.array([archive.crowd[words[i]] for i in may]); far[np.ix_(may, may)] = 1 - (2 * V @ V.T - r[:, None] - r[None] > line)
    for i in range(n):
        far[i, i] = 0
        for j in range(i):
            if pieces.stem(words[i]) == pieces.stem(words[j]) and not words[i][0].isdigit() or one_name(words[i], words[j]): far[i, j] = far[j, i] = 0
            elif far[i, j] == 0 and opposite(words[i], words[j]): far[i, j] = far[j, i] = 1
    if n < 2: return []
    g = fcluster(linkage(squareform(far, checks=False), 'complete'), .5, 'distance'); return [{words[i] for i in np.flatnonzero(g == k)} for k in np.unique(g) if (g == k).sum() > 1]


def local(W, rows, archive):
    """the word table of these articles only, every concept one column. -> table (rows are now 0, 1, 2 ...), {word: its concept}, the concepts"""
    import copy
    present = [w for w, c in zip(W.words, W.count(rows)) if c]; at = {w: i for i, w in enumerate(W.words)}; found = concepts(present, archive); L = copy.copy(W); X, L.pi, L.concept, n = W.X[rows].toarray(), W.pi.copy(), {}, W.X.shape[0]
    if not hasattr(W, 'columns'): W.columns = W.X.tocsc()
    for group in found:
        ids = sorted((at[w] for w in group), key=lambda i: -W.pi[i]); head = ids[0]; X[:, head] = X[:, ids].max(1); L.pi[head] = (np.unique(np.concatenate([W.columns[:, i].indices for i in ids])).size + .5) / (n + 1)
        for i in ids[1:]: X[:, i] = 0; L.pi[i] = 1e-9
        for w in group: L.concept[w] = W.words[head]
    from scipy.sparse import csr_matrix
    L.X = csr_matrix(X); return L, found


if __name__ == '__main__':
    class Fake(pieces.Archive):
        def __init__(self, names): t = np.load(Path(__file__).resolve().parents[3] / 'data/word-vectors.npz'); self.place = {str(w): i for i, w in enumerate(t['words'])}; self.vectors = t['vectors'].astype(float); self.vectors /= np.linalg.norm(self.vectors, axis=1, keepdims=True); from collections import Counter; self.capital, self.small = Counter({n: 9 for n in names}), Counter({w: 1 for w in self.place if w not in names})
    a = Fake({'iran', 'iranian', 'iraq', 'iraqi', 'russia'}); words = 'truce ceasefire iran iranian iraq iraqi monday tuesday win lose killed kill blast explosion accuse blame rise fall jail bail russia'.split(); got = concepts(words, a); same = lambda x, y: any({x, y} <= g for g in got)
    print('meaning:', [' / '.join(sorted(g)) for g in got])
    for p in ('truce ceasefire', 'blast explosion', 'kill killed', 'iran iranian', 'iraq iraqi'): assert same(*p.split()), 'must meet: ' + p
    for p in ('iran iraq', 'monday tuesday', 'win lose', 'rise fall', 'jail bail', 'iraq russia'): assert not same(*p.split()), 'must stay apart: ' + p
