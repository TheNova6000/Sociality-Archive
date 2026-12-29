# C84. While comparing, ignore the vectors that are known already

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25. The owner: *"we dont remove we just say ignore these vectores or vectores near them"*, *"we must keep original article but just while comparing ignore the previous known information"*, *"new information needs something to name the bundle"*, on attention: *"if not then we must add"*, *"yes try this in kaggle but after this review"*. No language model; a fixed table of word vectors is allowed. **Version 2, after two independent reviews (method; test).**

## What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| one earlier sentence is little to compare with | look113 | everything said before is the main rule |
| **the 81% against 66% of C83 was mostly the line:** each with its own best line 81.8 against 80.7% | review, method | lines chosen for every arm by itself; order compared, not only agreement |
| near at .55 counts increase/drop (.74), before/after (.92) as the same; vectors by lot do as well (.822 against .842) | review, checked | near only from .75, small words exact, vectors by lot as control |
| "Hasina's" became *hasinas* | review, checked | 's is cut before joining; names, days, numbers exact by a written rule |
| "10 points above always one answer" cannot be reached when 83% are told before | review, simulated | known and new count the same (balanced); always one answer = 50% |
| the next three events have only 125 sentences | review, counted | the 6th to 12th largest, about 255 |
| a headline that opens a bundle always wins its own naming | review | names judged only where three different ones stand to choose |

## Rule
1. **Memory:** all words an event has said so far, article after article; inside an article the sentences above count too. Articles stay untouched; nothing is deleted.
2. **Ignored share of a word:** 1 if it was said before. In the near arms also clip((cos - .75) / .25, 0, 1) to the nearest word said before; names, days, months, numbers, small words and words without a vector only if the same. *Name:* written with a capital inside a sentence in at least half of its places in the archive's excerpts.
3. **Left over** = weight of the words not ignored / weight of all. Weight = rarity in the event's **earlier articles** (C59, K = 5), held by the rarity in all articles published **before the event began**; nothing from the future. Above the line L: new. Else told before.
4. **Attention arm:** first every word takes one step towards the other words of its sentence (a .3, b 2, tau 3, C71).
5. **Changed:** told before, and a number is left over that is no date, year or clock time.
6. **Bundles:** a new sentence opens one. A told sentence joins the bundle whose opening covers it most, if at least .30; else "told, no clear bundle". Ties: the earliest.
7. **Name:** the headline in the bundle that holds most left-over weight of its opening; ties: the earliest; no headline: that of the opener's own article, marked.
*Limit known before:* new combinations of old words ("Trump backs Eisenkot") get lost.

## Arms
ONE (one earlier sentence), **ALL (main)**, NEAR, LOT (NEAR with vectors exchanged, 20 times), ATT (4, then NEAR).

## Step 1, development (Kaggle): the four events of look112 and look113, 260 sentences, one AI reader
Per arm: order (told above new, mean of the events), line L by balanced accuracy, tried on the event left out. **Then L and code are frozen.**
## Step 2, the test (one run, after the owner agrees the marks)
Seven events never used for this question (6th to 12th largest), first 60 sentences each. Two fresh AI readers who do not know of each other; every score against both, and their agreement. AI, not people. They get the plain sentences; Kaggle gets only word numbers and vectors turned by a secret rotation.

*Predictions:* step 1: ALL balanced .72 to .78, NEAR and ATT within 2 points of ALL in order, LOT no worse than NEAR. *Pre-mortem:* small events have few sentences and nearly everything is new; the memory fills up in long ones.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| step 1 (2026-12-25 16:10) | choose lines, look at the arms | order ONE .855, ALL .857, NEAR .862, ATT .865, LOT .852; balanced on the event left out .687, .750, .767, .764. No difference in order shown | development |
| step 1b (2026-12-25 16:10) | attention for the meaning of repeated words | MEANING .866, NEAR .862, ATT .865, STRANGE .847. **Not shown** against NEAR: +.005 (-.018 to +.032) | development |
| **steps 1 and 1b repeated** after the third review (2026-12-25 16:14) | the same, words cut rightly, no future | order ONE .862, ALL .863, NEAR .866, ATT .870, MEANING .870, LOT .856, STRANGE .851; balanced, event left out .735, .760, .778, .789, .777, -, .697 | **these numbers count** |
| **step 2, THE TEST** (2026-12-25 16:23) | seven unused events, two blind AI readers | **S1 PASSED: 72.0% and 71.2%** (mark 70%). S2 all not shown | the system of the timeline page |

