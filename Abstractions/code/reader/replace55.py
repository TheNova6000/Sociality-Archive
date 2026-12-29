"""Put the pages read again (reread55.py) in place of the old rows. Only rows on the list, only answers with status 200; checks before saving."""
import json, sqlite3, sys, threading
sys.path[:0] = ['pipeline/collect']; import capture
W = 'Abstractions/results/reread55'; DB = {'features': 'data/features.db', 'text3': 'Abstractions/results/news-server/text3.db'}
want = json.load(open(f'{W}/list.json')); n = sqlite3.connect(f'{W}/new.db'); n.row_factory = sqlite3.Row
again = [u for (u,) in n.execute('select url from pages where status != 200')]; src = {u: s for v in want.values() for u, s in v}
if again:
    n.close(); capture.read_site([{'url': u, 'source': src[u]} for u in again], f'{W}/new.db', threading.Lock()); n = sqlite3.connect(f'{W}/new.db'); n.row_factory = sqlite3.Row
N = {r['url']: dict(r) for r in n.execute('select * from pages')}; print('second try:', [(N[u]['status'], N[u]['note'], N[u]['length']) for u in again])
bad = [r['lead'][:80] for r in N.values() if r['lead'] and r['lead'].startswith(('Subscribed with', 'To display', 'Want to bookmark', 'This is a Mint'))]; assert not bad, bad
for r in list(N.values()): print(r['source'], r['status'], r['length'], (r['lead'] or r['note'] or '')[:90]) if '-v' in sys.argv else None
for name, p in DB.items():
    d = sqlite3.connect(p, timeout=30); cols = [c[1] for c in d.execute('pragma table_info(pages)')]; before = d.execute('select count(*), sum(runs is not null) from pages').fetchone(); k = t = 0
    with d:
        for u, _ in want[name]:
            r = N[u]
            if r['status'] != 200: print('kept as it was:', name, r['status']); continue
            c = d.execute(f"update pages set {','.join(x + '=?' for x in cols if x != 'url')} where url=?", [r[x] for x in cols if x != 'url'] + [u]).rowcount; assert c == 1; k += 1; t += r['runs'] is not None
        o = sqlite3.connect(f'file:{W}/{name}-before.db?mode=ro', uri=True); ch = {u for u, _ in want[name]}
        a = {r[0]: r for r in o.execute('select * from pages')}; b = {r[0]: r for r in d.execute('select * from pages')}
        assert set(a) <= set(b) and all(a[u] == b[u] for u in a if u not in ch), 'another row changed'
    print(name, 'replaced', k, 'of', len(want[name]), '| with real text', t, '| now without text', k - t, '| pages, with text: before', before, 'after', d.execute('select count(*), sum(runs is not null) from pages').fetchone(), d.execute('pragma integrity_check').fetchone()[0])
