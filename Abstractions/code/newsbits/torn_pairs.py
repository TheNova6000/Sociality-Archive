"""Why do the plainest torn pairs of torn.py stay apart? The app's own likeness between two stories (mean over article pairs), with and without fading.   torn_pairs.py
Word weights come from all articles, headline and excerpt; the opening sentences are not in events.json, so these are near the app's numbers, not equal to them."""
import json, re, html
from datetime import datetime
import numpy as np
import events_live as E, why as W
events = json.loads((W.ROOT / 'data/events.json').read_text(encoding='utf-8'))['events']; A = [(k, a) for k, e in enumerate(events) for a in e['articles']]; clean = lambda s: re.sub('<[^>]+>', ' ', html.unescape(s or ''))
k = np.array([x for x, _ in A]); V = E.three_views([a['title'] for _, a in A], [clean(a['excerpt']) for _, a in A], [''] * len(A)); tk = next(q for q in A[0][1] if 'publish' in q or q in ('time', 'date', 'seen')); h = np.array([datetime.fromisoformat(a[tk]).timestamp() / 3600 for _, a in A])
def find(s): c = [i for i, e in enumerate(events) if s in e['title']]; assert len(c) == 1, (s, len(c)); return c[0]
PAIRS = (('burnt alive in UP house fire', "die in fire at house in UP"), ('launches 4 rapid action police', 'RAPT companies launched'), ("Don't malign Tollywood", "Don't tarnish Telugu"), ('Government eases FDI disclosure', 'India trims compliance'), ("12 rounds fired at fashion designer", "Gang fires 12 shots at designer"), ('Rs 60 lakh life insurance in Manch', 'Phone under wiper'), ('suspected carbon monoxide poisoning at West Bengal', 'toxic gas leak at Durgapur'), ('Japan raises US troop', 'Japan agrees to 57%'), ('Dense fog disrupts Delhi airport', 'Dense fog blankets Delhi'), ('Russia and Ukraine accuse each other of violating Christmas', 'Ukraine and Russia trade blame over violations as Christmas'))
print('joined at .22 | hours apart | words alone | with fading | would join without the time rule')
for a, b in PAIRS:
    i, j = np.flatnonzero(k == find(a)), np.flatnonzero(k == find(b)); s = sum((v[i] @ v[j].T).toarray() for v in V) / 3; d = np.abs(h[i][:, None] - h[j][None]); f = s * np.exp(-d / 48); print(f'{len(i):3}+{len(j):<3} {d.mean():5.0f} h   {s.mean():.2f}   {f.mean():.2f}   {"yes" if s.mean() >= .22 else "no ":4} {a[:45]} / {b[:35]}')
