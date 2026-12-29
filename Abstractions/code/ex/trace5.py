"""EX5: where the errors come from (after the result; nothing here is a result).   trace5.py <ex1.json> <ex5.json>"""
import json, sys, math
import numpy as np
from collections import Counter
A,B=(json.load(open(p))['records'] for p in sys.argv[1:3]); one={(r['name'],r['seed']):r for r in A}
def keep(r,strict=False,thin=1.5):
    out=[]
    for e,x in zip(r['edge'],r['sides']):
        ok=[]
        for g,t,c,*p in x:
            q=min(max(round(1/t),1),len(p)); q=1 if 1/t<thin else max(q,2) if thin!=1.5 else q
            b=r['bars'].get(str(q)); ok.append(c>r['bars']['line'] if q==1 else (b['r0']-p[q-1])*math.sqrt(g)>b['z'] and (not strict or c>b['c']))
        if all(ok): out.append(e)
    return out
print('REAL sets lost: dimension (not rounded) and contrast of the two sides of each kept split; line bar')
for r in B:
    if r['part']==1 and r['name'] in ('chainlink','stripes','target','windows','chameleon_t5_8k','isolation'):
        k=set(keep(r)); print(r['name'],'bar line',round(r['bars']['line'],2),'flat c',round(r['bars']['2']['c'],2)); print('   ',[(int(a[0]),int(b[0]),round(1/a[1],2),round(1/b[1],2),round(min(a[2],b[2]),2)) for e,(a,b) in zip(r['edge'],r['sides']) if e in k][:10])
Z=[r for r in B if r['part']==2 and r['ks']]
print('\nLEVELS: kind | right number of kept splits | too few | too many | of those with right number, levels wrong because of the halving rule')
for kind in ('round 1','round 2','round 3','rings 1','rings 2','bars 1','bars 2'):
    q=[r for r in Z if r['kind']==kind]; o=[(r['out']['own-ground'],r['ks']) for r in q]; right=[(g,k) for g,k in o if g['kept']==k[-1]-1]
    print(kind,'|',len(right),'|',sum(g['kept']<k[-1]-1 for g,k in o),'|',sum(g['kept']>k[-1]-1 for g,k in o),'|',sum(not g['exact'] for g,k in right),'| examples',[(k,g['found']) for g,k in o if not g['exact']][:5])
print('\nlength ratio at the coarse true levels and the largest ratio elsewhere, sets with all splits right')
for kind in ('round 2','round 3','bars 2','rings 2'):
    t,f=[],[]
    for r in Z:
        if r['kind']==kind and r['out']['own-ground']['kept']==r['ks'][-1]-1:
            w=sorted((r['tree'][e][2] for e in keep(r)),reverse=True); q=[w[i]/w[i+1] for i in range(len(w)-1)]; t+=[q[k-2] for k in r['ks'][:-1]]; f.append(max([v for i,v in enumerate(q) if i+2 not in r['ks']],default=1))
    print(kind,'true',np.round(np.quantile(t,[.1,.5,.9]),2) if t else None,'largest other',np.round(np.quantile(f,[.1,.5,.9]),2) if f else None,len(f))
print('\nbroken pieces, dimension of the sides',{k:dict(Counter(round(1/s[1]) for r in Z if r['kind']==k for e,x in zip(r['edge'],r['sides']) if e in set(keep(r)) for s in x)) for k in ('rings 2','bars 2')})
F=lambda x: float('inf') if x is None else x; H,G,K='hdbscan-1pc','gmm-bic','kmeans-sil'
def pool(rule):
    won=[];emp=0
    for r in B:
        if r['part']!=1: continue
        a,g=one[r['name'],r['seed']],r['out'][rule]
        if g['k']==1: continue
        if not r['has_labels']: emp+=1; continue
        c=[(F(a['scores'][m]['dunn']),a['ar'][m]) for m in (H,G,K) if a['k'][m]>1]+[(F(g['dunn']),g['ar'])]
        if max(c,key=lambda v:v[0])[1]>=.95: won.append(r['name'])
    return won,emp
base={r['name'] for r in A if r.get('ar') and r['ar'][H]>=.95}
for s in ('own-ground','own-strict'): w,e=pool(s); print('pool with',s,len(w),'empty',e,'lost of H',sorted(base-set(w)),'gained',sorted(set(w)-base))
hit={h:{r['name'] for r in B if r['part']==1 and r['has_labels'] and r['out'][h]['ar']>=.95} for h in ('own-ground','own-strict')}; trio={r['name'] for r in A if r.get('ar') and max(r['ar'][m] for m in (H,G,K))>=.95}; print('ceiling HGK + both',len(trio|hit['own-ground']|hit['own-strict']),'near miss a1 AR',[round(r['out']['own-ground']['ar'],4) for r in B if r.get('name')=='a1'])
