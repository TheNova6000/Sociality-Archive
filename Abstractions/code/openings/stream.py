"""The Miranda news stream (EMNLP 2018), from the copy released with USTORY (WWW 2023), because the authors' own server is broken (2026-12-25).
load() -> list of dicts id, date, title, text, story. Used on Kaggle only; the text is never printed or saved in the output."""
import json, os, re, urllib.parse, urllib.request
ID = '1dN3hl06Lk2zKsxyc04DmakRqlWw8bhXC'; PATH = '/tmp/newsfeed.json'


def load():
    if not os.path.exists(PATH):
        u = f'https://drive.usercontent.google.com/download?id={ID}&export=download&confirm=t'
        with urllib.request.urlopen(u, timeout=120) as r:
            first = r.read(1 << 20)
            if first.lstrip()[:1] == b'<': raise SystemExit('a web page came back instead of the file: ' + re.sub(r'<[^>]+>', ' ', first[:3000].decode('utf8', 'replace'))[:300])
            with open(PATH + '.part', 'wb') as f:
                f.write(first)
                while (b := r.read(1 << 20)): f.write(b)
        os.replace(PATH + '.part', PATH)
    D = json.load(open(PATH, encoding='utf8'))
    if isinstance(D, dict): k = list(D); D = [dict(zip(k, v)) for v in zip(*[list(D[x].values()) if isinstance(D[x], dict) else D[x] for x in k])]
    return D


if __name__ == '__main__':
    import collections, hashlib, statistics as S
    D = load(); print('size', os.path.getsize(PATH), 'fingerprint', hashlib.sha256(open(PATH, 'rb').read()).hexdigest()[:16], 'rows', len(D), 'fields', {k: type(v).__name__ for k, v in D[0].items()})
    for k in D[0]:
        v = [d.get(k) for d in D]; print(' ', k, 'empty', sum(x in (None, '') for x in v), 'different', len({str(x) for x in v}), 'example' if k not in ('title', 'text') else 'middle length', str(v[0])[:40] if k not in ('title', 'text') else S.median(len(str(x)) for x in v))
    st = next(k for k in D[0] if k.lower() in ('story', 'cluster', 'label')); da = next(k for k in D[0] if 'date' in k.lower())
    c = collections.Counter(str(d[st]) for d in D); n = sorted(c.values()); print('stories', len(c), 'sizes: middle', S.median(n), 'largest', n[-5:], 'single', sum(x == 1 for x in n), 'true pairs', sum(x * (x - 1) // 2 for x in n))
    print('months', sorted(collections.Counter(str(d[da])[:7] for d in D).items())); print('dates with a time of day', sum(not str(d[da]).rstrip('Z').endswith('00:00:00') and len(str(d[da])) > 10 for d in D))
    span = collections.defaultdict(list); [span[str(d[st])].append(str(d[da])[:10]) for d in D]; import datetime as T
    try: L = [(T.date.fromisoformat(max(v)) - T.date.fromisoformat(min(v))).days for v in span.values()]; print('days a story lasts: middle', S.median(L), 'longest', sorted(L)[-5:])
    except ValueError as e: print('dates in another form', e)
