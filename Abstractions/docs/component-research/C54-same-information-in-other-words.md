# C54. Same information in other words, learned from our own groups

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-24 22:19. The owner: "do u think by this we can somehow cluster articles having same information? something which we ignored almost the full project"; the abstractor should make concepts and join like ones. Error aimed at: E80, one event in other words.

## Sources
| Source | How read | What we take |
|---|---|---|
| Shinyama, Sekine, Sudo 2002, Automatic paraphrase acquisition from news articles | search summary with abstract; paper not opened | papers reporting one event say the same in other words; names stay. No figures were found; a later source calls the yield limited |
| Androutsopoulos and Malakasiotis 2009, 0912.3747 | abstract | a paraphrase carries almost the same information |
| Bay's lab, e016 (merging concepts) | passages | merge only on evidence, never on shared words |

## What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| Word vectors, classes and trigger links join what is on one **topic** | look83, look87 | here two concepts must **replace** each other in reports of one event, and more often apart than together in one article |
| Adding whole neighbours harms | look85 | only single concepts are brought near, none is added |
| The surest groups are mostly right | EX27, 012 with precision .83 at a stricter cut | they teach; the labelled articles are kept out |

## Learned (seen before the plan; no labels, no scores)
1,094 events told by two or more papers in 15,738 free articles; **370 pairs**. Right by eye: hc = high court, gurgaon = gurugram, ceasefire = truce, quota = reservation, pak = pakistan, el nino in pieces. Wrong or only related: status = visibility, stock = subscription, bse = investor, deadlock = secretary. They move the likeness of 700 pairs of articles by .02 or more, of about 400,000.

## look90 (plan, before any score)
*Methods:* CONCEPTS, INFO (with the learned pairs), MIXC and MIXI (each averaged with letters), against LETTERS.
*Bar:* against LETTERS, 98.75% interval above 0, better on two of three sets. *What the learned pairs add:* MIXI against MIXC, described by the same reader.
*Predictions:* **X1** INFO minus CONCEPTS -.01 to +.03. **X2** MIXI minus LETTERS -.03 to +.04. **X3** MIXI minus MIXC -.01 to +.02: too few pairs learned for more.
*Pre-mortem:* 370 pairs touch few articles; related concepts join two events of one story; the groups that teach are those already alike in words, so the hardest rewordings are never seen.

**Result (2026-12-24 22:20, valid; `results/look90/`): the bar is missed; the learned pairs point the right way, by little.**
| | Precision | Recall | F1 | against LETTERS (98.75%) | 555 / 379 / fresh |
|---|---|---|---|---|---|
| MIXI (letters and concepts with learned pairs) | .646 | .642 | .644 | +.002 (-.040 to +.041) | .649 / .648 / .637 |
| LETTERS | .661 | .625 | .642 | | .683 / .627 / .616 |
| MIXC (the same without learned pairs) | .646 | .634 | .640 | -.002 (-.045 to +.038) | .649 / .639 / .633 |
| INFO | .552 | .647 | .595 | -.047 (-.109 to +.010) | .578 / .612 / .601 |
| CONCEPTS | .560 | .612 | .585 | -.057 (-.116 to -.002) | .571 / .605 / .587 |

What the learned pairs add: INFO minus CONCEPTS +.010 (-.021 to +.043), better on all three sets; MIXI minus MIXC +.004 (-.005 to +.015), better on two, level on the third.
*Predictions:* X1, X2 and X3 held.
*Review.* The abstractor learns true pairs by itself, and the only movement they bring is upwards, mostly in recall, as wanted; nothing is shown. The limit is the amount: 370 pairs from headlines and short excerpts. With whole article texts each event offers many more words, and more months give more events: that is the way to test the idea properly. It should be tried once there is more text, not tuned now.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| look90 | 370 learned pairs of concepts with the same information | +.010 on concepts, +.004 in the mix, neither shown | the way works, the data is too little; again with article text |
