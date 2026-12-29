"""Beside look65.py: the same sets under our saved judge (practice on shapes only: EX16 'shapes', EX15 'old'). look65b.py <folder>. Card C38, section 4. Asked after the result: a hint, not a finding."""
import sys, json, numpy as np
d = sys.argv[1]; R = np.concatenate([np.load(f'{d}/{q}l65-{a}.npy') for q in ('', 'two/') for a in (0, 1)]); K = ('bent', 'overlap', 'long', 'skewed', 'steps', 'gauss', 'tails', 'many'); recs = lambda f: json.load(open(f'results/ex/kaggle-{f}.json'))['records']
J = {(o['name'], o['i']): o['shapes'] for o in recs('ex16') if o['name'] in K[:5]}; J.update({(o['name'], o['i']): o['old'] for o in recs('ex15') if o['how'] == 'left out'})
j = np.array([J[K[int(r[0])], int(r[1])] for r in R]); g = np.random.default_rng(0)
def say(n, m):
    x = R[m]; q = j[m]; b = g.integers(0, len(x), (4000, len(x))); c = lambda v: f'{v.mean():+.3f} ({np.quantile(v[b].mean(1), .025):+.3f} to {np.quantile(v[b].mean(1), .975):+.3f})'
    print(f'{n:18s} {len(x):3d} | round {x[:, 6].mean():.3f} skew {x[:, 7].mean():.3f} bic {x[:, 8].mean():.3f} judge {q.mean():.3f} better of round and judge {np.maximum(x[:, 6], q).mean():.3f} | round-judge {c(x[:, 6] - q)} | round-bic {c(x[:, 6] - x[:, 8])}')
T = R[:, 0] < 5; h = np.arange(len(R)) >= 80
say('tables, first', T & ~h); say('tables, repaired', T & h); say('shapes, first', ~T & ~h); say('shapes, repaired', ~T & h)
for q in range(5): say(K[q] + ' repaired', (R[:, 0] == q) & h)
