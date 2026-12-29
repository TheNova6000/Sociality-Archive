# C88. Bundles by the owner's rule, on many cases

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25. The owner: *"run it across the data and lets take other cases too which have more bundles more articles like lets make a unit test covering much of possibilities to solve and make a generally good system"*.

## What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| the owner's bundle is one message with its reactions | C87 | new truth by this rule: 24 real stories, drawn by size with a seed before looking, two fresh AI readers (the same in 23 of 24) |
| 418 of 468 stories have one bundle in the app | survey | separate happenings may be hidden; 18 made cases with known bundles, 122 headlines |
| hints after the judge, gentle | HBCL, C43 | *kinds of happening* (arrest, win, protest, probe ...): headlines of different kinds are made less alike |
| "probe into a death" is about the probe | made cases | the kind that came into the story last counts |

## Development (12 open stories, 18 made cases)
| | real: pairs, B3 | made: pairs, B3 |
|---|---|---|
| always one bundle | .937, .939 | .527, .649 |
| now, line .12 | .946, .938 | .660, .803 |
| any common kind, pull .3, line .10 | .989, .982 | .757, .888 |
| **newest kind, pull .4, line .10 (chosen: best sum)** | .961, .969 | .848, .915 |

The kinds were written while looking at the made cases, which I wrote myself: their scores are flattering.

## The test, written before the locked stories were scored
12 locked stories (5 with two or more bundles), once, frozen as above. **B1:** B3 above the present app with both readers, and at least .93. **B2:** above "always one bundle". No mark for the interval: 12 stories are few.
*Predictions:* B1 60%, B2 65%. *Pre-mortem:* a reaction with another kind ("protest against") is torn off, although by the rule it belongs.

## Result of the one test (2026-12-25 18:01; `results/look120/locked.txt`; both readers give the same numbers)
| 12 locked stories | pairs | B3 | exact |
|---|---|---|---|
| always one bundle | .924 | **.921** | 7 |
| app before, line .12 | .859 | .889 | 5 |
| **new** | .918 | .916 | 6 |

**B1 NOT PASSED** (.916, needed .93; above the app: +.026, +.000 to +.079). **B2 NOT PASSED** (-.006, -.020 to +.000).
1. In none of the five locked stories with several bundles was a second one found. The kinds fit my made cases, not the world.
2. Seven of the twelve have one message, so "always one" is hard to beat.
3. Better than the app before on open, made and locked stories, so it replaces it. The locked stories are now used.
*Predictions:* B1 60%, B2 65%: both wrong.
**Unit tests:** `pipeline/tests/test_bundle_cases.py`, 18 cases; 7 stand in NOT_YET (accident with arrest and order; court case; earthquake; policy; same name; space mission; long story). They found a crash: headlines without a readable word.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| look120 | bundles by the owner's rule on many cases | **not passed** (.916; always one .921); better than before (.889) | in the app; unit tests |
