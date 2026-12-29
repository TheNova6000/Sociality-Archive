"""Are small stories torn as well? The owner, 2026-12-27: "i say its happening normally because of our system isnt that perfect".   torn.py
Stories of the archive drawn by a fixed rule (seed 8413), for each the three other stories most like it within five days. Reads ../data only; the list is for reading, on this laptop."""
import json, html, re, sqlite3, sys
from datetime import datetime, timedelta
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
import why as W
events = json.loads((W.ROOT / 'data/events.json').read_text(encoding='utf-8'))['events']; g = np.random.default_rng(8413); last = max(e['last'] for e in events if e['last'] <= datetime.now().astimezone().isoformat()); when = [datetime.fromisoformat(e['last']) for e in events]; end = datetime.fromisoformat(last)
text = [W.bag(' '.join(a['title'] + ' ' + re.sub('<[^>]+>', ' ', html.unescape(a['excerpt'] or '')) for a in e['articles'])) for e in events]; assert len(text) == len(events) and ' ' in text[0]; X = TfidfVectorizer(stop_words=W.SMALL, sublinear_tf=True, min_df=2, token_pattern=r'\S+').fit_transform(text).tocsr(); assert X.shape[1] > 5000, 'letters, not words'
inside = [i for i in range(len(events)) if timedelta(days=2) <= end - when[i] <= timedelta(days=6)]; out = []
for lo, hi, k in ((1, 1, 15), (2, 3, 15), (4, 9, 15), (10, 10 ** 6, 10)):
    c = [i for i in inside if lo <= len(events[i]['articles']) <= hi]
    for i in sorted(g.choice(c, k, replace=False).tolist()):
        s = (X @ X[i].T).toarray().ravel(); s[i] = 0; near = [j for j in np.argsort(-s) if abs((when[j] - when[i]).total_seconds()) < 5 * 86400][:3]; out.append(i); e = events[i]
        print(f"\n#{len(out)} [{len(e['articles'])}] {e['first'][5:16]} {e['title'][:120]}"); [print(f"     {s[j]:.2f} [{len(events[j]['articles'])}] {events[j]['first'][5:16]} {events[j]['title'][:120]}") for j in near]
