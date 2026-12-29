# C53. A news memory from Bay's lab

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-24 21:58. The owner: "try bays lab ... we can reprogram it for any data ... modular memory". The session had put it aside as made for physics chat (C52); after reading the design that was wrong: the content is physics, the modules are not. The lab is read only; no neural network.

## What was read
`docs/System.md`, `research/Concept-Graph-Architecture.md` (sections 1 to 4 and 10), READMEs of e013 to e017, heads of `baylab/graph/*.py`, `baylab/memory.py`. [passages]
| Module of the lab | Measured there | For news |
|---|---|---|
| Count-based tagger and concept reader (TnT, e014) | tags 93.0% right, unknown words 77.0% | who, what, how many, and actions as concepts |
| Facts with support (e013 to e016) | support of 2 or more: 78% right; all facts about 65% | not the facts themselves: the **support of a combination**. Many articles hold "police" and "Hyderabad" together, few hold "oocyte" and "racket" |
| Session memory: activation, ln of the sum of t^(-d), d = 1/2 (10.4) | 7 of 7 dialogues (portfolio notes) | slower forgetting than e^(-hours/48), which found no pair two or more days apart in EX28 |
| Typed relations (IS_A, PART, CAUSES), questions, speech | 0.9% to 16% of answers | not used: a definition of physics terms is not an event |

## What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| Rarity of single words counts linked words several times ("Chief", "Minister", "Revanth", "Reddy") | wrong joins, C45 section 9 | rarity of the whole shared combination, counted in the archive |
| Facts as extra clues gave +.013, not shown | look80 | concepts from a real tagger, no hand-made lists |
| Fading too fast for late reports | EX28 | power law, 1/2 as in ACT-R, not tuned |

## look88 (plan, before any score)
*Methods:* LETTERS (recipe); SLOW (letters, power law); CONCEPTS (cosine, 48 h); SUPPORT (root of cosine x surprise of the shared combination, 48 h); MEMORY (mean of letters and SUPPORT, power law).
*Bar:* `recount_bench.py ... LETTERS`: 98.75% interval above 0, better on two of three sets.
*Predictions:* **W1** SLOW minus LETTERS -.05 to +.01 on our news (few late pairs). **W2** CONCEPTS -.06 to +.02. **W3** SUPPORT above CONCEPTS by 0 to +.05. **W4** MEMORY minus LETTERS -.02 to +.05.
*Part 2, described:* on the Gun Violence Corpus (used, so development) the power law against 48 hours, all cuts. *Prediction:* best F1 higher by .02 or more, with late pairs found.
*Pre-mortem:* only seven late pairs in the fresh set, so SLOW cannot show its strength here; an event reported by eight papers makes its own combination less rare; one shared rare word may be an accident; excerpts are missing for a quarter of the fresh articles.

**Result (2026-12-24 21:59, valid; `results/look88/`): none passes the bar. Slow forgetting is level on our news and much better on other news (described).**
| Our three sets | Precision | Recall | F1 | against LETTERS (98.75%) | 555 / 379 / fresh |
|---|---|---|---|---|---|
| **MEMORY** (all three modules, with letters) | .640 | .659 | .649 | +.007 (-.033 to +.046) | .649 / .648 / .650 |
| LETTERS | .661 | .625 | .642 | | .683 / .627 / .616 |
| SLOW | .670 | .602 | .634 | -.008 (-.040 to +.024) | .684 / .627 / .590 |
| SUPPORT | .537 | .657 | .591 | -.051 (-.107 to +.002) | .586 / .587 / .600 |
| CONCEPTS | .560 | .612 | .585 | -.057 (-.116 to -.002) | .571 / .605 / .587 |

| Gun Violence Corpus (development since EX28) | F1 at our cut .24 | best cut, seen with the labels | late pairs found there, of 148 |
|---|---|---|---|
| title and 32 words, 48 hours | .499 | .681 | 37 |
| **title and 32 words, power law** | **.596** | **.770** | 64 |
| whole body, 48 hours | .654 | .700 | 10 |
| **whole body, power law** | **.726** | .848 | 67 |
| whole body, no forgetting | .802 | .888 | 120 |

