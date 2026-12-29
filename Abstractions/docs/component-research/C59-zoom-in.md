# C59. Zooming in: weigh the words again inside a group and split it

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25 by the owner (*"from single group we try to create more groups ... narrow down"*). Idea: `Abstractor/ZOOM-IN.md`. Sources: `Abstractor/docs/surveys/zoom-in.md`.

## What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| The level above events mixes stories and kinds | look97 | these groups are used as rooms, not as answers |
| Two stages with names and dull-word lists beat one stage | Yang 2002, Kumaran 2004 | the same idea, without fixed topics |
| Features are chosen again inside each group | cell biology, 2025 | weights -log p(word given group), held by the whole archive (k) |
| Splits always look good on the data that made them | the same field | words exchanged inside the room, whole step repeated on the copies |
| look94 looked inside only three groups | recount | says nothing for or against; old weights are a control |
| Gain of 2002 came from names and dull words per topic, not from the topics alone | Yang 2002, table 2 | dull words: the new weights; names: own arm |
| Names of the matter tell story from kind | look97 | arm NAMES |

## Outside review, 2026-12-25 00:52 (one independent reviewer; verdict: build after changes)
| Finding | Checked by me | What changed |
|---|---|---|
| One output was scored as events **and** stories | right, by reading | the level is named: stories = after the **first** real split |
| The height rule of look97 jumps over the story level | right, repeated on made-up rooms: story F1 .42 where .99 is in the same tree | new rule, in bits |
| "Entropy ladder" was only a word; joins were counted | right | bits are now defined and used |
| k cannot be chosen for stories on two sets: only one has story labels | right | k = 5, fixed on made-up news (1, 5, 20 gave the same there) |
| The bars had almost no power | taken from the reviewer's calculation (70% of rooms split perfectly: passes in 0 to 42% of draws) | main question is new against old weights; development run only |
| look94 was no warning: it looked inside three groups | right, recounted: 0, 0, 3 | text corrected |
| Yang 2002 overstated | right, read in the paper | survey corrected |
| Controls did not isolate; "unsplit rooms" was missing | right by reading | arms below |
| Meaning brings dull words back; words in one article take much weight | right by calculation, size in our news unknown | soft counts; the share is reported |
| Ceilings: rooms under 4 are never split | right, recomputed: .796 and .710 | numbers corrected |

*The reviewer could not break:* scores and code of look97; rooms formed and split on the same articles (3 to 6% false splits); rooms of one event (0 to 5%).

## look98 (second draft; fixed only with the owner's yes)
**Rooms:** the groups of look97's climb after its last joining round, 4 articles or more. Smaller ones stay whole.
**Weights inside:** -log p(word given room), k = 5; n counts a word as present as far as its best partner in the article is.
**Split:** matching, tree; of all cuts the one that saves most bits.
- bits(G) = - log2 of the probability of the room's word table, every word a beta-binomial with the archive's share p(w) and strength k
- saving = bits(G) - sum of bits(parts) - |G| * log2(number of parts)
- real: saving above 0 **and** above 95% of the best savings in 40 copies with words exchanged inside the room
**Ladder:** the parts are rooms again, until nothing real is left. Every rung is kept.
**Which rung is scored:** *stories* = after the first real split. The last rung is only described, against events.

| Arm | What | Tells |
|---|---|---|
| **NEW** | as above | |
| UNSPLIT | the rooms as they are | does zooming help at all? |
| OLD | the same with the archive's weights | do the new weights matter? |
| SWAP | the room's weights exchanged among words of like rarity | is it the right words, or any change? |
| NAMES | NEW, names and numbers count double | does the matter speak through names? |
| TREE | normal tree without time | the method to beat |

**Main question Z1:** stories, NEW minus OLD. **Z2:** NEW minus UNSPLIT. *Bar for each:* 97.5% interval above 0, stories drawn again 5,000 times. All else is described, with item by item (B3) and with the largest story left out.
**Predictions:** P1 Z2 passes (60%). P2 Z1 +.00 to +.10, does not pass (65%). P3 kind rooms break into real matters; *known beforehand from the wrong groups of look97, so no surprise counts.* P4 NEW does not reach .75.
**Pre-mortem:** short texts give few words, so bits may never be saved and all rooms stay whole; the voter lists rule the score; a true story is broken where its events share little; about 54 rooms tested at 5% give up to 3 false splits; real news is not as clean as made-up news.
**Data:** answers of all three sets are known. This run develops; it proves nothing. A claim needs new articles labelled for stories first.

**Trial of the rule on made-up rooms (2026-12-25 00:52; `Abstractor/code/recursive/zoom_trial.py`):**
| Rule | stories found (F1), four kinds of room | chance news wrongly split |
|---|---|---|
| most extra joins (look97) | .44, .80, .58, .99 | 2 to 10% |
| widest cut that beats the copies | .99, .93, 1.00, 1.00 | 5 to 10% |
| most bits, no copies | 1.00, .92, 1.00, .81 | **100%** |
| **most bits, tested against copies (chosen)** | **1.00, .90 to .97, .99 to 1.00, .77 to .78** | **3 to 7%** |

The rule by joins ("widest") was a little better on many small stories. Bits were chosen because they are the owner's entropy ladder, use the same formula as the weights, and need no list of heights. One room of a single event was never split.

