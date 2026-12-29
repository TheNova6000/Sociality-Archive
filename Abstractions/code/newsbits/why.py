"""Why do these articles belong together? Idea I156 (the owner, 2026-12-27). A copy: reads ../data read-only, changes no group, writes one local page.
    why.py            ten real events, picked by a fixed rule, to results/why/ten-events.html (headlines: for the owner's eyes, not for publishing)
    why.py check      made-up articles with a known answer
Every word is a yes or no: is it in the article? pi = its share in the whole archive. An event may have its own habit for a word (beta-binomial, strength A = .3, the value the archive of EX47 chose for itself).
    holds together    bits saved for this word by describing the event as one box instead of article by article     (integration)
    sets apart        bits lost for this word if the event and its nearest neighbour were one box                    (differentiation)
    tie of an article bits saved by describing it with the others instead of alone, all words together; the lowest is the weakest tie"""
import html, json, re, sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np
from scipy.special import gammaln
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, CountVectorizer
from events_live import one
import meaning

ROOT, A = Path(__file__).resolve().parents[3], .3
NEWS = {'fire', 'bill', 'mine', 'cry', 'interest', 'system', 'serious'}                      # the usual list of small words throws these away; in news they carry the matter
SMALL = sorted((ENGLISH_STOP_WORDS - NEWS) | {'say', 'said', 'news', 'read', 'new', 'video', 'watch', 'live', 'update', 'nbsp', 'amp'})
bag = lambda t: ' '.join(one(w) for w in re.findall(r'[a-z0-9]+', t.lower()) if len(w) > 1)


def habit(c, m, pi):
    """log2 P(this word is in exactly these c of m articles), the box has its own habit"""
    a, b = A * pi, A * (1 - pi); return (gammaln(A) - gammaln(A + m) + gammaln(a + c) - gammaln(a) + gammaln(b + m - c) - gammaln(b)) / np.log(2)


def alone(c, m, pi): return c * np.log2(pi) + (m - c) * np.log2(1 - pi)


class Why:
    def __init__(self, texts):
        self.vec = CountVectorizer(stop_words=SMALL, binary=True, token_pattern=r'\S+'); self.X = self.vec.fit_transform([bag(t) for t in texts]).tocsr(); self.words = self.vec.get_feature_names_out(); n = self.X.shape[0]; self.pi = (np.asarray(self.X.sum(0)).ravel() + .5) / (n + 1)

    def count(self, rows): return np.asarray(self.X[rows].sum(0)).ravel()

    def together(self, rows):
        c, m = self.count(rows), len(rows); return habit(c, m, self.pi) - alone(c, m, self.pi)

    def apart(self, rows, others):
        """bits for every word; + the event says it more, - the neighbour does"""
        c, d, m, k = self.count(rows), self.count(others), len(rows), len(others); g = habit(c, m, self.pi) + habit(d, k, self.pi) - habit(c + d, m + k, self.pi); return g, np.sign(c / m - d / k)

    def ties(self, rows):
        c, m = self.count(rows), len(rows); whole = habit(c, m, self.pi).sum(); out = []
        for r in rows: x = self.X[r].toarray().ravel(); out.append(float(whole - habit(c - x, m - 1, self.pi).sum() - alone(x, 1, self.pi).sum()))
        return out

    def phrases(self, bits, rows, texts, top=6, least=1.):
        """the strongest words; words that nearly always stand side by side are shown as one and counted once"""
        order = [i for i in np.argsort(-bits)[:40] if bits[i] > least and getattr(self, 'pi_shown', np.ones(len(self.words), bool))[i]]; same = getattr(self, 'concept', {}); said = [[same.get(w, w) for w in bag(t).split()] for t in texts]; out = []
        for i in order:
            w = self.words[i]; joined = False
            for p in out:
                for new in (p['words'] + [w], [w] + p['words']):
                    n = len(new); side = sum(any(s[k:k + n] == new for k in range(len(s) - n + 1)) for s in said); has = max(sum(w in s for s in said), sum(all(v in s for v in p['words']) for s in said))
                    if has and side >= .6 * has and len(new) <= 3: p['words'] = new; p['bits'] = max(p['bits'], float(bits[i])); joined = True; break
                if joined: break
            if not joined: out.append(dict(words=[w], bits=float(bits[i])))
        real = {}
        for t in texts:
            for w in re.findall(r'[A-Za-z0-9]+', t): real.setdefault(same.get(one(w.lower()), one(w.lower())), Counter())[w] += 1                                      # shown as it stands in the news, not cut
        def show(w):
            """the commonest writing; a concept shows its two commonest different words"""
            if w not in real: return w
            first = real[w].most_common(1)[0][0]; other = next((x for x, _ in real[w].most_common() if one(x.lower()) != one(first.lower()) and x.lower()[:4] != first.lower()[:4]), None) if w in same.values() else None; return f'{first} / {other}' if other else first
        for p in out: p['in'] = sum(all(w in s for w in p['words']) for s in said); p['shown'] = ' '.join(show(w) for w in p['words'])
        return sorted(out, key=lambda p: -p['bits'])[:top]


