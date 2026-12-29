"""EX17's small test: where the gain comes from, by the kind of mistake about the number of groups. Card C36, 6h. No new data."""
import json, numpy as np
R = [o for q in 'ab' for o in json.load(open(f'results/ex17{q}/kaggle-ex17.json'))['records'] if o['how'] != 'other']; TAB = ('bent', 'overlap', 'long', 'skewed', 'steps')
def kind(g, k): return 'one' if g == 1 and k > 1 else 'few' if g < k else 'many' if g > k else 'right'
print(len(R), 'sets')
for n, S in (('shapes', [o for o in R if o['name'] not in TAB]), ('tables', [o for o in R if o['name'] in TAB])):
    k = [o['k'][0] for o in S]; print(n, len(S))
    for j in ('old', 'blank', 'new'):
        c = np.array([kind(o[j + '_groups'], q) for o, q in zip(S, k)]); loss = np.array([o['best'] - o[j] for o in S]); print(f'  {j:6s} AR {np.mean([o[j] for o in S]):.3f} | share', *(f'{h} {np.mean(c == h):.2f}' for h in ('one', 'few', 'many', 'right')), '| loss against best', *(f'{h} {loss[c == h].sum() / len(S):.3f}' for h in ('one', 'few', 'many', 'right')))
    d = np.array([o['new'] - o['old'] for o in S]); print(f'  changed picks {np.mean([o["new_chosen"] != o["old_chosen"] for o in S]):.2f}, better by .05 {np.mean(d > .05):.2f}, worse by .05 {np.mean(d < -.05):.2f}')
for o in sorted(R, key=lambda o: o['new'] - o['old'])[:12]: print('  lost', o['name'], o['i'], 'k', o['k'], f"{o['old']:.2f} ({o['old_groups']}) -> {o['new']:.2f} ({o['new_groups']})", o['old_chosen'], '->', o['new_chosen'])
