"""EX12: two published transformers on our test sets, run with the authors' own code and weights. Plan: docs/experiment-log-ex.md, EX12.   ex12.py <seed> <scale> <processors>
TabClustPFN (Zhao et al. 2026, CC BY-NC 4.0: used for this test only, nothing copied) and TabK (Bakhtyari et al. 2026, MIT). Runs on Kaggle only; downloads both at fixed versions.
Sets: the 32 development sets, the 9 real sets, the first 20 of each family of EX11 (same draws). scale < 1: 3 + 2 + 1 per family. Writes ex12.json."""
import io, json, os, sys, time, traceback, types, urllib.request, zipfile
import numpy as np
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.metrics import adjusted_rand_score
from sklearn.mixture import GaussianMixture
import answers as Q, battery as A, panel, worlds as W
TC, TK, GD = '5f81dae39ec6fbb4e1978abbb1f89f1da1dcb44a', '35ba5c9aa784dd98281222ae66bc456700142b8d', '1GzZBgVXwOB8y9JM89xa7ln-la6v2sUO3'
REAL = ('iris', 'wine', 'cancer', 'digits', 'seeds', 'glass', 'ecoli', 'yeast', 'penguins'); HOME = '/tmp/papers'
best = lambda labs, p: max(float(adjusted_rand_score(y[y > 0], np.asarray(p)[y > 0])) for y in labs)

def fetch():
    for repo, sha in (('Tianqi-Zhao/TabClustPFN', TC), ('mrbakhtyari/TabK', TK)): zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(f'https://github.com/{repo}/archive/{sha}.zip', timeout=300).read())).extractall(HOME)
    with urllib.request.urlopen(f'https://drive.usercontent.google.com/download?id={GD}&export=download&confirm=t', timeout=600) as r, open(HOME + '/tc.ckpt', 'wb') as f:
        while b := r.read(1 << 22): f.write(b)
    print('checkpoint', os.path.getsize(HOME + '/tc.ckpt'), flush=True)

def tabk():
    p = f'{HOME}/TabK-{TK}/src/tabk'; m = types.ModuleType('tabk'); m.__path__ = [p]; sys.modules['tabk'] = m      # the package without its installer: its __init__ asks for an installed version number
    from tabk.architecture.inference import TabK
    return TabK.from_pretrained()

def tabclust():
    from unittest.mock import MagicMock
    for m in ('rpy2', 'rpy2.robjects', 'rpy2.robjects.packages', 'rpy2.robjects.conversion'): sys.modules[m] = MagicMock()      # R only makes their training data (prior/utils.py, generate_mixsim_params); grouping never calls it
    d = f'{HOME}/TabClustPFN-{TC}'; sys.path.insert(0, d); [sys.modules.pop(k) for k in list(sys.modules) if k.split('.')[0] in ('utils', 'model', 'datasets', 'configs', 'cluster', 'exp', 'prior')]
    import cluster as C; from utils.preprocess import DataPreprocessor; import pandas as pd
    net = C.load_model(HOME + '/tc.ckpt', 'cpu'); print('TabClustPFN: most groups', net.max_classes, 'parameters', sum(p.numel() for p in net.parameters()), flush=True)
    def run(X, k=None): return C.cluster(net, DataPreprocessor(categorical_encoding='label', nan_strategy='zero', normalization='z-norm', remove_zero_variance=True).fit_transform(pd.DataFrame(X)), num_clusters=k)
    return run, net.max_classes

if __name__ == '__main__':
    seed, scale = int(sys.argv[1]), float(sys.argv[2]); full = scale >= 1; t0 = time.time(); os.makedirs(HOME, exist_ok=True); fetch(); os.environ['TORCH_FORCE_WEIGHTS_ONLY_LOAD'] = '1'; import torch      # downloaded weights: tensors only, never code
    if seed >= 9000: raise SystemExit('development only')
    torch.set_num_threads(int(sys.argv[3])); print('python', sys.version.split()[0], 'torch', torch.__version__, flush=True); M = {}
    for n, f in (('tabk', tabk), ('tabclust', tabclust)):
        try: M[n] = f(); print(n, 'ready at', f'{time.time() - t0:.0f} s', flush=True)
        except Exception: print('ERROR loading', n, traceback.format_exc()[-1500:], flush=True)
    jobs = [('T', f, i) for i in range(20 if full else 1) for f in W.FAMILIES] + [('R', b, 0) for b in (REAL if full else REAL[:2])] + [('B', b, 0) for b in (list(A.DEV) if full else list(A.DEV)[:3] + ['isolation'])]; R = []
    for part, name, i in jobs:
        t = time.time(); r = dict(part=part, name=name, i=i)
        try:
            if part == 'T': X, y = W.make(name, np.random.default_rng([seed, i, W.FAMILIES.index(name)])); labs = [y]
            elif part == 'R': X, y = panel.load(name, 8101); y = np.unique(y, return_inverse=True)[1] + 1; labs = [y]
            else: X, labs, _ = A.load(name)
            X = X[:, X.var(0) > 0].astype(float); S = Q.scaled(X); k0 = [len(set(y[y > 0])) for y in labs]; r.update(n=len(X), d=X.shape[1], k=k0, ar={}, said={}, seconds={})
            if 'tabk' in M:
                t1 = time.time(); p = M['tabk'].predict_proba(X); k = int(np.argmax(p)) + 2; r['said']['tabk'] = k; r['tabk_p'] = [round(float(v), 4) for v in p]; r['seconds']['tabk'] = round(time.time() - t1, 2)
                r['ar'].update({'tabk+kmeans': best(labs, KMeans(k, n_init=10, random_state=0).fit_predict(S)), 'tabk+mixture': best(labs, GaussianMixture(k, n_init=3, random_state=0).fit_predict(S)), 'tabk+ward': best(labs, AgglomerativeClustering(k).fit_predict(S))})
            if 'tabclust' in M:
                run, most = M['tabclust']; t1 = time.time(); l, k = run(X); r['ar']['tabclust'] = best(labs, l); r['said']['tabclust'] = int(len(set(l.tolist()))); r['labels'] = np.asarray(l).astype(int).tolist(); r['seconds']['tabclust'] = round(time.time() - t1, 2); v = [best(labs, run(X, k)[0]) for k in k0 if 2 <= k <= most]; r['ar']['tabclust told k'] = max(v) if v else None
        except Exception: r['error'] = traceback.format_exc()[-1500:]
        R.append(r); print(part, name, i, r.get('n'), 'd', r.get('d'), 'true', r.get('k'), 'said', r.get('said'), {a: None if b is None else round(b, 2) for a, b in r.get('ar', {}).items()}, r.get('seconds'), 'ERROR ' + r['error'][-300:] if 'error' in r else '', f'at {time.time() - t0:.0f} s', flush=True)
        json.dump(dict(versions=dict(tabclust=TC, tabk=TK), records=R), open('ex12.json', 'w'))
    for p in 'BRT':
        V = [r for r in R if r['part'] == p and 'ar' in r]
        for m in ('tabclust', 'tabclust told k', 'tabk+kmeans', 'tabk+mixture', 'tabk+ward'): v = [r['ar'][m] for r in V if r['ar'].get(m) is not None]; print(p, m, len(v), 'mean AR %.3f' % np.mean(v) if v else '')
    print('errors', sum('error' in r for r in R))
