"""look120, the one test on the 12 locked stories. Card C88. Frozen: pull .4, line .10, newest kind."""
import sys; sys.path.insert(0, 'Abstractions/code'); from case_kinds import *
g = np.random.default_rng(1); cutat = lambda t, l: fcluster(tree(t), 1 - l + 1e-9, 'distance')
for r in ('reader1', 'reader2'):
    S = [(f'S{i + 1}', c['titles'], np.array(Rd[r][i])) for i, c in enumerate(C) if c['locked']]; B = [X.likeness(rows(H), A) for _, H, _ in S]; one = [np.zeros(len(c[2]), int) for c in S]; now = [cutat(t, .12) for t in B]; new = [cutat(hinted(t, c[1], .4), .10) for t, c in zip(B, S)]
    print(r); [print(line(n, p, S)) for n, p in (('always one bundle', one), ('NOW: line .12', now), ('NEW: kinds, .4, .10', new))]
    for n, q in (('now', now), ('always one', one)): d = [bcubed([new[i] for i in k], [S[i] for i in k])[0] - bcubed([q[i] for i in k], [S[i] for i in k])[0] for k in (g.integers(0, 12, 12) for _ in range(2000))]; print(f'   B3 new minus {n}: {bcubed(new, S)[0] - bcubed(q, S)[0]:+.3f} ({np.quantile(d, .025):+.3f} to {np.quantile(d, .975):+.3f})')
print(); [print(n, 'true', len(set(y)), 'now', len(set(a)), 'new', len(set(b))) for (n, _, y), a, b in zip(S, now, new)]
