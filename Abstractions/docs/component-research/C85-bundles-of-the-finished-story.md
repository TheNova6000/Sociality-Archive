# C85. Bundles when the whole story is known

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25. The owner: *"dude can u see the issue the bundling is not working i think this is because we dont have full article"*, *"this is something we r seeing many of or all events"*. Development only, on the 11 judged events; no fresh test yet.

## What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| known message counts little, a small extra much: "extend trade truce by six months **amid tensions over chip exports**" had .20 said before | the owner's story, looked at word by word | the step of bundling is changed, not the text |
| "same main message" alone .70 to .74, with the present rule +.008 (-.017 to +.032) | look116, 503 sentences | known or new stays as it is; not adopted |
| today's bundles find 26% of the pairs of headlines the readers put together | look117 | group again inside the finished story, as for events |

## look116, look117 (`code/core_look.py`, `core_look2.py`, `bundle_look.py`, `bundle_look2.py`, `bundle_look3.py`)
Truth of the bundles: the earlier sentence a reader named for every known one. New and changed open a bundle. Line chosen on ten events, tried on the eleventh.
| Bundles | all sentences | headlines |
|---|---|---|
| today, one pass | .259 | .376 |
| average link, stems | .487 | .510 |
| **average link, near words from .6, line .30** | **.496** | **.500** |
| near words, headlines only | | .439 |
| the same with attention | | .394 |
| all three views | .417 | .446 |
| two readers with each other (7 events) | .801 | |

About 35 settings were tried, so .50 is flattering. In the app: F1 .501, right .53, found .48.
*Reading:* deciding once and in order of time was the fault. Attention: -.045 (-.061 to +.017), left out.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| look116 | is the main message the same? | no gain | - |
| look117 | bundles of the finished story | .376 to .500 on used events | in the app; fresh test open |
