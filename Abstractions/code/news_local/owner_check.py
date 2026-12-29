"""40 pairs of articles for the owner to judge, blind: 20 arguable errors (review of 2026-12-25), 20 ordinary pairs drawn at random. The page holds no labels and no system answers; they are in key-do-not-open.json."""
import json, sqlite3, html
from pathlib import Path
import numpy as np
A = Path(__file__).resolve().parents[2]; O = A / 'results/owner-check'; g = np.random.default_rng(40)
WRONG = {'fresh': '50-63', 'learn1': '1079-1461 947-1985 121-1641 942-1056 1147-1734 611-1812 1515-1981 225-1243 942-1063', 'clean3': '268-583 62-194'}
MISSED = {'old': '266-428 58-154', 'mid': '225-327 269-312 84-226 230-300', 'fresh': '280-546 87-225', 'learn1': '468-1895 519-906', 'clean3': '313-744 365-744'}
db = sqlite3.connect(f"file:{(A.parent / 'data/archive.db').as_posix()}?mode=ro", uri=True); db.row_factory = sqlite3.Row
ART = {r['url']: dict(r) for r in db.execute('SELECT url, source, title, excerpt, published FROM articles')}; ART |= {r['url']: r for r in json.loads((A / 'results/news-server/articles-2026-12-24.json').read_text('utf-8')) if r['url'] not in ART}
S = ['old', 'mid', 'fresh', 'learn1', 'clean3']; U = {s: json.loads((A / f'results/base2/{s}-urls.json').read_text('utf-8')) for s in S}; Y = {s: np.load(A / f'results/base2/{s}.npz')['y'] for s in S}; G = np.load(A / 'results/look108/groups.npz')
read = lambda D: [(s, *map(int, p.split('-'))) for s, v in D.items() for p in v.split()]
w, m = read(WRONG), read(MISSED)
for s, i, j in w: assert Y[s][i] != Y[s][j] and G[f'EQUAL|{s}'][i] == G[f'EQUAL|{s}'][j], ('wrong join', s, i, j)
for s, i, j in m: assert Y[s][i] == Y[s][j] and G[f'EQUAL|{s}'][i] != G[f'EQUAL|{s}'][j], ('missed', s, i, j)
pick = [(*w[k], 'arguable') for k in g.choice(len(w), 10, False)] + [(*m[k], 'arguable') for k in g.choice(len(m), 10, False)]; used = {(s, x) for s, i, j, _ in pick for x in (i, j)}; events = set()
for want in (True, False):          # ordinary pairs: 10 of one event, 10 alike but of two events; every article and every event once
    n = 0
    for s in g.permutation(np.repeat(S, 400)):
        z = np.load(A / f'results/base2/{s}.npz') if (s, 'z') not in globals().get('C', {}) else None
        globals().setdefault('C', {}); C = globals()['C']
        if (s, 'z') not in C:
            i, j = np.triu_indices(len(Y[s]), 1); e = (z['letters'] + z['words'] + z['lead']) / 3; C[s, 'z'] = i, j, e
        i, j, e = C[s, 'z']; same = Y[s][i] == Y[s][j]; key = (s, want)
        if key not in C: C[key] = np.flatnonzero(same if want else ~same & (e > .15))
        k = g.choice(C[key]); a, b = int(i[k]), int(j[k]); E = {(s, int(Y[s][a])), (s, int(Y[s][b]))}
        if (s, a) in used or (s, b) in used or E & events: continue
        used |= {(s, a), (s, b)}; events |= E; pick.append((s, a, b, 'ordinary')); n += 1
        if n == 10: break
assert len(pick) == 40; rows, key = [], []
for n, k in enumerate(g.permutation(40)):
    s, i, j, kind = pick[k]; i, j = (i, j) if g.random() < .5 else (j, i); side = []
    for x in (i, j): r = ART[U[s][x]]; side.append(dict(title=r['title'], excerpt=(r['excerpt'] or '')[:300], source=r['source'], time=(r['published'] or '')[:16].replace('T', ' '), url=r['url']))
    rows.append(side); key.append(dict(pair=n + 1, set=s, i=i, j=j, kind=kind, label='same' if Y[s][i] == Y[s][j] else 'different', system='same' if G[f'EQUAL|{s}'][i] == G[f'EQUAL|{s}'][j] else 'different'))
