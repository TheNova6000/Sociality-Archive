# C82. Bundles of the same information: zooming in, used inside one event

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25. The owner: *"after getting classes we stopped and narrowed down and repeated and weights of words repeating will decrease and rare words will be main things ... get that experiment ... what if we do that and see if it fits?"*
Goal behind it: an event is split into bundles of the same information; bundles in order of time make the timeline.

## What we have (our own records; no new sources read)
| We learned | From | What it changes |
|---|---|---|
| splitting a found group again works (+.227) | look98, C59 | the same program, unchanged, now inside an **event** instead of a wide room |
| weighing words anew: +.020, not shown, for **stories** | look98 | inside an event all share the names, so it may matter more here: old weights stay as control |
| without the check it invents in every empty room | look106, C70 | the check stays; the unchecked arm is shown beside it, as the owner asks |
| the check is too strict for small rooms | look98 | only the five largest events first |
| today's bundles: almost equal headlines only, 24 events with two or more | `data/events.json` | they are the comparison |

## look111 (`code/bundles/look111.py`; titles only, as many articles have no excerpt)
Events: the five largest in `data/events.json` of 2026-12-24 (64, 50, 45, 40, 36 articles), as the live app groups them, wrong joins included.
Arms: **NEW** (weights renewed inside, checked), **FREE** (the same without check), **OLD** (archive weights, checked). A bundle = a group of the finest rung.
| Mark, fixed before the run | |
|---|---|
| **B1** it does not invent | NEW splits at most 10 of 100 shuffled copies of the events (20 each) |
| **B2** it fits | excerpts were **not** used. Without the words of the two titles, excerpts inside a bundle are more alike than when bundle names are dealt out at random (999 deals, p < .05) in at least 4 of 5 events |
| **B3** | the owner reads the bundles; no mark by machine |
FREE is read by the same two marks. *Predictions:* B1 holds for NEW (80%), FREE invents nearly always; B2 NEW 50%, FREE 60%. NEW and OLD nearly the same.
*Pre-mortem:* titles are short; wrong joins of the event look like bundles, and splitting those would pass B2 without being "information".

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| **look111** (2026-12-25 14:51) | do bundles come out by zooming in? | B1 passed (0 of 100 shuffled copies split); **B2 not passed (2 of 5)**; to the eye good | not adopted; candidate for bundles |

## Result of look111 (`results/look111/recount.txt`, `time.txt`, page `results/look111/timeline.html`)
| Event | articles | NEW: bundles | excerpts, p | OLD weights: bundles |
|---|---|---|---|---|
| Hasina returns | 64 | 10 | .071 | 1 |
| Trump meets Eisenkot | 50 | 11 | .522 | 8 |
| strikes and truce, Ukraine | 45 | 6 | **.002** | 1 |
| Khelo India Games | 40 | 3 | **.007** | 3 |
| fog in Delhi | 36 | 1 | none | 1 |
1. **New weights matter here:** two events split only with them. That differs from stories (look98). Seen on five events, no mark had been set for it.
2. **FREE = NEW** on all five events, and it too split none of 100 shuffled copies. So the check changed nothing here; it stays, because of look106.
3. **Dates were not used, yet bundles follow time** in 3 of the 4 split events (hours apart inside a bundle against by lot: 22 / 33, 14 / 28, 7 / 9, each p .002; Games 86 / 89, p .188). *Looked at after the run: a clue, no passed mark.*
4. **B2 was not reached.** Excerpts are missing or repeat the title, so few words were left; that may be the reason and is not shown.
5. **Mistakes seen by reading:** the death toll does not part (7 and 8 dead, 10 to 20 dead stay together); "Trump meeting" sits with a protest title; "Bangladesh tightens security" sits with "Dec 25 to 27"; the largest bundles are topics rather than one piece of information; the fog event is not split.
*Predictions:* B1 right; FREE wrong (it invented nothing); B2 for NEW 50%, not passed; "NEW and OLD the same" wrong.
**Next, if the owner agrees:** the owner marks bundles of 5 other events before seeing the result; numbers handled apart (a changed number = new information).
