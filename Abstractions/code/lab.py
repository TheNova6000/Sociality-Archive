"""Small helper that keeps the lab honest. Run from the Abstractions folder:

    lab.py new <short-name> "<question>"      start an experiment (next number, from the template)
    lab.py lock <A0N-name> <code files...>    freeze the plan and code by fingerprint; can be done once
    lab.py check                              do the records agree, are locked files unchanged, and is every
                                              experiment researched and documented (LAB-RULES section 13)?
"""
import datetime, hashlib, json, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]; EXP = ROOT / 'experiments'; MARK = '<!-- new rows above this line -->'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
today = lambda: datetime.date.today().isoformat()

def new(slug, question):
    if not re.fullmatch(r'[a-z0-9-]+', slug): raise SystemExit('short-name: small letters, digits and - only')
    taken = [int(m[1]) for p in EXP.iterdir() if (m := re.match(r'A(\d+)-', p.name))]
    name = f'A{max(taken, default=0) + 1:02d}-{slug}'
    index = EXP / 'README.md'; text = index.read_text(encoding='utf-8')
    if text.count(MARK) != 1: raise SystemExit('experiments/README.md needs its marker line exactly once')
    shutil.copytree(EXP / '_template', EXP / name)
    for p in (EXP / name).iterdir():
        t = p.read_text(encoding='utf-8')
        for a, b in (('{{NAME}}', name), ('{{QUESTION}}', question), ('{{DATE}}', today())): t = t.replace(a, b)
        p.write_text(t, encoding='utf-8')
    index.write_text(text.replace(MARK, f'| [{name[:3]}]({name}/README.md) | {question} | Planned |\n{MARK}'), encoding='utf-8')
    print('made', EXP / name)

def lock(name, files):
    d = EXP / name; f = d / 'LOCK.json'
    if f.exists(): raise SystemExit(f'{name} is already locked')
    if not files: raise SystemExit('name the code files to lock')
    paths = [d / 'PREREGISTRATION.md'] + [(ROOT / x).resolve() for x in files]
    if re.search(r'^- \*\*P1\.\*\*\s*$', paths[0].read_text(encoding='utf-8'), re.M): raise SystemExit('write the predictions first')
    f.write_text(json.dumps({'locked': datetime.datetime.now().isoformat(timespec='seconds'),
                             'sha256': {p.relative_to(ROOT).as_posix(): sha(p) for p in paths}}, indent=1), encoding='utf-8')
    print('locked', name, len(paths), 'files')

def changed(name):
    """Files that differ from the lock. A test run calls this first and stops if the list is not empty."""
    f = EXP / name / 'LOCK.json'
    if not f.exists(): return ['not locked']
    return [p for p, h in json.loads(f.read_text(encoding='utf-8'))['sha256'].items()
            if not (ROOT / p).exists() or sha(ROOT / p) != h]