*Predictions:* W1 held. W2 held (-.057, at the edge). W3 held (+.006, tiny). W4 held. Part 2 held (+.089 at the best cuts).
*Review.*
- **Session memory is the module that works.** The exponent 1/2 was taken over, not tuned. It costs nothing shown on our news and gives +.097 at the unchanged cut on the other corpus. Of our own 15 pairs over 24 hours apart it finds 7, the recipe 4, MEMORY 10: few pairs, a hint only.
- MEMORY has the same best cut (.30) and nearly the same score on all three sets: steadier than the recipe, not shown better.
- The rarity of a combination (SUPPORT) adds nearly nothing to concepts alone: shared words that are linked are still shared, and the wrong pairs are the same story, where rare combinations are shared too.
- *Limits:* the corpus had been looked at in EX28, and that is where the need for slower forgetting was seen; so the gain there is no clean test. No interval was made for part 2.

## look89: the three memories as blocks (plan 2026-12-24 22:06, before any score; the owner: "yes build the three memory version ... test it on both")
| Block | In the lab | Here (`code/memory3/memory3.py`) |
|---|---|---|
| Knowledge, permanent | facts with support | how rare a letter piece, a concept, a shared combination is in all articles |
| Running | what is being worked on | the recipe: the newest articles grouped all at once, 48 hours |
| Session | episodes with activation | open stories; a group is compared with the whole story, times sum of (1 + days)^(-1/2) over its reports, at most 1; joining refreshes it |

*What we learned and what it changes:* reading all at once matters most (look86) = running memory; slow forgetting alone helps late reports but also weakens near ones (look88), so near and late are now two blocks; comparing with a whole story was worse one by one, article by article (main project, `deep-dive-miranda.md`, branch H and "second look": equal, .668), so no big gain is expected on our news.
*Methods:* SESSION (running and session on letters), THREE (also concepts and support), against LETTERS; SLOW and MEMORY from look88 beside them. Two cuts, c1 and c2 ("no session" is among the choices), chosen on two sets, used on the third.
*Bar, our news:* `recount_bench.py ... LETTERS`, 98.75% interval above 0, better on two of three sets.
*American corpus, described (development data):* the setting chosen on our three sets, unchanged; `recount89.py`, 98.75% intervals. No tagger there.
*Predictions:* **X1** SESSION minus LETTERS -.02 to +.03 on our news. **X2** THREE minus LETTERS -.02 to +.05. **X3** American corpus: SESSION minus LETTERS +.05 to +.20, more late pairs than SLOW. **X4** THREE minus SESSION there -.05 to +.05.
*Pre-mortem:* a big story attracts everything on its topic; two cuts on three sets may be luck; on one-topic news the support of combinations means little.

**Result (2026-12-24 22:08, valid; `results/look89/`): the separate session block does not help. Slow forgetting inside one block stays the better use of the idea.**
| Our three sets | Precision | Recall | F1 | against LETTERS (98.75%) |
|---|---|---|---|---|
| MEMORY (look88) | .640 | .659 | .649 | +.007 (-.033 to +.046) |
| LETTERS | .661 | .625 | .642 | |
| THREE | .653 | .631 | .642 | -.000 (-.042 to +.039) |
| SLOW (look88) | .670 | .602 | .634 | -.008 (-.040 to +.024) |
| SESSION | .675 | .583 | .626 | -.017 (-.047 to +.014) |

| American corpus, settings from our news | Opening: F1, late pairs of 148 | Whole body: F1, late pairs |
|---|---|---|
| LETTERS | .499, 0 | .654, 2 |
| SESSION | .527, 9 | .659, 4 |
| THREE | .499, 3 | .582, 0 |
| MEMORY | .548, 4 | .670, 13 |
| **SLOW** | **.596**, 18 | **.726**, 23 |

SESSION minus SLOW there: -.069 (-.126 to -.016) and -.067 (-.112 to -.029).
*Predictions:* X1 and X2 held. **X3 failed** (+.028, and fewer late pairs than SLOW). X4 held for the opening (-.028), failed for the body (-.076).
*Review.* The session block needs its own cut (.50 to .60 was chosen), and our news has only 15 late pairs to learn it from, so it was set too strict to link anything late. With the best cuts seen with labels it reaches .641 and .734 on the American corpus, still under SLOW (.655, .809). So it is not only the cut: two hard decisions in a row lose more than one soft one. Concepts and support do not travel: on one-topic news they harm with whole bodies.
*What stays of the lab's design:* its forgetting law, as one soft factor for all pairs. The blocks remain sensible for **keeping** stories over days (timelines, trust in facts), which was not tested here.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| look88 | concepts, support, slow forgetting, all together | MEMORY .649 against .642, not shown; on other news slow forgetting .596 against .499 at the same cut (described) | slow forgetting is the part to take; goes along, described, in the next clean test |
| look89 | running and session memory as two blocks; with concepts | ours -.017 and .000; American .527 and .499, slow forgetting alone .596 | one soft forgetting beats two separate blocks for grouping |
