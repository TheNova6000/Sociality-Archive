"""look116, card C85: is the main message the same? Development on the 11 judged events (all used before). Reads data only.   core_look.py (from the project folder)"""
import json, re, sys, numpy as np
sys.path.insert(0, 'pipeline/process'); import pieces as X
D = 'Abstractions/results/'; J = lambda p: json.load(open(D + p, encoding='utf8')); L = lambda p: open(D + p).read().split()
U = [J('look112/units.json')] + J('look113/units.json') + J('look115/units.json'); r1, r2 = L('look115/reader1.txt'), L('look115/reader2.txt')
ans = L('look112/answers-fresh-ai.txt') + L('look113/answers-fresh-ai.txt') + [''.join(a if (a == 'n') == (b == 'n') else 'x' for a, b in zip(p, q)) for p, q in zip(r1, r2)]
E = json.load(open('data/events.json', encoding='utf8'))['events']; A = X.Archive([a for e in E for a in e['articles']], 'data/word-vectors.npz'); N = len(A.articles); GENERAL = X.SMALL_WORDS | set('says say said after amid over ahead day days'.split())
def stem(w):
    if w[0].isdigit() or len(w) < 5: return w[:-1] if len(w) > 3 and w.endswith('s') and not w.endswith('ss') else w
    for a, b in (('ations', ''), ('ation', ''), ('ensions', 'end'), ('ension', 'end'), ('ellations', 'el'), ('ellation', 'el'), ('elled', 'el'), ('elling', 'el'), ('ies', 'y'), ('ied', 'y'), ('ions', ''), ('ion', ''), ('ings', ''), ('ing', ''), ('ments', ''), ('ment', ''), ('ers', ''), ('ed', ''), ('es', ''), ('s', ''), ('e', '')):
        if w.endswith(a) and len(w) - len(a) >= 3: return w[:-len(a)] + b
    return w
def words(t, st, drop): W = dict.fromkeys(stem(w) if st else w for w in X.cut(t) if not (drop and w in GENERAL)); return set(W)
def table(st, drop, flat):
    from collections import Counter
    c = Counter(); [c.update({stem(w) if st else w for w in f}) for _, f in A.articles]; w = lambda x: np.log((N + 1) / (c[x] + 1)) ** (.5 if flat else 1); out = []
    for u, a in zip(U, ans):
        S = [words(x['text'], st, drop) for x in u[:len(a)]]; f = []
        for i, s in enumerate(S):
            b = [0, 0, 0, 0]
            for q in S[:i]:
                sh = sum(map(w, s & q)); x, y = sum(map(w, s)), sum(map(w, q))
                if x and y: b = [max(b[0], sh / x), max(b[1], sh / y), max(b[2], sh / min(x, y)), max(b[3], sh / np.sqrt(x * y))]
            allq = set().union(*S[:i]) if i else set(); f.append(b + [sum(map(w, s & allq)) / max(sum(map(w, s)), 1e-9)])
        out.append(np.array(f))
    return out
K = [np.array([x != 'n' for x in a if x != 'x']) for a in ans]; I = [np.array([i for i, x in enumerate(a) if x != 'x']) for a in ans]
auc = lambda v, k: ((v[k][:, None] > v[~k]) + .5 * (v[k][:, None] == v[~k])).mean() if 0 < k.sum() < len(k) else np.nan; bal = lambda t, k: (t[k].mean() + (~t[~k]).mean()) / 2; G = np.arange(.1, .95, .01)
def score(name, V):
    V = [v[i] for v, i in zip(V, I)]; told = []; lines = []
    for e in range(len(V)): v, k = np.concatenate(V[:e] + V[e + 1:]), np.concatenate(K[:e] + K[e + 1:]); q = np.array([bal(v >= g, k) for g in G]); l = np.median(G[q >= q.max() - 1e-9]); lines.append(l); told.append(V[e] >= l)
    t, k = np.concatenate(told), np.concatenate(K); print(f'{name:46} order {np.nanmean([auc(v, q) for v, q in zip(V, K)]):.3f} | balanced {bal(t, k):.3f} told found {t[k].mean():.0%} new found {(~t[~k]).mean():.0%} line {np.median(lines):.2f}')
if __name__ == '__main__':
    print(len(np.concatenate(K)), 'sentences, told before', f'{np.concatenate(K).mean():.0%}'); now = []
    for u, a in zip(U, ans):
        A.before.clear(); A.read = 0; R = [dict(article=x['article'], headline=x['title'], text=x['text'], words=list(dict.fromkeys(X.cut(x['text'])))) for x in u[:len(a)]]
        for r in R: w = X.cut(r['text']); r['places'] = [w.index(z) for z in r['words']]
        X.read_event(R, A, u[0]['time']); now.append(np.array([r['said'] for r in R]))
    score('NOW: in the app', now); t = np.concatenate([v[i] >= .45 for v, i in zip(now, I)]); k = np.concatenate(K); print(f'   with its line .45: balanced {bal(t, k):.3f} told found {t[k].mean():.0%} new found {(~t[~k]).mean():.0%}')
    for st in (0, 1):
        for drop in (0, 1):
            for flat in (0, 1):
                T = table(st, drop, flat)
                for c, n in enumerate(('new in one old', 'one old in new', 'smaller of both', 'cosine', 'new in all old')):
                    if flat and c in (0, 1): continue
                    score(f"{'stem ' if st else ''}{'no small ' if drop else ''}{'flat ' if flat else ''}{n}", [x[:, c] for x in T])
