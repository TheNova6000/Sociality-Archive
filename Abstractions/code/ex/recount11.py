"""EX11 judged a second way: figures rebuilt from the table of all answers, not from the scores noted in the run.   recount11.py <ex11.json> <ex11-table.npz> <plain.json>
(1) each noted choice is looked up in the table by name and its AR and groups compared; (2) the summary by collection and family, 95% intervals by drawing sets again; (3) named gains and losses against EX5's pool and HDBSCAN."""
import json, sys, numpy as np
from collections import defaultdict
J = json.load(open(sys.argv[1])); Z = dict(np.load(sys.argv[2])); at = np.r_[0, np.cumsum(Z['rows'])]; T = {}; col = Z['columns'].tolist()
for i, s in enumerate(Z['sets']): p, name, j, n, d, k = s.split('|'); a, b = at[i], at[i + 1]; T[p, name, int(j)] = dict(n=int(n), names=Z['names'][a:b].tolist(), ar=Z['ar'][a:b], F=Z['F'][a:b], k=k)
R = J['records']; bad = 0
for r in R:
    t = T[r['part'], r['name'], r['i']]; j = t['names'].index(r['chosen']); g = int(round(np.exp(float(t['F'][j, 0])))); bad += abs(t['ar'][j] - r['ar']) > 1e-4 or abs(g - r['groups']) > 1 or abs(t['ar'].max() - r['best']) > 1e-4
    if 'labels' in r: bad += len(set(r['labels'])) != r['groups'] or len(r['labels']) != t['n']
print('sets in table', len(T), 'choices', len(R), 'differences', bad, 'errors', len(J['errors']))
rng = np.random.default_rng(0); PL = json.load(open(sys.argv[3])); PL.update({'B|%s|0' % r['name']: r['ar']['hdbscan-1pc'] for r in json.load(open('results/ex/kaggle-ex6.json'))['records'] if r['has_labels']})      # HDBSCAN 1% from plain.py and EX6
def ci(v): v = np.asarray(v, float); b = rng.choice(v, (4000, len(v))).mean(1); return f'{v.mean():.3f} ({np.quantile(b, .025):.3f} to {np.quantile(b, .975):.3f})'
hd = lambda r: PL.get(f"{r['part']}|{r['name']}|{r['i']}", float('nan'))
def line(t, v): print(f"{t:12s} {len(v):4d} judge {ci([r['ar'] for r in v])} | >=.85 {np.mean([r['ar'] >= .85 for r in v]):.0%} >=.95 {sum(r['ar'] >= .95 for r in v)} | hdbscan {np.mean([hd(r) for r in v]):.3f} sil {np.mean([r['sil'] for r in v]):.3f} dunn {np.mean([r['dunn'] for r in v]):.3f} | ceiling {np.mean([r['best'] for r in v]):.3f}")
L = [r for r in R if r['how'] == 'left out']; print('\nLEFT-OUT FAMILIES (validation)'); line('all', L); fam = defaultdict(list); [fam[r['name']].append(r) for r in L]
for f, v in fam.items(): line(f, v); o = [r for r in v if r['k'] == [1]]; m = [r for r in v if r['k'] != [1]]; print(f"{'':12s} one group: right {sum(r['groups'] == 1 for r in o)} of {len(o)} | several: said one {sum(r['groups'] == 1 for r in m)}, too few {sum(1 < r['groups'] < r['k'][0] for r in m)}, right number {sum(r['groups'] == r['k'][0] for r in m)}, too many {sum(r['groups'] > r['k'][0] for r in m)} of {len(m)}; mean AR {np.mean([r['ar'] for r in m]):.3f}, ceiling {np.mean([r['best'] for r in m]):.3f}")
for p, t in (('B', '32 sets'), ('R', 'real'), ('E', 'empty')): print(); line(t, [r for r in R if r['part'] == p])
print()
for r in sorted((r for r in R if r['part'] in 'BR'), key=lambda r: (r['part'], r['ar'])): print(f"{r['part']} {r['name']:16s} n {r['n']:5d} d {r['d']:2d} true {str(r['k']):8s} said {r['groups']:3d} {r['chosen']:14s} AR {r['ar']:.2f} thought {r['predicted']:.2f} | hdb {hd(r):.2f} ceiling {r['best']:.2f}" + (f" | told the labels: AR {r['told']['forest']:.2f} {r['told']['svm']:.2f}, accuracy {max(r['told']['forest accuracy'], r['told']['svm accuracy']):.2f}" if 'told' in r else ''))
print('empty, groups said:', {r['name'] + str(r['i']): r['groups'] for r in R if r['part'] == 'E' and r['groups'] > 1})
print('most used measures', [(c, round(v, 3)) for v, c in J['important'][:15]])
