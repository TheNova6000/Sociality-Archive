"""EX18, judging. Card C38, section 6.   ex18.py <0 shapes | 1 tables and drops> <scale> <processors>
A 83 measures, practice on shapes; B + EX17's seven columns; C + step C (three columns); Cs the same with each set given another set's number; BD = B + practice on tables; D = C + tables; E = D + lone, thin, swarm.
Left out: tables one kind at a time, shapes two at a time. A judge never practises on the look-alikes (worlds4.LIKE) of the kind it is tested on. drops is for testing only. 100 trees, all rows. Writes ex18-<0|1>.json."""
import glob, json, os, sys, time
import numpy as np, worlds, worlds3, worlds4
from sklearn.ensemble import ExtraTreesRegressor
TAB, SHAPES = worlds3.TABLES, worlds.FAMILIES; PAIRS = (('gauss', 'dense'), ('many', 'boxes'), ('highdim', 'curves'), ('tails', 'scene'), ('rings', 'warp')); H = ('A', 'B', 'C', 'Cs', 'BD', 'D', 'E'); VIEW = dict(A='old', B='rep', C='num', Cs='mix', BD='rep', D='num', E='num')
def find(p): f = sorted(glob.glob(f'/kaggle/input/**/{p}', recursive=True)) or sorted(glob.glob(os.environ.get('HERE', 'results') + f'/**/*{p}', recursive=True)); assert f, p; return f
def load():
    S, R, N = {}, [], {}
    for t in ('ex15', 'ex16'):
        Z = np.load(find(f'{t}-table.npz')[0]); at = np.r_[0, np.cumsum(Z['rows'])]; F, v, a, h = Z['F'], Z['ar'], Z['names'], Z['hdb']
        for i, s in enumerate(Z['sets']):
            p, f, no, _, _, k = s.split('|')
            if p == 'T' and int(no) < 60: j = slice(at[i], at[i + 1]); S[f, int(no)] = dict(name=f, i=int(no), k=json.loads(k), F=F[j].astype(np.float32), ar=v[j].astype(float), names=a[j].tolist(), hdb=float(h[i]))
    for p in find('ex17-table.npz'):
        Z = np.load(p); at = np.r_[0, np.cumsum(Z['rows'])]; F = Z['F'].astype(np.float32)
        for i, s in enumerate(Z['sets']): _, f, no = s.split('|')[:3]; r = S[f, int(no)]; r['rep'] = np.hstack([r['F'], F[at[i]:at[i + 1]]]); assert len(r['rep']) == len(r['ar'])
    for p in find('ex18m-?.npz'):
        Z = np.load(p); at = np.r_[0, np.cumsum(Z['rows'])]; F, v, a = Z['F'].astype(np.float32), Z['ar'], Z['names']; N.update({(q[0], int(q[1])): int(q[2]) for q in (s.split('|') for s in Z['number'])})
        for i, s in enumerate(Z['sets']): _, f, no, _, k, h = s.split('|'); j = slice(at[i], at[i + 1]); S[f, int(no)] = dict(name=f, i=int(no), k=json.loads(k), F=F[j, :83], rep=F[j], ar=v[j].astype(float), names=a[j].tolist(), hdb=float(h))
    R = sorted([r for q, r in S.items() if q in N and 'rep' in r], key=lambda r: (r['name'], r['i'])); c = np.array([N[r['name'], r['i']] for r in R]); g = np.random.default_rng(18); o = np.arange(len(R))
    for w in (SHAPES, TAB, worlds4.NEW, ('drops',)): q = np.flatnonzero([r['name'] in w for r in R]); o[q] = g.permutation(q)      # another set's number, drawn within the same part, so the numbers are as large as the real ones
    for r, a, b in zip(R, c, c[o]):
        col = lambda s: np.c_[np.full(len(r['ar']), np.log(s)), r['F'][:, 0] - np.log(s), abs(r['F'][:, 0] - np.log(s))].astype(np.float32); r.update(old=r['F'], num=np.hstack([r['rep'], col(a)]), mix=np.hstack([r['rep'], col(b)]), number=int(a))
    return R
def practice(R, h, away):
    """The sets judge h may learn from when the kinds in away are tested."""
    use = set(SHAPES) | (set(TAB) if h in ('BD', 'D', 'E') else set()) | ({f for f in worlds4.NEW if not set(worlds4.LIKE[f]) & set(away)} if h == 'E' else set()); return [r for r in R if r['name'] in use - set(away)]
def fit(L, v, trees): return ExtraTreesRegressor(trees, min_samples_leaf=5, max_features=.4, n_jobs=-1, random_state=0).fit(np.concatenate([r[v] for r in L]), np.concatenate([r['ar'] for r in L]), sample_weight=np.concatenate([np.full(len(r['ar']), 1 / len(r['ar'])) for r in L]))
if __name__ == '__main__':
    half, scale, _ = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]; t0 = time.time(); trees = 100 if scale >= 1 else 10; R = load(); out, used, important = [], {}, {}; print('sets', len(R), f'at {time.time() - t0:.0f} s', flush=True); keep = {}
    for away in PAIRS if half == 0 else [(f,) for f in TAB] + [('drops',)]:
        T = [r for r in R if r['name'] in away]; o = [dict(name=r['name'], i=r['i'], k=r['k'], number=r['number'], hdb=r['hdb'], best=float(max(r['ar']))) for r in T]
        for h in H:
            L = practice(R, h, away); key = h, tuple(sorted({r['name'] for r in L})); m = keep.get(key) or fit(L, VIEW[h], trees); used['+'.join(away) + ' ' + h] = [len(L), sorted(key[1])]
            if half == 1 and h in ('A', 'B', 'C', 'Cs'): keep[key] = m      # these never practise on tables: one judge serves all
            important[h] = [round(float(q), 4) for q in m.feature_importances_[-10:]]
            for r, a in zip(T, o): j = int(m.predict(r[VIEW[h]]).argmax()); a[h] = float(r['ar'][j]); a[h + '_chosen'] = r['names'][j]; a[h + '_groups'] = int(np.exp(float(r['F'][j, 0])) + .5)
            del m
        out += o; print('+'.join(away), len(o), *(f'{h} {np.mean([a[h] for a in o]):.3f}' for h in (*H, 'hdb', 'best')), f'at {time.time() - t0:.0f} s', flush=True); json.dump(dict(half=half, scale=scale, trees=trees, finished=False, records=out, used=used, important=important), open(f'ex18-{half}.json', 'w'))
    json.dump(dict(half=half, scale=scale, trees=trees, finished=True, records=out, used=used, important=important), open(f'ex18-{half}.json', 'w')); print('done', f'{time.time() - t0:.0f} s')
