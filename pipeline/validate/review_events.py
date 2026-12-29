"""Make a review page for event labels and the methods' groups. Open the HTML file in a browser; nothing is sent anywhere.

    python pipeline/validate/review_events.py early   # the early-look articles of 2026-12-22
    python pipeline/validate/review_events.py seen    # the 555 articles used for choosing
    python pipeline/validate/review_events.py final   # the final test labels: no method is run, so nothing is scored

The page shows every labelled event with headline, opening, paper and time, and what each method did with it.
Tick each event right or wrong; "Download corrections" saves a JSON file to give back to the AI.
Also prints scores with 95% ranges from resampling whole events.
"""
import json
import sys
from itertools import combinations

import numpy as np

import compare_miranda
import events
import network
import test_events_final as t
from compare_network import FULL
from scores import pairwise

ROOT = t.ROOT
SETS = {"early": (ROOT / "pipeline/labels/events-early-2026-12-22.json", ROOT / "data/events_pool_early.json"),
        "seen": (t.OLD, ROOT / "data/label_pool.json"),
        "final": (t.NEW, t.POOL)}
BLIND = {"final"}  # sets whose test has not been scored: show labels only, run no method
# Calls the labeller (AI) was unsure about, so a person looks at them first. Article numbers in the pool.
UNSURE = {"early": {
    "one event or several?": [[84, 186, 197, 221, 224, 226], [133, 248], [55, 56, 67], [125, 156], [142, 158],
                              [175, 236], [218, 235], [11, 45], [128, 239, 255]],
    "kept apart, maybe one event?": [[223, 257, 260], [26, 42], [251, 239], [30, 83], [108, 110], [63, 64]]},
    "final": {
    "Warangal murder: Tuesday's arrest of five and the plot kept apart from Monday's custody of the wife": [[281, 302, 338, 342, 356, 365]],
    "Tuesday's cold morning kept apart from Monday's cold": [[296]],
    "US storm moving east joined to the storm that cut power": [[316]],
    "World Test Championship table kept apart from New Zealand's win": [[351]],
    "KTR's 'personal remarks' reply joined to his drugs-party reply, not the drug debate": [[306]],
    "Council drug speeches joined to the Assembly drug debate": [[284, 285, 307]],
    "Congress women MLAs' demand joined to their protest": [[278]],
    "Final voter roll 'to be published' and 'released' joined": [[298, 373]]}}


def methods(rows, tables, hours):
    times = [r["published"] for r in rows]
    return {"old": events.group_online(tables["headline"], times, 0.38),
            "012": network.linked(network.pair_scores([tables[c] for c in FULL], hours, "exp", 48), 0.30),
            "side": network.linked(network.pair_scores([tables[c] for c in ("headline", "text")], hours, "exp", 48), 0.24)}


def ranges(truth, groups, rounds=2000, seed=0):
    """95% ranges by resampling whole events (weights), keeping wrong joins between events."""
    ev = sorted(set(truth))
    at = {e: k for k, e in enumerate(ev)}
    tp = np.zeros(len(ev))
    fp = np.zeros((len(ev), len(ev)))
    true_pairs = np.array([0.0] * len(ev))
    for i, j in combinations(range(len(truth)), 2):
        a, b = at[truth[i]], at[truth[j]]
        same = groups[i] == groups[j]
        if a == b:
            true_pairs[a] += 1
            tp[a] += same
        elif same:
            fp[a, b] += 1
            fp[b, a] += 1
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(rounds):
        w = np.bincount(rng.integers(0, len(ev), len(ev)), minlength=len(ev)).astype(float)
        hit, wrong, real = w @ tp, w @ fp @ w / 2, w @ true_pairs
        p = hit / (hit + wrong) if hit + wrong else 1.0
        r = hit / real if real else 0.0
        out.append((p, r, 2 * p * r / (p + r) if p + r else 0.0))
    out = np.array(out)
    return np.percentile(out, [2.5, 97.5], axis=0), np.mean(out[:, 1] >= 0.5)


