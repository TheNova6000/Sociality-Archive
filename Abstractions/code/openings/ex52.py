"""EX52: does the app group better when it sees the opening of an article? Card C108.   ex52.py <seed> <scale> <processors>   (Kaggle, internet; scale below 1 = made-up articles, no data is opened)
events_live.py is the app's file, unchanged: three_views and group_together, cut .22, 48 hours. Only the input differs.
HEAD headline | OPEN headline and the first 300 letters of the text, as capture.py keeps them | SOME 0 to 4: five draws, 60% of the articles have an opening | DEALT openings dealt to other articles | SAME headline, with the cut that gives as many stories as OPEN
described: ALSO the opening is used as excerpt too, so letters and words see it | FULL the first 3,000 letters of the text as excerpt, and the opening
GUN     Gun Violence Corpus (Vossen and others 2018, CC BY 4.0), 510 articles, sorted by incident, whole days
STREAM  Miranda news stream, copy of USTORY, the test part of EX34: stories that begin on or after the day of the middle article
Writes groups, events and hours; no text, no addresses."""
import collections, json, re, sys, time, urllib.request
from datetime import datetime, timezone
import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
import events_live as E

LEAD, LONG, SHARE, DRAWS = 300, 3000, .6, 5; GUN = 'https://raw.githubusercontent.com/cltl/GunViolenceCorpus/master/verbose.conll'
t0 = time.time(); say = lambda *a: print(*a, f'| {time.time() - t0:.0f} s', flush=True); squash = lambda t: re.sub(r'\s+', ' ', t or '').strip()


def gun():
    """titles, texts, hours, incident (the most marked one), as in gvc.py"""
    D, cur = {}, None
    for l in urllib.request.urlopen(GUN, timeout=120).read().decode('utf-8').splitlines():
        if l.startswith('#begin'): cur = l; D[cur] = dict(DCT=[], TITLE=[], BODY=[], inc=collections.Counter())
        elif l.startswith('#end'): cur = None
        elif cur and l.strip():
            r = l.split('\t'); D[cur][r[2]].append(r[1]); m = re.match(r'(\d+)\.', r[3])
            if m: D[cur]['inc'][m.group(1)] += 1
    R = [v for _, v in sorted(D.items(), key=lambda q: (q[1]['DCT'][0], q[0]))]; assert len(R) == 510 and all(r['inc'] for r in R)
    return [' '.join(r['TITLE']) for r in R], [' '.join(r['BODY']) for r in R], np.array([np.datetime64(r['DCT'][0]).astype(int) * 24. for r in R]), [r['inc'].most_common(1)[0][0] for r in R]


def news_stream():
    """the test part of EX34 (ex31.split): a story counts if it begins on or after the day of the middle article"""
    import stream
    rows = stream.load(); day, story = np.array([r['date'] for r in rows]), np.array([str(r['story']) for r in rows]); middle = np.sort(day)[len(day) // 2]; begins = {}
    for d, s in zip(day, story): begins[s] = min(begins.get(s, d), d)
    keep = [i for i in np.argsort(day, kind='stable') if begins[story[i]] >= middle]; return [rows[i]['title'] for i in keep], [rows[i]['text'] for i in keep], day[keep] / 3.6e6, story[keep]


def made(g, events, each):
    """titles of an event share one word of its own, texts four; common words everywhere"""
    y = np.repeat(np.arange(events), each); name = lambda e, b: 'own' + ''.join(chr(97 + (e // 26 ** k) % 26) for k in range(3)) + chr(97 + b); common = ['common' + chr(97 + i % 26) + chr(97 + i // 26) for i in range(60)]; pick = lambda k: g.choice(common, k, replace=False).tolist()
    return [' '.join(g.permutation([name(e, 0)] * (g.random() < .8) + pick(6))) for e in y], [' '.join(g.permutation([name(e, b) for b in g.choice(6, 4, replace=False)] + pick(4))) + '. ' + ' '.join(pick(9)) + '.' for e in y], np.repeat(g.random(events) * 380, each) + g.random(len(y)) * 20, y


def group(titles, excerpts, openings, times): return np.array(E.group_together(E.three_views(titles, excerpts, openings), times))


def same_number(titles, hours, stories):
    """the app's likeness on headlines, one full tree; the cut whose number of stories is nearest"""
    none = [''] * len(titles); at = np.arange(len(titles)); far = np.clip(1 - E.likeness(E.three_views(titles, none, none), hours, at, at), 0, 1); np.fill_diagonal(far, 0); T = linkage(squareform(far, checks=False), 'average'); own = fcluster(T, 1 - E.TOGETHER + 1e-9, 'distance')
    count = lambda c: int(fcluster(T, c, 'distance').max()); cuts = np.r_[0., np.unique(T[:, 2])]; a, b = 0, len(cuts) - 1
    while b - a > 1: m = (a + b) // 2; a, b = (m, b) if count(cuts[m]) > stories else (a, m)
    c = min((cuts[a], cuts[b]), key=lambda c: abs(count(c) - stories)); return fcluster(T, c, 'distance') - 1, float(1 - c), own - 1


def run(name, titles, texts, hours, y, seed, out, info):
    g = np.random.default_rng(seed); order = np.argsort(hours, kind='stable'); titles, texts, hours, y = [squash(titles[i]) for i in order], [squash(texts[i]) for i in order], np.asarray(hours, float)[order], np.unique(np.asarray(y)[order], return_inverse=True)[1]; n = len(y); none = [''] * n; lead = [t[:LEAD] for t in texts]
    times = [datetime.fromtimestamp(h * 3600, timezone.utc).isoformat() for h in hours]; say(name, n, 'articles', y.max() + 1, 'events, without text', sum(not t for t in texts), '| headline is already the opening of the text', sum(l.lower().startswith(t.lower()[:40]) for t, l in zip(titles, lead)))
    G = dict(HEAD=group(titles, none, none, times)); say(' HEAD', G['HEAD'].max() + 1, 'stories'); G['OPEN'] = group(titles, none, lead, times); say(' OPEN', G['OPEN'].max() + 1)
    for k in range(DRAWS): has = g.random(n) < SHARE; G[f'SOME{k}'] = group(titles, none, [l if h else '' for l, h in zip(lead, has)], times)
    G['DEALT'] = group(titles, none, [lead[i] for i in g.permutation(n)], times); say(' SOME, DEALT'); G['SAME'], cut, own = same_number(titles, hours, G['OPEN'].max() + 1); same = lambda a, b: len(set(zip(a.tolist(), b.tolist()))) == a.max() + 1 == b.max() + 1; assert same(own, G['HEAD']), 'the full tree must give the groups of the app'
    G['ALSO'] = group(titles, lead, lead, times); G['FULL'] = group(titles, [t[:LONG] for t in texts], lead, times); say(' SAME at', round(cut, 3), '| ALSO, FULL')
    out.update({f'{name}|y': y, f'{name}|hours': hours, **{f'{name}|{a}': v.astype(np.int32) for a, v in G.items()}}); info[name] = dict(articles=n, events=int(y.max() + 1), cut=cut)


if __name__ == '__main__':
    seed, real = int(sys.argv[1]), float(sys.argv[2]) >= 1; out, info, g = {}, dict(seed=int(sys.argv[1]), real=real), np.random.default_rng(seed)
    for name, load in (('GUN', gun if real else lambda: made(g, 120, 3)), ('STREAM', news_stream if real else lambda: made(g, 30, 14))): run(name, *load(), seed, out, info); np.savez_compressed('ex52.npz', **out); json.dump(info, open('ex52.json', 'w'))
    say('done')
