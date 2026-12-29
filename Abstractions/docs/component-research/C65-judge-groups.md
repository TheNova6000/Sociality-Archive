# C65. A rule that judges groups, not pairs

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25 in the loop towards 80 to 90% (the owner: *"research first implementation do deep research and implement document everything"*). Sources: [survey above-80](../../Abstractor/docs/surveys/above-80.md) (a helper's research), [audit](../../Abstractor/docs/AUDIT-2026-12-25.md) (a helper's review), cards C58, C59, C61, C63.

## What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| Right groups are mostly branches of our tree (ceiling .893); the cut is worth only .02 | audit | learn the decision **"do these two groups belong together?"** |
| A better guess per pair gives no better groups | look101 | train on the joins the method itself proposes, not on all pairs |
| A group knows more than an article (names most members share) | MISSED-PAIRS, C58 | clues of the group: what all members share, what only one side has |
| "Same story, another event" is the largest wrong join (92 pairs) | audit | clues **against**: names, numbers, words that one group insists on and the other never uses |
| Splitting by bits works, going down | look98 | bits saved by joining is a clue going up |
| Cut carried between days loses points | audit, survey | no cut: join while the learned chance is over one half |
| The ladder clue changes with the window | audit | left out; only clues of the two groups and their nearest rivals |
| Rarities moved the score | look100 | frozen: articles before 2026-12-24 14:00 UTC |
| 645 true pairs are too few | survey no. 1 | learning set 1: 1,992 more articles of all subjects |
| Headline and full text use other words | survey no. 3 | **body map:** from headline words predict the words of the body, learned from our own articles with text, no labels |
| Finley 2005: no gain on news from learned clustering; Santos 2022: +3.4 points | survey | honest expectation 0 to +.04 |

## The system
1. **Pair judge:** SMALL of look100 (13 columns) + likeness in the body map.
2. **Climb with a judge:** all articles alone. Always look at the most promising pair of groups (highest mean pair chance). A second rule says join or not, from:
   - pair chances between the groups: mean, highest, lowest, share over one half
   - text and first sentences: mean likeness
   - **shared core:** rarity of names, numbers and words that most members of both sides have
   - **conflict:** rarity of names and numbers that most of one side have and nobody on the other side
   - bits saved by joining, per article
   - sizes, hours between the nearest members, same paper
   - **rival:** how much better is this partner than each side's next best
3. Join if the chance is over one half; a refused pair of groups is not asked again until one of them has grown.
4. **Learning:** run the climb on the learning sets, write down every proposal and whether it is right (more than half of the cross pairs are true), learn the rule, climb again with it, add the new proposals, learn again (three rounds).

Every join can be explained: which names are shared, which speak against it, how many bits are saved.

## look102 (plan; numbers and bar before the run)
*Learning and trying:* the three old sets and learning set 1; one set is left out each time, everything is learned on the others. Obvious label errors of the audit are corrected in a **copy**.
| Arm | Tells |
|---|---|
| RECIPE, LEAD | the known ones |
| PAIRS | pair judge, average link, one cut (as look100) |
| PAIRS+MAP | does the body map help? |
| **GROUPS** | the climb with the judge |
| GROUPS without conflict, without bits, without rival | which clue carries it |
| GROUPS learned on the old sets only | do the new examples help? |

*Deciding for going on to the clean test:* GROUPS (best frozen form named beforehand: with the map if PAIRS+MAP beats PAIRS on 3 of 4 sets) minus PAIRS: better on 3 of 4 left-out sets and together above 0 in 90% of draws. Then freeze everything and run **once** on card C64's 1,324 articles against RECIPE and the live app.
*Predictions:* PAIRS .69 to .72; MAP +.00 to +.02; GROUPS +.00 to +.04, goes on 45%; .75 on the clean set 25%; .80 under 10%.
*Pre-mortem:* few proposals with a true answer; groups of two or three make up most cases, so group clues say little; the helper's labels of the learning set differ from mine; the map learns topics.

## Built and prepared (2026-12-25 02:24, nothing run on real news yet)
- **Learning set 1:** 1,992 articles, 1,531 events, **1,425 true pairs**; labelled by a helper agent under the same rule, two sweeps, about 450 excerpts (`code/news_local/learn1_labels.py`, doubts listed there). Sample checked by the session: 40 joined pairs, about 38 clearly right; 40 look-alikes kept apart, no error seen. *For learning only.*
- **Audit's label errors:** six of nine accepted after reading (old 26/386, 22/74, 184/204, 9/127; mid 73/80; fresh 198/230), made in memory only.
- **Judge of groups:** `Abstractor/code/groups/judge.py`. Made-up news .974; best cut of the pair tree, seen with labels, .916; doubling the window with strangers changes nothing.
- **Body map:** a headline finds its own body first among 1,500 in 30%, in the first ten in 89% (map never saw that article). Average taken out, else every headline looks alike.
- **Frozen base:** 19,330 articles before 2026-12-24 14:00 UTC.
- Program `look102.py`, reader `code/news_local/recount102.py`, rehearsed. **Waits for the texts** of the learning set (only 78 of 1,989 now).

## Result of look102 (2026-12-25 02:44, valid; `results/look102/recount.txt`, `why.txt`)
**DOES NOT GO ON: GROUPS .613, PAIRS .676, -.063, better on 0 of 4 sets.** Each set judged by what was learned on the other three.
| System | all | old | mid | fresh | learning set 1 (all subjects, first use) |
|---|---|---|---|---|---|
| **LEAD, plain mean** | **.690** | .757 | .728 | .655 | .682 |
| PAIRS learned on the old sets only | .684 | .754 | .754 | .643 | .675 |
| PAIRS + body map | .678 | .758 | .692 | .635 | .674 |
| PAIRS | .676 | .765 | .656 | .613 | .675 |
| **RECIPE** | .668 | .696 | .620 | .610 | **.678** |
| GROUPS, best form | .628 | .721 | .727 | .663 | .595 |
| GROUPS | .613 | .745 | .618 | .593 | .595 |

1. **The judge of groups tears large events apart:** recall .91 for events of two articles, .29 for those of 13 and more. A lower bar (.35) gives .656. No single group clue helps or harms by more than .01.
2. **1,425 new pairs did not help** the learned rules on the old sets (.710 without, .679 with; corrected by the review: on news of all subjects this was not tested, both arms are the same there).
3. **The body map does not help** the groups (+.002).
4. **Everything ends near .68 on news of all subjects**, also the recipe with its old cut.
5. Seen with labels, one cut for all sets: letters + words + first sentences .719, letters + first sentences .711, with text and words .708. Words had been missing from the mean.

*Predictions:* PAIRS .69 to .72: a little lower. MAP: right. GROUPS +.00 to +.04: **wrong**, it harms.
**Outside review (2026-12-25 08:20):** the self-check was too easy, its events had 1 to 4 articles. With events of 12 to 20 in the same made-up world the judge gets .807 and a plain bar .988. The way of climbing is fine (a perfect judge reaches .93 to .96), but the clues order right and wrong joins no better than the mean chance alone. While learning it saw almost no joins of large groups. So **this build** failed; the idea is not refuted.
**Lesson:** a rule taught pair by pair or join by join is taught the wrong thing. Fewer learned numbers, taught on the final score: card [C66](C66-adjust-the-space.md).

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| look102 | judge groups; body map; new examples | **failed:** .613 against .676; map +.002; new examples no gain | learning set 1 as a fourth branch |
