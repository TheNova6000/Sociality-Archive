# C45. The system on news: hundreds of tiny groups

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-24 15:59. The owner, 2026-12-24: *"take sociality mongodb database and test it on abstraction system"*, then *"yes lets try dude use kaggle lets run"*, and *"before we run it on kaggle i think we need to fix somethings especially for news datasets"*.

## 1. What is different about news
| Fact (main project, read only) | What it means for our system |
|---|---|
| Final test: 379 articles, 290 events, 158 true pairs | most groups have one article; our grid stops at n / 8 = 47 groups, HDBSCAN at 75 (size 5 or more) |
| Bound: 379 articles in 75 groups join at least 770 pairs, 158 are true | unchanged system: F1 at most .34, whatever the judge does. The live app has .518 |
| Similarity is a cosine of rare words, known for some pairs only (papers that refuse text) | distances between articles, not columns; measures must take a similarity table |
| MongoDB is filled from the same archive and holds the app's own groups, no correct ones | the labelled sets are used: 555 articles (2026-12-20), 379 (2026-12-21 and 22) |
| Labels were made by AI, doubtful cards checked by another AI | every score inherits their errors |

## 2. Sources
*Read by the main project, notes re-read here:* Miranda et al. 2018, Staykovski et al. 2019, Linger & Hajaiej 2020 (deep-dive-miranda.md; average link on a whole window beats reading one by one), 012's plan and result. *Our own:* EX11 to EX25 (a judge learns what it practises on: E70, E74), C36 (choosing). No new paper was read for this card.

## 3. Parts to repair
1. **Groupings:** cuts of average, complete and single link from .10 to .64, on four mixes of the four clues, with four strengths of time (none, 24, 48, 96 hours). 012 and its side experiment are among them, so our system can choose the main project's own methods.
2. **Measures:** 21 that make sense for tiny groups (share alone, closeness inside against the nearest other group, nearest partners left out, agreement between groupings, time span).
3. **Practice:** the 555 labelled articles, whole loose stories drawn; aim pairwise F1.
4. **Control:** plain tuning on the same practice. If the judge does not beat it, the judge is not needed.

## 4. look80: facts as extra ways to group (plan 2026-12-24 16:29, before any run)
The owner: *"add it to the underlying sub system and let our jurdge choose over it"*, *"run a test on this"*, *"run it on kaggle"*. Research: `reports/Facts for grouping news events.md`. **Only the 555 older articles**; the 379 are not touched; runs beside EX26 and changes nothing in it.
*Facts:* action words (known for 59% of the articles), numbers with their unit (48%), headline and first two sentences, place (56%), event day, number conflict. Sent as similarities, no words.
*Lists:* WORDS (EX26's four clues, and a trained pair rule on words), FACTS (the same, plus five recipes with facts and a pair rule with facts), **MIXED** (as FACTS, but each article carries another article's facts: what more choices alone give). *Two steps:* pairs under .10 word similarity are strangers, the rule decides the rest.
*Test:* 40 times: practice on half of the stories, choice and score on the other half. TUNED, JUDGE (also sees whether facts agree inside groups), BEST.
*Predictions:* **S1** best listed: facts above words by .01 to .03, above mixed by .00 to .02. **S2** tuned: -.01 to +.02. **S3** judge: -.02 to +.02. Our expectation is "not shown": 013 found no gain on these articles.
*Rule (`recount80.py`):* a step counts only with at least +.02 over WORDS **and** over MIXED, each above in 28 or more of 40. S2 or S3 = worth a clean test on newly labelled days. The bar is not moved, and recipes are not added after the result.
*Limits:* two days of news; halves overlap; study 013 used these articles, so the facts are not new to them.

**Result (2026-12-24 18:19, 40 halves, valid; `results/look80/`): not shown, S1 to S3 all miss their bar.**
| Mean F1 on the other half | WORDS | FACTS | MIXED (shuffled facts) |
|---|---|---|---|
| tuned | .681 | .694 | .679 |
| judge | .694 | .700 | .697 |
| best listed | .756 | .770 | .757 |

