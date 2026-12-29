"""EX6: where the errors come from (after the result; ceilings use labels).   trace6.py"""
import json
L=lambda n: json.load(open(f'results/ex/kaggle-ex{n}.json'))['records']
R=[r for r in L(6) if r.get('has_labels')]; T={r['name']:r for r in L(2) if r.get('ar')}; S={r['name']:r for r in L(5) if r.get('has_labels')}; F=('hdbscan-1pc','gmm-bic','kmeans-sil','own-ground','eac')
print('eac picked by dunn: scores'); 
for r in R:
    if r['k']['own-ground']>1 and max((m for m in F if r['k'][m]>1),key=r['dunn'].get)=='eac': print(' ',r['name'],{m[:5]:(round(r['dunn'][m],2),round(r['ar'][m],2)) for m in F if r['k'][m]>1},'eac sizes',sorted([r['labels']['eac'].count(i) for i in range(r['k']['eac'])])[::-1])
five={r['name'] for r in R if max(r['ar'][m] for m in F)>=.95}; vs={r['name'] for r in R if r['told']['single']>=.95}; va={r['name'] for r in R if r['told']['average']>=.95}; lt={n for n,r in T.items() if max(a for a in r['ar'] if a is not None)>=.95}; st={n for n,r in S.items() if r['out']['own-strict']['ar']>=.95}
print('CEILINGS five',len(five),'| lumbermark tree best cut',len(lt),'| + votes single',sorted(vs-five-lt),'| + votes average',sorted(va-five-lt),'| own-strict adds to five',sorted(st-five))
print('five + lumbermark',len(five|lt),'+ vote trees',len(five|lt|vs|va),'nobody',sorted({r['name'] for r in R}-five-lt-vs-va-st)); print('vote trees beat the five on',sorted((vs|va)-five))
print('eac says one group',[(r['name'],round(r['told']['single'],2)) for r in R if r['k']['eac']==1])
print('middle wrong though one of five right',[(r['name'],max((m for m in F if r['k'][m]>1),key=r['agree'].get)[:6]) for r in R if r['name'] in five and r['k']['own-ground']>1 and r['ar'][max((m for m in F if r['k'][m]>1),key=r['agree'].get)]<.95])
