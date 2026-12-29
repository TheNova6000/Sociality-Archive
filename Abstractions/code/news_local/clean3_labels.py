"""AI labels (events) for clean set 3: 1,324 English articles, all subjects, 2026-12-24 14:00 to 19:00 UTC. Written 2026-12-25 by the session from all headlines and about 60 excerpts, BEFORE any method ran on them. Not checked by the owner.
Rule as before (fresh_labels2.py): one event = one happening, one decision, or one person's one speech; reports, numbers, reactions and the immediate aftermath of the same day belong to it; a later step is its own event; in a long debate each announcement is its own event. New for all subjects: ONE MATCH is one event (toss, records, result); every review, feature, opinion, list or column is its own event; the release of one paper with the minister's briefing on it is one event.
Numbers are those of results/news-clean3/pool.json; every article not named is an event of its own."""
import collections, json
from pathlib import Path
E = '''21 39 135 149 161|12 36 132 884|9 98 672|126 1323|16 43 325 594 936|408 616 717 721 1156|40 196 352 382 424 436 541 548 613 639 671 757 844 962 981 1027 1040 1079 1096 1103 1106 1163 1197 1245
59 85 321 390 619 666 834|115 339 467|137 292|114 337|61 356|7 314 447|110 169|81 376|267 928|131 244|166 218|133 276 559 627 901|157 423 703 866 1203|162 607|204 363|50 538|95 664
193 313 365 440 578 626 744 1034 1159 1310|678 887|489 691 940 1091|593 1236|143 290 645 1204|186 251 329 495 712|590 783|795 1032|942 1077 1212|805 1110|233 573|773 804 955 991 1042 1058 1064
453 454 577 782 992 1295|520 728 1116|589 831 1052|618 732|201 582 842 995 1267|494 694|407 432 1074|653 1095|513 630|417 427|191 225 689|772 856|350 1019|501 514 644 1172|195 521 787|539 677
449 765 822 861 908 1048 1100|629 634 655 683 709 952 1022 1046|662 1041|271 493 749|411 466|498 651|786 871 916|515 533 912|486 661|372 1188|342 939 980|637 846|68 898 1170|319 625|695 968|409 1307|413 581
165 902 1026 1093|1118 1119|380 872 945 1192|345 725|84 526|585 766 919|323 476|532 537|369 656|789 1043|300 1025|192 658 699|886 934|553 611|377 821|475 1059|510 1193|949 1056|1030 1128|425 472|969 1154|92 988
828 1051|488 974|504 896|716 1057|767 1162|768 823|1020 1256|1098 1210|364 580 704 1281|159 330 729 1233|44 592|1068 1279|801 999|1174 1309|660 702|1248 1266|122 972|379 888|555 1231|648 1104|552 1067|931 1139
46 351|102 145|279 551|852 944|209 857|1039 1073|674 838|198 1255|849 864|470 500|91 647 870|406 1247|813 956'''
DOUBTFUL = '43 and 1093 (retirement, wife of the pilot), 726 and 891 (statements in the GST debate), 1126 (minister on intimate images), 408 and 717 (two banks), 407 against 128 (court returns plea), 669 and 941 (truce, analysis), 995 and 1267 (praise for a cabinet decision), 532 and 537, 409 and 1307, 580 with Bethlehem, 68 with 898, 552 and 1067, 747 and 926 (CJI at Tirupati), 398 and 759'
if __name__ == '__main__':
    d = Path(__file__).resolve().parents[2] / 'results/news-clean3'; R = json.loads((d / 'pool.json').read_text('utf-8')); ev = list(range(len(R))); seen = set()
    for g in E.replace('\n', '|').split('|'):
        g = list(map(int, g.split())); assert len(g) > 1 and not seen & set(g), g; seen |= set(g)
        for i in g: ev[i] = g[0]
    old = {r['url']: r['event'] for r in json.load(open(d.parent / 'news-clean2/labels-part1.json'))}; at = {r['url']: i for i, r in enumerate(R)}; both = [u for u in old if u in at]; bad = [(at[a], at[b]) for x, a in enumerate(both) for b in both[:x] if (old[a] == old[b]) != (ev[at[a]] == ev[at[b]])]; print(len(both), 'articles also in part 1; pairs labelled differently', bad)
    n = collections.Counter(ev); p = d / 'labels.json'; assert not p.exists(), 'labels exist'; p.write_text(json.dumps([dict(url=r['url'], event=e) for r, e in zip(R, ev)]), encoding='utf-8'); print(len(R), 'articles', len(n), 'events,', sum(v > 1 for v in n.values()), 'with two or more; true pairs', sum(v * (v - 1) // 2 for v in n.values()), '| largest', n.most_common(4))