Live app .581. Facts minus words: best +.013 (27 of 40), tuned +.013 (22), judge +.006 (16). All three predictions held.
*Review.* Shuffled facts do as well for the judge, so its small gain is not from facts. Adding action, numbers or day to the score **harms** (.447, .624, .438 against .697 for text alone): most pairs of strangers agree on them. Headline with the first two sentences ("main points") beside the text was the best single recipe (.727 against .697): seen after the fact, **not** a result; it needs saved text too. Of 228 true pairs 012 misses 103; 86 of them lie between .10 and .40 word similarity, where 2,095 strangers lie as well: the doubtful middle is real, but facts do not separate it (action .54 against .40, place .36 against .32).
*What it means:* facts stay for search, filters and perhaps timelines. **Headline and excerpt alone reach .681 where the live app has .581:** a good sign for look81.

## 5. Two facts for the real app (2026-12-24 17:48)
**The article text is missing for new articles.** Saved text: 430 of the 555, 317 of the 379, but **23 of the 563 fresh articles** and 1,579 of 18,536 in the archive. The step that saves it (`pipeline/collect/capture.py`) is run by hand, and two large papers refuse it. The simple recipe (.671) and our news version (.681) both use text: **their scores on the 379 do not hold for the app as it is today.** The fresh set shows the real situation. Two ways: save the text of new articles (the owner's choice: it asks the papers' sites), or a recipe from headline and excerpt alone.
**A whole archive can be grouped without the full table** (`code/news/whole_archive.py`). Joining needs a mean of at least the cut, so at least one pair reaches it; groups live inside chains of such pairs, and each chain is solved alone. Checked: the same groups as the full table on 60 made-up archives, with short and long chains. The recipe has a natural limit too: with 48 hours and .24 no pair further apart than 68.5 hours can link, close to the app's 72; a chain can last longer. **Real articles (2026-12-24 18:19):** the same groups as the full table on the 555 and the 379 at three cuts (headline and excerpt). All 15,688 usable articles since 2026-12-19: 9 to 12 s for finding the chains; longest chain 42 articles at cut .38, 187 at .30, 2,364 at .24 (45 MB). So a whole archive is no obstacle; at .24 chains start to grow together, which will get worse as the archive grows.

**Text can be had (2026-12-24 18:38):** trial on the cloud server, one page of each of eight papers: six gave their text, one page had none, NDTV refused. 63 MB of memory. 317 of the 563 fresh articles are being read (`code/reader/read_pages.py`); 223 belong to two papers that refuse, so at most about 60% of the fresh set can have text. The older sets had 77% and 84%.

