"""Every benchmark set and real set sorted by the component that loses it. Uses labels: for finding errors only.   errormap.py
proposer  = no answer and no tree cut we have is right; number = some tree holds the right groups, but no finished answer has them;
judge     = a finished answer is right and dunn picks another; gate = a finished answer is right and the "no groups" gate says none."""
import json
L=lambda n: json.load(open(f'results/ex/kaggle-ex{n}.json'))['records']; F=('hdbscan-1pc','gmm-bic','kmeans-sil','own-ground')
S5={r['name']:r for r in L(5) if r['part']==1 and r['has_labels']}; T2={r['name']:max(a for a in r['ar'] if a is not None) for r in L(2) if r.get('ar')}; X={r['name']:r for r in L(10) if r['part']=='bench'}; out={}
for r in L(6):
    if not r['has_labels']: continue
    n=r['name']; fin={**{m:r['ar'][m] for m in F},'own-strict':S5[n]['out']['own-strict']['ar'],'automato':X[n]['ar'],'eac':r['ar']['eac']}; tree={'lumbermark':T2[n],'votes':max(r['told'].values()),'hills':X[n]['told'][0]}; c=[m for m in F if r['k'][m]>1]; pick=None if r['k']['own-ground']==1 else max(c,key=lambda m:r['dunn'][m])
    if pick and r['ar'][pick]>=.95: w='solved'
    elif max(r['ar'][m] for m in F)>=.95: w='gate' if pick is None else 'judge'
    elif max(fin.values())>=.95: w='number (another answer of ours is right)'
    elif max(tree.values())>=.95: w='number (only a tree cut is right)'
    else: w='proposer'
    b=max(fin,key=fin.get); t=max(tree,key=tree.get); out.setdefault(w,[]).append((n,r['n'],'k',r['k_true'],'best answer',b,round(fin[b],2),'best cut',t,round(tree[t],2)))
for w,v in sorted(out.items(),key=lambda q:-len(q[1])): print(f'\n{w}: {len(v)}'); [print('  ',*q) for q in v] if w!='solved' else print('  ',[q[0] for q in v])
print('\n9 real sets, best of our answers'); [print('  ',r['kind'],r['n'],r['d'],'true',len(set(r['y'])),{m[:7]:(r['k'][m],round(r['ar'][m],2)) for m in ('hdbscan-1pc','gmm-bic','kmeans-sil','own-ground','own-strict')}) for r in L(9) if r['part']=='R']
