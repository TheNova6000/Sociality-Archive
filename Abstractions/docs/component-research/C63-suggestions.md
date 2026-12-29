# C63. The suggestion system: every tool hints, none decides

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25. The owner: *"we need to make whole sub system for suggestion similar to how we did in hbcl this is the sign again ... using all of those as suggestion all we tested use them as suggestion and try again"*. Before: [C43](C43-suggest-not-force.md) (HBCL's step for the point system), [C61](C61-everything-together.md) (the ladder fails as judge and helps as a clue).

## What we learned and what it changes
| HBCL measured (C43) | Here |
|---|---|
| Experts finish first; the suggestion multiplies afterwards: P' = P x lift^strength / Z. Forced in as an expert 0.5%, as a suggestion 2.5% better | the judge (SMALL of look100) never sees the tools; suggestions change its odds afterwards |
| lift = how many times more often than expected | lift = true pairs among pairs with this value / true pairs **the judge expected** there |
| Overlapping suggestions: the larger, not both | strongest raise and strongest lowering, not the sum |
| Letting a factor also lower: one of two changes worth 3% | arm UP against BOTH |
| Suggest the **kind**, not the word: largest step of its note | arm KIND: groups hint to groups |
| Dropping superfluous suggestions helped | arm DROP |
| Gates did not help | none; a sure judge is hardly moved anyway |
| In look100 half of the ladder's gain was only a curve in the likeness | the likeness itself is a suggester too, and alone the control CURVE |

## look101 (plan, before any run; one Kaggle run on the owner's word "try again")
**Judge:** SMALL of look100, unchanged.
**Suggesters (12):** entropy ladder, magnets, rare phrases, rare combination, learned pairs (matching), window and sentence as added vectors, zooming by bits (how long together on the way down), walker (closure's tool: does a walker from one article reach the other?), descent (pull and push), slow forgetting, curve of the likeness.
**Lift:** values cut into 7 classes; log((seen + 3) / (expected + 3)), at most 2 up or down.
**Fair learning:** for each test set only the other two are used. Each of them is judged by a rule from the other, so expected counts are honest; lifts from one are tried on the other to choose strength (0, .25, .5, .75, 1, 1.5; by error) and the cut.
| Arm | What |
|---|---|
| JUDGE | no suggestions |
| **BOTH** | strongest raise and strongest lowering |
| UP | raises only |
| SUM | all added |
| KIND | BOTH, half from the pair, half from the mean between the judge's groups |
| DROP | BOTH without suggesters that do not lower the error on the two learning sets |
| CURVE | only the likeness suggests |
| FORCED | all tools as columns of the judge |
| LADDER | SMALL + ladder as column, best of look100 (.720) |
| SHUFFLED | BOTH with every suggestion dealt among pairs of like likeness, 20 copies |

**Deciding comparison:** BOTH minus JUDGE, F1 on three sets, 95% interval above 0 and better on two of three. All else described: error, BOTH against FORCED (HBCL's claim), against CURVE (is it the tools?), against LADDER.
**Predictions:** BOTH .705 to .73, passed 25%; BOTH better than FORCED in error 55%; DROP keeps ladder and combination; KIND +-.02; CURVE gets half of the gain.
**Pre-mortem:** the strongest of 12 hints is often luck; lifts learned on two sets of about 200 true pairs; the sets differ in text; everything is seen data, a fourth look at the same labels.

## Result of look101 (2026-12-25 01:51, valid; `results/look101/recount.txt`)
**NOT PASSED: BOTH .698, judge alone .699, -.001 (-.030 to +.026).**
| Arm | F1 | error on unseen pairs (lower is better) |
|---|---|---|
| LADDER (look100, one clue as column) | **.720** | 1,029 |
| SUM of all hints | .719 | 1,101 |
| KIND, hints for groups | .705 | 1,115 |
| UP, raises only | .705 | 1,153 |
| JUDGE | .699 | 1,159 |
| **BOTH** | .698 | 1,110 |
| DROP | .694 | 1,102 |
| CURVE only | .693 | 1,121 |
| FORCED, all as columns | .678 | **981** |
| hints shuffled, 20 copies | .703 | 1,136 |

1. **The hints are real, but small:** none of 20 shuffled copies lowers the error as much as BOTH. Most of it (38 of 49) the curve of the likeness gives alone.
2. **A better guess for pairs did not give better groups.** FORCED has by far the lowest error and the worst F1. The groups depend on a few pairs at the border and on the cut, and the cut must be carried over from other days.
3. **"Suggest, not force" is not settled here:** in F1 the suggestion is ahead (+.019, -.018 to +.061), in error the forced form is clearly ahead.
4. **The tools mostly say no.** Strong lowerings (ladder -1.97, walker -1.63), hardly any raise. Raising alone does nothing: what the tools like, the judge likes already.
5. HBCL's "strongest only" was not better than the sum here (.698, .719; not tested against each other).

*Predictions:* BOTH .705 to .73: wrong. Better than FORCED in error: wrong. DROP keeps ladder and combination: wrong. KIND +-.02: right. CURVE half of the gain: more than half.

### Lesson
All these systems lie between .68 and .72, inside the noise of the three sets (about +-.04). **These sets can no longer tell our ideas apart.** Every further try on them picks luck. The simple system with the ladder stays the candidate; the next step is new news, not a new mixture.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| look101 | suggestions against the judge alone | **not passed**, -.001; error lower, groups not better | small rule + ladder stays |
