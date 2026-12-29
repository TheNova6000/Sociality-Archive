"""The repaired, exact base for look107, look108 and later work (card C71).   base2.py [again]
Makes ONCE, for each of the five used sets, results/base2/<set>.npz and <set>-urls.json, then checks them with EQUAL.

In the npz, for n articles in the order of the urls file; a pair table is the upper half as one row, order of np.triu_indices(n, 1):
  letters, words, lead, text   cosine of each voice for every pair (float32, no list cut, no rounding); text is 0 where one side has none
  both_text                    True where both articles have real article text
  hours, has_excerpt, has_text, menu, paper, y     one value per article (menu: its saved text was a website menu and was taken out)
The word rules, rarities and the letter model are those of groups_prepare.py (rarities only from the articles before the clean test).

THE MENU RULE, no labels: a saved page is site furniture when its words resemble (cosine .55 or more) those of at least 3 other pages of the
same paper whose HEADLINES AND EXCERPTS are about something else (cosine under .15). Real articles on one story resemble each other too, but then their
headlines do as well. .55 was put in the empty middle: over all 3,962 saved pages no page scores between .46 and .61.
It cannot see: a paper with fewer than 4 saved pages, a menu shared by only 2 pages, one page that holds the text of another story.
A page taken out counts as having no text; its first sentences then come from the excerpt.

Reading needs numpy only:   import base2; D = base2.load(); M = base2.equal(D['old']); result = base2.judge({s: base2.equal(D[s]) for s in D})"""
import collections, json, re, sys, time
from pathlib import Path
import numpy as np

A = Path(__file__).resolve().parents[2]
OUT = A / 'results/base2'
SETS = ('old', 'mid', 'fresh', 'learn1', 'clean3')
VOICES = ('letters', 'words', 'lead', 'text')
CUTS = np.round(np.arange(.10, .72, .02), 2)
ALIKE, ELSEWHERE, PAGES = .55, .15, 3


# ---------- the menu rule ----------
def menu_score(text, head, paper):
    """For every page: its likeness to the 3rd most similar page of the same paper with a headline about something else."""
    score = np.zeros(len(paper))
    for p in np.unique(paper):
        k = np.flatnonzero(paper == p)
        if len(k) <= PAGES:
            continue
        T = np.asarray((text[k] @ text[k].T).todense(), np.float32)
        H = np.asarray((head[k] @ head[k].T).todense(), np.float32)
        np.fill_diagonal(T, 0)
        T[H >= ELSEWHERE] = 0
        score[k] = np.sort(T, 1)[:, -PAGES]
    return score


def check_menu_rule():
    """Made-up paper: 6 menu pages, 6 reports of one story, 8 ordinary articles; and the same menu in a paper with 3 pages."""
    from scipy.sparse import csr_matrix
    from sklearn.preprocessing import normalize
    g = np.random.default_rng(0)
    n, text, head = 23, np.zeros((23, 400)), np.zeros((23, 400))
    for a in range(n):
        head[a, g.choice(300, 6, False)] = 1
        text[a, g.choice(300, 40, False)] = 1
        text[a] += head[a]
    menu = [0, 1, 2, 3, 4, 5, 20, 21, 22]
    text[menu] = 0
    text[np.ix_(menu, range(300, 380))] = 1
    head[6:12] = head[6]
    text[6:12, 100:180] = 1
    paper = np.array([0] * 20 + [1] * 3)
    s = menu_score(csr_matrix(normalize(text)), csr_matrix(normalize(head)), paper)
    assert (s[:6] >= ALIKE).all(), 'the planted menu is not found'
    assert (s[6:20] < ALIKE).all(), 'reports of one story or ordinary articles are taken out'
    assert (s[20:] == 0).all(), 'three pages are too few to judge'


