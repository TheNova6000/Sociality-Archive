"""Read a fixed list of article pages once, on the small cloud server, with the main project's own reader (capture.py, unchanged).   read_pages.py <list.json> <database> [how many per site]
Its rules hold: robots.txt, an honest name, stop after three refusals, never the text itself, only word counts, names, fingerprints and a 300-character opening. Slower than usual: 12 seconds between two pages of one site, because the collector asks the same sites. Own folder and own database: the collector's files are not touched. Pages already read are skipped, so it can be started again."""
import json, resource, sqlite3, sys, threading, types
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit
resource.setrlimit(resource.RLIMIT_DATA, (220 * 2 ** 20,) * 2)      # a 500 MB machine shared with other work
sys.modules['events'] = types.ModuleType('events')      # capture.py needs it only to choose articles; our list is ready, and the server has no scikit-learn
import capture, polite
polite.HOST_GAP = 12; threading.stack_size(2 ** 20)
NEVER = capture.REFUSES | {'indianexpress', 'dnaindia', 'ndtv'}      # they said no: not asked
if __name__ == '__main__':
    want, path, most = json.load(open(sys.argv[1], encoding='utf8')), sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 10 ** 6
    db = sqlite3.connect(path); db.executescript(capture.SCHEMA); done = {u for (u,) in db.execute('SELECT url FROM pages')}; db.commit(); db.close(); sites = {}
    for r in want:
        if r['source'] not in NEVER and r['url'] not in done: sites.setdefault(urlsplit(r['url']).hostname, []).append(r)
    sites = {s: v[:most] for s, v in sites.items()}; print({s: len(v) for s, v in sites.items()}, flush=True); lock = threading.Lock(); P = ThreadPoolExecutor(7); [f.result() for f in [P.submit(capture.read_site, v, path, lock) for v in sorted(sites.values(), key=len, reverse=True)]]      # at most 7 sites at once (16 filled the memory), the longest first
    print('finished, most memory %.0f MB' % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024), flush=True)
