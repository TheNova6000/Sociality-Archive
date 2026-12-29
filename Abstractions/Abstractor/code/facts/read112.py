"""Reader of look112. Without the owner's answers it shows only K2 and the names, never the system's answers.   read112.py [line of 40 letters]"""
import json, re, sys, numpy as np
from collections import Counter
sys.path.insert(0, '../pipeline/process'); from bundles import words
U = json.load(open('results/look112/units.json', encoding='utf8')); r = json.load(open('results/look112/kaggle-look112.json')); assert len(U) == len(r['answer']) and U[39]['article'] >= 0
print(f"K2: in exchanged copies {r['copies_both']:.1%} of the sentences called known or changed ({'passed' if r['copies_both'] <= .05 else 'NOT PASSED'}); with half alone {r['copies_known']:.1%}")
if len(sys.argv) < 2:
    E = json.load(open('../data/events.json', encoding='utf8'))['events']; N = sum(len(e['articles']) for e in E); W = lambda t: {w for w in words(t) if len(w) > 2 or w.isdigit()}; df = Counter(w for e in E for a in e['articles'] for w in W(a['title'])); E.sort(key=lambda e: -len(e['articles']))
    for e in E[:5]:
        T = [a['title'] for a in e['articles']]; c = Counter(w for t in T for w in W(t)); n = len(T); top = sorted((w for w in c if c[w] >= .3 * n and np.log(N / df[w]) > 3), key=lambda w: -c[w] / n * np.log(N / df[w]))[:5]
        place = {w: np.mean([words(t).index(w) for t in T if w in words(t)]) for w in top}; big = lambda w: Counter(m for t in T for m in re.findall(rf'\b{re.escape(w)}\b', t, re.I)).most_common(1)[0][0]; print('NAME', n, '|', ' '.join(big(w) for w in sorted(top, key=place.get)), '| now:', e['title'][:70])
else:
    a = sys.argv[1].strip(); assert len(a) == 40 and set(a) <= set('kcnx-'); I = [i for i in range(40) if a[i] in 'kcn']; new = lambda x: x == 'n'; s = r['answer']; same = np.mean([new(a[i]) == new(s[i]) for i in I]); base = np.mean([new(a[i]) for i in I]); base = max(base, 1 - base)
    print(f"K1: {len(I)} judged, same {same:.0%}, always the more frequent {base:.0%} -> {'passed' if same >= .75 and same >= base + .10 else 'NOT PASSED'}", Counter((a[i], s[i]) for i in I))
    for n, t in (('half alone', [x >= .5 for x in r['said']]), ('luck alone', r['luck'])): print(f"  described, {n}: {np.mean([(not new(a[i])) == bool(t[i]) for i in I]):.0%}")
    for i in I:
        if new(a[i]) != new(s[i]): print(f"  {i + 1} owner {a[i]}, system {s[i]}, said {r['said'][i]:.2f}: {U[i]['text'][:90]} || {U[r['match'][i]]['text'][:90]}")
