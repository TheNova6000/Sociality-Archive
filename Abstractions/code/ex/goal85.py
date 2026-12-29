"""The owner's goal of 2026-12-23: average 85% over all test sets. Where we stand, and what a classifier that is TOLD the labels reaches on the 9 real sets (a guide to what is possible).   goal85.py"""
import json, numpy as np
from sklearn.metrics import adjusted_rand_score as ar
from sklearn.model_selection import cross_val_predict, StratifiedKFold
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from scipy.optimize import linear_sum_assignment as match
L=lambda n: json.load(open(f'results/ex/kaggle-ex{n}.json'))['records']; F=('hdbscan-1pc','gmm-bic','kmeans-sil','own-ground')
def acc(y,p): y=np.unique(y,return_inverse=True)[1]; p=np.unique(p,return_inverse=True)[1]; C=np.zeros((y.max()+1,p.max()+1)); np.add.at(C,(y,p),1); i,j=match(-C); return C[i,j].sum()/len(y)
B=[r for r in L(6) if r['has_labels']]; S5={r['name']:r for r in L(5) if r['part']==1 and r['has_labels']}
def pick(k,d): c=[m for m in F if k[m]>1]; return None if k['own-ground']==1 or not c else max(c,key=lambda m:d[m])
P={r['name']:(r['ar'][pick(r['k'],r['dunn'])] if pick(r['k'],r['dunn']) else 0.) for r in B}
for n,v in (('pool',list(P.values())),*((m,[r['ar'][m] for r in B]) for m in F),('best answer per set, with labels',[max(r['ar'][m] for m in F) for r in B])): print(f'32 development sets  {n:34s} mean AR {np.mean(v):.3f}  sets at .85 or more {sum(x>=.85 for x in v)}')
print('pool below .85:',{n:round(v,2) for n,v in sorted(P.items(),key=lambda q:q[1]) if v<.85})
import inspect, ex9; print([l.strip()[:200] for l in inspect.getsource(ex9).split('\n') if 'load' in l or 'panel' in l.lower()][:6])
R=[r for r in L(9) if r['part']=='R']; print(R[0].keys())
json.dump({r['kind']:r['y'] for r in R},open('/tmp/x.json','w')) if False else None
for r in R: y=r['y']; print(r['kind'],{m[:7]:(round(r['ar'][m],2),round(acc(y,r['labels'][m]),2) if 'labels' in r else None) for m in F})
