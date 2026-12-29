"""The timeline page: what was new on which day. Uses the frozen system of card C84 (code/ignore5) unchanged. Reads data only, writes results/timeline.html.
Display only: a bundle opened by an opening sentence is shown inside the bundle of its article's headline."""
import html, json, re, sys, tempfile, os
from collections import Counter
from datetime import datetime
import numpy as np
sys.argv = ['x']; sys.path[:0] = ['code', 'code/ignore5']
import build114 as C, step2 as S, importlib.util
U = [json.load(open('results/look112/units.json', encoding='utf8'))] + json.load(open('results/look113/units.json', encoding='utf8')) + json.load(open('results/look115/units.json', encoding='utf8'))
f = os.path.join(tempfile.mkdtemp(), 'n.py'); C.pack(U, [None] * len(U), f); m = importlib.util.spec_from_file_location('n', f); M = importlib.util.module_from_spec(m); m.loader.exec_module(M); M = M.load(); R = [S.run(d, M['V'], M['soft'], M['centre']) for d in M['events']]
url = {a['title']: a['url'] for a in C.ART}; q = html.escape; T = lambda t: {w for w in C.words(t) if len(w) > 2 or w.isdigit()}; df = Counter(w for a in C.ART for w in T(a['title'])); every = len(C.ART); day = lambda x: f'{datetime.fromisoformat(x):%a %d %b}'
def called(H):
    n = len(H); c = Counter(w for t in H for w in T(t)); top = sorted((w for w in c if c[w] >= .3 * n and np.log(every / df[w]) > 3), key=lambda w: -c[w] / n * np.log(every / df[w]))[:4]; at = {w: np.mean([C.words(t).index(w) for t in H if w in C.words(t)]) for w in top}
    big = lambda w: Counter(x for t in H for x in re.findall(rf'\b{re.escape(w)}\b', t, re.I)).most_common(1)[0][0]; return ', '.join(big(w) for w in sorted(top, key=at.get)) if len(top) > 1 else 'Mixed: these articles share almost nothing'
def mark(t, new): return re.sub(r"[\w’'.-]+", lambda m: f'<b>{q(m[0])}</b>' if set(C.cut(m[0])) & new and not m[0].lower() in C.SMALL else q(m[0]), t)
many = lambda n: f'{n} article' + 's' * (n != 1)
nav, body = [], []
for e, (u, r) in enumerate(zip(U, R)):
    home = {}; seen, new = set(), {}
    for i, x in enumerate(u):
        w = set(C.cut(x['text'])); new[i] = w - seen; seen |= w
        if x['title']: home[x['article']] = i
    to = {}
    for b, o in enumerate(r['opener']): h = home[u[o]['article']]; t = r['bundle'][h]; to[b] = b if u[o]['title'] or t < 0 or t >= b else to[t]
    G = {}; loose = []
    for i, b in enumerate(r['bundle']): (G.setdefault(to[b], []) if b >= 0 else loose).append(i)
    H = [x['text'] for x in u if x['title']]; title = called(H); nav.append(f'<a href="#e{e}">{q(title)}</a>'); n = len(H); body.append(f'<section id="e{e}"><h2>{q(title)}</h2><p class="sum">{n} articles, {day(u[0]["time"])} to {day(u[-1]["time"])}. <strong>{len(G)} pieces of information.</strong></p>'); shown = set()
    for d in sorted({x['time'][:10] for x in u}):
        I = [i for i, x in enumerate(u) if x['time'][:10] == d]; body.append(f'<h3>{day(d)}<span>{many(len({u[i]["article"] for i in I}))}</span></h3>'); back = []
        for b in sorted({k for k, v in G.items() if set(v) & set(I)}, key=lambda b: min(G[b])):
            if b in shown: back.append(b); continue
            shown.add(b); g = G[b]; o = r['opener'][b]; h = o if u[o]['title'] else r['names'][b][0]; A = {u[i]['article'] for i in g}; later = [day(x) for x in sorted({u[i]['time'][:10] for i in g}) if x > d]
            L = ''.join(f'<li>{"<a href=" + chr(34) + q(url.get(u[i]["text"], "")) + chr(34) + ">" + q(u[i]["text"]) + "</a>" if u[i]["title"] and url.get(u[i]["text"], "").startswith("http") else q(u[i]["text"])} <small>{q(u[i]["source"])}, {day(u[i]["time"])}</small></li>' for i in g)
            body.append(f'<div class="b"><p class="name">{mark(u[h]["text"], new[h])}</p><details><summary>{len(A)} article{"s" if len(A) > 1 else ""}{", again on " + ", ".join(later) if later else ""}</summary><ul>{L}</ul></details></div>')
        lo = [i for i in loose if i in I]
        if back or lo: body.append('<details class="again"><summary>Already known, repeated today: ' + many(len({u[i]['article'] for b in back for i in G[b] if i in I} | {u[i]['article'] for i in lo})) + '</summary><ul>' + ''.join(f'<li>{q(u[i]["text"])} <small>{q(u[i]["source"])}</small></li>' for i in sorted([i for b in back for i in G[b] if i in I] + lo)) + '</ul></details>')
    body.append('</section>'); print(f'{n:3} articles {len(u):3} sentences -> {len(G):3} pieces | {title}')
CSS = 'html{scroll-behavior:smooth}body{font:16px/1.55 "Segoe UI",system-ui,sans-serif;color:#111827;background:#fff;margin:0}main{max-width:780px;margin:0 auto;padding:2.5rem 1.25rem 6rem}h1{font-size:2rem;margin:0 0 .4rem}nav{display:flex;flex-wrap:wrap;gap:.5rem;margin:1.4rem 0 1rem}nav a{background:#e8f3fc;color:#111827;text-decoration:none;padding:.3rem .8rem;border-radius:6px}nav a:hover,nav a:focus-visible{background:#cbe4f8}section{padding-top:2.6rem}h2{font-size:1.5rem;margin:0}.sum{margin:.2rem 0 0}h3{font-size:1rem;margin:1.8rem 0 .6rem;padding-bottom:.3rem;border-bottom:2px solid #cbe4f8}h3 span{float:right;font-weight:400;color:#4b5563}.b{background:#f1f8fd;border-radius:8px;padding:.7rem 1rem;margin:.5rem 0}.name{margin:0;font-size:1.05rem}summary{cursor:pointer;color:#374151;font-size:.92rem}ul{margin:.4rem 0 .2rem;padding-left:1.2rem}li{margin:.25rem 0}li a{color:#0b4f82}small{color:#4b5563}.again{margin:.6rem 0 0;padding:.2rem 1rem}'
open('results/timeline.html', 'w', encoding='utf8').write(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>What was new, day by day</title><style>{CSS}</style><main><h1>What was new, day by day</h1><p>Each box is one piece of information, on the day it first appeared. Words the event had not used before are <b>bold</b>. What was already known is folded away, not deleted. The program makes mistakes, and they are left in.</p><nav>{"".join(nav)}</nav>{"".join(body)}</main></html>')
