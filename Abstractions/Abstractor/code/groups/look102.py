"""look102: does a judge of GROUPS beat the judge of pairs? Card C65.   look102.py <0> <scale> <processors>   (Kaggle)
Every set is left out once; pair judge, cut and group judge are learned on the other sets. A learning set gets its pair chances from rules that have not seen it. Writes look102.json: groupings only."""
import base64, io, json, lzma, sys, time, warnings, numpy as np, judge as J
from multiprocessing import get_context
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings('ignore'); COL = ['letters', 'words', 'names', 'numbers', 'glove', 'text', 'lead', 'both', 'paper', 'map']; CUTS = np.round(np.arange(.06, .72, .02), 2); CHANCE = np.round(np.linspace(.04, .8, 39), 3); S = {}; f1 = lambda c: 2 * c[0] / max(c[1] + c[2], 1)
def load(sets):
    for s, N in sets.items():
        n = len(N['y']); i, j = N['i'].astype(int), N['j'].astype(int); o = np.r_[0, np.cumsum(N['len'].astype(int))]; h = N['h'].astype(float); S[s] = dict(n=n, i=i, j=j, C=dict(zip(COL, N['C'].T / 250.)), t=np.exp(-abs(h[i] - h[j]) / 48), h=h, paper=N['paper'].astype(int), words=[N['words'][o[a]:o[a + 1]].astype(int) for a in range(n)], idf=N['idf'].astype(float), kind=N['kind'].astype(int), y=N['y'].astype(int), same=N['y'][i] == N['y'][j]); a = np.bincount(S[s]['y']); S[s]['true'] = int((a * (a - 1) // 2).sum())
def table(s, mapped):
    c, t = S[s]['C'], S[s]['t']; X = [c['letters'], c['letters'] * t, c['words'], c['names'], c['numbers'], c['glove'], c['paper'], t, c['text'], c['lead'], c['lead'] * t, c['both'], c['both'] * c['letters']]
    return np.column_stack(X + ([c['map'], c['map'] * t] if mapped else []))
def rule(names, mapped): return make_pipeline(StandardScaler(), LogisticRegression(C=.1, max_iter=2000)).fit(np.vstack([table(s, mapped) for s in names]), np.concatenate([S[s]['same'] for s in names]))
def chances(learn, test, mapped):
    """honest chances for the learning sets, and for the test set"""
    r = {s: rule([q for q in learn if q != s] or [s], mapped).predict_proba(table(s, mapped))[:, 1] for s in learn}; r[test] = rule(learn, mapped).predict_proba(table(test, mapped))[:, 1]; return r
def tree(s, v): n = S[s]['n']; D = np.ones((n, n), np.float32); D[S[s]['i'], S[s]['j']] = 1 - np.clip(v, 0, 1); D = np.minimum(D, D.T); a, b = np.triu_indices(n, 1); return linkage(D[a, b], 'average')
cut = lambda t, c: np.unique(fcluster(t, 1 - c + 1e-9, 'distance'), return_inverse=True)[1]
def count(s, g): y = S[s]['y']; m = np.zeros((y.max() + 1, g.max() + 1)); np.add.at(m, (y, g), 1); z = m.sum(0); return np.array([(m * (m - 1) / 2).sum(), (z * (z - 1) / 2).sum(), S[s]['true']])
def by_cut(V, learn, test, cuts): T = {s: tree(s, V[s]) for s in V}; c = max(cuts.tolist(), key=lambda c: f1(sum(count(s, cut(T[s], c)) for s in learn))); return cut(T[test], c), c
def pack(s, p): c = S[s]['C']; return dict(S[s], p=p, text=np.where(c['both'] > .5, c['text'], -1.), lead=c['lead'])
ARMS = {'GROUPS': (False, ()), 'GROUPS+MAP': (True, ()), 'no conflict': (False, ('conflict',)), 'no bits': (False, ('bits',)), 'no rival': (False, ('rival',)), 'no core': (False, ('core',)), 'no group clues': (False, ('conflict', 'bits', 'rival', 'core'))}
def one(q):
    test, arm, only, rounds = q; learn = [s for s in S if s != test and (only is None or s in only)]; t0 = time.time()
    if arm in ('RECIPE', 'LEAD'):
        V = {s: S[s]['t'] * (S[s]['C']['letters'] if arm == 'RECIPE' else np.where(S[s]['C']['both'] > .5, (S[s]['C']['letters'] + S[s]['C']['text'] + S[s]['C']['lead']) / 3, (S[s]['C']['letters'] + S[s]['C']['lead']) / 2)) for s in learn + [test]}; g, c = by_cut(V, learn, test, CUTS); return test, arm, only is not None, dict(groups=g.tolist(), cut=c)
    if arm in ('PAIRS', 'PAIRS+MAP'): g, c = by_cut(chances(learn, test, arm != 'PAIRS'), learn, test, CHANCE); return test, arm, only is not None, dict(groups=g.tolist(), cut=c)
    mapped, drop = ARMS[arm]; V = chances(learn, test, mapped); r = J.learn([pack(s, V[s]) for s in learn], J.without(*drop), rounds); out = {str(b): J.climb(pack(test, V[test]), r, bar=b).tolist() for b in ((.35, .5, .65) if arm in ('GROUPS', 'GROUPS+MAP') else (.5,))}; return test, arm, only is not None, dict(groups=out['.5' if '.5' in out else '0.5'], bars=out, weights=r.weights, seconds=time.time() - t0)
if __name__ == '__main__':
    import group_numbers as G
    t0 = time.time(); load({s: np.load(io.BytesIO(base64.b85decode(d))) for s, d in G.DATA.items()}); scale = float(sys.argv[2]); rounds = max(1, int(3 * scale)); OLD = tuple(s for s in S if not s.startswith('learn')); Q = [(s, a, None, rounds) for s in S for a in ('GROUPS', 'GROUPS+MAP', 'no conflict', 'no bits', 'no rival', 'no core', 'no group clues', 'PAIRS', 'PAIRS+MAP', 'LEAD', 'RECIPE')] + [(s, a, OLD, rounds) for s in S for a in ('GROUPS', 'PAIRS')]; out = dict(scale=scale, sets={s: dict(y=S[s]['y'].tolist(), true=S[s]['true'], arms={}) for s in S}); print({s: (S[s]['n'], len(S[s]['i']), S[s]['true']) for s in S}, flush=True)
    with get_context('fork').Pool(int(sys.argv[3])) as p:
        for s, a, old, r in p.imap_unordered(one, Q, chunksize=1): out['sets'][s]['arms'][a + (' (old sets only)' if old else '')] = r; print(s, a, old, round(f1(count(s, np.array(r['groups']))), 3), round(r.get('seconds', 0)), f'{time.time() - t0:.0f} s', flush=True); json.dump(out, open('look102.json', 'w'))
    print('done')