## 6. look81: grouping from headline and excerpt alone (plan 2026-12-24 17:53, before any run; sent only after look80 is read)
*What we learned and what it changes:* new articles have no saved text (section 5), so the recipe must work without it. Known for short text: few shared words make grouping harder (Ahmed et al. 2022 [abstract], main project's survey); the event is told in title and first lines (Jiang et al. 2021 [passages]); words and time carry most (Saravanakumar 2021 [passages]); a whole window beats one by one (Staykovski 2019, 012). New sources were not needed for this step.
*Data:* the 555 with their text hidden (excerpts known for 74%, the fresh set 76%). *Clues:* letters of headline and excerpt (the live app's), title words, words of headline and excerpt, letters of the title.
*Arms:* RECIPE (six mixes, four time widths, two joins, cuts tuned), RULE (a trained rule per pair), RULE+FACTS. No judge: it did not beat tuning (EX26). Each arm tuned freely and **carefully** (best F1 among settings with practice precision of .80 or more); the careful one counts, since wrong joins are what readers see.
*Test:* 40 halves of the stories, as in look80. The live app reaches .573 on all 555, checked again from these numbers.
*Predictions:* T1 careful recipe minus live between +.02 and +.08; T2 rule minus recipe -.02 to +.03; T3 facts -.01 to +.02.
*Bars (`recount81.py`):* **T1** at least +.03 F1 over the live app, above in 28 of 40, precision not lower. **T2, T3** at least +.02 and above in 28 of 40; otherwise the simpler arm stays. What passes goes, with the setting chosen on all 555, to the fresh test.
*Pre-mortem:* .80 precision on the practice half need not hold on the other half; without text the gain of 012 over the live app may vanish; a trained rule may learn this one week's news.

**Result (2026-12-24 18:30, 40 halves, valid; `results/look81/`): T1 to T3 all miss their bar.**
| Mean on the other half | Precision | Recall | F1 | minus live app |
|---|---|---|---|---|
| live app | .646 | .533 | .580 | |
| RECIPE careful (counts) | .721 | .518 | .589 | +.010 (23 of 40) |
| RECIPE free | .622 | .650 | .628 | +.048 (32) |
| RULE careful / free | .777 / .659 | .436 / .683 | .528 / .659 | -.052 / +.079 (37) |
| RULE+FACTS careful / free | .751 / .632 | .439 / .639 | .512 / .615 | -.068 / +.035 |

*Review.* **Careful tuning fails twice:** precision .80 on the practice half becomes .72 on the other, and recall falls; the settings chosen differ from half to half. **Choosing among many recipes costs a lot:** the letters clue alone, with only its cut, width and join tuned, had .681 in look80, but .628 when six mixes compete here (other halves drawn; seen after the fact). With about 100 true pairs in a practice half, every extra choice is mostly luck. The free pair rule (+.079) is the best lead, not a result. Facts harm again.
*What it means:* fewer choices, or more labelled news. Not more clues to choose from.

## 7. Outside review of the whole news line (2026-12-24 18:44)
No scoring bug, no leak between halves. **Real:** event definition uneven (E79); three label errors in the 555; the careful rule cannot work on so few pairs; bars finer than the data (a single test sees about +.07 to +.09); too many choices (.028 for a menu within one clue, .024 more for extra mixes; the fixed recipe has .691 on the same halves, chosen with hindsight). **Corrected here:** "facts harm" (section 4) is too strong: adding them to a mean harms, in the trained rule they gave +.022 and -.044, so *no reliable gain*. look81's free single clue beat the live app by .07 to .10 in 35 to 39 of 40 halves, which its verdict line hid. **What limits the score, in the reviewer's order:** labels, choice of settings, clues, missing text (text .697 against .681 without), grouping method.

**The 555 labelled again by the same rule (2026-12-24 18:48, before EX27 was read; all articles read, no score looked at):** three joins (244 to its Nipah bulletin; 336, 338, 374; 400, 406) and four splits (festival preparations, later murder clues, arrests after the media attack, the farmers' march). Copy: `results/news-labels/old-555-rule.json` (`code/news_local/old_labels2.py`); the main project's file is unchanged. Use it for every choice from now on; figures before it used the old labels.

## 8. How high can the score be? Two readers on the same articles (plan 2026-12-24 19:48, before the second labels were seen)
Why: nine ways to group and eight ways to compare end between .50 and .67. Without knowing how far two careful readers agree, nobody can say whether .65 is far from the top. In HLGD one person against five reaches F1 .90 on single stories (C46).
*How:* a second reader (AI, fresh, sees only the 563 articles and the written rule; no labels, no methods) groups them. Agreement = pairwise F1 between the two readings (`two_readers.py`). The methods of EX27 are read against both.
*Prediction:* F1 between the readers .72 to .88. The order of the methods stays the same against the second reader.
*Meaning, fixed now:* under .75 the label rule is the first thing to repair; over .85 the methods have real room. *Limit:* both readers are AI of one family and may share blind spots, so people may agree less; the owner's own check of the doubtful calls is worth more.

**Result (2026-12-24 19:49; `results/second-reader/`): the two readers agree at F1 .964 (.92 to .99).** 276 true pairs each, 266 shared, 10 only in one, 10 only in the other. The prediction (.72 to .88) failed: agreement is much higher.
| | first reader | second reader |
|---|---|---|
| live app | .417 | .417 |
| 012 | .563 | .554 |
| FROZEN | .616 | .604 |
| TEXT | .630 | .618 |

*Review.* The order of the methods and the gain over the live app do not hang on who labelled. Of TEXT's 63 wrong joins the second reader calls only 2 right: they are real errors, not label noise. By the meaning fixed beforehand: **the methods have real room.** And more: a reader who understands reaches .96 **from the same headlines and excerpts** that every word-based method leaves at .67 or less. So the information is there; counting words does not get it out.
*Limits:* both readers are AI, probably with the same habits: this shows that the rule can be applied steadily, not that the labels are right. The second reader says its second pass was done from memory. The hard calls are mostly the same as in the first list: the owner's look at them is still wanted.

## 9. What are the recipe's wrong joins? (2026-12-24 20:48; describes, tests nothing)
All 41 groups of FROZEN that mix events on the fresh 563 were read (`wrong_joins.py`) and marked by a written rule (`story_marks.py`): one story = the same concrete matter going on; the same person or kind of news is not enough.
| 86 wrong pairs | Pairs | Groups |
|---|---|---|
| same story, another event | 62 | 21 |
| doubtful | 5 | 4 |
| unrelated | 19 | 16 |

Of 247 joined pairs 65% are the same event, 90% the same event or story (without the wrong pairs about the voter list, 29 of the 86: 74% and 89%).
*Limits:* one AI reader, **not blind**, the rule written with the groups in view, no prediction beforehand. Only wrong joins were read, so nothing is known about stories that stay apart. By groups, nearly half of the mixing is unrelated news. **The precision mark of .80 for events is still not reached**; this does not replace it.
*What it means:* most wrong pairs are near misses, a few are plain nonsense (a vaccine and a court case share "promise"). *Next test, on the new days:* label event **and** story before any method runs; prediction then: precision for event or story .80 to .92.

## 10. What made the gain? (2026-12-24 21:03; saved results only, `what_helped.py`, `results/ex27/what_helped.txt`)
On the 555 (used for choosing, so the best values flatter), changes added one after the other:
| Step | Precision | Recall | F1 |
|---|---|---|---|
| live app: one by one, 72 h, cut .38 | .641 | .518 | .573 |
| whole window, average link, same cut | .720 | .474 | .571 |
| and cut .24 | .481 | .728 | .579 |
| **and fading over 48 h** (the recipe) | .690 | .684 | **.687** |
| fading without the lower cut (.38) | .793 | .320 | .456 |
| no fading, its own best cut (.30) | .653 | .645 | .649 |

**No single change does it; the lower cut and the fading work as a pair.** The lower cut finds more, the fading removes the false joins this brings. With each version at its own best cut, fading is worth +.038 here. Average link beats complete link (.687 against .645, best cuts).
On the fresh 563: the recipe wins 84 true pairs and loses 6; 48 of the net 78 lie within 6 hours, and so do 45 of the 47 extra wrong joins. Beyond 24 hours it finds 1 of 7, the live app 4.
**Answered 21:10 by look86 (card C50): it matters most, -.114 without it on three sets.** *Not known when this was written:* whether "whole window" matters at all, because the one-by-one method was never run with fading and a low cut on these sets with this clue. One development set, no interval.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| EX26 | the news version, the unchanged system, live app, 012, side, plain tuning | news version F1 .681, live .518, 012 .612, side .671, tuned .662, unchanged .004, best listed .743 | groupings and practice made for news work; the judge is not needed so far; the clues are now the limit (.743) |
| look80 | facts as extra recipes and as measures for the judge, against shuffled facts, the 555 only | tuned +.013, judge +.006 over words; bar +.02 missed three times | facts do not improve grouping; headline and excerpt alone already .681 against .581 live |
| look81 | recipe, pair rule, pair rule with facts; headline and excerpt only; the 555 | careful recipe +.010 over the live app (bar +.03); free recipe +.048, free pair rule +.079 (described only) | choosing among many settings on few labels costs most of the gain |
| EX27 | one fixed recipe (letters, whole window, 48 h, .24) against the live app on 563 fresh articles | **.616 against .417, +.199 (+.110 to +.280)**; with text .630; 012 .563 with precision .825 | the simple recipe is right for the app; next: precision, and events told in other words |
| second reader | the fresh 563 labelled again, blind | readers agree at .964; recipe .604 to .616, live .417 with either | labels are steady; the gap from .65 to .96 is understanding, not more word counting |
| wrong joins read | the 41 mixed groups of the recipe, fresh 563 | 62 of 86 wrong pairs are the same story, 19 unrelated (not blind) | two levels are worth a real test on new days |
