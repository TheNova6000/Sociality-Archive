"""look116, second part: the present rule, with word stems, together with "tells the main message of an earlier one". Development, 11 judged events."""
import sys; sys.path.insert(0, 'Abstractions/code'); from core_look import *
from collections import Counter
def present(st):
    out = []
    cut = X.cut
    if st: # the same rule, words reduced to their stem; vectors by the first full word met
        full = {}; [full.setdefault(stem(w), w) for w, _ in A.common.most_common()]
    for u, a in zip(U, ans):
        A.before.clear(); A.read = 0; R = []
        for x in u[:len(a)]:
            w = [full.get(stem(z), z) for z in cut(x['text'])] if st else cut(x['text']); e = list(dict.fromkeys(w)); R.append(dict(article=x['article'], headline=x['title'], text=x['text'], words=e, places=[w.index(z) for z in e]))
        X.read_event(R, A, u[0]['time']); out.append(np.array([r['said'] for r in R]))
    return out
def core(within):
    """best overlap with one earlier HEADLINE: shared weight / weight of the smaller one, stems, softened archive rarity; at least 3 shared words. within: rarity softened by how many earlier headlines use the word? no (0)"""
    c = Counter(); [c.update({stem(w) for w in f}) for _, f in A.articles]; w = lambda x: np.log((N + 1) / (c[x] + 1)) ** .5; out = []
    for u, a in zip(U, ans):
        S = [words(x['text'], 1, 1) for x in u[:len(a)]]; f = []
        for i, s in enumerate(S):
            b = 0
            for j in range(i):
                if not u[j]['title']: continue
                q = S[j]; sh = s & q
                if len(sh) >= 3: x, y = sum(map(w, s)), sum(map(w, q)); z = sum(map(w, sh)); b = max(b, z / min(x, y) if within == 'small' else (z / x + z / y) / 2)
            f.append(b)
        out.append(np.array(f))
    return out
P, Q = present(0), present(1); score('present', P); score('present, stems', Q)
for name, C in (('smaller', core('small')), ('mean', core('mean'))):
    for base, B in (('present', P), ('stems', Q)):
        BB, CC = [b[i] for b, i in zip(B, I)], [c[i] for c, i in zip(C, I)]; told = []; pick = []; g1, g2 = np.arange(.3, .7, .025), np.arange(.4, 1.02, .04)
        for e in range(11):
            o = [x for x in range(11) if x != e]; b, c, k = (np.concatenate([z[x] for x in o]) for z in (BB, CC, K)); s = np.array([[bal((b >= x) | (c >= y), k) for y in g2] for x in g1]); i, j = np.unravel_index(s.argmax(), s.shape); pick.append((g1[i], g2[j])); told.append((BB[e] >= g1[i]) | (CC[e] >= g2[j]))
        t, k = np.concatenate(told), np.concatenate(K); W = np.random.default_rng(1); b0 = np.concatenate([x >= .45 for x in ([z[i] for z, i in zip(P, I)])]); d = [bal(t[r], k[r]) - bal(b0[r], k[r]) for r in (W.integers(0, len(k), len(k)) for _ in range(2000))]
        print(f'{base} OR main message ({name}): balanced {bal(t, k):.3f} told found {t[k].mean():.0%} new found {(~t[~k]).mean():.0%} | against now {bal(t, k) - bal(b0, k):+.3f} ({np.quantile(d, .025):+.3f} to {np.quantile(d, .975):+.3f}) | lines', Counter((round(float(x), 2), round(float(y), 2)) for x, y in pick).most_common(2))
