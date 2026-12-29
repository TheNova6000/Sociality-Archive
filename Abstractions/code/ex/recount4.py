"""EX4: judge from the saved file, written apart from ex4.py's report.   recount4.py <ex4.json>
Finds the levels again from the saved strengths and luck bars, then rates with 95% intervals."""
import json, sys
R = json.load(open(sys.argv[1]))['records']; print('sets', len(R), 'errors', [r['kind'] for r in R if 'error' in r]); R = [r for r in R if 'out' in r]
def ci(k, n, z=1.96): p = k / n; c = (p + z * z / 2 / n) / (1 + z * z / n); h = z * (p * (1 - p) / n + z * z / 4 / n / n) ** .5 / (1 + z * z / n); return f'{k}/{n} = {p:.0%} ({c - h:.0%} to {c + h:.0%})'
near = 0
for r in R:
    for m in ('new-tree', 'ward'):
        o = r['out'][m]; again = [k for k in range(2, 31) if all(o['v'][k] > b for b in o['bar'].values())]; near += again != o['found']; r[m] = o['found']
        r[m, 'exact'] = (set(r[m]) == set(r['ks']) and min(o['at_k']) >= .9) if r['ks'] else not r[m]; assert r[m, 'exact'] == o['exact'], r['kind']
print('sets where the 95% bar worked out another way changes the levels:', near, 'of', 2 * len(R)); kinds = sorted({r['kind'] for r in R}); part = lambda f: [r for r in R if f(r['kind'])]
GROUP = {**{k: part(lambda x, k=k: x == k) for k in kinds}, 'ROUND': part(lambda x: x.startswith('round')), 'SHAPES': part(lambda x: x[:4] in ('ring', 'bars')), 'NONE 5 kinds': part(lambda x: x.startswith('none') and x[5:] not in ('curve', 'ring')), 'CURVE, RING': part(lambda x: x in ('none:curve', 'none:ring'))}
for k, q in GROUP.items():
    print(f'\n{k}'); lv = bool(q[0]['ks'])
    for m in ('new-tree', 'ward'):
        s = ci(sum(r[m, 'exact'] for r in q), len(q)); t = ''
        if lv: a = [(x, i, len(r['ks'])) for r in q for i, x in enumerate(r['out'][m]['level'])]; t = f" | each level {ci(sum(x for x, *_ in a), len(a))} coarsest {sum(x for x, i, _ in a if i == 0)}/{len(q)} | held all {ci(sum(min(r['out'][m]['best']) >= .9 for r in q), len(q))} | extra levels in {sum(bool(set(r[m]) - set(r['ks'])) for r in q)}"
        print(f'  {m:9s} exact {s}{t}')
    p = [r['out']['plscan'] for r in q]; print('  plscan   ', f"all levels among the layers {ci(sum(all(x['level']) for x in p), len(p))} | at any size {ci(sum(min(x['best']) >= .9 for x in p), len(p))}" if lv else f"some layer {ci(sum(any(f > 1 for f in x['found']) for x in p), len(p))}", '| layers on average', round(sum(len(x['found']) for x in p) / len(p), 1))