def records_check():
    """LAB-RULES section 13: research first and records at once. Returns a list of problems."""
    bad = []; D = ROOT / 'docs'; first = lambda line: line.strip().strip('|').split('|')[0]
    ids = lambda text: set(re.findall(r'X\d+b?', text))
    ledger = (D / 'Results-Ledger.md').read_text(encoding='utf-8')
    in_ledger = set().union(*[ids(first(l)) for l in ledger.splitlines() if re.match(r'\| ?X\d', l)] or [set()])
    in_index = set().union(*[ids(first(l)) for l in (EXP / 'README.md').read_text(encoding='utf-8').splitlines() if l.startswith('| [X')] or [set()])
    for log in sorted(D.glob('experiment-log-*.md')):
        parts = re.split(r'^## (?=~*X\d)', log.read_text(encoding='utf-8'), flags=re.M)[1:]
        for part in parts:
            x = re.match(r'~*(X\d+b?)', part)[1]; n = int(re.match(r'X(\d+)', x)[1])
            if x not in in_ledger: bad.append(f'{x} ({log.name}) has no row of its own in Results-Ledger.md')
            if x not in in_index: bad.append(f'{x} ({log.name}) has no row in experiments/README.md')
            if n < 99: continue                     # rule 13 applies from X99 on
            cards = re.findall(r'component-research/(C[\w-]+\.md)', part)
            if not cards: bad.append(f'{x}: no research card linked (rule 1b, 13A)')
            if not re.search(r'predict', part, re.I): bad.append(f'{x}: no predictions written')
            if not re.search(r'pre-?mortem', part, re.I): bad.append(f'{x}: no pre-mortem')
            if re.search(r'^\*\*(result|verdict)', part, re.I | re.M):
                for c in cards:
                    f = D / 'component-research' / c
                    if f.exists() and x not in f.read_text(encoding='utf-8'): bad.append(f'{x}: result not written back into {c}')
    index = (EXP / 'README.md').read_text(encoding='utf-8'); has_row = lambda text, x: re.search(rf'^\| *\[?{x}\b', text, re.M)
    log = D / 'experiment-log-ex.md'                # the EX loop (docs/LOOP-EX.md): every rule from the first entry on
    parts = re.split(r'^## (?=EX\d)', log.read_text(encoding='utf-8'), flags=re.M)[1:] if log.exists() else []; unfinished = []
    for part in parts:
        x = re.match(r'EX\d+', part)[0]; cards = set(re.findall(r'component-research/(C[\w-]+\.md)', part))
        if not cards: bad.append(f'{x}: no research card linked (rule 1b, 13A)')
        if not re.search(r'^\W*predictions', part, re.I | re.M): bad.append(f'{x}: no predictions written')
        if not re.search(r'^\W*pre-?mortem', part, re.I | re.M): bad.append(f'{x}: no pre-mortem')
        if int(x[2:]) >= 18 and not re.search(r'what we learned and what it changes', part, re.I): bad.append(f'{x}: no "What we learned and what it changes" (rule 13G)')
        if not re.search(r'^\*\*verdict', part, re.I | re.M): unfinished.append(x); continue
        if not has_row(ledger, x): bad.append(f'{x}: no row of its own in Results-Ledger.md')
        if not has_row(index, x): bad.append(f'{x}: no row in experiments/README.md')
        if not any(re.search(rf'\b{x}\b', (D / 'component-research' / c).read_text(encoding='utf-8')) for c in cards if (D / 'component-research' / c).exists()): bad.append(f'{x}: result not written back into its card')
    if len(unfinished) > 1: bad.append(f'more than one EX open at once (13B): {unfinished}')
    for c in sorted((D / 'component-research').glob('C*.md')):
        if 'What the experiments showed' not in c.read_text(encoding='utf-8'): bad.append(f'{c.name}: no "What the experiments showed" section')
    for p in sorted(EXP.glob('A*')):
        m = re.match(r'A(\d+)', p.name)
        if not p.is_dir() or int(m[1]) < 13: continue   # rule 13 applies from A13 on
        pre = (p / 'PREREGISTRATION.md').read_text(encoding='utf-8') if (p / 'PREREGISTRATION.md').exists() else ''
        if not re.search(r'pre-?mortem', pre, re.I): bad.append(f'{p.name}: no pre-mortem in the plan')
        if 'component-research/C' not in pre: bad.append(f'{p.name}: plan links no research card')
        res = ROOT / 'results' / p.name[:3].lower()
        if res.exists() and any(res.rglob('*.json')) and p.name[:3] not in ledger: bad.append(f'{p.name}: has results but no ledger row')
    newest = max([f.stat().st_mtime for f in list(D.glob('experiment-log-*.md')) + [D / 'Results-Ledger.md']])
    if (ROOT / 'handoff.md').stat().st_mtime < newest - 120: bad.append('handoff.md section 0 is older than the log or ledger: rewrite it')
    return bad

def check():
    bad = records_check(); index = (EXP / 'README.md').read_text(encoding='utf-8')
    for p in sorted(EXP.glob('A*')):
        if p.name not in index: bad.append(f'{p.name} is missing from experiments/README.md')
        if p.is_dir():
            for f in ('PREREGISTRATION.md', 'README.md'):
                if not (p / f).exists(): bad.append(f'{p.name} has no {f}')
            if (p / 'LOCK.json').exists(): bad += [f'{p.name}: changed after the lock: {c}' for c in changed(p.name)]
            elif list((ROOT / 'results' / p.name[:3].lower()).glob('test*')): bad.append(f'{p.name} has test results but no lock')
    for md in ROOT.rglob('*.md'):
        if '_template' in md.parts: continue
        for link in re.findall(r'\]\(([^)#\s]+)', md.read_text(encoding='utf-8')):
            if not re.match(r'[a-z]+:', link) and not (md.parent / link).exists(): bad.append(f'{md.relative_to(ROOT)}: broken link {link}')
    print('\n'.join(bad) or 'all records agree'); return bool(bad)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['new'] and len(a) == 3: new(a[1], a[2])
    elif a[:1] == ['lock'] and len(a) >= 2: lock(a[1], a[2:])
    elif a == ['check']: sys.exit(check())
    else: raise SystemExit(__doc__)
