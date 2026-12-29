"""Development look (made-up shapes, seeds 0 and 8699 only): why does the jump statistic cut so fine?   tryknob.py"""
import numpy as np, warnings; from sklearn.cluster import KMeans; from sklearn.metrics import adjusted_rand_score as ar; import knob as B
warnings.filterwarnings('ignore'); r = np.random.default_rng(8699)
def blobs(m): return np.concatenate([r.normal(size=(m, 2)) + c for c in ((0, 0), (9, 0), (0, 9))]), np.repeat([0, 1, 2], m)
for m in (100, 400):
    X, y = blobs(m); Z = B.prepared(X)
    for starts in (10, 100):
        if m == 400 and starts == 100: continue
        W = np.array([KMeans(k, n_init=starts, random_state=0).fit(Z).inertia_ for k in range(1, 51)]); j = np.diff(np.r_[0, 1 / (W / (len(Z) * 2))]); o = np.argsort(-j)[:6]; print(f'blobs of {m}, {starts} starts: best K', [(int(i) + 1, round(float(j[i] / j[2]), 2)) for i in o], 'jump relative to K=3')
X, y = blobs(100); Z = B.prepared(X)
for K in (3, 6, 10, 15, 25, 42):
    f = KMeans(K, n_init=10, random_state=0).fit(Z); l, i = B.knob(X, given=(f.labels_, f.cluster_centers_)); print('pieces', K, 'groups', i['groups'], 'AR %.2f' % ar(y, l), 'kappa', i['kappa'], [(k, float('%.2g' % t)) for k, t in i['joins']][:7])
print('\nshapes, pieces given (joining alone)'); t = r.uniform(0, 2 * np.pi, 600); x = r.uniform(0, 12, 600)
S = dict(ring=(np.r_[np.c_[5 * np.cos(t), 5 * np.sin(t)] + r.normal(size=(600, 2)) * .2, r.normal(size=(200, 2)) * .6], np.r_[np.zeros(600), np.ones(200)]), waves=(np.r_[np.c_[x, np.sin(x)], np.c_[x, np.sin(x) + 3]] + r.normal(size=(1200, 2)) * .2, np.repeat([0, 1], 600)), one=(r.normal(size=(600, 2)), np.zeros(600)), flat=(r.uniform(size=(600, 2)), np.zeros(600)))
for n, (X, y) in S.items():
    Z = B.prepared(X)
    for K in (2, 5, 10, 15, 25, 40): f = KMeans(K, n_init=10, random_state=0).fit(Z); l, i = B.knob(X, given=(f.labels_, f.cluster_centers_)); print(f'{n:6s} pieces {K:2d} groups {i["groups"]:2d} AR {ar(y, l):.2f} kappa {i["kappa"]}', i['how'], [(k, float('%.1g' % t)) for k, t in i['joins']][:6])
