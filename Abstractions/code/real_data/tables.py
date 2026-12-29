"""What do two trained tables of vectors know? Card C74. A fixed list of public names, no news of ours. Saves a cut of Wikipedia2Vec (words and pages) for later runs: w2v.npz."""
import bz2, glob, gzip, sys, time, urllib.request
import numpy as np
t0 = time.time(); say = lambda *a: print(*a, f'| {time.time() - t0:.0f} s', flush=True)
WORDS = 'hyderabad warangal karimnagar nizamabad secunderabad khammam telangana chennai revanth ktr kcr brs trs bjp modi hydraa godown warehouse fire blaze crore lakh fir plea bail collector mla tehsildar monday tuesday court tennis parties companies families killed dead'.split()
PAGES = ['Hyderabad', 'Warangal', 'Karimnagar', 'Nizamabad, Telangana', 'Secunderabad', 'Khammam', 'Telangana', 'Chennai', 'Revanth Reddy', 'Anumula Revanth Reddy', 'K. T. Rama Rao', 'K. Chandrashekar Rao', 'Telangana Rashtra Samithi', 'Bharat Rashtra Samithi', 'Narendra Modi', 'Telangana High Court', 'High Court of Judicature at Hyderabad', 'Osmania University', 'Fire', 'Warehouse', 'Bail', 'Court', 'Tennis court', 'Murder', 'India national cricket team']
PAIRS = [('fire', 'blaze'), ('warehouse', 'godown'), ('killed', 'dead'), ('hyderabad', 'chennai'), ('hyderabad', 'warangal'), ('monday', 'tuesday'), ('plea', 'bail'), ('fire', 'court')]


def look(name, W, V, pages=False):
    V = V / np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-9); at = {}
    for i, w in enumerate(W): at.setdefault(w, i)
    def key(w):
        for x in (w, w.title(), w.upper()):
            if x in at: return at[x]
    near = lambda i: [W[k] for k in np.argsort(-(V @ V[i]))[1:8]]
    say(name, V.shape); miss = [w for w in WORDS if key(w) is None]; print(' words not known:', miss)
    for w in ('warangal', 'godown', 'revanth', 'ktr', 'brs', 'fire', 'court', 'plea'):
        if key(w) is not None: print('  ', w, '->', near(key(w)))
    print(' likeness', {f'{a}-{b}': round(float(V[key(a)] @ V[key(b)]), 2) for a, b in PAIRS if key(a) is not None and key(b) is not None})
    p = [('ENTITY/' if pages else '') + x.replace(' ', '_') for x in PAGES]; print(' pages or phrases not known:', [x for x in p if x not in at])
    for x in p:
        if x in at and any(q in x for q in ('Warangal', 'Revanth', 'Rama_Rao', 'Samithi', 'Tennis_court', 'High_Court')): print('  ', x, '->', near(at[x]))


u = 'http://wikipedia2vec.s3.amazonaws.com/models/en/2018-04-20/enwiki_20180420_100d.txt.bz2'
urllib.request.urlretrieve(u, '/tmp/w.bz2'); say('Wikipedia2Vec loaded'); W, V = [], []; words = pages = 0
with bz2.open('/tmp/w.bz2', 'rt', encoding='utf8') as f:
    say('first line', f.readline().split())
    for l in f:
        w, *v = l.rstrip('\n').split(' ')
        e = w.startswith('ENTITY/'); words += not e; pages += e
        if len(v) != 100 or (words > 400000 if not e else pages > 800000): continue
        W.append(w); V.append(np.array(v, np.float32))
        if len(W) % 200000 == 0: say(len(W), 'kept', words, 'words', pages, 'pages')
V = np.array(V); say('in the file:', words, 'words', pages, 'pages'); np.savez_compressed('w2v.npz', words=np.array(W), vectors=V.astype(np.float16)); print('first pages', [w for w in W if w.startswith('ENTITY/')][:12]); look('WIKIPEDIA2VEC', W, V, True); del V, W
F = glob.glob('/kaggle/input/**/GoogleNews-vectors-negative300.bin*', recursive=True); F = [x for x in F if __import__('os').path.isfile(x)]; print(F)
with (gzip.open if F[0].endswith('gz') else open)(F[0], 'rb') as f:
    n, d = map(int, f.readline().split()); n = min(n, 1200000); W, V = [], np.zeros((n, d), np.float32)
    for i in range(n):
        w = b''
        while (c := f.read(1)) != b' ': w += c if c != b'\n' else b''
        W.append(w.decode('utf8', 'replace')); V[i] = np.frombuffer(f.read(4 * d), np.float32)
look('WORD2VEC GOOGLE NEWS, first 1,200,000', W, V)
