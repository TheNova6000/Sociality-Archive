# C50. Does what we learned about news travel to other data?

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-24 21:05, asked by the owner: "test it on normal bench 32 groups and others to see if the learning can be generalised". Kaggle only after the outside review; review back about 21:10, one reviewer.

## What the review found, and what was done
| Finding | Checked by the session | Done |
|---|---|---|
| The normal benchmark is already answered: average link with the best listed cut, **picked with the labels**, has mean AR .645 on the 32 sets and .599 on the nine tables; the judge .796 and .589 | yes, same figures from EX11's saved table | no run on the 32; one learned cut cannot realistically beat its own best |
| Letters, hours and .24 mean nothing on points; a translated recipe is another method | agreed | dropped; never say "our recipe on the 32 sets" |
| HLGD was used in look82, has ten stories; time alone reaches F1 .585 there | the use in look82: yes; .585 stands in C46 | described only, with a same-day baseline |
| Sister sets leak; k-means to 20 is unfair; scaling differs | not checked one by one | nothing run there |
| The judge offers at most about 55 groups, so it cannot propose 420 | grid seen in `answers.py` | noted for any later work |
| Best new test: Gun Violence Corpus (news, dates, about 2 articles an incident) | repository, CC-BY-4.0, titles, dates, incident numbers seen; counts not seen | **needs the owner's yes** (Rules.md, section 8: downloading a dataset) |

## look86 (plan, before any run)
**What we learned and what it changes:** the lower cut and the fading made the gain together (C45, section 10), but one by one was never run with both. So both ways, with and without fading, each with one cut chosen on the other two sets.
*Part 1, three labelled sets:* RECIPE against WINDOW, ONLINE+FADE, ONLINE, LIVE. *Predictions:* RECIPE minus ONLINE+FADE between -.02 and +.05; minus WINDOW +.01 to +.07; ONLINE+FADE above ONLINE.
*Reading:* `recount_bench.py ... RECIPE`, 98.75% intervals. A part "matters" if the version without it is below with its interval under 0. If ONLINE+FADE is not shown below, the app could keep its one-by-one way: a proposal, not a proof that they are equal.
*Part 2, HLGD, described only:* recipe unchanged (.24, 48 h, headlines). *Prediction:* F1 over all pairs .35 to .60, above LIVE; not above same day told the story.
*Pre-mortem:* weak similarities under .06 are stored as 0, so one by one differs a little from the app; the three sets were used for choosing; HLGD has headlines only and whole days, ten stories.

**Result (2026-12-24 21:10; `results/look86/`)**
*Part 1, three labelled sets (development), one cut chosen on the other two:*
| | Precision | Recall | F1 | against RECIPE (98.75%) |
|---|---|---|---|---|
| **RECIPE** (all at once, fading) | .661 | .625 | **.642** | |
| WINDOW (all at once, no fading) | .628 | .575 | .600 | -.042 (-.092 to +.008) |
| ONLINE+FADE (one by one, fading) | .539 | .518 | .528 | **-.114 (-.185 to -.047)** |
| LIVE (one by one, .38) | .705 | .408 | .517 | **-.126 (-.197 to -.051)** |
| ONLINE (one by one, cut chosen) | .502 | .507 | .504 | **-.138 (-.216 to -.062)** |

*Predictions:* RECIPE minus ONLINE+FADE inside -.02 to +.05: **failed, far larger**. Minus WINDOW: held. ONLINE+FADE above ONLINE: held, by .02.
*Review.* **Reading all articles at once is the part that is shown to matter**, once the cut is low: one by one, an early wrong join pulls in more, and its best cut jumps between sets (.28 to .38). Fading helps on all three sets, not shown. This corrects C45, section 10: "whole window gives nothing" is true only at the old cut. The app cannot keep its one-by-one way and get the gain.

