"""Summarise validate_v1 control logs: true groups found, false groups, and no-group sets (one Gaussian + shapes) with a false group."""
import sys, re
for f in sys.argv[1:]:
    T = K = F = sf = n = 0
    for path in f.split(','):
        for l in open(path, encoding='utf-8', errors='ignore'):
            m = re.search(r'with a false group (\d+)/(\d+) \| true found (\d+)/(\d+) \| kept groups real (\d+), false (\d+)', l)
            if not m: continue
            a, b, c, d, e, g = map(int, m.groups())
            if 'shape' in l or 'one Gaussian' in l: sf += a; n += b
            T += c; K += d; F += g
    print(f'{f.split(",")[0].split("/")[-1][:30]:30s} true found {T}/{K}, false groups {F}, no-group sets with a false group {sf}/{n}')