## look98, final plan: many small experiments in one run (2026-12-25 00:58, before the run)
The owner: *"build multiple experiments so we can be clear on whats going on what is truly working and what is not"* (answer to the question whether to build and send one run).
Each arm changes **one** thing of NEW. System `Abstractor/code/recursive/zoom.py`, program `look98.py`, reader `code/news_local/recount98.py`.
| # | Question | Compared | My prediction |
|---|---|---|---|
| **Z1** | Do the new weights matter? | NEW - OLD | +.00 to +.10, not passed (65%) |
| **Z2** | Does zooming in help at all? | NEW - UNSPLIT | passed (60%) |
| 3 | Is it the right words? | NEW - SWAP | above 0 |
| 4 | Do names help? | NAMES - NEW | -.02 to +.05 |
| 5 | Does matching by meaning help inside a room? | NEW - EQUAL (only equal words) | -.03 to +.03 |
| 6 | Bits or joins? | NEW - JOINS | above 0 |
| 7 | Is the test against copies needed? | NEW - UNTESTED | above 0; UNTESTED splits nearly every room |
| 8 | Are the splits better than chance? | the same splits with members drawn by lot | clearly |
| 9 | Do the rooms matter? | rooms of the second round; all news as one room (TOP) | wide rooms best |
| 10 | Where is it lost: rooms, trees or stopping place? | perfect splits; best place in the own trees; the place chosen | most lost in the stopping place |
| 11 | What are the rungs? | every rung against stories and events, three sets, public headlines | headlines: first rungs near the ten stories |
| 12 | How clear must a story be? | made-up rooms with 70, 50, 35, 20% of the story words | fails under 35 to 50% |

*Bars:* only Z1 and Z2, 97.5% interval above 0. **All others are described:** with so many comparisons one will look good by luck. The answers of these sets are known, so nothing here is proof.
*Valid only if* the rooms of round 2 are exactly those of look97 and the counts of true pairs are right.
*Rehearsal on made-up sets:* it found a mistake in the reader (question 10 gave .09 where 1.00 was right); repaired before the run.

## Result of look98 (2026-12-25 01:04, valid; `results/look98/recount.txt`, `why.txt`)
**Z2 PASSED: zooming in helps, +.227 (+.073 to +.381) over the unsplit rooms. Z1 NOT PASSED: the new weights add +.020 (-.007 to +.037).** Development data, AI labels.
| Stories, fresh news | F1 | B3 | without the largest story |
|---|---|---|---|
| wide rooms, unsplit | .335 | .560 | .239 |
| **NEW, wide rooms zoomed** | **.562** | .756 | .487 |
| OLD weights | .542 | .750 | .478 |
| SWAP | .602 | .748 | .485 |
| NAMES | .607 | .756 | .486 |
| EQUAL (no meaning) | .543 | .736 | .460 |
| JOINS | .305 | .732 | .350 |
| UNTESTED (no copies) | .602 | .784 | .536 |
| same splits, members by lot | .353 | | |
| second round of look97, unsplit | .563 | .795 | .493 |
| **narrow rooms zoomed** | .593 | .817 | **.582** |
| normal tree | .525 | .835 | .572 |

**What works**
1. The splits are real: .562 against .353 for the same splits drawn by lot.
2. **The owner's example came true:** the court room (23 articles, 10 stories) fell apart into the cash-for-vote case (7 articles), the HYDRAA land case (4), the RTI portal (3), each one whole, pure story; five other rulings of three matters stayed together.
3. Bits instead of joins: +.258 (+.080 to +.416). The repair from the review mattered.

**What does not**
1. **Which weights** hardly matters: new, old, or exchanged among like words give .54 to .60, all intervals over 0. *The room and the split do the work, not the forgetting.* (Yang 2002 found the reverse; there the gain came from names and dull words.)
2. **The test against copies is too strict for small rooms:** of 24 rooms of 4 to 5 articles, all mixed, it splits 8; without it 20. Without the test the score is higher, +.040 (+.015 to +.094). Nearly every room of this data is mixed, so splitting always is rewarded here; on made-up chance news it was wrong every time.
3. **Up and down again brings us back:** wide rooms zoomed .562, round 2 without any zoom .563. The best is a smaller step: narrow rooms zoomed, .593; against the normal tree +.069 (-.028 to +.147), not shown.
4. Public headlines as one room: 205 groups instead of ten stories (.288). In a big room bits prefer many small groups. The normal tree's longest stretch stays the best way there (.840 ARI, look91).
5. The rungs are not events: at most .50, the recipe has .62.

**Where the points are lost (F1)**
| Step | reached | lost |
|---|---|---|
| perfect | 1.000 | |
| rooms already part some stories, small rooms are not split | .796 | **.204** |
| the trees inside | .723 | .073 |
| **the stopping place** | .562 | **.161** |

**How clear must a story be (made-up)?** With one article per event: fine at 70% of the story words, .68 at 50%, lost at 35%. With 1 to 3 articles per event still .79 at 35%.

*Predictions:* right: Z1, Z2, names, meaning, joins, lot, clearness, NEW under .75. **Wrong:** SWAP (I expected the right words to matter), UNTESTED (I expected the test to help), wide rooms best, headlines, and the largest loss lies in the rooms, not in the stopping place.

### Lesson
Splitting again is worth it; new weights are not needed. Next gain: the stopping rule for small rooms, and rooms that do not part stories. *Any change now is chosen on known answers; it must be shown on new articles.*

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| look98 | twelve questions on zooming in | zooming passed (+.227), new weights not (+.020); test against copies too strict for small rooms | splitting by bits; old weights are enough |
