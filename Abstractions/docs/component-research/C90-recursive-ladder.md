# C90. The recursive ladder in the general machine: weigh anew inside every group

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25. The owner: *"we need to make a function abstractor which takes in unlabedl data and gives out tree and remember all the new things we just learn the ladder recursive ladder can somehow find more inner classes we can test this"*.

## What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| on the hard step the smallest groups are lost: words .71, numbers .54 | EX36, EX37 | inside every group the translator starts anew: what all share fades, columns get their spread inside the group |
| weighing words anew split an event where old weights left it whole; for stories no gain | look111, look98 | worth a test on known levels |
| without a check it invents in every empty room | look106 | the luck copies are made and translated inside the group as well |

## EX39 (`code/recladder/ex39.py`; written before the run)
ONCE = the machine of EX37 (one translation for all). ANEW = the recursive ladder. Same sets, same seeds. 40 sets of steps 1 to 4 in numbers and words, 40 empty ones each, 20 empty sets of each of the five kinds, the five kinds themselves.
| Mark | |
|---|---|
| **R1** | fit of the smallest groups on hard, ANEW minus ONCE, 95% interval above 0, in words **and** in numbers |
| **R2** | invents in at most 4 of 40 empty sets of numbers and of words, and at most 10 of 100 of the five kinds |
| **R3** | five kinds: fit at the finest level at most .02 below ONCE and pieces at most .10 above, in at least 4 of 5 |
All three: ANEW becomes the standard of the library. Else it stays a switch, off, with its numbers beside it.
*Predictions:* R1 words 60%, numbers 35%, both 25%; R2 80%; R3 50%. *Pre-mortem:* in small groups a table made anew is mostly chance; in numbers, columns that carry only noise get full weight.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| EX39, EX39b (2026-12-25 18:36) | weigh anew inside every group | **R1 NOT PASSED, R2 passed, R3 NOT PASSED.** Numbers with much noise better (+.131), texts worse (-.103) | a switch, off |

## Fault in EX39, found when reading it: the words part is void
The made-up words carry their group in their letters (`w` + level + group + word). EX36 and EX37 compared whole words; EX39 used the translator for headlines, which also compares pieces of letters, so it read the answer (hard: 1.00 instead of .71). **The words part is repeated as EX39b with whole words, as planned.** The verdict of R1 cannot change by it: the numbers alone do not pass (+.006, -.008 to +.021). Also in EX39b: pictures with 12 draws of luck, because ONCE stopped early there (.39; EX37 had .845).

## Result (2026-12-25 18:36; numbers and kinds from EX39, words from EX39b)
| Fit of the smallest groups | once | anew | difference (95%) |
|---|---|---|---|
| numbers, medium | .88 | .90 | +.020 (-.015 to +.055) |
| numbers, hard | .53 | .54 | +.006 (-.008 to +.021) |
| **numbers, very hard (40 of 60 columns are noise)** | .35 | **.48** | **+.131 (+.108 to +.154)** |
| words, medium | 1.00 | .99 | -.007 (-.010 to -.005) |
| **words, hard** | .71 | .61 | **-.103 (-.126 to -.080)** |
| words, very hard | .54 | .49 | -.049 (-.060 to -.039) |

Invented in empty data: numbers 0 and 0, words 2 and 2 of 40, five kinds 3 and 3 of 100. Real kinds within the limits in 3 of 5 (needed 4): movement -.02, pictures more pieces.
**R1 not passed, R2 passed, R3 not passed.** It does not become the standard.
*Reading:* scaling the columns anew helps when most columns are noise for the whole but not for the group. In texts the archive of a small group is too small: rarity counted from 20 texts is mostly chance.
**Also seen: the tree depends on the draw of luck.** Digits, 12 seeds: 2 of 12 stop early (fit .46 instead of .84), with the recursive ladder 5 of 12. One split that fails by bad luck closes the whole branch.
*Predictions:* R1 25% for both, right; R2 80%, right; R3 50%, no.
