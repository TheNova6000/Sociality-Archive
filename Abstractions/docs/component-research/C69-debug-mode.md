# C69. Debug mode: the system taken apart into modules

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25. The owner: *"lets do a debug mode where we divide whole system into modules and run them to see where the structure is going wrong does the model even have a good higher answer inside the system and how r we missing it like maybe small integration thing can also be a issue"*. Two helper agents develop, the session researches and joins.

## Sources [abstracts]
| Source | Finding | For us |
|---|---|---|
| Nushi and others, 1611.08309 | in a chain of parts errors spread, grow or are hidden; **put in a repaired part, one at a time, and measure the whole** | modules B2: one perfect part at a time |
| Lourenço and others, 2002.04640; Chowdhury and others, 1903.00405 | find the cause by many runs with one thing changed; share of the error per step | the same, both ways round |
| **Dynamic Tree Cut**, Langfelder 2008 (10.1093/bioinformatics/btm563) | branches cut at **different** heights find nested groups that one height cannot | our audit: one cut .72, best cut for every branch .89 |
| FOSC-X 2026, 2606.18972; adaptive cut 2026, 2512.08741 | the best choice of branches by dynamic programming, if a sign of quality per branch is given; clear gains over one cut on many networks | the open question is the **sign**: B3 |
| Resampling of branches, Sebastiani and Perls 2016 (10.3389/fgene.2016.00144) | which branch is higher than chance? | near to our shuffled copies |
| Bruch and others, 2210.11934 | mixing search scores: a weighted mean beats mixing ranks; once the weights are learned, the kind of normalising hardly matters | but we use **equal** weights, so scale does matter: M3 |
| Nandakumar 2008 (10.1109/TPAMI.2007.70796) | the best mix uses how likely a score is among equal and among different pairs | a scale made from strangers: M4 |

## What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| New mixtures and new groupers end near .70 | look84 to look105 | no new method; **find the leak** |
| Right groups are often branches of the tree | audit | look inside the tree for the answer |
| The four voices were never put on one scale; the mean has three voices without text and four with it | reading the code | first suspects for a small integration mistake |

## Modules
| | Module | Who | Program |
|---|---|---|---|
| M1 | what goes in | helper 1 | `code/news_local/debug_front.py` |
| M2 | each voice alone; is the answer in one of them? | helper 1 | |
| M3 | how the voices are joined | helper 1 | |
| M4 | repair trials, listed before running | helper 1 | |
| B1 | waterfall: where is each pair lost? | helper 2 | `code/news_local/debug_back.py` |
| B2 | one perfect part at a time | helper 2 | |
| B3 | is the event a branch of the tree, and what marks a good branch? | helper 2 | |
| B4 | integration suspects | helper 2 | |
| B5 | repair trials, listed before running | helper 2 | |

*Data:* five used sets, 2,761 true pairs; anything chosen is chosen on four and read on the fifth. **Gains are leads, not proof.**
*Predictions (before the helpers report):* most true pairs are lost in the likeness itself (60 to 75%); common scale for the voices +.00 to +.03; choosing branches by a sign +.00 to +.03; the best cut per branch with labels .85 to .90; no single integration mistake is worth more than .03.

## First count by the session (2026-12-25 08:39; `code/news_local/debug_inside.py`, `results/debug/inside.txt`)
The owner: *"i just want to know if our system really has higher score then 70 inside like it gets the information but it was never sure or we made other heuristics overwrite it"*. Five used sets, 2,761 true pairs; labels used to look, not to choose.
| | P | R | F1 |
|---|---|---|---|
| EQUAL, one cut .22 | .688 | .727 | .707 |
| **the same tree, the best branch chosen everywhere** | .932 | .802 | **.862** |

- **80% of the events are exactly one branch of the tree** (84% nearly); the one cut shows 64% exactly.
- True pairs: 2,008 found. Of the 753 lost: **343 were found by a voice alone and lost in the mean**; 410 are found by no voice.
- The grouping gives as much as it takes: 162 pairs alike enough are parted, 155 not alike enough are found. Time pushes 125 under. 37 never came on the list.

**Reading:** the information is inside. It is lost in two places: **the mean** overrules a voice that was right, and **one cut** cannot fit every branch.
*Careful:* .862 needs the answers; "a voice alone" also joins wrong pairs of its own. It is a ceiling, not a forecast.

## What the two developers found (2026-12-25 08:50; `results/debug/front.txt`, `back.txt`)
**An integration mistake, as the owner suspected:** on 28 articles (thehindu, france24) the saved "article text" is the **menu of the website**. These pages look alike to each other and unlike their own event: of 84 true pairs they touch 58 were missed. Taken out: **.708 to .723 (+.005 to +.030)**; random texts taken out: nothing.
| Front half | |
|---|---|
| order of pairs (average precision) | letters .634, words .652, first sentences .594, text .282 (often missing), **their mean .714** |
| a true partner is the nearest article | 92% in the mean, 98% among the first three |
| repair trials | menu out **.723**; common scale .688; missing text guessed .703; new word rule with menu out .724; excerpts filled .717; all together .708 |
| pairs with text on both sides | F1 .72; text missing .64 |

| Back half | |
|---|---|
| F1 .700 comes out, **.862 is inside the tree** (counted twice, by a helper and by the session) | 423 of 532 events are exactly a branch |
| where it is lost | **84% of the wrong pairs are alike by themselves, 66% of the missed ones unlike by themselves** |
| best sign of a good branch | gap to the parent .82 (area under the curve); whole event against mixed group only .70 to .73 |
| six repair trials (gap, cut by size, second pass, split by bits, learned join, size and gap) | **all failed**, .677 to .697 |
| integration | tree, time, rounding, order: in order; at most .005 |
| live app's way on the same likeness | .652 |

**More from the front half (full report, 2026-12-25 08:50):**
- **Where it comes from:** `pipeline/collect/capture.py` of the main project takes any 100 letters of page paragraphs as the article. For The Hindu that is mostly the login or subscription menu, for France24 a notice that the video is blocked. **Repaired 2026-12-25 09:00 with the owner's yes:** boxes such as menus, login, video notices and comments are skipped; 72 tests pass; checked on real pages. The 55 saved rows were read again and replaced 2026-12-25 09:33. `results/base2` was made before that, with menus left out by rule.
- **Second mistake, mine:** the numbers of learning set 1 were saved before 245 of its texts had arrived. With them EQUAL is .708, not .700.
- Words that matter in news stand on the stop list: *fire, bill, US*. Real, little effect.
- Pairs with headlines only look too alike: their best cut is .27, not .22. A cut of their own was not tried.
- "Any voice is enough" wins 240 right and 1,685 wrong pairs.
- Differences under about .01 mean nothing: tiny changes move F1 by .005 to .01.

**Correction:** the reader's measure looked better than it is: over all five sets 80% clean cards needs a cut near .34 and leaves 53% of the events whole (not 67%, that was one set).

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| debug mode | find the leak | **menu text taken for articles: +.015**; the back half is in order; the likeness itself is the limit | menu text out; exact numbers |