def pick(events, seed=8411):
    """fixed rule, no choosing by eye: last seven days, at least two papers; 4 events of 4 to 6 articles, 3 of 7 to 15, 3 of more"""
    last = max(e['last'] for e in events if e['last'] <= datetime.now().astimezone().isoformat()); since = (datetime.fromisoformat(last) - timedelta(days=7)).isoformat(); g, out = np.random.default_rng(seed), []
    for lo, hi, k in ((4, 6, 4), (7, 15, 3), (16, 10 ** 6, 3)):
        c = [i for i, e in enumerate(events) if lo <= len(e['articles']) <= hi and since <= e['last'] <= last and e['support']['owners'] > 1]; out += sorted(g.choice(c, min(k, len(c)), replace=False).tolist())
    return out


def main(seed=8411):
    events = json.loads((ROOT / 'data/events.json').read_text(encoding='utf-8'))['events']; import sqlite3
    db = sqlite3.connect(f"file:{(ROOT / 'data/archive.db').as_posix()}?mode=ro", uri=True); excerpt = dict(db.execute('SELECT url, excerpt FROM articles')); texts, box = [], []
    for e in events:
        box.append(range(len(texts), len(texts) + len(e['articles'])))
        for a in e['articles']: texts.append(f"{a.get('title') or e['title']} {re.sub('<[^>]+>', ' ', html.unescape(excerpt.get(a['url']) or ''))}")
    rows_ = [dict(title=a.get('title') or e['title'], excerpt=excerpt.get(a['url']) or '', published=a.get('published') or e['first']) for e in events for a in e['articles']]; archive = meaning.pieces.Archive(rows_, ROOT / 'data/word-vectors.npz'); W = Why(texts); weight = np.log(1 / W.pi); papers = {one(x) for e in events for a in e['articles'] for x in re.split(r'[./]+', a['url'])[1:4] if len(x) > 5}; W.pi_shown = np.array([w not in papers for w in W.words]); chosen, out = pick(events, seed), []; when = [datetime.fromisoformat(e['last']) for e in events]
    for i in chosen:
        rows = list(box[i]); near = [j for j, e in enumerate(events) if j != i and abs((when[j] - when[i]).total_seconds()) < 5 * 86400 and len(e['articles']) > 1]; v = W.count(rows) / len(rows) * weight; best, score = None, 0
        for j in near:
            u = W.count(list(box[j])) / len(box[j]) * weight; s = float(u @ v / np.sqrt((u @ u) * (v @ v) + 1e-9))
            if s > score: best, score = j, s
        t = [texts[r] for r in rows]; other = list(box[best]) if best is not None else []; both = rows + other; words_only = [p['shown'] for p in W.phrases(W.together(rows), rows, t)]
        def torn(T, a, b): g, _ = T.apart(a, b); return round(float(g.sum()), 1)                      # bits that speak for two events; below zero: one matter
        before = torn(W, rows, other) if other else None; L, found = meaning.local(W, both, archive); here, there = list(range(len(rows))), list(range(len(rows), len(both)))
        ties = L.ties(here); weak = int(np.argmin(ties)); r = dict(title=events[i]['title'], articles=len(rows), owners=events[i]['support']['owners'], first=events[i]['first'][:10], last=events[i]['last'][:10], words_only=words_only, together=L.phrases(L.together(here), here, t), concepts=sorted(' / '.join(sorted(c)) for c in found if len({w[:4] for w in c}) > 1), weakest=dict(title=events[i]['articles'][weak].get('title') or '', bits=round(ties[weak], 1), middle=round(float(np.median(ties)), 1)), negative=sum(b < 0 for b in ties))
        if other: g, side = L.apart(here, there); r['neighbour'] = dict(title=events[best]['title'], articles=len(other), likeness=round(score, 2), apart_words=before, apart=torn(L, here, there), here=L.phrases(np.where(side > 0, g, 0), here, t, 3), there=L.phrases(np.where(side < 0, g, 0), there, [texts[k] for k in other], 3))
        out.append(r)
    return out


