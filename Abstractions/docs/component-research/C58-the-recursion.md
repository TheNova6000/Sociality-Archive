# C58. The recursion: one rule used again on its own results

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25. The owner: *"lets try this out once build the system and lets test if it really works out"* (yes for **one** Kaggle run). Idea: `Abstractor/RECURSIVE.md`. Sources: `Abstractor/docs/surveys/recursive-structure.md`.

## What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| Matching beats averaging | look92 | groups are matched article by article |
| Time pulls stories apart | look91 | time only in round 1 (events), none from round 2 on |
| Big groups are alike by luck | survey, section 6 | every likeness is corrected by shuffled news **with groups of the same size** |
| Life was a poor measure | look94 | the cut of a round comes from comparing the number of joins with shuffled news |
| HLGD is nearly solved by the plain tree (.840) | look91 | our own news decides; HLGD only described |

## The system (`Abstractor/code/recursive/recursive.py`)
- Words to articles: every word finds its best partner, both ways, weight = rarity, learned pairs and word vectors as in look92.
- Round 1, events: this likeness, fading over 48 hours, average link, cut chosen on the event labels of the **other two** sets.
- Round 2 and later: thing = group. like(A, B) = mean over the parts of A of the best partner in B, and back; made of the likeness of the round before. Corrected: (likeness - m) / (1 - m), m = mean in 40 shuffled copies with the same groups.
- Cut of every later round, **without labels**: the height where real news makes most joins **beyond** those of shuffled news (idea of the gap statistic). If this surplus is not larger than in 95% of the shuffled copies, no level: the climb stops; number of rounds = height of the ladder. *Changed on made-up news, before any real news was touched:* the first rule (at most 5% chance joins) was far too strict there, F1 .46 where .88 was possible.

## look97 (plan, before any run)
*Data:* fresh 563 with story labels made by the session **before the program was written** (`results/news-fresh/stories.json`, c1257d103f304a24; AI labels, not checked by the owner; 340 stories, 33 with two or more events, 1,012 true pairs, 276 inside one event). The story labels stay on the laptop, the program never sees them. The event labels of this set were used before.
*Score:* F1 over pairs of articles in one story. Intervals: stories drawn again 5,000 times.
| Bar | Question | Passed if |
|---|---|---|
| **W1** | Does climbing once more find stories? | F1(after round 2) minus F1(events only): 97.5% interval above 0 |
| **W2** | Is the recursion better than the normal tree? | F1(after round 2) minus F1(PLAIN: tree on articles, no time, same rule for the cut): 97.5% interval above 0 |
| **E** | Does a second round improve **events** (the score of Sociality)? | two rounds with time against one round, settings chosen on two sets: interval above 0, better on two of three sets |
**"It really works" = W1 and W2.** Only W1: levels can be climbed, but the plain tree does it as well.
*Controls (described):* BAG (groups by mean instead of best partner), RAW (no correction), best cut seen with labels, HLGD.
*Predictions:* **R1** W1 +.02 to +.20, passes (60%). **R2** W2 -.08 to +.08, does not pass (70%). **R3** E -.02 to +.02, does not pass. **R4** the climb stops after 2 to 4 rounds. **R5** precision for stories after round 2 under .6: common names ("Revanth Reddy") join different matters.
*Pre-mortem:* shuffled news is easy to beat, because topics also share words, so the cut may be too low; one large story (voter lists, 27 articles, 351 of 1,012 pairs) rules the score; 340 stories are mostly single articles, where the recursion equals the plain tree; my labels follow words in headlines too, which favours all word methods alike.

**Rehearsal on made-up news (2026-12-25 00:26, before the run):** events alone .38, normal tree .56, recursion .78, without the correction .88. With the best height seen with labels, tree and recursion are **equal** (.853, .855): the gain comes from finding the height, not from better likeness. The normal tree has a harder job with the rule for the height, because its joins mix events and stories; so W2 tests the **whole system**, and the best heights are reported beside it. The correction stays as planned, although RAW was better on made-up news.

## Result (2026-12-25 00:29, valid; `results/look97/recount.txt`)
**W1 NOT PASSED. W2 NOT PASSED. E NOT PASSED.** So by the rule set before: *it does not (yet) really work on our news.*
| Stories, fresh news (AI labels) | precision | recall | F1 | item by item (B3) | best height seen with labels |
|---|---|---|---|---|---|
| events only | .925 | .219 | .355 | **.844** | - |
| normal tree, no time | .690 | .423 | .525 | .835 | .594 |
| **recursion** | .535 | .594 | **.563** | .795 | .608 |
| groups by mean (BAG) | .444 | .668 | .533 | .713 | .591 |
| no correction (RAW) | .429 | .624 | .508 | .737 | .579 |

- W1: +.208 (-.074 to +.395). W2: +.038 (-.196 to +.208). E: events .601 with two rounds, .638 with one: -.037 (-.094 to +.003), better on 0 of 3.
- The correction by shuffled news helps: +.055 (+.008 to +.126) against RAW (described).
- *Predictions:* R1 failed (I said 60% for passing). R2, R4 (two to three joining rounds, then a stop) and R5 held. R3: did not pass, as said, but the loss is larger than the range.

### Why (looked at after the verdict, exploratory; `results/look97/why.txt`)
1. **Few large stories decide.** The voter lists are 351 of 1,012 true pairs. Without them: normal tree .572, **recursion .493**, events only .428. The lead over the tree is that one story. Item by item the recursion is the worst of the three.
2. **It climbs to the wrong kind of level.** 522 wrong pairs, 343 of them in five groups. The largest joins unrelated rulings of the Telangana High Court; others join sports, drug arrests, Assembly quarrels. These things are alike in **kind**, not one matter. Shuffled news cannot see this: words of one kind really do go together.
3. **It does reach stories:** in 30 of 33 stories with several events at least two events are joined (events only 17, normal tree 27).
4. **Public headlines (described):** there the climb works round by round without labels: F1 .226, .539, **.825** with precision .97, then it stops by itself. Ten very different long stories; every kind is one story there. The normal tree with the same rule stops at .065, with the longest steady stretch it had found them (look91), and its best height gives .908.

### Lesson
The system finds **a** level above events, but in everyday news the next level is a mixture of *story* (same matter) and *kind* (same sort of thing). To separate them the likeness must know **what** agrees: names of the matter (persons, places, projects) speak for a story; words of a kind (court, directs, arrested, seeks) do not.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| look97 | find stories by using the same rule again on events | not passed: .563 against .525 and .355, intervals over 0; joins kinds of news | the correction by shuffled news; story and kind must be told apart |

**Added 2026-12-25 00:52, outside review:** scores and code hold. The rule for the height prefers the level with most joins and can skip stories (made-up rooms; on public headlines it stopped at .36 where .04 was best). On our news it landed near the best height, so the verdict stands.
