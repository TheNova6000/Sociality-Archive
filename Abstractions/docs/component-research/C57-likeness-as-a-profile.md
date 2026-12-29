# C57. Likeness as a profile over many directions, not one number

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-24 23:43. The owner: *"keep all word vectors over hyperspace over all higher dimensions and use those directions with similarity like not compress whole document into one vector and also not compress whole documents into one dimension for similarity layer"*.

## In formal terms
| So far | Now |
|---|---|
| article = one vector (average) | article = all its word vectors (C56) |
| likeness of two articles = **one number** S | likeness = a **profile** (S_1 ... S_H): how much agrees in every direction, and how much is left over there |
| "how alike?" | "alike in **what**, different in **what**?" |

In a transformer this is **many heads**: each head compares in its own part of the space, and the heads are not added up at once. The final question "same event, yes or no" needs one answer, so the profile is brought together only at the very end.
Example: two court orders agree in actions and things, and differ in names. One event told by two papers agrees in names, numbers and things together.

## Sources [abstracts]
| Source | Finding | For us |
|---|---|---|
| 2309.04823, FaNS | news stories compared apart by who, what, when, where, why, how, then joined: agreement with people 37% higher than one overall comparison | for; it used a large language model to find the parts |
| 2111.08366, Aspire | papers matched part by part with optimal transport beat single vectors | for |
| 2601.03435 | asking for likeness **in a named respect** agrees far better with people than overall likeness | for |
| 1905.10650, 1905.09418 | most heads of a trained transformer can be removed with little loss; a few specialised ones do the work | expect few useful directions |

## What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| Title, body and names compared apart, then **averaged**: worse | look85, FIELDS -.035 | not averaged: kept apart, or weighted by a rule |
| Demanding a shared name harms | look85, NAMES -.032 | nothing is demanded |
| Facts as clues +.013, not shown; a rule on eight clues .653 | look80, look82 | the control is the same rule on single numbers |
| Matching beats averaging | look92 | every direction is matched word by word |

## look95 (plan, before any score)
22 numbers for each pair: matched importance in 5 kinds of words (names, numbers, actions, things, describing words) and 12 regions of the word space (found without labels), left-over importance in the 5 kinds. Pairs with a match under .12 count as strangers (this loses 26 of 645 true pairs, for all but LETTERS alike).
| Method | Labels used? |
|---|---|
| ONE: everything added up | no |
| **SPREAD:** ONE, higher when **several** kinds agree (entropy of the shares) | no |
| RULE1: logistic rule on single numbers (ONE, letters, time) | two sets, tested on the third |
| **PROFILE:** the same rule with all directions | the same |
*Bar:* against LETTERS, 98.75% interval above 0, better on two of three sets. *What the directions add:* PROFILE against RULE1, the same reader.
*Predictions:* **X1** SPREAD minus ONE -.02 to +.03. **X2** PROFILE minus RULE1 -.02 to +.04. **X3** PROFILE minus LETTERS -.03 to +.06. **X4** names and numbers weigh more than describing words; left-over names weigh against.
*Pre-mortem:* 48 columns learned from about 400 true pairs may learn luck; the tagger mistakes names in headlines; the regions may be meaningless; most articles agree in one or two kinds only, so the profile is thin.

**Result (2026-12-24 23:44, valid; `results/look95/`): the profile has the highest score so far, by a hair; nothing is shown.**
| Three sets | Precision | Recall | F1 | against LETTERS (98.75%) | 555 / 379 / fresh |
|---|---|---|---|---|---|
| **PROFILE** (rule on 22 directions) | .650 | .645 | **.647** | +.005 (-.044 to +.050) | .664 / .657 / .629 |
| ONE (all added up) | .646 | .643 | .645 | +.003 (-.055 to +.062) | .651 / .664 / .628 |
| LETTERS | .661 | .625 | .642 | | .683 / .627 / .616 |
| RULE1 (rule on single numbers) | .704 | .588 | .641 | -.001 (-.051 to +.050) | .688 / .639 / .599 |
| SPREAD (several kinds must agree) | .623 | .603 | .613 | -.029 (-.089 to +.028) | .631 / .602 / .601 |

PROFILE minus RULE1 +.007 (-.052 to +.065). SPREAD minus ONE -.032 (-.082 to +.014).
*Predictions:* X1 failed (SPREAD below its range). X2 and X3 held. X4 half: matched **names** close in time weigh most (+.37), then numbers (+.22); describing words weigh against (-.11); left-over names hardly count (-.06, -.03).
*Review.* What the rule learned makes sense: same names and same numbers within hours. But **the profile was still pressed into one number** (the chance of "same event") before the articles were grouped. So this was half of the owner's idea. SPREAD shows that demanding agreement in many kinds is wrong: short articles agree in one or two only.

## Deeper research (2026-12-24 23:44; the owner: "do a deep research on what im talking about")
**The idea has a name: a multilayer (multiplex) network.** Every direction is a layer: one layer links articles by names, another by actions, another by things. The articles are the same in all layers, the links are not. Nothing is added up.
| Finding | Source, how read |
|---|---|
| Adding layers up "leads to information loss and may obscure the actual organization"; keeping them apart finds smaller, overlapping groups that neither the sum nor the single layers show | 1408.2925 [abstract, passages] |
| **The method there is the map equation: our entropy ladder (C40), extended to layers.** A walker follows links inside one layer and now and then changes the layer | the same |
| Separate layers win when they are incomplete or unequally dense | PMC4690346 [abstract] |
| **Against:** adding up **helps** when the same groups show in many layers, and a limit after adding can help much for small groups | PMC5809009, PMC5125641 [abstracts] |
| Tensor methods: likenesses stacked into a block (article x article x direction) and simplified as a whole | 1807.03602, 1610.07126 [abstracts] |
| Search engines keep the whole word-by-word table and count how many matches are exact, near, far, instead of adding up | 1706.06613, 1711.08611 [abstracts]; neural, but the counting is not |
| Cosine is a sum over directions; each direction can be read as a shared meaning once the axes are chosen well (ICA) | 2406.10984 [abstract] |
| One to three directions can dominate a cosine | 2109.04404 [abstract] |

**Session's reading:** two articles about one event need not agree in all layers. What makes an event is that a **group** hangs together through several layers: A and B by names, B and C by numbers, A and C by things. Pairs pressed into one number cannot show that; layers can. It fits the 118 missed pairs, of which 67 hang together only through others.
**The honest doubt:** our layers all come from the same few words, so they say much the same, and then adding up is the better way (PMC5809009).

## Next (draft, look96, waits for the owner)
**Entropy ladder on layers:** layers names, numbers, actions, things, describing words, letters; a walker that changes layers with a small chance; groups by the shortest description; rungs by walking slower. Against the same ladder on the sum. It is judged group by group with the shuffle of [PLAN-LEVELS-1](../../Abstractor/docs/PLAN-LEVELS-1.md), because at events alone the ladder is weak (.435).

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| look95 | profile of 22 directions; several kinds must agree | .647 against .645 added up, not shown; .613 | names and numbers within hours weigh most; the layers must stay apart while grouping, not only while comparing |
