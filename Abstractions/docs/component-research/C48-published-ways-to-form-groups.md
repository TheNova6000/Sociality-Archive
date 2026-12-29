# C48. Published ways to form groups from pair scores

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-24 19:38. Component: forming groups (errors E80, E81). List and test rule: [methods-from-papers.md](../methods-from-papers.md).

## Sources
| Source | What it says |
|---|---|
| Lauren et al. 2026, 2610.00566 [passages] | eleven ways compared on linkage graphs (joining records of one person): most groups small, as in news. Louvain, Leiden and label propagation among the most accurate; on their hardest set F .93 against .87 for plain chains. Advice: drop weak pairs first |
| Linger and Hajaiej 2020, 2004.08123 [page summary] | news: weighted cosines, graph, Louvain in batches; B-cubed 93.9 |
| Staykovski et al. 2019 [main project's notes] | news: TF-IDF, graph of pairs, Louvain; 94.4 against 92.4 for one by one |
| Main project, deep-dive-miranda.md [own] | "Louvain wasn't tested. It needs the networkx package": Kaggle has it |
| Traag et al. 2011 [known]; Hassanzadeh and Miller 2009 [known]; van Dongen 2000 [known] | the other methods |

## Plan of look84 (before any run)
Same scores for all (letters of headline and excerpt, 48 hours). Eight methods against average link. Resolution 1 for Louvain, expansion and inflation 2 for Markov, as published.
*Predictions:* no method passes; Louvain and Potts within .02 of average link; CLOSURE and MERGE-CENTER worst (chains), below by .03 or more; COMPLETE with higher precision and lower recall.
*Pre-mortem:* modularity is known to join small groups in large graphs, but here the parts are tiny and apart; label propagation and Louvain depend on order (one seed); eight methods on used labels: a pass needs a 99.4% interval.

**Result (2026-12-24 19:42, valid; `results/look84/`; the first sending stopped at its own self-check, which was too strict for CENTER; repaired, no score had been made): none passes, all lie below average link.**
| Method | Precision | Recall | F1 | against average link (99.4%) |
|---|---|---|---|---|
| **AVERAGE** | .661 | .625 | **.642** | |
| COMPLETE | .594 | .640 | .616 | -.026 (-.075 to +.025) |
| POTTS | .667 | .572 | .616 | -.026 (-.067 to +.013) |
| MERGE-CENTER | .623 | .564 | .592 | -.050 (-.118 to +.014) |
| MARKOV | .628 | .547 | .585 | -.057 (-.111 to -.009) |
| CLOSURE | .651 | .526 | .581 | -.061 (-.125 to -.003) |
| LOUVAIN | .651 | .526 | .581 | the same groups as CLOSURE |
| LABELS | .588 | .571 | .579 | -.063 (-.127 to -.006) |
| CENTER | .495 | .507 | .501 | -.141 (-.225 to -.060) |

*Predictions:* none passes: held. Louvain within .02: failed (-.061). Chains worst: partly (CENTER is worst). COMPLETE with higher precision: failed (its best cut is lower).
*Review.* Louvain at resolution 1 never cut a connected part: with hundreds of tiny groups its yardstick, the whole graph, is too coarse. Lauren et al. used resolutions of 150 to 800; then it comes close to POTTS, which was tested. Average link has the steadiest cut (.24 on every set).
*What it means:* forming groups is not our limit. The next batch changes how articles are compared.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| look84 | eight published methods against average link, three sets | all below (.501 to .616 against .642) | average link stays |
