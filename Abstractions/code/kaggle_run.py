"""Run an experiment on Kaggle as a PRIVATE script, using only the standard library. The token is read from ~/.kaggle and never printed.

    kaggle_run.py push <notebook-name> <experiment A0N-name> <code folders, joined by +> <first seed> <scale> [program] [internet or ""] [earlier runs whose output it reads, joined by +]
    kaggle_run.py status <notebook-name>
    kaggle_run.py fetch <notebook-name> <results folder>

The program (test.py unless named) is run with <first seed> <scale> <all processors>. Seeds 9000+ are real tests and need an unchanged lock.
Add the word internet when the run must download public data by itself.
A public Kaggle dataset is named among the earlier runs as data:<owner>/<dataset>."""
import base64, io, json, sys, urllib.error, urllib.parse, urllib.request, zipfile
from pathlib import Path
import lab

TOKEN = (Path.home() / '.kaggle/access_token').read_text().strip()
MARK = '# made by the levels lab helper'
MINE = lab.ROOT / 'results' / 'kaggle-runs.json'          # notebooks this helper made

def call(url, body=None):
    r = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None,
                               headers={'Authorization': 'Bearer ' + TOKEN, 'Content-Type': 'application/json', 'User-Agent': 'python-client'})
    try: return json.loads(urllib.request.urlopen(r, timeout=60).read())
    except urllib.error.HTTPError as e: raise SystemExit(f'Kaggle said {e.code}: {e.read()[:300].decode(errors="replace").replace(TOKEN, "***")}')

API = 'https://www.kaggle.com/api/v1/kernels/'
def user(): return call('https://api.kaggle.com/v1/security.OAuthService/IntrospectToken', {'token': TOKEN})['username']
def get(what, name): return call(API + what + '?' + urllib.parse.urlencode({'userName': user(), 'kernelSlug': name}))
def runs(): return json.loads(MINE.read_text()) if MINE.exists() else {}

def push(name, exp, folder, seed, scale, program='test.py', net='', source=''):
    if int(seed) >= 9000:
        if (c := lab.changed(exp)): raise SystemExit(f'real test refused, the lock is not intact: {c}')
        if any(int(r['seed']) >= 9000 and r['experiment'] == exp for r in runs().values()): raise SystemExit('the real test was already sent once')
    if name not in runs():
        mine = call(API + 'list?' + urllib.parse.urlencode({'group': 'profile', 'pageSize': 100, 'search': name}))
        if any(k.get('ref', '').endswith('/' + name) for k in mine): raise SystemExit(f'{name} exists on Kaggle and was not made here; pick another name')
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
        files = {p.name: p for f in reversed(folder.split('+')) for p in sorted((lab.ROOT / 'code' / f).glob('*.py'))}     # the first folder wins
        if program not in files: raise SystemExit(f'no {program} in {folder}')
        for n, p in files.items(): z.writestr(n, p.read_bytes())
    text = f'''{MARK}
import base64, io, os, subprocess, sys, zipfile
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'      # one thread per process: programs start one process per processor
zipfile.ZipFile(io.BytesIO(base64.b64decode("{base64.b64encode(buf.getvalue()).decode()}"))).extractall('/tmp/run')
sys.exit(subprocess.run([sys.executable, '-u', '/tmp/run/{program}', '{int(seed)}', '{float(scale)}', str(os.cpu_count())]).returncode)
'''
    r = call(API + 'push', {'slug': f'{user()}/{name}', 'newTitle': name, 'text': text, 'language': 'python', 'kernelType': 'script', 'isPrivate': True,
                            'enableGpu': False, 'enableInternet': net == 'internet', 'datasetDataSources': [x[5:] for x in source.split('+') if x.startswith('data:')], 'competitionDataSources': [], 'kernelDataSources': [f'{user()}/{x}' for x in source.split('+') if x and not x.startswith('data:')], 'categoryIds': []})
    if r.get('error'): raise SystemExit(r['error'])
    MINE.write_text(json.dumps({**runs(), name: dict(experiment=exp, seed=int(seed), scale=float(scale), version=r.get('versionNumber'))}, indent=1))
    print('sent', name, 'version', r.get('versionNumber'))

def status(name): s = get('status', name); print(s.get('status'), s.get('failureMessage') or ''); return s.get('status')

def fetch(name, folder):
    out = get('output', name); d = lab.ROOT / 'results' / folder; d.mkdir(parents=True, exist_ok=True)
    for f in out.get('files', []):
        p = d / f'kaggle-{Path(f["fileName"]).name}'; p.write_bytes(urllib.request.urlopen(f['url'], timeout=120).read()); print('saved', p.name, p.stat().st_size)
    (d / f'log-kaggle-{name}.txt').write_text(str(out.get('log') or ''), encoding='utf-8')

if __name__ == '__main__':
    a = sys.argv[1:]; C = {'push': (push, 5), 'status': (status, 1), 'fetch': (fetch, 2)}
    if not a or a[0] not in C or not C[a[0]][1] + 1 <= len(a) <= C[a[0]][1] + (4 if a[0] == 'push' else 1): raise SystemExit(__doc__)
    C[a[0]][0](*a[1:])
