"""EX33: our frozen system on news that people sorted into events, the Tokyo Olympics (OG2021, titles version). Card C76, once.   ex33.py <0> <scale> <processors>   (Kaggle, internet; scale below 1 = made-up titles, the data is not opened)
Novak and others 2025, CLARIN.SI 11356/1922, CC BY-NC-ND 4.0. No language model. Writes groups, events and hours, no titles and no addresses.
EQUAL  mean of letters, words, first sentences (here: the title), times exp(-hours / 48), average link, cut .22        RECIPE  letters, 48 hours, .24        LIVE  the app: one by one, letters, .38, 72 hours
Described: EQUAL .27, EQUAL without time, SAME DAY, ALONE, and EQUAL at every cut. Rarity from the titles themselves; labels are only read by the reader. ALL = every language, the task of the published .340."""
import csv, io, json, sys, time, urllib.request, zipfile
import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
import ex31 as X

URL = 'https://www.clarin.si/repository/xmlui/bitstream/handle/11356/1922/OG2021.zip?sequence=3&isAllowed=y'
CUTS = np.round(np.arange(.08, .72, .02), 2); t0 = time.time(); say = lambda *a: print(*a, f'| {time.time() - t0:.0f} s', flush=True)


def data():
    z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'}), timeout=120).read())); n = [x for x in z.namelist() if x.lower().endswith('.csv') and not x.startswith('__')][0]; csv.field_size_limit(10 ** 9)
    R = list(csv.DictReader(io.TextIOWrapper(z.open(n), encoding='utf-8-sig'))); K = {k.lower(): k for k in R[0]}; say(n, len(R), 'rows, fields', list(R[0])); f = lambda x: next(K[k] for k in K if k == x or k.startswith(x))
    t, l, d, c = f('title'), f('lang'), f('publish') if any(k.startswith('publish') for k in K) else f('date'), f('cluster'); return [r[t] or '' for r in R], np.array([r[l] for r in R]), np.array([np.datetime64(r[d].strip().replace(' ', 'T')[:19]).astype('datetime64[s]').astype(int) / 3600 for r in R]), np.unique([r[c] for r in R], return_inverse=True)[1]
def made():
    g = np.random.default_rng(0); y = np.repeat(np.arange(120), 3); w = [[f'{chr(97 + a % 26)}{chr(97 + b)}{chr(97 + a // 26)}word' for b in range(7)] for a in range(120)]
    return [' '.join(g.permutation(w[a])[:5]) for a in y], np.array(['eng', 'eng', 'deu'] * 120), np.repeat(np.arange(120) * 6., 3) + g.random(360), y


def online(C, h, cut):
    """the live app's way, as in look86.py: articles in order of time, an event is open for 72 hours after its last article"""
    lab = np.empty(len(h), int); M, L = [], []
    for i in np.argsort(h, kind='stable'):
        s = [(C[i, m].sum() / np.sqrt(l), k) for k, (m, l) in enumerate(zip(M, L)) if h[i] - h[m[-1]] <= 72]; s = [x for x in s if x[0] >= cut]
        if s: k = max(s, key=lambda x: (x[0], -x[1]))[1]; L[k] += 2 * C[i, M[k]].sum() + 1; M[k].append(i)
        else: k = len(M); M.append([i]); L.append(1.)
        lab[i] = k
    return lab


def groups(title, h, small):
    V = {}
    for v in ('letters', 'words', 'lead'):
        a, _ = X.VOICE[v]; r = X.rows_of(title, title, a, 1); V[v] = np.clip(X.upper(len(title), lambda lo, hi, r=r, q=r.T.tocsr(): (r[lo:hi] @ q).toarray()), 0, 1)
    say('  voices ready', len(title)); n = len(title); i, j = np.triu_indices(n, 1); t = np.exp(-np.abs(h[i] - h[j]) / 48).astype(np.float32); del i, j; E = (V['letters'] + V['words'] + V['lead']) / 3
    tree = lambda s: linkage(np.clip(1 - s, 0, 1).astype(np.float64), 'average'); at = lambda T, c: np.unique(fcluster(T, 1 - c + 1e-9, 'distance'), return_inverse=True)[1]; T = tree(E * t); G = {'EQUAL': at(T, .22), 'EQUAL .27': at(T, .27)}; cuts = {f'{c:.2f}': at(T, c) for c in CUTS}
    G['RECIPE'] = at(tree(V['letters'] * t), .24); say('  groups ready')
    if small: G['NO TIME'] = at(tree(E), .22); G['SAME DAY'] = np.unique(h // 24, return_inverse=True)[1]; G['ALONE'] = np.arange(n); C = squareform(V['letters']); np.fill_diagonal(C, 1); G['LIVE'] = online(C, h, .38); say('  live way ready')
    return G, cuts


if __name__ == '__main__':
    X.check(); real = float(sys.argv[2]) >= 1; title, lang, h, y = data() if real else made(); eng = np.char.startswith(np.char.lower(lang.astype(str)), 'en'); say(len(y), 'articles', len(set(y.tolist())), 'events | English', int(eng.sum()), 'articles', len(set(y[eng].tolist())), 'events'); out = {}
    for s, k in (('ENGLISH', eng), ('ALL', np.ones(len(y), bool))):
        G, cuts = groups([a for a, b in zip(title, k) if b], h[k], s == 'ENGLISH'); out[f'{s}|y'] = np.unique(y[k], return_inverse=True)[1]; out[f'{s}|hours'] = h[k] - h.min(); out |= {f'{s}|{a}': g.astype(np.int32) for a, g in G.items()}; out |= {f'{s}|cut {c}': g.astype(np.int32) for c, g in cuts.items()}
    np.savez_compressed('ex33.npz', **out); json.dump(dict(real=real, articles=len(y), english=int(eng.sum())), open('ex33.json', 'w')); say('done')
