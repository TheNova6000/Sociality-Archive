"""look113, card C83: three events cut into sentences -> units (stay here), numbers for Kaggle, plain text for a fresh reader."""
import base64, html, json, re, sqlite3, sys, zlib, numpy as np
from collections import Counter
sys.path.insert(0, '../pipeline/process'); from bundles import squash, words
E = json.load(open('../data/events.json', encoding='utf8'))['events']; E.sort(key=lambda e: -len(e['articles'])); NUM = dict(zip('one two three four five six seven eight nine ten eleven twelve'.split(), map(str, range(1, 13))))
W = lambda t: {NUM.get(w, w) for w in words(re.sub(r"['’]s\b", '', squash(t.replace('’', "'")))) if len(w) > 1 or w.isdigit()}; df = Counter(w for e in E for a in e['articles'] for w in W(a['title'] + ' ' + (a['excerpt'] or ''))); N = sum(len(e['articles']) for e in E); idf = lambda w: np.log((N + 1) / (df[w] + 1)); lead = {}
for p in ('../data/features.db', 'results/news-server/text3.db'): lead.update({u: l for u, l in sqlite3.connect(f'file:{p}?mode=ro', uri=True).execute('select url, lead from pages') if l})

def sentences(t):
    """whole sentences only: openings are cut at 300 letters, so a last piece without an end mark is dropped; U.S., Dr. and the like do not end a sentence"""
    t = re.sub(r'(?<=[a-z0-9])([.!?]["”’]?)(?=[A-Z])', r'\1 ', t); t = re.sub(r'\b(U\.S|U\.K|U\.N|Dr|Mr|Mrs|Ms|St|Gen|Lt|Sen|Rep|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept|Sep|Oct|Nov|Dec|[A-Z])\.(?=\s)', r'\1<dot>', t)
    return [q.replace('<dot>', '.').strip() for q in re.split(r'(?<=[.!?])\s+|(?<=[.!?]["”’])\s+', t) if re.search(r'[.!?]["”’\']?$', q.strip()) and not q.strip().endswith(('…', '...'))]
cover = lambda a, b: sum(idf(w) for w in a & b) / max(sum(idf(w) for w in a), 1e-9)
ALL, OUT = [], []
for e in (0, 2, 4):
    ev = E[e]; U = []
    for k, a in enumerate(sorted(ev['articles'], key=lambda a: a['published'])):
        own = []; text = html.unescape(max(a['excerpt'] or '', lead.get(a['url'], ''), key=len)); S = [a['title']] + sentences(text)
        for j, s in enumerate(S):
            if j and (len(W(s)) < 5 or any(cover(W(s), o) >= .5 for o in own) or s.endswith(('…', '...'))): continue
            own.append(W(s)); U.append(dict(article=k, title=j == 0, time=a['published'], source=a['source'], text=s, words=sorted(W(s))))
    v = sorted({w for u in U for w in u['words']}); ix = {w: i for i, w in enumerate(v)}; OUT.append(dict(p=[max(df[w], 1) / N for w in v], digit=[w[0].isdigit() for w in v], rows=[[ix[w] for w in u['words']] for u in U], article=[u['article'] for u in U])); ALL.append(U); print(e, len(ev['articles']), 'articles', len(U), 'sentences', sum(u['title'] for u in U), 'titles', ev['title'][:60])
json.dump(ALL, open('results/look113/units.json', 'w', encoding='utf8'), ensure_ascii=False); open('code/facts3/event_numbers.py', 'w').write(f"DATA = r'''{base64.b85encode(zlib.compress(json.dumps(OUT).encode())).decode()}'''\n")
for n, U in enumerate(ALL): open(sys.argv[1] + f'/event{n + 1}.txt', 'w', encoding='utf8').write('\n'.join(f"{i + 1}. [{u['time'][5:16].replace('T', ' ')}, article {u['article'] + 1}{', headline' if u['title'] else ''}] {u['text']}" for i, u in enumerate(U[:60])))