PAGE = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Why together?</title><style>
:root{{--blue:#cfe6f7;--soft:#eef6fc;--ink:#111820}}*{{box-sizing:border-box}}body{{margin:0;background:#fff;color:var(--ink);font:17px/1.5 Georgia,serif}}main{{max-width:820px;margin:auto;padding:28px 18px 60px}}
h1{{font-size:30px;margin:0 0 6px}}h2{{font-size:21px;line-height:1.3;margin:0 0 4px}}p{{margin:6px 0}}.small{{font:14px/1.45 system-ui,sans-serif}}article{{border-top:2px solid var(--ink);padding:18px 0 14px}}
h3{{font:600 14px system-ui,sans-serif;margin:14px 0 6px}}.row{{display:grid;grid-template-columns:minmax(120px,230px) 1fr 92px;gap:10px;align-items:center;font:15px system-ui,sans-serif;margin:3px 0}}.bar{{background:var(--blue);height:16px;border-radius:3px}}.row span:last-child{{text-align:right}}
.chip{{display:inline-block;background:var(--soft);border:1px solid var(--blue);border-radius:14px;padding:2px 11px;margin:2px 4px 2px 0;font:15px system-ui,sans-serif}}.two{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}.box{{background:var(--soft);padding:12px 14px;border-radius:6px}}.weak{{border:2px solid var(--ink);background:#fff}}
@media(max-width:560px){{.two{{grid-template-columns:1fr}}.row{{grid-template-columns:125px 1fr 66px}}}}</style><main><h1>Why do these articles belong together?</h1>
<p>Ten real events from your archive, picked by a fixed rule and not by eye. Longer bar: the word ties the event together more strongly, in bits. Words of like meaning count as one, by word vectors; names, days, numbers and opposites never do. No group was changed.</p><p class="small">Only for you: the page holds headlines of other papers. Do not publish it.</p>{body}</main></html>"""


def page(out):
    e = html.escape; parts = []
    for r in out:
        most = max((p['bits'] for p in r['together']), default=1); bars = ''.join(f"<div class='row'><span>{e(p['shown'])}</span><div class='bar' style='width:{max(p['bits'] / most * 100, 2):.0f}%'></div><span>{p['in']} of {r['articles']}</span></div>" for p in r['together']); chips = lambda ps: ''.join(f"<span class='chip'>{e(p['shown'])}</span>" for p in ps) or "<span class='small'>nothing clear</span>"
        n = r.get('neighbour'); near = f"<h3>{'These two look like one matter' if n['apart'] < 0 else 'What sets it apart from the event most like it?'}</h3><div class='two'><div class='box'><p class='small'>Said here</p>{chips(n['here'])}</div><div class='box'><p class='small'>Said in: {e(n['title'])} ({n['articles']} articles)</p>{chips(n['there'])}</div></div>" if n else ''
        w = r['weakest']; weak = f"<h3>{'Loosest article: it says much that the others do not. Worth a look, not proof of a mistake' if w['bits'] < 0 else 'Loosest article, but it holds'}</h3><p class='box {'weak' if w['bits'] < 0 else ''}'>{e(w['title'])}<br><span class='small'>{w['bits']} bits; a middle article of this event has {w['middle']}</span></p>"
        same = f"<p class='small'>Counted as one meaning: {e('; '.join(r['concepts'][:8]))}</p>" if r['concepts'] else ''; parts.append(f"<article><h2>{e(r['title'])}</h2><p class='small'>{r['articles']} articles, {r['owners']} papers, {r['first']} to {r['last']}</p><h3>What holds it together?</h3>{bars}{same}{near}{weak}</article>")
    return PAGE.format(body=''.join(parts))


if __name__ == '__main__':
    if sys.argv[1:] == ['check']:
        g = np.random.default_rng(0); common = [f'common{i}' for i in range(60)]; fill = lambda: ' '.join(g.choice(common, 5, replace=False)); noise = [f'{fill()} lone{i}' for i in range(800)]
        fire = [f'warangal godown fire {fill()}' for _ in range(6)]; bail = [f'warangal minister bail {fill()}' for _ in range(6)]; texts = noise + fire + [f'cricket trophy {fill()}'] + bail; W = Why(texts); rows = list(range(800, 807)); other = list(range(807, 813)); t = [texts[r] for r in rows]
        top = W.phrases(W.together(rows), rows, t); assert top[0]['words'] == ['warangal', 'godown', 'fire'] or set(sum((p['words'] for p in top[:3]), [])) >= {'warangal', 'godown', 'fire'}, top
        ties = W.ties(rows); assert int(np.argmin(ties)) == 6 and ties[6] < 0 < min(ties[:6]), ties
        d, side = W.apart(rows, other); here = {W.words[i] for i in np.argsort(-d * (side > 0))[:2]}; there = {W.words[i] for i in np.argsort(-d * (side < 0))[:2]}; assert here == {'godown', 'fire'} and there == {'minister', 'bail'} and 'warangal' not in here | there, (here, there)
        print('why: the right words hold and separate; the shared place does not separate; the stray article is the weakest tie, below zero'); sys.exit()
    out = main(*map(int, sys.argv[1:2])); (ROOT / 'Abstractions/results/why/ten-events.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8'); (ROOT / 'Abstractions/results/why/ten-events.html').write_text(page(out), encoding='utf-8')
    for r in out: print(f"\n{r['title'][:95]}  [{r['articles']} articles, {r['owners']} papers]\n  together:", '; '.join(f"{p['shown']} {p['bits']:.0f} ({p['in']})" for p in r['together']), '\n  one meaning:', ' ; '.join(r['concepts']), f"\n  weakest: {r['weakest']['bits']} (middle {r['weakest']['middle']}), below zero {r['negative']}: {r['weakest']['title'][:90]}"); n = r.get('neighbour'); print(f"  apart from: {n['title'][:80]} ({n['likeness']}, bits for two events: words {n['apart_words']}, meaning {n['apart']}) | here", ', '.join(p['shown'] for p in n['here']), '| there', ', '.join(p['shown'] for p in n['there'])) if n else None
