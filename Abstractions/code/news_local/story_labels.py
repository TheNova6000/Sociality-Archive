"""AI labels for STORIES in the fresh set (563 articles, 420 events), written 2026-12-25 before any program for look97 existed. The owner has not checked them.
RULE. One story = events about one concrete matter: the same case, decision, project, dispute, accident, contest, visit or occasion, with its earlier and later steps and the quarrel around it. NOT enough: the same topic (leopards in two districts), place, person, party, kind of crime, a festival or a calendar day (Christmas, Farmers' Day), a newspaper column.
Numbers are the 'strict' events of labels2.json; every event not named is a story of its own. Made from headlines and some excerpts."""
import collections, json
from pathlib import Path
S = dict(
 oocyte='31 46 47 65 145 188 229 414 508 513', voters_sir='5 6 7 8 85 139 149 208 245 377 390 392 438 453 542 557 617', cash_for_vote='11 12', kcr_land='45 135 136 461',
 sports_debate='3 4 131', khelo_games='22 23 24 62 63 579', drought='48 49 50 77 196 436', drugs_2017='18 27 298', leopard_yusufpet='17 449', leopard_vikarabad='89 117 440', land_22a='99 442',
 delhi_visit_metro='39 320 484', cabinet='232 238', slbc_tunnel='55 56', nipah='210 285 589', cab_strike='67 443', delimitation='20 150', numaish='66 488', book_fair='269 396', pv_anniversary='324 520 525 607',
 singur='353 452 561', abvp='70 548', hasina='628 634 640', delhi_fog='337 485 590', chinakuri='256 343', president_visit='228 455 467', red_snooker='80 477', snooker_nationals='137 470', srilanka_t20='2 478',
 ring_road='41 60 572 621', siddipet_couple='44 451', nda_meeting='345 623', assembly_rights='82 84 91')
DOUBTFUL = 'event 13 (arrests: oocyte?), 27 in drugs_2017, 24 and 23 (games or sports debate), 484 (metro visit or cabinet), 136 (KCR land?), 41 in ring_road, 145 in oocyte, assembly_rights as one story'
if __name__ == '__main__':
    d = Path(__file__).resolve().parents[2] / 'results/news-fresh'; L = json.loads((d / 'labels2.json').read_text('utf-8')); ev = {r['strict'] for r in L}; to = {}
    for k, t in S.items():
        for e in map(int, t.split()): assert e in ev and e not in to, (k, e); to[e] = k
    ids = {k: i for i, k in enumerate(dict.fromkeys(to.get(e, f'alone{e}') for e in sorted(ev)))}; out = [dict(url=r['url'], event=r['strict'], story=ids[to.get(r['strict'], f"alone{r['strict']}")]) for r in L]; n = collections.Counter(r['story'] for r in out); m = collections.Counter(r['event'] for r in out); c = lambda q: sum(v * (v - 1) // 2 for v in q.values())
    p = d / 'stories.json'; assert not p.exists(), 'story labels exist'; p.write_text(json.dumps(out), encoding='utf-8'); print(len(out), 'articles', len(m), 'events', len(n), 'stories,', len(S), 'of them with two or more events; true story pairs', c(n), 'of them inside one event', c(m)); print('largest', sorted(((n[ids[k]], k) for k in S), reverse=True)[:6])