# ---------- making the tables, once ----------
def make():
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.preprocessing import normalize
    from scipy.sparse import csr_matrix
    from datetime import datetime
    sys.path[:0] = [str(A.parent / 'pipeline/process')]
    import groups_prepare as G                      # reads the archive read-only
    R, F, urls = G.R, G.F, G.urls
    row = {r['url']: r for r in R}
    full = lambda r: f"{r['title']}. {r['excerpt'] or ''}"
    paper = np.array([row[u]['source'] for u in urls])
    head = TfidfVectorizer(stop_words='english').fit_transform([full(row[u]) for u in urls])
    score = menu_score(G.TX, head, paper)
    out = score >= ALIKE
    menu = {u for u, x in zip(urls, out) if x}
    report = ['MENU RULE over all %d saved pages: %d taken out' % (len(urls), out.sum())]
    report += [f'  {p}: {int(out[paper == p].sum())} out of {int((paper == p).sum())} pages' for p in np.unique(paper[out])]
    report += ['  papers with fewer than 4 pages, not judged: %d' % sum((paper == p).sum() <= PAGES for p in np.unique(paper))]
    long = lambda t: {w.lower() for w in re.findall(r'[^\W_]+', t) if len(w) > 3}
    share = lambda u: len(long(row[u]['title']) & {p for w in F[u]['words'] for p in re.findall(r'[^\W_]+', w)}) / max(len(long(row[u]['title'])), 1)
    report += ['  highest score left in %.2f, lowest taken out %.2f' % (score[~out].max(), score[out].min()), '  the 5 left in that come nearest (score, share of headline words in the text):']
    left = [k for k in np.argsort(-score) if not out[k]][:5]
    report += [f'    {score[k]:.2f}  {share(urls[k]):.2f}  {paper[k]}  {urls[k]}' for k in left]
    notice = collections.Counter((p, F[u]['lead'][:60]) for p, u in zip(paper, urls))
    more = [k for k, u in enumerate(urls) if notice[paper[k], F[u]['lead'][:60]] >= 3 and not out[k]]
    report += ['  left in although they begin like 3 or more pages (a notice before a real article): %s' % dict(collections.Counter(paper[more].tolist()))]
    first = lambda t: ' '.join(re.split(r'(?<=[.!?])\s+', t or '')[:2])
    lead = lambda r: first(F[r['url']]['lead'] if r['url'] in F and r['url'] not in menu and F[r['url']]['lead'] else r['excerpt'])
    cos = lambda X: np.asarray((X @ X.T).todense(), np.float32)
    papers = {p: k for k, p in enumerate(sorted({r['source'] for r in R}))}
    OUT.mkdir(exist_ok=True)
    for s in SETS:
        r, y = G.rows(s)
        L = [R[a] for a in r]
        n = len(L)
        up = np.triu_indices(n, 1)
        w = np.array([G.has.get(x['url'], -1) if x['url'] not in menu else -1 for x in L])
        have = w >= 0
        T = np.zeros((n, n), np.float32)
        T[np.ix_(have, have)] = cos(G.TX[w[have]])
        S = dict(letters=cos(G.let.transform([f"{x['title']} {x['excerpt'] or ''}" for x in L])), words=cos(G.wv.transform([full(x) for x in L])),
                 lead=cos(G.lv.transform([f"{x['title']}. {lead(x)}" for x in L])), text=T)
        t = np.array([datetime.fromisoformat(x['published']).timestamp() / 3600 for x in L])
        np.savez_compressed(OUT / f'{s}.npz', **{k: np.clip(v[up], 0, 1) for k, v in S.items()}, both_text=(have[:, None] & have[None])[up], hours=(t - t.min()).astype(np.float32),
                            has_excerpt=np.array([bool(x['excerpt']) for x in L]), has_text=have, menu=np.array([x['url'] in menu for x in L]),
                            paper=np.array([papers[x['source']] for x in L], np.int16), y=np.unique(y, return_inverse=True)[1].astype(np.int32))
        (OUT / f'{s}-urls.json').write_text(json.dumps([x['url'] for x in L]), 'utf-8')
        size = (OUT / f'{s}.npz').stat().st_size / 2 ** 20
        assert size < 60, (s, size)
        report.append(f"  {s}: {n} articles, {int(have.sum())} with text, {sum(x['url'] in menu for x in L)} menus out, {size:.1f} MB")
    return report


