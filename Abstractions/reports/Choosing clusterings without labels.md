# Choosing clusterings without labels

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

Written 2026-12-23 by the session alone, with Firecrawl. The owner's questions: who solved our problem, how, and which simple rules (heuristics) pick a good answer? EX16 was still running; nothing here uses its result.

## The answer in short
1. **Nobody we found has solved it in general.** The best results hold on some kinds of data, or are small on real tables.
2. **The branch that works best is the one we are in:** many methods propose, several measures describe each answer, and a chooser learns on practice sets with known groups.
3. **Practice data must resemble the target.** This is the clearest lesson, and EX16 tests it now.
4. **No single simple rule wins everywhere.** The papers that compare many rules all advise using several together.
5. **We already have most of the good rules.** New for us: a vote over all answers (DISCOTEC), Wemmert-Gancarski, point-biserial, DBCV, and "is there a stable split left inside a group?".

## Who succeeded, and how far
| Paper | How it chooses | Result | Limit |
|---|---|---|---|
| ClustRecNet 2509.25289 | network trained on 34,000 made-up sets picks the method; silhouette or CH picks the number | beats three earlier systems on 20 real tables | mean AR there only **.252** |
| DISCOTEC 2505.04464 | vote: which points do most answers put together? Take the answer closest to that | loses .22 AR against the best answer on shape sets (silhouette .31, CH .27); .10 on UCI tables (silhouette .41, CH .12) | follows many similar wrong answers |
| Akhanli and Hennig 2002.01822 | several measures, each put on one scale by random groupings, then added | one of its two sums worked in every setting | neither worked in all. We built this in EX1 |
| Stadion 2006.08530 | the answer is stable, and no group has a stable split inside | right number on 50 to 56 of 73 sets with k-means | Wemmert-Gancarski, a simple formula, got 53 |
| ELECT 2211.01834 (finding outliers) | learns from pairs of answers; looks for past sets where methods rank alike | as good as the 55th of 297 models | far from the best model |
| MetaOD 2009.10606 (finding outliers) | learns from past sets | 4th best of 302 with similar past data | **58th** without similar past data |

Scores of different papers cannot be compared with each other: other sets, other answers, other measures.

**Against learned choosing:** 2311.05473 (838 medical tables, outliers) found one good default method, or an average of six, at least as good as learned choosing.

## The picking rules
| Rule, in one line | Evidence | Do we have it? |
|---|---|---|
| **Neighbours stay together:** few points have their nearest neighbours in another group | with the number of groups told, mean AR .71 on our benchmark's collection; silhouette .44 (2208.01261) | yes: `cross`, `dunn`. The number of groups was **not** tested there |
| **Silhouette:** close to the own group, far from the next | good on round groups, 2511.05983 has it among the best; fails on rings | yes |
| **Wemmert-Gancarski:** distance to the own centre against the next centre | among the best in two studies (2006.08530, 2511.05983) | no; in look58 |
| **DBCV, point-biserial** | among the best over 16,177 sets (2511.05983); DBCV only middle in 2612.30845 | no |
| **Agreement:** the answer most like all others | DISCOTEC's authors find their vote better | yes: `agree` |
| **Vote** (DISCOTEC) | see above | no; in look58 |
| **Comes back on part of the data** | CARVE 2606.00327: near perfect on rings | built, waits for EX17 |
| **No stable split left inside** | Stadion | no; EX8's "anything left to split?" was close and failed |
| **Eigengap:** jump in the graph's eigenvalues | best mean rank of 50 methods (2612.30845), mostly on Gaussian groups | tried in X90: four times as many false groups as our v1.3. Their version differs a little |
| **HDBSCAN as default** | best on their 11 real sets (2612.30845) | yes; on our nine real sets it is weak (plain accuracy .557, AR .345) |
| **BIC of a mixture** | good in many features (2612.30845) | yes |
| **Add the places of several rules** | about as good as choosing with some labels (2210.01078, outliers over time); helps only if each rule beats chance and they err differently | partly; in look58 |

## What we checked ourselves
`look58.py` runs these rules side by side on 300 fresh made-up sets of 15 kinds. Plan and expectations: card C36, 6d. **Result (2026-12-23 20:59, 216 usable sets, development data):** no rule beats our small learned judge (AR .732). The best simple rule is agreement with one vote per kind of method (.672), then BIC (.645), plain agreement (.603), DISCOTEC's vote (.573), silhouette (.419). Adding a rule to the judge gains at most .002. Full table: card C36, 6d.

## What we will do
1. **EX16 and EX17 stay as planned.** EX16 tests varied practice data, EX17 repeatability.
2. **look58 decides which new rules are worth a place among the judge's measures.** A rule goes on only if it adds to the judge, with an interval above 0, and does so again on fresh sets.
3. **Not first:** a judge that compares pairs. ELECT supports it, but our own look gave +.010 with an interval touching 0.
4. **Not now:** a neural network that chooses. It is outside version 1, and the published one reaches AR .252 on real tables.

## What this does not show
- Most papers were read in passages, not from start to end. Labels per paper: `research_notes/Choosing clusterings without labels/notes.md`.
- Three of the sources are about finding outliers. It is the same choice without labels, but not the same task.
- "Nobody has solved it" means: not found in these searches.
