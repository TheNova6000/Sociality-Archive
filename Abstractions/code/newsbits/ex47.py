"""EX47: Sociality's own grouping step with its decision replaced by the two forces. Card C102.   ex47.py <seed> <scale> <processors>   (Kaggle, internet)
Data: Tokyo Olympics news, titles, sorted into events by people (Novak and others 2025, CLARIN.SI 11356/1922, CC BY-NC-ND 4.0), English part. scale below 1 = made-up titles, the data is not opened.
LIVE  events_live.py, copied unchanged from the app: group_together, cut .22       BITS  the same views, likeness and tree; every join is decided in bits (newsbits.py)       BITS-W  without the times in the bits
Writes groups, events and counts; no titles, no addresses."""
import csv, io, json, sys, time, urllib.request, zipfile
from datetime import datetime, timezone
import numpy as np
import events_live as E, newsbits as B

URL = 'https://www.clarin.si/repository/xmlui/bitstream/handle/11356/1922/OG2021.zip?sequence=3&isAllowed=y'; t0 = time.time(); say = lambda *a: print(*a, f'| {time.time() - t0:.0f} s', flush=True)


def data():
    z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'}), timeout=120).read())); n = [x for x in z.namelist() if x.lower().endswith('.csv') and not x.startswith('__')][0]; csv.field_size_limit(10 ** 9)
    R = list(csv.DictReader(io.TextIOWrapper(z.open(n), encoding='utf-8-sig'))); K = {k.lower(): k for k in R[0]}; f = lambda x: next(K[k] for k in K if k == x or k.startswith(x)); R = [r for r in R if r[f('lang')].lower().startswith('en')]
    d = f('publish') if any(k.startswith('publish') for k in K) else f('date'); return [r[f('title')] or '' for r in R], np.array([np.datetime64(r[d].strip().replace(' ', 'T')[:19]).astype('datetime64[s]').astype(int) / 3600 for r in R]), np.unique([r[f('cluster')] for r in R], return_inverse=True)[1]


def all_ways(titles, hours, dealt=False):
    times = [datetime.fromtimestamp(h * 3600, timezone.utc).isoformat() for h in hours]; empty = [''] * len(titles); G = dict(LIVE=np.array(E.group_together(E.three_views(titles, empty, empty), times))); tree, X, how = B.live_tree(titles, hours), B.table(titles), {}
    G['BITS'], how['BITS'] = B.divide(X, hours, tree)
    if not dealt: G['BITS-W'], how['BITS-W'] = B.divide(X, hours, tree, timed=False)
    return G, how


if __name__ == '__main__':
    seed, real = int(sys.argv[1]), float(sys.argv[2]) >= 1; g = np.random.default_rng(seed); titles, hours, y = data() if real else B.made(g); order = np.argsort(hours, kind='stable'); titles, hours, y = [titles[i] for i in order], hours[order], np.unique(y[order], return_inverse=True)[1]
    say(len(y), 'articles', y.max() + 1, 'events'); G, how = all_ways(titles, hours); say('groups ready', how); out = dict(y=y, **G); empty = []
    for k in range(3): D, h = all_ways(B.deal(titles, g), hours, True); empty.append({a: dict(boxes=int(v.max() + 1), in_events=float(np.mean(np.bincount(v)[v] > 1))) for a, v in D.items()}); say('words dealt out', k, empty[-1], h)
    np.savez_compressed('ex47.npz', **out); json.dump(dict(seed=seed, real=real, how=how, empty=empty), open('ex47.json', 'w')); say('done')
