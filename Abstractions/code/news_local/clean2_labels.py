"""AI labels, events and stories, for the second clean set, part 1 (166 articles, 2026-12-24 07:16 to 17:00 UTC). Written 2026-12-25 before any method ran on them and before the stopping rule for the clean test was settled. Not checked by the owner.
Rules as before: events, fresh_labels2.py; stories, story_labels.py. Numbers are the article numbers of pool.json."""
import json
from pathlib import Path
EVENTS = ['35 38 42 43 48 50 66 77 80 94 145 163', '16 24 139 155', '5 21 65', '59 68 74 88 93 152', '10 22 89', '61 82 90 148 157', '20 39', '15 73', '27 28 135', '29 156', '60 84', '56 67 136', '96 104', '91 142', '87 97 108 147', '85 120', '133 134', '140 151', '99 146', '51 149']
STORIES = dict(oocyte='56 70 107', metro='16 53', nipah='91 103 153', abvp='143 160')          # one article of every event that belongs together
DOUBTFUL = '33 (delimitation and metro in one speech), 50 (highway and railways), 82 and 89 (road deaths, same yearly report?), 140 and 151, 153, 70 (opinion), 68 as part of the Goyal meeting'
if __name__ == '__main__':
    d = Path(__file__).resolve().parents[2] / 'results/news-clean2'; R = json.loads((d / 'pool.json').read_text('utf-8')); ev = list(range(len(R)))
    for g in EVENTS:
        g = list(map(int, g.split()))
        for i in g: assert ev[i] == i; ev[i] = g[0] if i != g[0] else i
    st = ev[:]
    for g in STORIES.values():
        g = [ev[int(i)] for i in g.split()]; assert len(set(g)) == len(g)
        for i in range(len(R)):
            if ev[i] in g: st[i] = min(g)
    p = d / 'labels-part1.json'; assert not p.exists(), 'labels exist'; p.write_text(json.dumps([dict(url=r['url'], event=e, story=s) for r, e, s in zip(R, ev, st)]), encoding='utf-8'); c = lambda v: sum(v.count(a) * (v.count(a) - 1) // 2 for a in set(v)); print(len(R), 'articles', len(set(ev)), 'events', c(ev), 'true pairs |', len(set(st)), 'stories', c(st), 'true pairs')