*Part 2, HLGD, described only (1,647 American and world headlines, nothing chosen on it):*
| | Precision | Recall | F1, all pairs | F1, listed pairs | listed pairs, test stories |
|---|---|---|---|---|---|
| **RECIPE unchanged** | .624 | .458 | **.528** | .595 | .594 |
| LIVE | .317 | .409 | .357 | .490 | .467 |
| WINDOW, .24 | .225 | .515 | .314 | .575 | .586 |
| SAME DAY, told the story | .179 | .603 | .276 | .466 | .588 |

Best cut seen with the labels: .20 (F1 .545), so .24 is nearly right there too. Without fading 2,178 pairs join different stories, with it none.
*Predictions:* .35 to .60 and above LIVE: held. Not above same day: failed over all pairs (it is above).
*Limits:* on the listed pairs of the test stories the recipe (.594) is **no better than the date alone** (.588 here, .585 in the paper), and below the trained rule (.671). The listed pairs fall into 59 pieces, not the ten real stories, so the redrawn ranges are too narrow and are not quoted. HLGD was used before (look82). A description, not a clean test.

## EX28: the recipe unchanged on the Gun Violence Corpus (plan 2026-12-24 21:23, before any method ran on it; the owner allowed the download the same evening)
*Seen before the plan (a look at the shape only):* 510 news articles of 2016 and later, each with a date, title and body; 241 incidents of 1 to 4 articles (41 alone), 348 true pairs; one article names two incidents (the more marked one counts). CC-BY-4.0, labelled by people.
*Input as ours:* title and the first 32 words (median of our excerpts), whole days. Rarity from the corpus itself.
*Methods:* RECIPE (.24, 48 h) against LIVE (.38, 72 h), NO TIME, SAME DAY, ALONE. Others of the kind, not told the number of groups: HDBSCAN, k-means and average link with silhouette, Louvain. Told the number: k-means, average link. FULL (whole body) and the best cut with labels are described.
*Bar (the review's suggestion; the owner has set no other):* 95% interval of RECIPE minus LIVE above 0 over redrawn incidents, **and** F1 above SAME DAY and NO TIME. Run once.
*Predictions:* RECIPE F1 .35 to .65, above LIVE; best cut between .18 and .32; first or second among those not told the number.
*Pre-mortem:* one topic, so all articles share words (shooting, police): wrong joins across incidents, and rarity learned on one topic; reports days later are cut off by the fading.

**Result (2026-12-24 21:25): not passed; table and review in the log, EX28.**

### Published scores near this problem (read 2026-12-24)
| Data | System | Score | Like ours? |
|---|---|---|---|
| Gun Violence Corpus, test part (74 articles), **mentions** linked, not articles [2506.01488, tables 4, 5] | GPT-3.5-Turbo; Llama; Held 2021; ACCI 2025; Chen 2025 | B-Cubed .411; .384; .822; .866; .852 | no: harder task inside the text, most trained on the corpus |
| the same, lemma baseline [2011.12249] | simple rules | far below | no |
| Miranda English news, 222 stories [2101.11059, table 1] | words only .864; words and time .917; Miranda .924; Staykovski .944; with an adapted language model .948 | B-Cubed | **same task**, stories of about 39 articles |
| News14, WCEP18, WCEP19 [2612.02360] | untrained windowed threshold .854, .800, .804; USTORY .789, .810, .825; best .899, .861, .877 | B-Cubed | same task, larger stories, sentence model as input |

No published score was found for grouping whole **articles** of this corpus. So a place in a world ranking cannot be read from it; the place among standard methods that we run ourselves can.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| look86, part 1 | whole window and fading, with and without, three sets | without the whole window -.114 (shown), without fading -.042 (not shown) | reading everything at once is the main part |
| look86, part 2 | the recipe unchanged on HLGD, described | F1 .528, live way .357; best cut there .20 | the recipe travels to other news, by this first look |
| **EX28** | the recipe unchanged on the Gun Violence Corpus, once | F1 .499, live way .495: **not passed**; best cut .08; whole body .654 | the numbers .24 and 48 hours belong to our news; article text is what travels best |
