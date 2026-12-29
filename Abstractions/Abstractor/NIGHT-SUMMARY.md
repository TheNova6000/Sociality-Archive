# Everything we tried from the evening of 2026-12-24 to the morning of 2026-12-25

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

Asked for by the owner: *"note all the experiments we did from last night and what are the conclusions, how much each gave us, where it works and where it fails"*. And: *"i dont want to use small llm or anything it defeats everything here"*: **no language model in any version.** look104 stays only as a measurement.

**How to read the numbers.** F1 over pairs of articles (1 = perfect). *Events* and *stories* are different tasks; numbers of different rows may come from different data, so **compare only inside a row**. "Shown" = the interval of the difference lies above 0. "Used" = data seen before, so no proof. All labels are made by AI.

## 1. Events: which articles tell one event?
| Test | Idea | Result inside its own test | Gain | Works | Fails |
|---|---|---|---|---|---|
| look92 | match articles word by word instead of averaging (the owner) | .643; averaging .243; recipe .642 | **+.40 over averaging, shown**; +.00 over the recipe | keeps every word, can be explained | no better than letters |
| look93 | gradient descent over the likenesses (the owner) | pull and push .632; recipe .642 | -.010 | reaches the level of the tree | with pull and hold everything falls together (.299); never rests |
| look95 | likeness in 22 directions, not one number (the owner) | .647; recipe .642 | +.005, not shown | names and numbers close in time weigh most | too few examples for so many directions |
| **look100, A** | letters + article text + first sentences | .689; recipe .625 | **+.064, passed (used)** | wherever the text is saved | against the older recipe value (.642) not shown |
| look100, B | every old tool as **one** extra clue | with the entropy ladder .720; without .699 | +.021, not shown | **entropy ladder** and **rare word combinations** lower the pair error | magnets, rare phrases, vector phrases, learned pairs: no use. The ladder changes with the size of the window |
| look100, C | closure and bits check finished groups | .689 to .620; bits .689 | -.069; 0 | | closure wants to split every group |
| look101 | all tools as suggestions, after HBCL (the owner) | .698; judge alone .699 | -.001 | better at judging pairs | the groups do not get better |
| look102 | a learned judge of whole groups | .613; pairs .676 | -.063 | small events (91% of the pairs in events of two) | large events (29%): it saw almost none while learning |
| look102 | body map: headline words to body words | .678; without .676 | +.002 | finds an article's own text (first ten: 92%) | no help for groups |
| **look103** | adjust the space, check on another branch (the owner) | adjusted .679; **equal weights .708**; recipe .668 | equal weights **+.040, better on 4 of 4 sets (used)** | equal parts of letters, words, first sentences, text | the adjusted weights do not travel: .74 where learned, .67 elsewhere |
| **EX30, clean** | equal weights on all kinds of news, once | **.704**; recipe .567; live app .515. Without one cricket match .674, .639, .623 | +.137 and +.189, **not shown** | highest of the three both ways | the lead hangs on one large event |
| look105 | signs of a story step as a veto (arrest, stage, place, numbers) | .703 at best; .700 | at most +.003 | the signs are real | far too rare; different numbers often mean the **same** event |
| look104 | *measurement only:* a small sentence model | .738; .700 | +.038, shown (used) | shows what counting words leaves behind | **not used, the owner's decision** |

## 2. Levels and stories
| Test | Idea | Result | Works | Fails |
|---|---|---|---|---|
| look94 | does real news have levels? | not passed: 1, 0 and 8 real groups in three sets | how high a group forms tells true from chance | how long a group "lives" says nothing |
| look91, part 2 | navigate the space; find levels in public headlines | navigation .515; **normal tree without time .840 (ARI)**, found without labels | ten long, very different stories; **the owner's rule "where the groups stay the same, there is a level"** | everyday news |
| look97 | recursion: the same rule again on its own results (the owner) | stories .563; normal tree .525; not shown | climbs to the ten public stories (.23, .54, .83) and stops by itself | everyday news: joins news of one **kind** (all court rulings) |
| **look98** | zooming in: split a group again (the owner) | wide groups .335 to **.562** | **+.227, passed (used):** the court group fell into cash-for-vote, HYDRAA land, RTI portal. Bits (entropy) beat counting joins by +.258 | new word weights +.020, not shown; not shown better than the normal tree (.525) |
| words in a row (C62) | n-grams (the owner) | rare shared phrase: about 1.5 times the odds of one event | rare **combinations**, side by side or not | common phrases ("Telangana High Court") |

