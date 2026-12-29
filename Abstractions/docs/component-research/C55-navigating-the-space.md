# C55. Navigating the space: the owner's original plan, and what is known about it

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-24 22:29. Said by the owner on 2026-12-14 (time as position in the vector), 12-21 and 12-22 (arrange data in hyperspace, find the abstractions in it, zoom), 12-23 (navigate the space) and again on 12-24: "take whole front part of llm tokeniser roPE and vectors ... this hyper space navigating it". **Never tested on news before.** Research only, no run.

## The plan in five parts, and who has studied each
| Part of the plan | What is known | Source, how read |
|---|---|---|
| **Vectors hold levels** | From counts of words that occur together, the leading directions (eigenvectors) split **broad branches first, finer ones later**. Shown for idealised trees, confirmed in word2vec, and the same mark in Gemma 2B. "Need not reflect a hierarchy-specific mechanism": it comes from the counts | 2605.23821 (May 2026) [passages] |
| **Concepts are directions** | Concepts as vectors, categories as shapes with corners, hierarchy tied to right angles; checked on 900+ WordNet concepts in Gemma and LLaMA-3 | 2406.01506 [abstract] |
| **Position by rotation, for time** | Rotations with random speeds give **any** well-behaved fading, on average exactly; the error falls fast with the number of dimensions. The speeds are drawn from the Fourier transform of the fading | 2607.26369, propositions 3.1, 3.2 [passages]; timestamps instead of word places: 2609.30576 [abstract] |
| **Navigation = attention = clustering** | Simplified attention moves points like mean shift. They form groups, **stay long** (time grows like e^sharpness), then merge step by step: a staircase | 2512.01868, sections 4, 5 [passages]; 2312.10794, 2410.06833 [abstracts] |
| **Memory** | The attention update is recall from a Hopfield memory with three kinds of resting points: one for **all**, some for a **part**, one for a **single** pattern | 2008.02217 [abstract] |
| **Explainable, without black box** | A transformer layer derived from compression: attention gathers each group, the next step makes it sparse (CRATE); a relative is built layer by layer without backpropagation (ReduNet) | 2311.13110, 2105.10446 [abstracts] |
| **Abstractions inside language models** | Sparse autoencoders split a wide feature into finer ones when given more room; nested ones (Matryoshka) keep wide and narrow side by side; trees of features | 2309.08600, 2503.17547, 2602.11881 [abstracts] |
| Warning | wide features get "absorbed" by their children, so levels found this way are not safe | 2409.14507 [abstract] |

## Two links to what we already have
1. **Our fading is a rotation.** Speeds drawn from a Cauchy distribution with scale 1/48 give e^(-hours/48). Checked with 200,000 speeds: .883, .608, .367, .133 at 6, 24, 48, 96 hours against .882, .607, .368, .135.
2. **Joining the closest pair is navigation at endless sharpness.** At high sharpness everything stands still except the closest pair, which merges; then the next (2512.01868, theorem 6). Our recipe does nearly this (it uses the average of all pairs, not the moved points). So we have used one corner of the owner's idea, at one zoom, without vectors that know meaning.

## What speaks against it on our news
SVD of words: tried twice in the main project, no gain. GloVe: topic, not event (look83). One step towards the neighbours: worse, -.072 (look85). Softer attention brings related events together, and that is the error we fight (62 of 86 wrong pairs are the same story). In the theory everything ends in one group; the levels are resting places on the way. Grouping news at several scales is not new either: Altuncu et al. 2018, 1808.01175 [abstract], 9,000 Vox articles, with Doc2vec and Markov stability.
**So the hope is in the levels, not in a better event score.**

## Draft of the test (to be fixed in writing before any score; waits for the owner)
| Block | How | Neural? |
|---|---|---|
| 1 Tokeniser | pieces learned by joining frequent neighbours (byte pairs) on our 17,000 articles | no |
| 2 Vectors | normalised counts of pieces that occur together, eigenvectors; first directions = broad, all = fine | no |
| 3 Time | rotation with Cauchy speeds; beside it the exact fading, since few dimensions make the rotation noisy | no |
| 4 Navigation | mean-shift steps with sharpness b, from soft to sharp | no |
| 5 Levels | count the groups at every b; long stretches without change = levels | no |

*Question 1, events:* F1 on our three sets against the recipe, one setting chosen on two sets. *Expected:* -.10 to +.02.
*Question 2, levels:* HLGD has events inside ten stories, by people. Agreement of the levels found with events and with stories. **Control: the recipe's own tree, cut at several heights,** because a tree gives levels too. *Expected:* level with it, -.05 to +.10 for stories.
*Counts as a success:* not worse at events and better at stories than the control, with intervals; the owner sets the marks.

