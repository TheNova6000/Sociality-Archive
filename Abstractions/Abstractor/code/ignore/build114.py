"""Numbers for card C84. Words are cut anew (Hasina's = hasina); the sentences and answers of the used events stay as they were.   build114.py dev"""
import base64, html, io, json, re, sys, numpy as np
from collections import Counter
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS as SMALL
sys.path.insert(0, '../pipeline/process'); from bundles import words
NUM = dict(zip('one two three four five six seven eight nine ten eleven twelve'.split(), map(str, range(1, 13)))); MONTH = 'january february march april may june july august september october november december jan feb mar apr jun jul aug sept sep oct nov dec'.split(); DAY = 'monday tuesday wednesday thursday friday saturday sunday'.split()
COUNT = set('zero thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred hundreds thousand thousands lakh lakhs million millions billion billions crore crores dozen dozens first second third fourth fifth half double triple'.split())
join = lambda t: re.sub(r"(?<=\w)[-'.](?=\w)", lambda m: (' ' if m[0] == '-' else m[0]) if m.string[m.start() - 1].isdigit() and m.string[m.end()].isdigit() else '', t.lower())  # by-election = byelection, but 3.5 is not 35 and 25-27 are two numbers
cut = lambda t: [NUM.get(w, w) for w in words(join(re.sub(r"(?<=\w)['’]s\b", '', t).replace('’', "'"))) if len(w) > 1 or w.isdigit()]
EV = json.load(open('../data/events.json', encoding='utf8'))['events']; ART = [a for e in EV for a in e['articles']]; SAID = [(a['published'], set(cut(a['title'] + ' ' + (a['excerpt'] or '')))) for a in ART]
big, small = Counter(), Counter()
for a in ART:
    for m in re.finditer(r"(?<=[a-z,;] )([A-Za-z][\w’'-]*)", a['excerpt'] or ''):
        for w in cut(m[1]): (big if m[1][0].isupper() else small)[w] += 1
name = lambda w: big[w] >= small[w]  # no place inside a sentence: no evidence, so only the same word counts
near = lambda w: w in ix and w not in SMALL and w not in COUNT and not w[0].isdigit() and w not in MONTH and w not in DAY and not name(w); Z = np.load('results/glove/kaggle-glove-small.npz'); ix = {str(w): i for i, w in enumerate(Z['words'])}; VEC = Z['vectors'].astype(np.float64); VEC /= np.linalg.norm(VEC, axis=1, keepdims=True)
MON = r'(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sept?(?:ember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\b\.?'; D_ = r'\d{1,2}(?:st|nd|rd|th)?'; RANGE = rf'{D_}(?:\s*(?:-|–|and|to|or)\s*{D_})?\b'
DATE = re.compile(rf"\b{MON}\s+{RANGE}(?:,?\s*\d{{4}})?|\b{RANGE}\s+(?:of\s+)?{MON}(?:,?\s*\d{{4}})?|\b(?:19|20)\d\d(?:-\d\d)?\b|\b\d{{1,2}}(?:[:.]\d\d)?\s*(?:am|pm|a\.m|p\.m)\b|\b\d{{1,2}}:\d\d\b|\b\d{{4}}\s*(?:gmt|ist|hrs|hours)\b", re.I)
def dates(t): return {w for m in DATE.finditer(t) for w in cut(m[0])}
def pack(events, answers, path):
    every = sorted({w for U in events for u in U for w in cut(u['text'])}); g = np.random.default_rng(np.random.SeedSequence().entropy); Q = np.linalg.qr(g.normal(size=(100, 100)))[0]; g.shuffle(every); at = {w: i for i, w in enumerate(every)}
    V = np.array([VEC[ix[w]] @ Q if w in ix else np.zeros(100) for w in every]); soft = np.array([near(w) for w in every]); have = np.abs(V).sum(1) > 0; out = []
    for U, a in zip(events, answers):
        v = sorted({at[w] for u in U for w in cut(u['text'])}); pos = {x: i for i, x in enumerate(v)}; rows, order = [], []
        for u in U: first = {}; [first.setdefault(pos[at[w]], j) for j, w in enumerate(cut(u['text']))]; rows.append(sorted(first)); order.append([first[x] for x in sorted(first)])
        before = [x for d, x in SAID if d < U[0]['time']]; df = Counter(w for x in before for w in x); N = max(len(before), 1); number = [sorted(pos[at[w]] for w in set(cut(u['text'])) - dates(u['text']) if w[0].isdigit()) for u in U]; out.append(dict(rows=rows, order=order, vector=v, p=[max(df[every[x]], 1) / N for x in v], number=number, article=[u['article'] for u in U], title=[u['title'] for u in U], answers=a))
    b = io.BytesIO(); np.savez_compressed(b, V=V.astype(np.float32), soft=soft, centre=V[have].mean(0).astype(np.float32), events=np.frombuffer(json.dumps(out).encode(), np.uint8))
    open(path, 'w').write(f"import base64, io, json\nimport numpy as np\nDATA = r'''{base64.b85encode(b.getvalue()).decode()}'''\ndef load(): Z = np.load(io.BytesIO(base64.b85decode(DATA))); return dict(V=Z['V'].astype(float), soft=Z['soft'], centre=Z['centre'].astype(float), events=json.loads(Z['events'].tobytes()))\n")
    print(len(every), 'words, near allowed for', soft.sum(), '| names e.g.', [w for w in every if name(w) and w in ix][:14], '| soft e.g.', [w for w, s in zip(every, soft) if s][:14])
if __name__ == '__main__' and sys.argv[1] == 'dev':
    A = open('results/look112/answers-fresh-ai.txt').read().split() + open('results/look113/answers-fresh-ai.txt').read().split(); U = [json.load(open('results/look112/units.json', encoding='utf8'))] + json.load(open('results/look113/units.json', encoding='utf8')); pack([u[:len(a)] for u, a in zip(U, A)], A, 'code/ignore/numbers_dev.py')
