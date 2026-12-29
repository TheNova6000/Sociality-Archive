"""Block 1, the tokeniser: pieces learned by joining the most frequent neighbours (byte-pair encoding, as in language models). Card C55.   Self-check: pieces.py"""
import collections, heapq, re
WORD = re.compile(r"[a-z]+|\d+")
def learn(texts, merges):
    """-> {word: its pieces}. Pieces inside a word carry '_' in front, except the first."""
    W = collections.Counter(w for t in texts for w in WORD.findall(t.lower())); words = list(W); S = [[w[0]] + ['_' + c for c in w[1:]] for w in words]; n = [W[w] for w in words]; C, where = collections.Counter(), collections.defaultdict(set)
    for i, s in enumerate(S):
        for p in zip(s, s[1:]): C[p] += n[i]; where[p].add(i)
    H = [(-c, p) for p, c in C.items()]; heapq.heapify(H); done = 0
    while H and done < merges:
        c, p = heapq.heappop(H)
        if C[p] != -c: 
            if C[p] > 1: heapq.heappush(H, (-C[p], p))
            continue
        if -c < 2: break
        new = p[0] + p[1].lstrip('_'); touched = set(); done += 1
        for i in list(where[p]):
            s, o, k = S[i], [], 0
            for q in zip(s, s[1:]): C[q] -= n[i]; where[q].discard(i); touched.add(q)
            while k < len(s):
                if k + 1 < len(s) and (s[k], s[k + 1]) == p: o.append(new); k += 2
                else: o.append(s[k]); k += 1
            S[i] = o
            for q in zip(o, o[1:]): C[q] += n[i]; where[q].add(i); touched.add(q)
        for q in touched:
            if C[q] > 1: heapq.heappush(H, (-C[q], q))
    return dict(zip(words, S))
if __name__ == '__main__': d = learn(['low lower lowest low low newest newer new new'] * 3, 12); assert all(''.join(x.lstrip('_') for x in s) == w for w, s in d.items()) and d['low'] == ['low'] and d['new'] == ['new'], d; print('tokeniser fine', {w: d[w] for w in ('lowest', 'newer')})
