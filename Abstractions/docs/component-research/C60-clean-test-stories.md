# C60. Clean test: does climbing one step and zooming in beat the normal tree?

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

> **Void, 2026-12-25 08:34:** the frozen system goes down without the check against shuffled copies and would invent groups among unrelated articles (look106, card C70). The check must go back in and the system be frozen anew.
Opened 2026-12-25. The owner: *"yes label the new news and prepare the clean test"*. Before: cards C58, C59.

## What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| Zooming in helps; new weights do not | look98 | splitting kept, weights = rarity in the archive (simpler) |
| Narrow rooms were best, seen after the run | look98 | one round up, not two |
| The test against copies asked the wrong question in small rooms: a room of unrelated articles **should** split | made-up rooms below | no copies on the way down |

**Stopping rule, made-up rooms (`Abstractor/code/recursive/stop_trial.py`, 40 rooms each; share of article pairs put right, for clear 70% / 50% / 35%):**
| Room | against copies, 95% | **bits only (chosen)** |
|---|---|---|
| one story of 2 to 3 events | 1.00 / .93 / .86 | 1.00 / .93 / .86 |
| 2 stories | .96 / .88 / .74 | .98 / .92 / .80 |
| 3 stories | .85 / .89 / .85 | .86 / .89 / .85 |
| unrelated articles | .07 / .04 / .00 | .66 / .67 / .53 |
| 6 stories | .99 / .96 / .92 | .99 / .96 / .92 |

Known before: look98 had UNTESTED above NEW on real, used news. So the choice is not blind; the clean test judges it.
Correction to C59: "chance news wrongly split in 100%" was no fault of the rule. The way **up** keeps its test against copies.

## EX29 (plan, fixed before any method sees the articles)
**System:** `Abstractor/code/recursive/final.py` with `recursive.py` and `zoom.py`, frozen, fingerprint **bd8bc2f516538a35**. Nothing is tuned on the new articles.
**Articles:** English, about Telangana, after 2026-12-24 07:13 UTC, never scored. Labelled in parts, always before any method runs.
| Part | Articles | Events | Stories | Labels |
|---|---|---|---|---|
| 1 | 166 (12-24, 07:16 to 17:00 UTC) | 121 | 115 | `results/news-clean2/labels-part1.json`, e2c8c5244b2ed92e, AI, unchecked |

**Size:** the seen gain is +.069 with an uncertainty of +-.09 on 563 articles. To show such a gain with a chance of 80% about **1,900 articles** are needed (1.96 / 2.8 rule, uncertainty falling with the root of the size); at about 300 a day that is six days. **It is run once, when 1,900 are labelled, or not at all. No look before.** Part 1 alone would show nothing and spend the articles.
**Bar:** stories, ZOOM minus TREE, F1 over pairs, 95% interval above 0, stories drawn again 5,000 times. *Described:* B3, without the largest story, events only, rooms unsplit; and for events the recipe against the live app.
**Prediction:** gain +.00 to +.06; passed 30%. The gain was picked as the best of many, so it will shrink.
**Pre-mortem:** stories over six days are longer and the climb has no time in it; one large story may rule again; the labeller has seen how the system fails; labels are not checked by a person.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| not run yet | | part 1 labelled, system frozen | |