## look91 (plan fixed 2026-12-24 22:33, before any score; the owner: "yes go on test it run it")
Built: `code/navigate/pieces.py` (tokeniser, 8,000 joins, 7,564 pieces used), `space.py` (vectors, rotation, navigation, levels). On made-up news with 4 stories and 12 events the zoom finds both, and names both as levels by itself. Rotation with 300 directions misses the exact fading by .03 on average.
**What we learned and what it changes:** neighbours added once did harm (look85), so navigation is judged over all zooms, not one step; the space and the way of moving are tested apart (letters or vectors; tree or navigation).
*Question 1, our three sets:* NAV-LETTERS, TREE-VECTORS, NAV-VECTORS, NAV-ROPE against LETTERS; `recount_bench.py`, 98.75% intervals. "Not worse" = the lower end above -.05.
*Question 2, HLGD:* levels found without labels, at most three (longest stretches where the grouping stays the same, agreement .9 or more), against stories and events; control: the recipe's tree at 36 heights with the same rule. **Bar:** NAV minus TREE for stories, no time, letters space: 95% interval above 0 (`recount91.py`). GloVe vectors and 48 hours are described.
*Predictions:* **X1** NAV-LETTERS minus LETTERS -.08 to +.01. **X2** both vector spaces below letters by .03 to .15. **X3** NAV-ROPE within .04 of NAV-VECTORS. **X4** stories: NAV minus TREE -.05 to +.10.
*Pre-mortem:* real news has no clear gaps, so no long stretch may appear; only ten stories, wide intervals; HLGD was used before (look82, look86); large groups pull small ones in.

**Result, question 1 (2026-12-24 22:48, valid; `results/look91/recount.txt`): navigation in this form fails at events.**
| Three sets | Precision | Recall | F1 | against LETTERS (98.75%) |
|---|---|---|---|---|
| LETTERS (recipe) | .661 | .625 | .642 | |
| TREE-VECTORS | .287 | .484 | .360 | -.282 (-.392 to -.169) |
| NAV-LETTERS | .912 | .144 | .249 | -.393 (-.511 to -.273) |
| NAV-ROPE | .135 | .225 | .169 | -.474 (-.586 to -.353) |
| NAV-VECTORS | .124 | .216 | .157 | -.485 (-.601 to -.349) |

*Predictions:* X1 failed (-.393 against -.08 to +.01). X2 failed, worse than expected. X3 held (.169 and .157).
*Review.* Two things are bad, separately: the vectors (even the tree has .360 on them; every article was **averaged** into one vector, which keeps the topic) and the way of moving. Suspected in the moving, **not tested**: an article attends mostly to itself (the paper forbids that in the sharp limit, 2512.01868, footnote to 5.2); 25 steps are too few when merging takes about e^sharpness; softer attention lets hundreds of strangers pull. The made-up test had clean gaps and showed none of this.
*What it does not say:* nothing was adjusted, climbed or cross-checked ([OWNERS-VISION](../OWNERS-VISION.md), steps 3 to 5), and words were not compared with words.
**Question 2 (levels): below.**

**The owner, about 22:45:** "take vectors of words and a document having all vectors can be ... compared to others on similarity". So: no average; match word with word (Word Mover's Distance, Kusner et al. 2015; late interaction, ColBERT, Khattab and Zaharia 2020; both from memory, to be read before a plan). Explained to the owner, waits for a yes.

**Result, question 2 (2026-12-25 00:04, valid; `results/look91/recount91.txt`, `story-level.txt`): BAR MISSED for navigation; the control finds the stories by itself.**
1,647 headlines, 777 events, ten stories marked by people. Agreement (ARI) of the levels found without labels, best of at most three:
| Space, time | Navigation: stories, events | Normal tree: stories, events |
|---|---|---|
| **letters, no time** | .515, .170 | **.840**, .071 |
| letters, 48 hours | .055, .354 | .288, .307 (best height .545) |
| GloVe averages, no time | .161, .005 | .380, .064 |
| GloVe averages, 48 hours | .145, .429 | .310, .251 (best height .503) |

NAV minus TREE for stories, letters without time (the bar): **-.325 (-.475 to -.064)**. X4 failed. *Navigation with pull only stays rejected.*

**What nobody had asked for:** the **longest steady stretch** of the normal tree on letters without time has 28 groups and agrees with the ten stories at **.840 (.75 to .93 with stories drawn again)**; 94% of the headlines sit in a group of their own story, and the best of all 36 heights reaches only .857. No label was used to find it. The first in rank was also the best of the three.
*Reading:*
- A level **above events** was found by the owner's rule: where the groups stay the same while zooming, there is a level.
- **Time is a second zoom:** without time the tree shows stories, with 48 hours it shows events (.545 at the best height).
*Why this is a clue and not a result:* it was the control, not the claim; HLGD was used before (look82, look86); its ten stories were picked by its makers to be different, so the gaps between them are wide. Our own news showed no resting places (look93, look94), with time in the likeness each time. **The same test without time was never made on our news.**

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| look91, question 2 | levels by zooming in HLGD; navigation against the tree | navigation .515, tree .840 for stories, both found without labels | steady stretches can be real levels; take time out to see stories |