## Step 1b, attention for the meaning of a repeated word (the owner, 2026-12-25: *"its important to get correct meaning for example bank"*, *"yes add version 3 and run all three"*; written before the run)
In ATT a word said before is always ignored, so attention cannot do its real work. **MEANING:** an ordinary word said before is ignored only as far as its moved vector fits one of its earlier ones: 0 at the level of strange surroundings (median likeness of a word to itself when moved by a sentence of another event), 1 if the same. Names, days, numbers, small words stay exact.
Compared on the four used events: NEAR (without attention), ATT, MEANING; control STRANGE (MEANING with surroundings from another event). Outcomes: better, worse, not shown.
*Predictions:* MEANING against NEAR between -.03 and +.02 in order, not shown: inside one event words seldom change their meaning.

### Result of step 1b (2026-12-25 16:10; `results/look114/kaggle-step1b.json`)
1. MEANING against NEAR +.005 (-.018 to +.032), against ATT +.002 (-.020 to +.027): **not shown**, as expected.
2. The right surroundings order better than strange ones, .866 against .847: +.019 (-.001 to +.041). A hint that the surroundings carry something; the interval just touches 0.
3. **One step is small:** a word moved by surroundings of another event still has a likeness of .982 to itself; *bank* with money and *bank* with river .95. A larger step is the next thing to vary, on used events only.

## Third review, of the code: scoring right, five faults in cutting the words; mended
Rarity counted later articles too; a word without evidence passed for "no name"; number words above twelve were near words; "market 40" was read as a date; 3.5 became 35. Tests in `code/test_build114.py` failed before and pass now. Steps 1 and 1b repeated. The turned vectors are **not** secret against someone with the public table: they hide the words from the eye only; the notebook is private.

### Reading the repeat
ALL against ONE +.002 (-.029 to +.030), NEAR against ALL +.003 (-.010 to +.017), ATT against NEAR +.004 (-.001 to +.009), NEAR against LOT +.010 (-.002 to +.022), MEANING against ATT +.001 (-.020 to +.021): all **not shown**. MEANING against STRANGE +.019 (+.001 to +.038): the right surroundings beat strange ones, by a hair, on used data. Two thirds of what is known is found. Changed: 5 of 22 found, 5 of 8 right: weak.

### Marks proposed to the owner for step 2 (not agreed yet)
**S1** the system with attention (ATT) has a balanced accuracy of at least 70% against each of the two readers. **S2** attention against none, and everything against one sentence: better, worse or not shown, by the 95% interval of the order. Changed and names: only described.

## Agreed by the owner (2026-12-25, "yea lets make this possible and the timeline", in answer to the question about both)
Mark S1 at 70% with each reader, S2 as three outcomes; order: larger attention steps on used events, freeze, one test on seven unused events; then the timeline page.

## Step 1c, larger attention steps (used events; written before the run)
Step a = .3, .5, .7, .9, taken once or twice (b 2, tau 3 as before), for ATT and MEANING; 16 settings. **Rule for the choice:** the highest order wins, but only if it is at least .010 above ATT with a = .3, one step; else that one stays. Its line is fixed with it. Beside it: how far *bank* (river) stands from *bank* (money).
*Predictions:* no setting gains .010 (60%); from .7 on words of a sentence are washed together and order falls.

### Result of step 1c and freeze (2026-12-25 16:20)
ATT with a = .7, one step: order .885, +.015 above a = .3, so it wins by the rule (chosen best of 16 on used data: expect less on new). The line is .45. *Bank* money/river: .95 at .3, .56 at .7. **Frozen, fingerprint 8ca8bff370436226.** Step 2: 255 sentences of seven events, 178 of them headlines; marks S1, S2 as agreed; scoring program written before any answer.
*First sending refused by Kaggle (over 1 MB: practice data was packed along); taken out, frozen files the same (8ca8bff370436226), sent once.*

### Result of step 2 (look115, 2026-12-25 16:23; one run; `results/look115/result.txt`)
| Balanced accuracy (guessing 50%) | reader 1 | reader 2 |
|---|---|---|
| **ATT, the system** | **72.0%** (68 to 77) | **71.2%** (67 to 76) |
| NEAR, no attention | 70.5% | 70.5% |
| ALL | 69.7% | 68.9% |
| ONE, one earlier sentence | 70.9% | 70.9% |
| MEANING | 71.3% | 71.3% |

1. **S1 passed**, narrowly; the lower ends of the intervals are under 70. The two readers agree in 96% (kappa .91).
2. **S2: attention against none +.008 and +.012, not shown; everything against one sentence +.020 and +.027, not shown.** The simple ONE would also have passed. The pass belongs to the kind of rule, not to attention.
3. **Careful, not complete:** new found 96 to 97%; of what is known only 47% is found. "Told before" is right in 62 of 66 and 60 of 65.
4. Lower than on used data (.79), as expected of a best of 16. Events differ: 55 to 84%.
5. Changed: 0 of 2 and 0 of 3: too few, no sign that it works here.
6. The readers are AIs. No person has judged.

**Timeline page:** `code/timeline.py` writes `results/timeline.html` (11 events, frozen system; private, holds headlines).
