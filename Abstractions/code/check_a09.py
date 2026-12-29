"""Independent look at the saved A09 test: recompute some rows here (other machine, other library versions) and recount the totals."""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / 'code/a09'))
if __name__ == '__main__':
    import test as t
    d = json.loads((R / 'results/a09/kaggle-test-9000.json').read_text()); J = t.jobs(9000, 1); assert len(J) == len(d['rows']) == 2760
    pick = [i for i in range(0, 2760, 37) if J[i][2].get('n', 240) < 1000]; bad = [i for i in pick if t.one(J[i])['found'] != d['rows'][i]['found']]
    print('rows recomputed', len(pick), 'different', len(bad), bad)
    for part in ('familiar', 'new', 'hard'):
        for lv in (True, False):
            S = [r for r in d['rows'] if r['part'] == part and ('L' in r) == lv]
            if S: print(part, 'levels' if lv else 'empty', len(S), {m: sum(r['ok'][m] for r in S) for m in S[0]['ok']})
