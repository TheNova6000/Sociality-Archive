"""Marks S1 and S2 of card C84, written before any answer.   read115.py"""
import json, sys, numpy as np
import engine as E
M = json.load(open('results/look115/kaggle-step2.json')); T = [open(f'results/look115/reader{i}.txt').read().split() for i in (1, 2)]; g = np.random.default_rng(1); ev = M['events']; L = M['line']
for t in T: assert [len(x) for x in t] == [len(e['answer']) for e in ev] and set(''.join(t)) <= set('kcnx')
def data(t): return [(np.array([i for i, x in enumerate(a) if x != 'x']), np.array([x != 'n' for x in a if x != 'x']), e) for a, e in zip(t, ev)]
def draws(D, n=2000):
    for _ in range(n):
        S = []
        for I, k, e in D: a = np.array(e['article'])[I]; u = np.unique(a); S.append(np.concatenate([np.flatnonzero(a == x) for x in g.choice(u, len(u))]))
        yield S
def bal(D, arm, S): told = np.concatenate([np.array(e['said'][arm])[I][s] >= L[arm] for (I, k, e), s in zip(D, S)]); k = np.concatenate([k[s] for (I, k, e), s in zip(D, S)]); return E.balanced(told, k)
def order(D, arm, S): return np.nanmean([E.auc(np.array(e['said'][arm])[I][s], k[s]) for (I, k, e), s in zip(D, S)])
a, b = (''.join(t) for t in T); both = [(x != 'n', y != 'n') for x, y in zip(a, b) if 'x' not in (x, y)]; p = np.mean([x == y for x, y in both]); m = np.array(both).mean(0); q = m[0] * m[1] + (1 - m[0]) * (1 - m[1]); print(f'two readers: same {p:.0%} of {len(both)}, kappa {(p - q) / (1 - q):.2f}'); s1 = []
for n, t in enumerate(T):
    D = data(t); every = [np.arange(len(I)) for I, _, _ in D]; dr = list(draws(D)); k = np.concatenate([k for _, k, _ in D]); print(f'\nreader {n + 1}: {len(k)} judged, told before {k.mean():.0%}')
    for arm in L: v = bal(D, arm, every); B = [bal(D, arm, s) for s in dr[:1000]]; told = np.concatenate([np.array(e['said'][arm])[I] >= L[arm] for I, _, e in D]); print(f"  {arm:8} balanced {v:.1%} ({np.quantile(B, .025):.0%} to {np.quantile(B, .975):.0%}), told found {told[k].mean():.0%}, new found {(~told[~k]).mean():.0%}, plain {np.mean(told == k):.0%}, order {order(D, arm, every):.3f}"); s1 += [v] if arm == 'ATT' else []
    for x, y in (('ATT', 'NEAR'), ('ALL', 'ONE'), ('ATT', 'ONE'), ('MEANING', 'ATT')): B = [order(D, x, s) - order(D, y, s) for s in dr]; lo, hi = np.nanquantile(B, [.025, .975]); print(f"  S2 {x} against {y}: {order(D, x, every) - order(D, y, every):+.3f} ({lo:+.3f} to {hi:+.3f})", 'better' if lo > 0 else 'worse' if hi < 0 else 'not shown')
    c = [(x, y) for u, e in zip(t, ev) for x, y in zip(u, e['answer'])]; print('  changed: reader', sum(x == 'c' for x, _ in c), 'system', sum(y == 'c' for _, y in c), 'both', sum(x == y == 'c' for x, y in c)); print('  ATT per event', [f"{E.balanced(np.array(e['said']['ATT'])[I] >= L['ATT'], k):.0%}" if 0 < k.sum() < len(k) else '-' for I, k, e in D])
print('\nS1', 'PASSED' if min(s1) >= .70 else 'NOT PASSED', [f'{x:.1%}' for x in s1])
