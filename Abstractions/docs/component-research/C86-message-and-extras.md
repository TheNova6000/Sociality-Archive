# C86. Two levels inside a story: message and extras

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25. The owner: *"but still man its bad"*, *"yes build the two levels and show me those 3 stories"*. Preview; the app is not changed.

## What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| the same message with a small addition stands in several boxes | the owner's truce story, C85 | a box that shares a core of words takes every headline that holds 80% of it; the rest is grouped again; additions are shown below |
| truce/ceasefire, begin/start, accuse/blame are different words for us | Ukraine story | a hand-written list of 26 lines of news words with one meaning |

## look118 (`code/two_levels.py`, `two_levels_score.py`; 2026-12-25 17:39; 11 used events, headlines, truth by AI readers)
| | F1 | right | found |
|---|---|---|---|
| boxes, as in the app | **.501** | .53 | .48 |
| messages, best of 16 settings | .415 | .44 | .40 |
| messages, setting shown to the owner (.8, 6 words) | .398 | .37 | .43 |
| boxes with the list of meanings | .502 | .52 | .49 |
| messages with the list, best | .411 | .42 | .40 |

**The truce story became clearly better (the warning of China got its own box); on the 11 judged stories the rule is worse.** One good example is not a proof. Not adopted. The list of meanings changes nothing measurable; its phrases ("takes effect") did not work yet.
*Reading:* a shared core is mostly the subject (dense fog, Delhi, flights), not the message. In Delhi 19 of 27 headlines fell into one box, refunds and Amritsar among them. Counting words does not tell subject from message.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| look118 | message and extras | .50 to .40 at the shown setting, .415 at best | no |