(O / 'key-do-not-open.json').write_text(json.dumps(key, indent=1), encoding='utf-8')
data = json.dumps(rows, ensure_ascii=False).replace('</', '<\\/')
page = '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>40 pairs: same event?</title><style>
body{font:17px/1.5 system-ui,sans-serif;margin:0;background:#fff;color:#111}main{max-width:1000px;margin:auto;padding:20px}h1{font-size:24px;margin:0 0 6px}.two{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:18px 0}@media(max-width:700px){.two{grid-template-columns:1fr}}
.a{background:#eaf4fd;border-radius:10px;padding:16px}.a b{display:block;font-size:19px;margin:4px 0 8px}.s{color:#444;font-size:14px}.k{display:flex;flex-wrap:wrap;gap:10px}button{font:inherit;padding:12px 16px;border:2px solid #111;border-radius:8px;background:#fff;color:#111;cursor:pointer}button.on{background:#111;color:#fff}button:focus-visible{outline:3px solid #4aa3e0}.bar{height:8px;background:#eaf4fd;border-radius:4px;margin:10px 0}.bar i{display:block;height:8px;background:#4aa3e0;border-radius:4px}ul{margin:6px 0 0;padding-left:20px}</style>
<main><h1>Is this the same event?</h1><details open><summary>The four answers</summary><ul><li><b>Same event:</b> both report the same single happening, such as one fire, one match or one court order.</li><li><b>Same story, different event:</b> they belong together, but are two happenings, such as an arrest and later the bail.</li><li><b>Different:</b> two separate things, even if of the same kind.</li><li><b>Not sure:</b> you cannot tell.</li></ul></details>
<div class="bar"><i id="b"></i></div><div class="s" id="n"></div><div class="two" id="p"></div><div class="k" id="k"></div><p class="k"><button id="back">Back</button><button id="next">Next</button><button id="save">Save my answers as a file</button></p><p class="s" id="m" role="status">Keys 1 to 4 choose, arrow keys move. Your answers stay in this browser until you save them.</p></main>
<script>const D=__DATA__,N=['Same event','Same story, different event','Different','Not sure'],V=['same','story','different','unsure'],$=x=>document.getElementById(x);let A={};try{A=JSON.parse(localStorage.getItem('pairs40')||'{}')}catch(e){}let c=0;while(c<39&&A[c+1])c++;
function el(t,x,k){const e=document.createElement(t);e.textContent=x;if(k)e.className=k;return e}
function show(){const d=Object.keys(A).length;$('b').style.width=d/40*100+'%';$('n').textContent='Pair '+(c+1)+' of 40, '+d+' answered';$('p').replaceChildren(...D[c].map(r=>{const a=el('div','','a');a.append(el('span',r.source+', '+r.time+' UTC','s'),el('b',r.title),el('div',r.excerpt||'(no description)'));const l=el('a','open the article','s');if(/^https?:/.test(r.url)){l.href=r.url;l.target='_blank';l.rel='noopener noreferrer';a.append(l)}return a}));$('k').replaceChildren(...N.map((t,i)=>{const b=el('button',(i+1)+'  '+t,A[c+1]===V[i]?'on':'');b.onclick=()=>pick(i);return b}))}
function pick(i){A[c+1]=V[i];try{localStorage.setItem('pairs40',JSON.stringify(A))}catch(e){}if(c<39)c++;else $('m').textContent='Last pair. Now press "Save my answers as a file".';show()}
function go(d){c=Math.min(39,Math.max(0,c+d));show()}$('back').onclick=()=>go(-1);$('next').onclick=()=>go(1);
$('save').onclick=()=>{const u=URL.createObjectURL(new Blob([JSON.stringify(A)],{type:'application/json'})),l=document.createElement('a');l.href=u;l.download='my-40-answers.json';l.click();setTimeout(()=>URL.revokeObjectURL(u),2000);$('m').textContent='Saved '+Object.keys(A).length+' answers to your Downloads folder as my-40-answers.json.'};
document.onkeydown=e=>{if(e.ctrlKey||e.metaKey||e.altKey)return;if('1234'.includes(e.key))pick(+e.key-1);else if(e.key==='ArrowLeft')go(-1);else if(e.key==='ArrowRight')go(1)};show()</script></html>'''.replace('__DATA__', data)
(O / 'check-40-pairs.html').write_text(page, encoding='utf-8')
from collections import Counter; print(Counter((k['kind'], k['label'], k['system']) for k in key), '| empty excerpts', sum(not x['excerpt'] for r in rows for x in r), '| labels in the page:', any(x in page for x in ('arguable', 'ordinary', '"label"')))
