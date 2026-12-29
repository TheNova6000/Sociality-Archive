# Plan: does real news have levels?   (experiment 1, look94)

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

Written 2026-12-24, before any run. Status: **agreed by the owner ("lets go with the levels test first"), changed as listed below, sent 2026-12-24 23:56, before any score.** **Read 2026-12-25 00:00: NOT PASSED, see the end.** Bars are the session's proposal; the owner may set others.

## Changes made while building, all before any real data was scored
| Change | Why (made-up news) |
|---|---|
| **A look inside** every real group, words exchanged only among its own members | with two hidden levels the first version found the 6 stories and none of the 30 events: an event hidden in a story must be compared with its story, not with all news |
| Each group has its own probability; false finds held at about 5% (Benjamini and Hochberg) instead of beating the luckiest group of every copy | too strict: 11 of 30 events found, now 21 |
| 400 copies for the comparison, 100 more to count wrong alarms; the test is void above 8% on average | with 120 copies the bar was too shaky |
| L1 is read on the **lowest** groups; L2 also counts levels found inside | follows from the look inside |
| The climb of look93 is left out as second opinion | it does not rest on real news |
**What the program can see:** stories 6 of 6. Events inside stories: 28 to 30 of 30 if an article carries 7 or more of the event's 10 words, only about 5 of 30 if it carries 5. So "nothing found inside" does not mean "nothing there". Without structure: nothing found.

## Question
Climbing from single articles upwards: are there groupings that last longer than chance, and is there a second rung above the first?

## What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| A shapeless cloud also splits somewhere | survey 4 | every rung is compared with shuffled news |
| Events rest at different heights; no single cut fits all | look92: the ladder's groups halve from rung to rung | each group has its own **birth and death**; no search for one common zoom |
| One rising pull does not rest on real news | look93, read before any run of this plan | again: birth and death for each group; the climb is second opinion only |
| Most missed pairs belong together only as a group | [MISSED-PAIRS](MISSED-PAIRS.md) | the second rung compares **groups**, not articles |
| Equal words find as many true pairs as meanings | [WHY-IT-WORKS](WHY-IT-WORKS.md) | equal words only: simpler, and it can be shuffled honestly |

## How
**Rung 1, articles into groups**
1. Each article = its words with their importance. Likeness = matching, equal words, 48 hours.
2. Tree by `recipe`. For every group: born at the likeness where it forms, dies at the likeness where it joins something else. **Life = log(birth / death).**
3. **Shuffle:** exchange words between articles of the same day so that every article keeps its number of words and every word its number of articles. Togetherness of words is destroyed, nothing else. 200 shuffled copies.
4. A group is **real** if it lives longer than the longest-lived group of the same size class in 95% of the copies.

**Rung 2, groups into larger groups**
5. The real groups of rung 1 become single items: a bag of all their words. Left-over articles stay items of one.
6. The same again, with 96 hours instead of 48; the shuffle now exchanges words between these items. So rung 2 cannot live on what rung 1 already explained.
7. Again for rung 3, until nothing real is found. **The number of rungs is the height of the ladder.**

**Second opinion:** the climb (`descent.py`) on rung 1; do its long-lived groups agree with those of the tree?

## Checks
- Shuffled news treated as real news must give no rung in at least 95% of cases. If not, the test is void.
- Made-up news with two levels must give two rungs, with one level one rung, with none none.

## What counts
| Outcome | Bar | Meaning |
|---|---|---|
| **L1** first rung | real groups found in all three sets, and their pairs are true events with precision .80 or more | the ladder has a first step, found without a chosen cut |
| **L2** second rung | at least one more rung in two of three sets | first sign of abstraction above events |
| **L3** the rungs mean something | rung 2 read by hand, 30 joined groups mixed with 30 random pairs of groups, without knowing which is which: 70% or more called "same story", random ones 15% or less | only then may we speak of stories |

**Predictions:** L1 holds, precision .80 to .95 but recall only .30 to .50. L2 holds in at least two sets. L3 uncertain: 50 to 80% "same story". Tree and climb agree on 60 to 90% of the real groups.

## What may go wrong
1. The shuffle is too kind: words also go together by topic ("police", "arrested"), so chance groups are easy to beat and everything looks real. Precision in L1 guards against that.
2. Small groups of two live long by luck; so the size classes.
3. Rung 2 joins by common names (the Chief Minister) and not by story.
4. The three sets were used often; L1 is a check on old data, not proof. L3 is one AI reader; the owner's look counts more.

## Cost
Kaggle, about 10 to 20 minutes, word numbers only, no text. On the laptop: about half a minute to make the numbers.

## Result (2026-12-25 00:00; valid: shuffled news shows a rung in 6.0% of copies)
**L1 NOT PASSED. L2 NOT PASSED.** L3 not reached.
| Set | Real groups on rung 1 | Rung 2 | Found inside |
|---|---|---|---|
| 555 | 1 | 0 | 0 |
| 379 | 0 | not reached | 0 |
| fresh 563 | 8 (sizes 25, 10, 5, 3, 2, 2, 2, 2) | 0 | 0 |

Precision of the lowest groups .146, recall .082. The predictions for L1 and L2 failed.

### Why (looked at after the verdict; exploratory, 20 shuffled copies per set, `results/look94/why.txt`)
Middle values for groups of two:
| | True events | Groups in shuffled news |
|---|---|---|
| forms at likeness | **.36 to .41** | **.11** |
| joins others at | .17 to .23 | .05 to .06 |
| life = log of the ratio | .56 to .76 | .64 to .68 |

1. **The life of a group was the wrong measure.** It is a ratio: a chance pair formed at .11 and swallowed at .06 "lives" as long as a true event formed at .41 and swallowed at .23. The made-up news did not show this, because there everything outside the groups was equally unlike.
2. **How high a group forms does separate:** 132 to 176 groups per set form higher than all but about one per shuffled copy, 68 to 80 of them are one pure event. By life it is 19 to 26 groups, 6 to 11 pure.
3. **And something true remains:** events in real news do **not** rest longer than chance groups. They join their surroundings about as quickly as chance groups do. The same was seen in look93, where the climb did not rest. So with these likenesses real news has real groups, but **no clear gaps between the levels**: it is more a slope than a staircase.

### What may be said, and what not
- May: "The planned test of the ladder failed. Groups are real, resting places are not shown."
- Not: "News has no levels" (the measure was poor for that), and not: "132 to 176 real groups" as a result (seen after the verdict).

### What a second plan should change (draft, waits for the owner)
Measure **height**, not life. For the second level the shuffle must keep the first: events stay whole, only their belonging to stories is shuffled. The question is then: do **events** resemble each other more than events with exchanged words would? New bars, before any run.

**Added 2026-12-25 00:04, from look91:** on public headlines with ten marked stories the whole tree, **without time**, does rest: its longest steady stretch is the story level (.840, no labels). look93 and look94 had time in the likeness, which pulls stories apart. So the second plan must test stories without time.
