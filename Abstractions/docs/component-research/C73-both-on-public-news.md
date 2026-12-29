# C73. One-way suggestions and attention, tested on large public news (Kaggle)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25. The owner: *"can we test both of things one way suggestion and kaggle on real data?"*, *"both one way suggestion and also attention"*, then *"yes download both and run the two tests on kaggle"*. EX31 and EX32. No language model. Nothing of the news leaves Kaggle but counts and scores.

## The data (looked at on Kaggle, counts only; `results/real-data/`)
| | News stream | Headlines |
|---|---|---|
| Name | Miranda and others 2018, "Newsfeed14" | News Category Dataset v3, Rishabh Misra 2022 (arXiv 2209.11429) |
| Size | 16,136 English articles of 2014, 788 stories (middle size 13, largest 480), 418,057 true pairs | 209,527 HuffPost headlines with a short description, 2012 to 2022, 42 subjects |
| Fields | title, text, **day** (no time of day), story | headline, short description, subject, date |
| Terms | offered by the authors for download, **no licence stated for the data**: private use, not passed on | CC BY 4.0: name the author |
| Source | copy released with USTORY (WWW 2023); the authors' own server hangs up at login; fingerprint b599e05927b89bf9 | Kaggle, rmisra/news-category-dataset |

## Sources
Miranda 1809.00540 (F1 .941 on their test part, with weights trained on their training part); Rupnik 2016 (the labels); C43 and C63 (suggestions, HBCL); C72 (both tests on our own news); 1601.03764 and 2103.03404 (C71). Read earlier or as abstracts; no new method is taken.

## What we learned and what it changes
| We learned | Change |
|---|---|
| Suggestions .706 against .723 on our news, but only about 2,800 true pairs to learn from | here 100 times more true pairs: if hints need examples, this shows it |
| Stories here are larger and longer than our events | cut, lifts and strength are learned on the first part of the year, not brought from our news |
| Attention +.016 for 7 subjects, on the edge; growth not shown | up to 32 subjects of equal size, more queries |
| All neighbours alike beat attention | it is a named rival now, with its own line in the reading |
| The highest number in look108 was a control | the controls stay in every table |

## EX31, one-way suggestions on the news stream
Arms and lifts as in C72: E, J, P, G, **PG**, PG without attention, E+G, BACK, SHUFFLED. Attention stays in as a hint. Voices: letters, words, first sentences (title + first two sentences), text.
**Added 2026-12-25 09:57, before any score**, after the owner: *"from attention we get new vectors so all comparions or other operations r done on these new vectors do we do this>?"* So far we did not: the four voices count letters and words, and in look108 only the matching word by word used the new vectors, on headline and excerpt. *Corrected after reading the code:* there names and numbers (and words without a vector) matched only themselves, always fully; common words, the same word too, were compared by their moved vectors (still .987 alike).
| Arm | What |
|---|---|
| **NEW** | everything on the new vectors: title, first two sentences and the 30 most telling words of the text; every word with a vector is moved by its neighbours at its place, and **every** comparison uses the moved vectors, the same word too; groups are joined on this likeness alone |
| NEW0 | the same without attention |
| NEW-X | the same, moved by the neighbours of another article |
| E+NEW | the equal mean with NEW as fifth voice |

*Reading:* NEW minus NEW0 and minus NEW-X tell whether attention helps when everything uses it. Described, **not** a second chance for the bar. *Prediction:* NEW .55 to .75, under E 85%; NEW better than NEW0 45%; E+NEW within .01 of E.

**Split by time:** stories that begin in the first half of the articles are for learning (cut, lifts, strength, rarity of words), the later ones for the test, scored **once**. Articles of learning stories that fall into the test time are left out.
**Bar, fixed now:** PG minus E, F1 over pairs on the test part: 95% interval (stories redrawn) above 0 **and** better in at least 3 of 4 equal stretches of the test time.
**Also shown, no second chance:** without the largest story, B-cubed, E+G, PG minus BACK, PG minus PG without attention, place among the shuffled copies.
**Predictions:** E .75 to .88; PG passes 15%; E+G within .01 of E; attention as a hint within .005.
**Pre-mortem:** half-year split changes the kind of news; a few huge stories rule the pairs; equal texts (copies) make it easy for every arm; the time step of 48 hours is short for stories of weeks, so all arms may split them (the time factor is learned from a short list on the learning part, the same for all arms).

