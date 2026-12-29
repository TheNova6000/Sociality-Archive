import sys,json,sqlite3,glob,numpy as np
sys.path[:0]=['code/news_local']; import news_prepare as N, clean, textdata, pairs_prepare as PP
db=sqlite3.connect(f"file:{(N.MAIN/'data/archive.db').as_posix()}?mode=ro",uri=True); db.row_factory=sqlite3.Row; R={r['url']:r for r in clean.clean([dict(r) for r in db.execute('SELECT * FROM articles')]) if not r['reason']}
F={**textdata.load(set(R)),**textdata.load(set(R),N.CODE.parent/'results/news-text/text.db')}
J=json.load(open('results/look85/'+[f for f in __import__('os').listdir('results/look85') if f.startswith('kaggle') and f.endswith('.json')][0]))['sets']; J95=json.load(open(glob.glob('results/look95/kaggle*.json')[0]))['sets']; J83=json.load(open(glob.glob('results/look83/kaggle*.json')[0]))['sets']
tot={}
for s,(q,key) in PP.SETS.items():
    L=sorted((r for r in json.loads(q.read_text('utf-8')) if r['url'] in R),key=lambda r:R[r['url']]['published']); t=np.array([r['url'] in F and bool(F[r['url']]['words']) for r in L]); y=np.array(J[s]['y']); assert len(y)==len(L); i,j=np.triu_indices(len(y),1); e=y[i]==y[j]; b=t[i]&t[j]; print(s,len(L),'with text',t.sum(),'| true pairs',e.sum(),'both have text',(e&b).sum())
    for a,g in (('LETTERS',J[s]['LETTERS']),('TEXT',J[s]['TEXT']),('PROFILE',J95[s]['PROFILE']),('RULE(look83)',J83[s]['RULE'])):
        g=np.array(g['groups']); p=g[i]==g[j]
        for w,m in (('both text',b),('not both',~b)): c=tot.setdefault((w,a),np.zeros(3)); c+=[(p&e&m).sum(),(p&m).sum(),(e&m).sum()]
for k,c in tot.items(): print('%-10s %-13s P %.3f R %.3f F1 %.3f (true pairs %d)'%(*k,c[0]/c[1],c[0]/c[2],2*c[0]/(c[1]+c[2]),c[2]))
