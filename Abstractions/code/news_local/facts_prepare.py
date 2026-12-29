"""look80, step 1, on the laptop: facts of the 555 older articles as numbers. Card C45, section 4.   facts_prepare.py
From headline and excerpt, and the opening where it was saved: ACTION (what happened: words of the main project's 17 type lists, rare ones weigh more), NUMBERS (with the word after them), LEAD (main points: headline and first two sentences), PLACE, event DAY, number conflict, same paper. Only similarities between articles leave the laptop, no words. The 379 test articles are not touched. Writes code/news_facts/facts_numbers.py."""
import json, re, sqlite3
from pathlib import Path
import numpy as np
import news_prepare as N, bundles, clean, facts, textdata
from sklearn.feature_extraction.text import TfidfVectorizer
SMALL = {'a', 'an', 'the', 'of', 'in', 'on', 'at', 'to', 'for', 'and', 'by', 'from'}
stem = lambda w: re.sub(r'(ing|ed|es|s)$', '', w.lower())
def action(t): return ' '.join(stem(m.group(0)).replace(' ', '_') for p in facts.TYPES.values() for m in p.finditer(t))
def numbers(t):
    w = re.findall(r"[\w.,']+", t.lower()); out = set()
    for a, b in zip(w, w[1:] + ['']):
        d = a.replace(',', '').strip(".'")
        if re.fullmatch(r'\d+(\.\d+)?', d) and not 1990 < float(d) < 2035: out.add((d, '' if b in SMALL else stem(b)))
    return out
def share(a, b):
    if not a or not b: return np.nan
    x, y = {n for n, _ in a}, {n for n, _ in b}; return (len(a & b) / min(len(a), len(b)) + len(x & y) / min(len(x), len(y))) / 2
if __name__ == '__main__':
    db = sqlite3.connect(f"file:{(N.MAIN / 'data/archive.db').as_posix()}?mode=ro", uri=True); db.row_factory = sqlite3.Row
    every = [r for r in clean.clean([dict(r) for r in db.execute('SELECT * FROM articles WHERE first_seen < ?', (N.UNTIL,))]) if not r['reason']]; db.close(); by = {r['url']: r for r in every}; key = {r['url']: r['event'] for r in json.loads((N.MAIN / 'pipeline/labels' / N.SETS['old']).read_text('utf-8'))}; rows = sorted((by[u] for u in key if u in by), key=lambda r: r['published']); n = len(rows); F = textdata.load(key)
    text = lambda r: f"{r['title']}. {r.get('excerpt') or ''}"; first = lambda r: ' '.join(re.split(r'(?<=[.!?])\s+', (F[r['url']]['lead'] if r['url'] in F and F[r['url']]['lead'] else r.get('excerpt') or ''))[:2]); T = {}
    v = TfidfVectorizer(token_pattern=r'\S+', lowercase=False).fit([action(text(r)) for r in every]); A = v.transform([action(text(r)) for r in rows]); t = (A @ A.T).toarray(); has = np.asarray(A.sum(1)).ravel() > 0; t[~has] = np.nan; t[:, ~has] = np.nan; T['action'] = t
    v = TfidfVectorizer(stop_words='english', sublinear_tf=True).fit([text(r) for r in every]); A = v.transform([f"{r['title']}. {first(r)}" for r in rows]); T['lead'] = (A @ A.T).toarray()
    q = [numbers(f"{r['title']}. {first(r)}") for r in rows]; T['numbers'] = np.array([[share(a, b) for b in q] for a in q]); p = [facts.places(text(r)) for r in rows]; T['place'] = np.array([[len(a & b) / len(a | b) if a and b else np.nan for b in p] for a in p]); d = [facts.event_day(text(r), r['published']).toordinal() for r in rows]; T['day'] = np.exp(-abs(np.subtract.outer(d, d)).astype(float)); T['conflict'] = np.array([[bundles.numbers_conflict(a['title'], b['title']) for b in rows] for a in rows], float); T['paper'] = np.array([[a['source'] == b['source'] for b in rows] for a in rows], float)
    i, j = np.triu_indices(n, 1); y = np.unique([key[r['url']] for r in rows], return_inverse=True)[1]; out = {c: np.where(np.isnan(t[i, j]), 65535, np.rint(np.clip(np.nan_to_num(t[i, j]), 0, 1) * 1000)).astype(np.uint16) for c, t in T.items()}; out['y'] = y.astype(np.int16)
    s = N.pack(**out); (N.CODE / 'news_facts' / 'facts_numbers.py').write_text(f"DATA = r'''{s}'''\n", encoding='ascii'); print(n, 'articles; known for', {c: f'{np.mean(~np.isnan(np.diag(t))):.0%}' for c, t in T.items()}, 'size', len(s) // 1024, 'KB')