## 3. What we made that stays
| | |
|---|---|
| Labelled news | 1,324 articles (683 true pairs) and 1,992 articles (1,425 true pairs), all subjects |
| Saved text features | about 2,070 more articles |
| Second blind reader | agrees with the first at **.927**: about the most any system can show. Scores are the same against both |
| Corrections | archive growth alone moved the recipe from .642 to .625: rarities must be frozen |

## 4. Conclusions
1. **What helps:** more **text** (first sentences, article text), whole words beside letters, equal weights. Together about +.04 to +.07 over the recipe on used data.
2. **What does not:** new ways of grouping, new ways of mixing the same words. They all end near **.70**.
3. **The entropy ladder** is the best of the old tools: as a hint for events, and for splitting mixed groups by bits. As a judge of events it fails.
4. **Matching, zooming in and the cross-check** are the owner's ideas that proved themselves. Navigation, descent, adjusting and suggestions did not raise the score.
5. **The largest remaining errors:** steps of one story joined as one event; one fact in quite other words missed.
6. **Clean and shown, one result:** the recipe beats the live app on two days of Telangana news, .616 against .417 (EX27). On all kinds of news nothing is shown (EX30).

**Added 2026-12-25 08:34, look106:** zooming in without the check against shuffled copies invents groups in every room of unrelated articles (60% of the articles with new weights, 41% with old). With the check 9 to 12% of such rooms are split wrongly. True single events are never split.

## 5. Corrected after the outside review of this morning
| I had written | Better |
|---|---|
| learned rules lose to a plain mean | they are about level; their **cut** travels worse |
| 1,425 new pairs did not help | news of all subjects did not help on one state's news; on news of all subjects it was not tested |
| the judge of groups is refuted | this build failed; its clues said no more than the mean chance |
| the score tells which system is better for a reader | not alone. On EX30's news, cards with one event only and events shown whole: live app .78 and .43; equal weights with a stricter cut .78 and .67 **on that one set only**; over five sets 80% clean cards leaves 53% whole |

## 6. Next, without any language model
**Test the reader's measure fairly:** choose the stricter cut on four sets so that about 80% of the cards are clean, and check on the fifth how many events are shown whole, against the live app.

**Added 2026-12-25, debug mode and look107:** website menus had been saved as article text; without them the equal mean gives .723 (was .708). Learning weights for the voices adds nothing: they already speak on one scale. Letters can go, but not letters and words together (used sets).

**look108, attention without a language model:** works for the meaning of words (.847 against .500), brings nothing for events (.716 against .723), because our wrong pairs share the subject and the meaning.

**look109 and look110:** one-way suggestions .706 against .723, not passed. Attention helps to find subjects (.434 against .418) but not events; listening to all neighbours alike is as good or better.

**Corrected 2026-12-25 10:39:** missing here so far: **EX28, the only clean test with labels made by people** (Gun Violence Corpus): recipe .499, live way .495, no gain. EX32 (attention, 32 subjects): not passed. Direction reviewed: [REVIEW-DIRECTION](docs/REVIEW-DIRECTION-2026-12-25.md).

**The owner checked 40 pairs (2026-12-25):** on 20 arguable errors 15 times with the system, 5 with the label; on 18 ordinary pairs 13 with the label. The AI labels follow a narrower event than the owner.

**EX33, passed:** on 4,009 English titles sorted into 729 events by people our frozen system has .448, the live app's way .372 (+.017 to +.162 better). First proof on labels by people.

**EX34, the last test:** on large stories of weeks our system as it is has no advantage (.512, live way .534); with settings from the first half for both .505 against .480. Its advantage lies with events of a day (EX33).
