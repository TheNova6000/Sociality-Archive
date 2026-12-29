"""EX7: where the errors come from (after the result; the rule tried at the end is an idea, not a result).   trace7.py"""
import json,numpy as np
from collections import Counter
from sklearn.metrics import adjusted_rand_score as ar
R=[r for r in json.load(open('results/ex/kaggle-ex7.json'))['records']]
right=lambda L,T: len(L)==len(T) and all(ar(a,b)>=.9 for a,b in zip(L,T))
def cause(r):
    o=r['out']['confirmed']
    if not r['truth']: return 'false level'
    if not all(r['held']): return 'a true split was not kept'
    k=len(r['kept'])+1
    if o['by']=='ward': return 'Ward gave only part of the levels'
    return 'extra splits kept' if k>max(r['truth'][-1])+1 else 'kept splits right, jump misplaced'
for p in 'ABC': print(p,Counter(cause(r) for r in R if r['part']==p and not r['out']['confirmed']['exact']))
for k in ('moons 2','mixed 1','mixed 2','even 2','bars 2','rings 2'):
    q=[r for r in R if r['kind']==k and r['n']==600 and all(r['held']) and len(r['truth'])==2 or r['kind']==k=='mixed 1']; t=[];o=[]
    for r in q:
        w=[x[0] for x in r['kept']]; j=max(r['truth'][0])+1; s=[w[i]/w[i+1] for i in range(len(w)-1)]
        if len(r['truth'])==2 and j-2<len(s): t.append(s[j-2]); o.append(max([v for i,v in enumerate(s) if i!=j-2],default=1))
        elif s: o.append(max(s))
    print(k,len(q),'length ratio at the true coarse level',np.quantile(t,[.1,.5,.9]).round(2) if t else '-','largest elsewhere',np.quantile(o,[.1,.5,.9]).round(2) if o else '-')
print('half circle: kept splits',Counter(len(r['kept']) for r in R if r['kind']=='none:half'))
def idea(r):                                              # Ward only if it also reaches the finest grouping of the kept splits
    W=r['out']['ward']['levels']; C=r['out']['confirmed']
    return W if C['by']=='ward' and ar(W[-1],r['finest'])>=.9 else r['out']['splits']['levels']
for p in 'ABC': q=[r for r in R if r['part']==p]; n=[(right(idea(r),r['truth']),r['out']['confirmed']['exact']) for r in q]; print(p,'idea',sum(a for a,_ in n),'confirmed',sum(b for _,b in n),'of',len(q),'+',sum(a and not b for a,b in n),'-',sum(b and not a for a,b in n))
q=[r for r in R if r['kind'] in('moons 1','moons 2','mixed 1','mixed 2')]; print('idea on moons and mixed',Counter((r['kind'],right(idea(r),r['truth'])) for r in q))
