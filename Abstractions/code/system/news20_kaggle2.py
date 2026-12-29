"""Loop 5 X51 on Kaggle: 20 Newsgroups again (as X42, SVD 50), sd vs nn scale, scored strictly and softly (purity >= .7,
coverage >= .5) at the 20-group and 6-topic levels."""
import sys, time, warnings, numpy as np
from sklearn.datasets import fetch_20newsgroups
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize
import levels_v1 as L, experiment as E
warnings.filterwarnings('ignore'); seed = int(sys.argv[1]); t0 = time.time()
D = fetch_20newsgroups(subset='all', remove=('headers', 'footers', 'quotes'), data_home='/kaggle/working/skl')
rng = np.random.default_rng(seed); keep = []
for g in range(20):
    i = np.flatnonzero((D.target == g) & np.array([len(t.split()) >= 30 for t in D.data])); keep += list(rng.choice(i, 100, replace=False))
keep = np.array(keep); docs = [D.data[i] for i in keep]; names = np.array(D.target_names)[D.target[keep]]
topic = np.array(['comp' if n.startswith('comp') else 'rec' if n.startswith('rec') else 'sci' if n.startswith('sci') else
                  'politics' if n.startswith('talk.politics') else 'forsale' if n.startswith('misc') else 'religion' for n in names])
T = TfidfVectorizer(max_features=5000, sublinear_tf=True, stop_words='english', min_df=3).fit_transform(docs)
Z = normalize(TruncatedSVD(50, random_state=seed).fit_transform(T))
for sc in ('sd', 'nn'):
    G = [set(g['items']) for g in L.find_levels(Z, seed=seed, scale=sc)['groups']]
    for nm, lab in (('20 groups', names), ('6 topics', topic)):
        c, k, r, f = E.union_score(G, lab); sf, sk, per = E.soft_score(G, lab)
        print(f'{sc}: {nm}: strict {c}/{k} (false {f}) | soft {sf}/{sk}: ' + ', '.join(f'{a} {p:.2f}/{cv:.2f}' for a, (p, cv) in per.items() if cv > 0), flush=True)
    print(f'  {len(G)} groups ({time.time() - t0:.0f} s)', flush=True)
