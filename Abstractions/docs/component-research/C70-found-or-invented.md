# C70. Is a level found, or invented?

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25. The owner: *"while we go right back into another abstraction like recalculating weights with newer weights do u really think the system is doing correct thing? if there is no abstraction underneath is the system really gonna give the same abstraction we gave it? or it will invent one?"*
Sources: over-clustering in cell biology (Grabski 2023, DenAdel 2025, in [survey zoom-in](../../Abstractor/docs/surveys/zoom-in.md)): choosing features again inside a group and testing on the same data finds groups that are not there. Cards C59, C60.

## What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| A tree gives groups for any data, also for noise | its nature | the question must be asked of news whose inside is known |
| New weights are counted from the same articles that are then split | C59 | they can make chance look like a pattern |
| On 2026-12-25 01:12 I took the check against shuffled copies out of the way down ([C60](C60-clean-test-stories.md)) | made-up rooms, share of pairs put right | that looked only at pairs put apart, not at groups invented |

## look106 (`Abstractor/code/recursive/invent.py`, `results/look106/invent.txt`; made-up news, 42 rooms of each kind, run on the laptop in one minute)
| What is really inside | true levels | weights | check | rooms split | levels found | **articles in invented groups** |
|---|---|---|---|---|---|---|
| **nothing** (24 unrelated articles of one kind) | 0 | new | **no** | **100%** | 1.4 | **60%** |
| | | old | no | 100% | 1.3 | 41% |
| | | new | yes | 9% | .1 | 6% |
| | | old | yes | 12% | .1 | 5% |
| one event, 12 reports | 0 | either | either | 0% | 0 | 0% |
| 5 stories | 1 | either | either | 100% | 1.0 | 0% |
| 4 stories of 3 events | 2 | either | either | 100% | **1.3** | 0% |

**Answers**
1. **If nothing is underneath, it invents** unless it is checked: every room is split, and new weights invent **more** (60% of the articles against 41%).
2. **With the check against shuffled copies it mostly says "nothing here":** 9 to 12% wrong alarms (aimed at 5%).
3. **If something is underneath, it gives that back:** one event stays whole, five stories come out as five stories.
4. **It also misses:** of two true levels it finds 1.3. Small events inside a story are not seen.
5. New weights bring nothing here that old weights do not; look98 on real news said the same (+.020, not shown).

**Correction of C60:** the system frozen for the story test (`final.py`) goes down **without** the check. That was wrong: it would invent groups in rooms of unrelated articles. The check goes back in before that system is used; its fingerprint is void. Nothing had been run with it on real news.
*Limits:* made-up news is cleaner than real news; only the bits rule was tested.

**Rule from now on:** no level is reported unless the same procedure, run on shuffled copies, does not show it.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| look106 | found or invented? | unchecked: invents in 100% of empty rooms; checked: 9 to 12%; true single events never split | the check is compulsory; old weights are enough |
