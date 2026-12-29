"""Loop 5 X42 on Kaggle: 20 Newsgroups (UCI 113, CC BY 4.0) - text with nested labels. 100 posts per group (2000),
headers/footers/quotes removed; TF-IDF (5000 words, sublinear) -> truncated SVD to 50 dims -> unit length -> v1.3.
Levels: 20 groups, and 6 topics (comp, rec, sci, politics, religion, forsale)."""
import sys, time, warnings, numpy as np
from collections import Counter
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
keep = np.array(keep); docs = [D.data[i] for i in keep]; y = D.target[keep]; names = np.array(D.target_names)[y]
topic = np.array(['comp' if n.startswith('comp') else 'rec' if n.startswith('rec') else 'sci' if n.startswith('sci') else
                  'politics' if n.startswith('talk.politics') else 'forsale' if n.startswith('misc') else 'religion' for n in names])
T = TfidfVectorizer(max_features=5000, sublinear_tf=True, stop_words='english', min_df=3).fit_transform(docs)
for dims in (20, 50):
    Z = normalize(TruncatedSVD(dims, random_state=seed).fit_transform(T))
    R = L.find_levels(Z, seed=seed); G = [set(g['items']) for g in R['groups']]
    for nm, lab in (('20 groups', names), ('6 topics', topic)):
        c, k, r, f = E.union_score(G, lab); print(f'SVD {dims}: {nm}: {c}/{k} found, real {r}, false {f}', flush=True)
    for g in R['groups'][:25]:
        print(f'   [{g["size"]} parent {g["parent"]} isl={int(bool(g["island"]))}] ' + ', '.join(f'{k} {v}' for k, v in Counter(names[g["items"]]).most_common(3)), flush=True)
    print(f'  ({time.time() - t0:.0f} s)', flush=True)
