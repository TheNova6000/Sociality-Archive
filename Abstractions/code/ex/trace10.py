"""EX10: causes, and AuToMATo as the gate of EX5's pool (seen afterwards, not a result).   trace10.py"""
import json
L=lambda n: json.load(open(f'results/ex/kaggle-ex{n}.json'))['records']; A={(r['name'],r['seed']):r for r in L(10)}; S=L(6); F=('hdbscan-1pc','gmm-bic','kmeans-sil','own-ground'); B=[r for r in L(10) if r['part']=='bench']
w=[r for r in B if r['ar']<.95]; print('missed',len(w),'| right hills exist, wrong number kept',sorted(r['name'] for r in w if r['told'][0]>=.95),'| hills never right',sorted(r['name'] for r in w if r['told'][0]<.95)); print('said one group',[r['name'] for r in B if r['k']==1])
def pool(r): c=[m for m in F if r['k'][m]>1]; return max(c,key=lambda m:r['dunn'][m]) if c and A[r['name'],r['seed']]['k']>1 else None
print('pool with AuToMATo as gate:',sum(bool(pool(r)) and r['ar'][pool(r)]>=.95 for r in S if r['has_labels']),'of 32; empty',sum(pool(r) is not None for r in S if not r['has_labels']),'of 35')
N={(r['kind'],r['i']):r for r in L(9) if r['part']=='T' and r['n']<2000}; T=[(r,N[r['name'].split('|')[0],int(r['name'].split('|')[1])]) for r in L(10) if r['part']=='thick']
assert all(r['n']==q['n'] for r,q in T); print('same thick sets, with groups:',{m:sum(q['ar'][m]>=.95 for r,q in T if q['ar']) for m in ('hdbscan-1pc','own-strict','own-top2')},'AuToMATo',sum(r['ar']>=.95 for r,q in T if q['ar']),'| without:',{m:sum(q['k'][m]==1 for r,q in T if not q['ar']) for m in ('hdbscan-1pc','own-strict')},'AuToMATo',sum(r['k']==1 for r,q in T if not q['ar']))
