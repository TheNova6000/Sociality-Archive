"""EX9: where the errors come from, and one combination seen afterwards (not a result).   trace9.py"""
import json, numpy as np
R=json.load(open('results/ex/kaggle-ex9.json'))['records']; T=[r for r in R if r['part']=='T']; H='hdbscan-1pc'; S='own-strict'
for k in ('spirals','waves','frames','bands','far'):
    q=[r for r in T if r['kind']==k]; g=max(r['y'][-1] for r in q)
    f=[max([r['length'][i]/r['length'][i+1] for i in range(len(r['length'])-1)],default=0) for r in q]; print(k,'largest drop between kept splits, 10/50/90%',np.quantile(f,[.1,.5,.9]).round(2),'| own-top2 wrong',sum(r['ar']['own-top2']<.95 for r in q),'of them one level only',sum(r['ar']['own-top2']<.95 and len(r['levels']['2.0'])==1 for r in q))
print('false groups of own-strict',{k:sum(r['k'][S]>1 for r in T if r['kind']==k) for k in sorted({r['kind'] for r in T}) if 'none' in k})
far=[r for r in T if r['kind']=='far']; print('far: dunn of k-means (2 groups), HDBSCAN (3)',np.median([r['dunn']['kmeans-sil'] for r in far]).round(3),np.median([r['dunn'][H] for r in far]).round(3))
ok=lambda r:(r['k'][S]>1 and r['ar'][H]>=.95) if r['y'] else r['k'][S]==1
print('SEEN AFTERWARDS. HDBSCAN 1% only if own-strict finds groups: with groups',sum(ok(r) for r in T if r['y']),'of 100, none',sum(ok(r) for r in T if not r['y']),'of 120; real sets mean AR',np.mean([r['ar'][H] if r['k'][S]>1 else 0 for r in R if r['part']=='R']).round(3))
five={(r['name'],r['seed']):r for r in json.load(open('results/ex/kaggle-ex5.json'))['records'] if r['part']==1}; six=json.load(open('results/ex/kaggle-ex6.json'))['records']; g=lambda r:five[r['name'],r['seed']]['out'][S]['k']>1
print('the same on the 32 sets:',sum(g(r) and r['ar'][H]>=.95 for r in six if r['has_labels']),'| empty of EX5:',sum(g(r) and r['k'][H]>1 for r in six if not r['has_labels']),'of 35 false | lost by the gate:',[r['name'] for r in six if r['has_labels'] and not g(r) and r['ar'][H]>=.95])