def page(name, rows, pool_info, truth, found, scores, labels_split=None):
    labels_split = labels_split or {}
    index = {r["url"]: k for k, r in enumerate(pool_info)}
    arts = [{"n": index.get(r["url"], -1), "url": r["url"], "paper": r["source"], "time": r["published"][5:16].replace("T", " "),
             "title": r["title"], "opening": (pool_info[index[r["url"]]].get("opening") or pool_info[index[r["url"]]].get("excerpt") or "")[:300]
             if r["url"] in index else "", "label": str(truth[k]), "new": labels_split.get(r["url"]) == "final", **{m: str(g[k]) for m, g in found.items()}}
            for k, r in enumerate(rows)]
    data = json.dumps({"set": name, "articles": arts, "scores": scores, "unsure": UNSURE.get(name, {})}, ensure_ascii=False)
    return TEMPLATE.replace("__DATA__", data.replace("</", "<\\/")).replace("__NAME__", name)


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "early"
    label_path, pool_path = SETS[name]
    labels = {r["url"]: r["event"] for r in json.loads(label_path.read_text("utf-8"))}
    pool_info = json.loads(pool_path.read_text("utf-8")) if pool_path.exists() else []
    rows, tables, _, hours = compare_miranda.prepare(labels)
    truth = [labels[r["url"]] for r in rows]
    found = {} if name in BLIND else methods(rows, tables, hours)
    scores = {}
    for m, g in found.items():
        p, r, f = pairwise(truth, g)
        (lo, hi), chance = ranges(truth, g)
        scores[m] = {"P": p, "R": r, "F1": f, "lo": list(lo), "hi": list(hi), "chance_R": chance}
        print(f"{m:5} P {p:.2f} [{lo[0]:.2f}-{hi[0]:.2f}]  R {r:.2f} [{lo[1]:.2f}-{hi[1]:.2f}]  "
              f"F1 {f:.2f} [{lo[2]:.2f}-{hi[2]:.2f}]  share of resamples with R>=0.50: {chance:.2f}")
    out = ROOT / f"data/review/events-{name}.html"
    out.parent.mkdir(exist_ok=True)
    split = {r["url"]: r.get("split") for r in json.loads(label_path.read_text("utf-8"))}
    out.write_text(page(name, rows, pool_info, truth, found, scores, split), encoding="utf-8")
    print("wrote", out)