## EX32, attention on many subjects
**Task:** find the subject of a headline (with its description) from its 10 nearest of the archive. Subjects that are the same under two names are joined **before** any run: ARTS, ARTS & CULTURE, CULTURE & ARTS; PARENTS, PARENTING; STYLE, STYLE & BEAUTY; WORLDPOST, THE WORLDPOST, WORLD NEWS; HEALTHY LIVING, WELLNESS; GREEN, ENVIRONMENT; TASTE, FOOD & DRINK; COLLEGE, EDUCATION. 42 become 32.
**Archive:** the same number of articles per subject. **Queries:** at least 200 per subject, not in the archive; likely the same event left out as in look110.
**Arms:** none, **attention** (a .3, b 2, nearness 3, centre), longer step .5, all neighbours alike, wrong neighbours, rare words only. Settings as in look108, nothing chosen here.
**Bar, fixed now:** attention minus none **and** attention minus wrong neighbours: both 95% intervals above 0.
**The owner's claim, own line:** gain with all subjects minus gain with 2 subjects, 95% interval above 0.
**Rival, own line:** attention minus all neighbours alike.
**Predictions:** bar passed 70%; growth shown 45%; attention better than all alike 35%.
**Pre-mortem:** subjects such as WOMEN, IMPACT, FIFTY are columns of a paper, not concepts; one paper only, so style is shared by all; GloVe lacks newer names.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| EX32, trial | does it run | clean; the control at chance (.030 and .034, chance .031) | nothing changed after it |
| **EX32, real** (2026-12-25 10:37) | attention on 32 subjects, 26,368 articles, 9,500 queries | **BAR NOT PASSED: .420 against .426 without attention and .429 with wrong neighbours**; growth not shown | attention as a rule on a table is closed for subjects and events |
| EX31, trial (2026-12-25 10:21) | does it run; learning part only | runs in 3 minutes, all checks pass. **Fault found: the list of cuts ends too high** (every arm wants .12, the lowest it may take), and joins of large groups bring 80% of the wrong pairs. Scores not used | cuts must reach lower before any real run |
| EX31, real | suggestions, everything on new vectors | **on hold:** the owner wants the design rethought (I123). The test part is unread | |

### EX32 in detail (recounted by the session from the saved values: the same)
| Arm | right subject, 32 subjects | right among the 10 nearest |
|---|---|---|
| **rare words only (TF-IDF)** | **.451** | .245 |
| TF-IDF and averaged vectors together (extra line) | .447 | **.289** |
| wrong neighbours | .429 | .242 |
| no attention | .426 | .246 |
| all neighbours alike | .424 | .249 |
| **attention** | **.420** | .246 |
| attention, longer step | .407 | .251 |

Attention minus none -.006 (-.012 to +.001); minus wrong neighbours -.009 (-.016 to -.002); minus rare words -.031 (-.041 to -.021). Growth from 2 to 32 subjects -.001 (-.007 to +.005): not shown. Control at chance (.031).

1. **The small gain of look110 did not hold** on 5 times more queries, equal subject sizes and another source. That was "passed on the edge".
2. The longer the step, the worse the vote: moved words of one headline become alike and lose what made them special.
3. **Adding averaged vectors to counted words gives the best neighbours** (.289 against .245) though not a better vote: meaning beside words, not instead of them.
4. *Limits:* the ignored word *fire* and the plural rule (card C71, end) damaged all arms alike; 8% of the words had no vector. A repaired input could move all numbers; that it would turn the order is not likely and not tested. One paper only; some subjects are columns.

*Predictions:* passed 70%: **wrong**. Growth 45%: not shown. Better than all alike 35%: no.
