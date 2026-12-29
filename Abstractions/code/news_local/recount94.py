"""look94 by the plan's bars L1 and L2.   recount94.py     Lowest groups = real groups with no real group inside."""
import json, numpy as np
J = json.load(open('results/look94/kaggle-look94.json'))['sets']; pairs = lambda G, y: (sum(int(y[a] == y[b]) for g in G for i, a in enumerate(g) for b in g[:i]), sum(len(g) * (len(g) - 1) // 2 for g in G)); T = np.zeros(3); one = []; two = []; void = []
for s, S in J.items():
    y = np.array(S['y']); true = int(sum(c * (c - 1) // 2 for c in np.bincount(y))); up = S['up']; print(f'== {s}: {len(y)} articles, {y.max() + 1} events, {true} true pairs'); void += [r['false'] for r in up]
    for i, r in enumerate(up): G = r['groups']; a, b = pairs(G, y); print(f"  rung {i + 1}: {r['items']} items, {len(G)} real groups, articles in them {sum(map(len, G))}, sizes {sorted(map(len, G))[::-1][:12]}, wrong alarms on shuffled news {r['false']:.2f} | pairs that are one event {a}/{b}")
    base = [g for g in up[0]['groups']] if up else []; D = [g for _, g, _ in S['down']]; low = [g for g in base + D if not any(set(d) < set(g) for d in D)]; a, b = pairs(low, y); T += (a, b, true); print(f'  inside rung 1: {len(D)} real groups | lowest groups {len(low)}: precision {a / max(b, 1):.3f} recall {a / true:.3f}'); one.append(len(base) > 0); two.append(len(up) > 1 and len(up[1]['groups']) > 0 or len(D) > 0)
print('all three: lowest groups precision %.3f recall %.3f' % (T[0] / T[1], T[0] / T[2])); ok = np.mean(void) <= .08
print('CHECK shuffled news shows a rung in %.1f%% of copies: %s' % (100 * np.mean(void), 'fine' if ok else 'TOO OFTEN, TEST VOID')); print('L1', 'PASSED' if ok and all(one) and T[0] / T[1] >= .8 else 'NOT PASSED', '| L2', 'PASSED' if ok and sum(two) >= 2 else 'NOT PASSED', '| L3 needs the blind reading')
