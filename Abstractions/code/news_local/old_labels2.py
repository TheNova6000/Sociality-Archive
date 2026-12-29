"""The 555 older articles, labelled again by the written rule of fresh_labels2.py (outside review, E79). AI labels. Read in full, all events and all single articles; no method or score was looked at. The main project's file is not changed.   old_labels2.py
Numbers = places in data/label_pool.json."""
import collections, json
from pathlib import Path
JOIN = [[244, 65], [336, 338, 374], [400, 406]]      # the same bulletin; one visit of the deputy chief minister; one portrait
SPLIT = [[53, 136, 138], [402], [381], [205, 444]]      # preparations before the festival; later clues in a murder; arrests after the attack; the farmers' march before the barrier was removed
if __name__ == '__main__':
    A = Path(__file__).resolve().parents[2]; M = A.parent; at = {r['url']: i for i, r in enumerate(json.loads((M / 'data/label_pool.json').read_text('utf-8')))}; L = json.loads((M / 'pipeline/labels/events-2026-12-20.json').read_text('utf-8')); e = {at[r['url']]: r['event'] for r in L}; new = max(e.values()) + 1; count = lambda: (len(set(e.values())), sum(c * (c - 1) // 2 for c in collections.Counter(e.values()).values())); print('before', count())
    for S in SPLIT:
        assert len({e[i] for i in S}) == 1, S
        for i in S: e[i] = new
        new += 1
    for J in JOIN:
        for i in J: e[i] = e[J[-1]]
    print('after', count()); (A / 'results/news-labels/old-555-rule.json').write_text(json.dumps([dict(r, event=e[at[r['url']]]) for r in L], indent=0), encoding='utf-8')
