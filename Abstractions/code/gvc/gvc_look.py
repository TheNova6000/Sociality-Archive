"""The shape of the Gun Violence Corpus, no method, no score. Vossen et al. 2018, github.com/cltl/GunViolenceCorpus, CC-BY-4.0. Card C50.   gvc_look.py   (Kaggle, internet; the owner allowed the download 2026-12-24)"""
import collections, json, re, urllib.request
URL = 'https://raw.githubusercontent.com/cltl/GunViolenceCorpus/master/verbose.conll'
t = urllib.request.urlopen(URL, timeout=120).read().decode('utf-8'); L = t.splitlines(); print(len(L), 'lines'); print('\n'.join(L[:14])); D = {}; cur = None
for l in L:
    if l.startswith('#begin'): cur = l; D[cur] = []
    elif l.startswith('#end'): cur = None
    elif cur and l.strip(): D[cur].append(re.split(r'\t| (?=\S)', l) if '\t' not in l else l.split('\t'))
print('documents', len(D), 'columns', collections.Counter(len(r) for v in D.values() for r in v)); print('types', collections.Counter(r[2] for v in D.values() for r in v if len(r) > 2)); date = {k: ' '.join(r[1] for r in v if len(r) > 2 and r[2] == 'DCT') for k, v in D.items()}; print('dates', list(date.values())[:6], 'missing', sum(not d for d in date.values()))
inc = {k: collections.Counter(m.group(1) for r in v for c in r[3:] for m in [re.match(r'\(?(\d+)\.', c)] if m) for k, v in D.items()}; print('incidents in a document', collections.Counter(len(c) for c in inc.values())); main = {k: c.most_common(1)[0][0] for k, c in inc.items() if c}; size = collections.Counter(main.values()); print('incidents', len(size), 'documents an incident', sorted(collections.Counter(size.values()).items()), 'true pairs', sum(v * (v - 1) // 2 for v in size.values()))
print('title words', sorted(sum(r[2] == 'TITLE' for r in v if len(r) > 2) for v in D.values())[::50], 'body words', sorted(sum(r[2] == 'BODY' for r in v if len(r) > 2) for v in D.values())[::50]); print('sample of column four', collections.Counter(r[3] for v in D.values() for r in v if len(r) > 3).most_common(8)); json.dump(dict(documents=len(D), incidents=len(size)), open('gvc_look.json', 'w'))