# ---------- reading and judging ----------
def load():
    """{set: dict}: the npz as a dict, with n, i, j (the pairs), t (time factor of each pair), same (one event) added."""
    D = {}
    for s in SETS:
        d = dict(np.load(OUT / f'{s}.npz'))
        n = len(d['y'])
        i, j = np.triu_indices(n, 1)
        d.update(n=n, i=i.astype(np.int32), j=j.astype(np.int32), t=np.exp(-abs(d['hours'][i] - d['hours'][j]) / 48).astype(np.float32), same=d['y'][i] == d['y'][j])
        d['true'] = int(d['same'].sum())
        D[s] = d
    return D


def equal(d, voices=VOICES):
    """EQUAL: mean of the voices that can speak for this pair, times the time factor. No voice at all: 0."""
    b = d['both_text'].astype(np.float32)
    top = sum(d[v] for v in voices)                 # text is already 0 where it is missing
    k = sum(b if v == 'text' else np.ones_like(b) for v in voices)
    return top / np.maximum(k, 1) * d['t']


def tree(v):
    """Average link on one row of pair likenesses."""
    from scipy.cluster.hierarchy import linkage
    return linkage(1 - np.clip(v.astype(np.float64), 0, 1), 'average')


def cut(t, c):
    from scipy.cluster.hierarchy import fcluster
    return np.unique(fcluster(t, 1 - c + 1e-9, 'distance'), return_inverse=True)[1]


pairs = lambda z: int((z * (z - 1) // 2).sum())
f1 = lambda c: 2 * c[0] / max(c[1] + c[2], 1e-9)


def count(y, g):
    """Right pairs, joined pairs, true pairs."""
    return np.array([pairs(np.unique(y.astype(np.int64) * (g.max() + 1) + g, return_counts=True)[1]), pairs(np.bincount(g)), pairs(np.bincount(y))])


def choose(curves, cuts=CUTS):
    """The cut with the best mean of three neighbouring cuts, over the learning sets."""
    m = np.mean(curves, 0)
    return float(cuts[int(((m[:-2] + m[1:-1] + m[2:]) / 3).argmax()) + 1])


def judge(likes, Y=None, cuts=CUTS):
    """likes: {set: row of pair likenesses}. Every set is read at the cut chosen on the other sets."""
    Y = Y or {s: np.load(OUT / f'{s}.npz')['y'] for s in likes}
    G = {s: {float(c): cut(t, c) for c in cuts} for s, t in ((s, tree(v)) for s, v in likes.items())}
    curve = {s: [f1(count(Y[s], G[s][float(c)])) for c in cuts] for s in likes}
    at = {s: choose([curve[q] for q in likes if q != s], cuts) for s in likes}
    C = {s: count(Y[s], G[s][at[s]]) for s in likes}
    return dict(each={s: f1(C[s]) for s in likes}, all=f1(sum(C.values())), cut=at, groups={s: G[s][at[s]] for s in likes}, count=sum(C.values()))


if __name__ == '__main__':
    t0 = time.time()
    check_menu_rule()
    lines = ['self-check of the menu rule passed']
    if 'again' in sys.argv or not all((OUT / f'{s}.npz').exists() for s in SETS):
        lines += make()
        D = load()
        r = judge({s: equal(d) for s, d in D.items()}, {s: d['y'] for s, d in D.items()})
        lines += ['EQUAL on the repaired base: together %.4f | %s' % (r['all'], ' '.join('%s %.3f (cut %.2f)' % (s, r['each'][s], r['cut'][s]) for s in SETS))]
        (OUT / 'made.txt').write_text('\n'.join(lines) + '\n', 'utf-8')
    else:
        lines.append('tables exist already; "again" makes them anew')
    print('\n'.join(lines), f'\n{time.time() - t0:.0f} s')