TEMPLATE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Event review: __NAME__</title>
<style>
:root{--blue:#5aa9e6;--soft:#e8f3fc;--ink:#111;--line:#d6e6f5;--bad:#b3261e;--ok:#1b6e3a}
body{font:14px/1.45 system-ui,sans-serif;margin:0;color:var(--ink);background:#fff}
header{position:sticky;top:0;background:#fff;border-bottom:2px solid var(--blue);padding:10px 18px;z-index:2}
h1{font-size:18px;margin:0 0 6px}main{padding:12px 18px;max-width:1150px}
table.s{border-collapse:collapse;margin:6px 0}table.s td,table.s th{border:1px solid var(--line);padding:3px 8px;text-align:right}
.tabs button,.bar button{border:1px solid var(--blue);background:#fff;padding:4px 10px;margin:2px;border-radius:4px;cursor:pointer}
.tabs button.on{background:var(--blue);color:#fff}
.card{border:1px solid var(--line);border-radius:6px;margin:10px 0;padding:8px 10px}
.card.right{border-left:6px solid var(--ok)}.card.wrong{border-left:6px solid var(--bad)}
.card h3{font-size:14px;margin:0 0 6px;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.tag{font-size:12px;padding:1px 6px;border-radius:10px;background:var(--soft)}.tag.bad{background:#fde7e5;color:var(--bad)}.tag.good{background:#e3f4e9;color:var(--ok)}
.art{display:grid;grid-template-columns:42px 92px 110px 1fr 70px;gap:8px;padding:4px 0;border-top:1px dashed var(--line)}
.art:first-of-type{border-top:0}.art .t{font-weight:600}.art .o{color:#555;font-size:13px}
.g{font-family:monospace;font-size:12px;text-align:center;border-radius:4px;padding:1px 3px}
a{color:#1f6fb2}textarea{width:100%;min-height:30px;font:inherit;margin-top:4px}
.help{background:var(--soft);padding:8px 12px;border-radius:6px;margin:8px 0}
</style></head><body>
<header><h1>Event review: __NAME__ <span id="count" class="tag"></span></h1>
<div class="tabs" id="tabs"></div>
<div class="bar"><label>Method to compare: <select id="method"></select></label>
<button id="dl">Download corrections</button> <input id="q" placeholder="search headlines" size="28"></div></header>
<main><div class="help">Each card is <b>one event as labelled</b> (the answer key). For each card ask: <b>are these all the same happening?</b>
(Same incident, announcement or hearing. A different step in a longer story, or the same kind of news about different people, is a <i>different</i> event.)
Click <b>Right</b> or <b>Wrong</b>; when wrong, write what it should be, e.g. "#45 is a different event" or "join with #260".
The grey box on each article is the group the chosen method put it in: same colour = method joined them.</div>
<div id="scores"></div><div id="list"></div></main>
<script>
const D=__DATA__;const KEY="review-"+D.set;let marks=JSON.parse(localStorage.getItem(KEY)||"{}");
const A=D.articles, M=Object.keys(D.scores);const sel=document.getElementById("method");const BL=!M.length;
M.forEach(m=>sel.add(new Option(m,m)));sel.value=M.includes("012")?"012":M[0];
if(BL){sel.parentElement.style.display="none";document.querySelector(".help").innerHTML=`This is the <b>answer key</b> for the final test. No method has been run yet, so there are no scores here.
Each card is <b>one event</b>: the articles the AI says report the <b>same happening</b> (same incident, announcement or hearing).
A different step in a longer story, or the same kind of news about different people, counts as a <i>different</i> event.
Read the headlines in each card and click <b>Right</b> if they are all the same happening, <b>Wrong</b> if not, and write why in the box
(for example "the leopard article is a different leopard"). Start with <b>AI unsure</b>. Articles marked <span class=tag>new</span> came after the early look.
When done, click <b>Download corrections</b> and give the file to the AI.`}
const byLabel={};A.forEach(a=>(byLabel[a.label]??=[]).push(a));
const unsureOf={};Object.entries(D.unsure).forEach(([why,gs])=>gs.forEach(g=>g.forEach(n=>(unsureOf[n]??=[]).push(BL?why:why+" #"+g.join(", #")))));
const color=s=>{let h=0;for(const c of s)h=(h*31+c.charCodeAt(0))%360;return`hsl(${h} 70% 85%)`};
let s=BL?"":"<table class=s><tr><th>method</th><th>precision</th><th>recall</th><th>F1</th><th>95% range of F1</th><th>resamples with recall ≥ 0.50</th></tr>";
M.forEach(m=>{const x=D.scores[m];s+=`<tr><td style=text-align:left>${m}</td><td>${x.P.toFixed(3)}</td><td>${x.R.toFixed(3)}</td><td>${x.F1.toFixed(3)}</td><td>${x.lo[2].toFixed(2)} to ${x.hi[2].toFixed(2)}</td><td>${(100*x.chance_R).toFixed(0)}%</td></tr>`});
document.getElementById("scores").innerHTML=BL?"":s+"</table>";
const views={"Labelled events (2+ articles)":()=>Object.values(byLabel).filter(g=>g.length>1),
 "AI unsure":()=>{const seen=new Set();return Object.values(byLabel).filter(g=>g.some(a=>unsureOf[a.n]))},
 ...(BL?{"Single articles that are new":()=>Object.values(byLabel).filter(g=>g.length==1&&g[0].new)}:{}),
 "Method joined, label says different":()=>{const m=sel.value,out=[];const byM={};A.forEach(a=>(byM[a[m]]??=[]).push(a));
   Object.values(byM).forEach(g=>{if(new Set(g.map(a=>a.label)).size>1)out.push(g)});return out},
 "Method missed":()=>{const m=sel.value;return Object.values(byLabel).filter(g=>g.length>1&&new Set(g.map(a=>a[m])).size>1)},
 "Single articles":()=>Object.values(byLabel).filter(g=>g.length==1)};
if(BL){delete views["Method joined, label says different"];delete views["Method missed"]}
let view=Object.keys(views)[BL?1:0];const tabs=document.getElementById("tabs");
Object.keys(views).forEach(v=>{const b=document.createElement("button");b.textContent=v;b.onclick=()=>{view=v;draw()};tabs.append(b)});
function key(g){return g.map(a=>a.n).sort((x,y)=>x-y).join("-")}
function draw(){[...tabs.children].forEach(b=>b.classList.toggle("on",b.textContent==view));
 const m=sel.value,q=document.getElementById("q").value.toLowerCase();
 let gs=views[view]().filter(g=>!q||g.some(a=>a.title.toLowerCase().includes(q)));
 gs.sort((a,b)=>a[0].time.localeCompare(b[0].time));
 document.getElementById("count").textContent=gs.length+" cards · "+Object.keys(marks).length+" checked";
 document.getElementById("list").innerHTML=gs.map(g=>{const k=key(g),mk=marks[k]||{};
  const split=new Set(g.map(a=>a[m])).size>1,mixed=new Set(g.map(a=>a.label)).size>1;
  const un=[...new Set(g.flatMap(a=>unsureOf[a.n]||[]))];
  return`<div class="card ${mk.v||""}" data-k="${k}"><h3>${mixed?"Method group (labels differ)":BL?(g.length>1?"One event, "+g.length+" articles":"Alone (its own event)"):"Label event "+g[0].label}
  ${g.length>1&&!mixed?(split?`<span class="tag bad">${m} split it</span>`:`<span class="tag good">${m} joined all</span>`):""}
  ${un.map(u=>`<span class="tag">AI unsure: ${u}</span>`).join("")}
  <span style="margin-left:auto"><button onclick="mark('${k}','right')">Right</button><button onclick="mark('${k}','wrong')">Wrong</button></span></h3>
  ${g.map(a=>`<div class="art"><span>#${a.n}</span><span>${a.time}</span><span>${a.paper}</span>
   <span><a class="t" href="${a.url}" target="_blank" rel="noopener">${esc(a.title)}</a><div class="o">${esc(a.opening)}</div>${mixed?`<span class=tag>label ${a.label}</span>`:""}</span>
   ${BL?(a.new?`<span class="tag">new</span>`:"<span></span>"):`<span class="g" style="background:${color(a[m])}">${m}:${a[m]}</span>`}</div>`).join("")}
  <textarea placeholder="note (what it should be)" onchange="note('${k}',this.value)">${mk.note||""}</textarea></div>`}).join("")}
function esc(s){return s.replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]))}
function save(){localStorage.setItem(KEY,JSON.stringify(marks))}
function mark(k,v){marks[k]={...(marks[k]||{}),v};save();draw()}
function note(k,t){marks[k]={...(marks[k]||{}),note:t};save()}
sel.onchange=draw;document.getElementById("q").oninput=draw;
document.getElementById("dl").onclick=()=>{const b=new Blob([JSON.stringify({set:D.set,marks},null,1)],{type:"application/json"});
 const a=document.createElement("a");a.href=URL.createObjectURL(b);a.download=`review-${D.set}.json`;a.click()};
draw();
</script></body></html>"""

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
