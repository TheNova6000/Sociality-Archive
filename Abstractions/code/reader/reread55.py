"""Read again the pages whose saved text begins with a notice or menu (card C69), into a separate database. Nothing is replaced here.   reread55.py   (from the project's main folder)"""
import json, sqlite3, sys, threading
from urllib.parse import urlsplit
sys.path[:0] = ['pipeline/collect']; import capture
W = 'Abstractions/results/reread55'; DB = {'features': 'data/features.db', 'text3': 'Abstractions/results/news-server/text3.db'}
JUNK = ' or '.join(f"lead like '{x}%'" for x in ('Subscribed with another', 'To display this content', 'Want to bookmark', 'This is a Mint Premium'))
if __name__ == '__main__':
    want = {}; sites = {}
    for name, p in DB.items():
        d = sqlite3.connect(f'file:{p}?mode=ro', uri=True); b = sqlite3.connect(f'{W}/{name}-before.db')
        with b: d.backup(b)
        assert b.execute('select count(*) from pages').fetchone() == d.execute('select count(*) from pages').fetchone() and b.execute('pragma integrity_check').fetchone()[0] == 'ok'
        want[name] = d.execute(f'select url, source from pages where runs is not null and ({JUNK})').fetchall(); b.close()
    json.dump(want, open(f'{W}/list.json', 'w')); print({k: len(v) for k, v in want.items()}, 'backed up', flush=True)
    for u, s in dict(sum(want.values(), [])).items(): sites.setdefault(urlsplit(u).hostname, []).append({'url': u, 'source': s})
    print({k: len(v) for k, v in sites.items()}, flush=True); d = sqlite3.connect(f'{W}/new.db'); d.executescript(capture.SCHEMA); d.commit(); d.close(); lock = threading.Lock()
    T = [threading.Thread(target=capture.read_site, args=(v, f'{W}/new.db', lock)) for v in sites.values()]; [t.start() for t in T]; [t.join() for t in T]; print('finished', flush=True)
