"""First look at two public datasets on Kaggle: do they load, which fields, how many. Prints counts and field names only. Card C73."""
import collections, ftplib, glob, json, os, time
t0 = time.time(); U = '/SUMMAPublic/Corpora/Clustering/2018.0/'; os.makedirs('/tmp/m', exist_ok=True)      # login as in the authors' own download_data.sh
for x in ('dataset/dataset.dev.json', 'dataset/dataset.test.json'):
    p = '/tmp/m/' + x.split('/')[-1]
    try:
        with ftplib.FTP('ftp.priberam.pt', timeout=60) as r, open(p, 'wb') as f: r.login('ftp.priberam.pt|anonymous', ''); r.retrbinary('RETR ' + U + x, f.write, 1 << 20)
        print(x, os.path.getsize(p), f'{time.time() - t0:.0f} s', flush=True)
        try: D = json.load(open(p, encoding='utf8'))
        except ValueError: D = [json.loads(l) for l in open(p, encoding='utf8') if l.strip()]
        D = D if isinstance(D, list) else list(D.values()); print(' rows', len(D), 'fields', {k: type(v).__name__ for k, v in D[0].items()})
        lang = next((k for k in D[0] if k.lower() in ('lang', 'language')), None); print(' languages', collections.Counter(str(d.get(lang)) for d in D).most_common(5))
        for k, v in D[0].items(): print('  ', k, 'filled', sum(bool(d.get(k)) for d in D), 'different', len({json.dumps(d.get(k), sort_keys=True)[:200] for d in D}), 'length', len(str(v)), 'example' if k.lower() not in ('text', 'body', 'title') else '', str(v)[:60] if k.lower() not in ('text', 'body', 'title') else '')
    except Exception as e: print(x, 'FAILED', type(e).__name__, str(e)[:200], flush=True)
F = glob.glob('/kaggle/input/**/News_Category*.json', recursive=True); print('headlines files', F, flush=True)
if F:
    D = [json.loads(l) for l in open(F[0], encoding='utf8')]; print(' rows', len(D), 'fields', list(D[0])); c = collections.Counter(d['category'] for d in D); print(' subjects', len(c), dict(c)); print(' years', collections.Counter(d['date'][:4] for d in D)); print(' no description', sum(not d['short_description'] for d in D))
print('glove files', glob.glob('/kaggle/input/**/*.npz', recursive=True)); print('processors', os.cpu_count(), f'{time.time() - t0:.0f} s')
