# C61. Everything together: what do all highs and lows say, and what is the best next experiment?

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25. The owner: *"how can we make use of all the data we found all the highs and lows ... even older system which has many things and also use of closure magnet and other tools"*. Aim: the highest score for **events** in our news (stories: card C60, waits for new articles).
**No experiment can be promised to win.** This card looks for the one with the best chance.

## 1. The evidence (three labelled sets, 645 true pairs, one setting chosen on two sets; AI labels; all used many times)
| Fact | Number | Source |
|---|---|---|
| Live app, normal recipe | .517, .642 (on clean fresh news .417, .616) | look86, EX27 |
| Highest ever here | text .665, rule with GloVe .662, rule on clues .659, news memory .649, profile .647 | look85, 83, 82, 88, 95 |
| Methods over .60 | 52 saved groupings, among them ten copies of the recipe | recomputed 2026-12-25 |
| True pairs that none of the 52 finds | **82 of 645**; found by all 209; by any 563 (with 885 wrong pairs) | the same |
| Voting of the 52, pairs only | half: P .674 R .636; quarter: P .619 R .704 (about .66); nine of ten: **P .834** R .505 | the same |
| **Both articles have text** (304 true pairs) | recipe .633, **text .697**, profile .627, rule .638 | `code/news_local/where_text.py` |
| **Not both** (341 true pairs) | recipe .652, text .633, profile .670, **rule .686** | the same |
| Articles with text | 430 of 555, 317 of 379, 336 of 563; two large papers refuse, about 60 to 80% can be had | C45 |
| Other news, whole body | .654 against .499 | EX28 |
| Second reader (AI) | .964 agreement | C48 |

**Reading:** voting over what we have ends at about .66: the methods read the same words. Text is new information, but TEXT uses it in the simplest way (a mean) and loses where text is missing. The rule looks best there (+.054 over TEXT, -.010 to +.114: not shown).
**Corrected after the review:** "never put into one system" was wrong. look80 did it on halves of the 555:
| look80, each recipe alone | F1 |
|---|---|
| learned rule on words, with text | .664 |
| plain mean of letters and text | .697 |
| **plain mean of letters, text and first sentences** | **.727** (first sentences shuffled: .624) |

The simple mean beat the learned rule. It was the best of several on one set and was never tried on the other two.

## 2. Every tool: what it is good for, and its job
| Tool | Highs | Lows | Job in the draft |
|---|---|---|---|
| Letters, 48 h, average link | steady | other wording | clue, and the way of grouping |
| Matching by meaning, learned pairs | level, finds other pairs | cost | clue |
| Profile (names, numbers, actions apart) | .670 without text | many columns, few pairs | names and numbers as clues |
| GloVe in a rule | .662 | alone .243 | clue |
| News memory, slow forgetting | .649; other news .596 | level here | clue: second time scale |
| HBCL surprise | better at guessing words | level | clue |
| **Rare word phrases** (the owner, card C62) | at equal shared words 37% against 14 to 16% one event | nothing for pairs in other words | clue |
| Article text | .697 where present | missing for many | clues: likeness, names, first paragraph, copied phrases |
| Entropy ladder | stops by itself | too large for events | clue: how early on the ladder two articles share a group |
| Magnets | rings and curves on points; stories on made-up news | events .40 on made-up news | clue: share of temperatures at which two articles stay together |
| Closure, stay | local question (.81 on points) | as judge of whole answers | check of a finished group against its halves |
| Zooming in by bits | splits mixed rooms, +.227 for stories | events | the same check, other formula |
| Older point system: guide, judge | tables and points | EX26: the judge gave no gain on news | the principle "many clues, one learned rule" |
| Gradient descent, navigation, three memories, recursion for events | | .632, .249, .626, .601 | left out |

## What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| A plain mean with first sentences beat a learned rule | look80 | it becomes the main candidate |
| All methods read the same words | voting ends at .66 | text first, nothing else in the core |
| Every extra choice is mostly luck with so few pairs | look81 | few arms, about 10 clues, no own weight for text (checked: .652 to .658 against .665) |
| Old tools rework the same likenesses | look92, look93 | each is tested alone against its own shuffled copy |

## Outside review (2026-12-25 01:29; one reviewer; verdict: run after changes; 8 of 8 items walked)
| Finding | My check | Change |
|---|---|---|
| Done before in look80 | right | above |
| Forecast .68 to .70 is a ceiling seen with labels (.692) | right by its reasoning | .655 to .685 |
| Bars hardly passable: range about +-.045; a true gain of +.03 shows 24 to 30% of the time | taken over | one deciding comparison |
| Text clues need a flag and an own weight for letters; candidates also through text; how the cut is chosen was missing | right | written into the plan |
| Count of saved groupings: 49 or 52, small differences | not cleared up; nothing hangs on it | noted |
| Older judge: EX26 answered it | right | left out |

*Not followed:* the reviewer wanted "small rule minus TEXT" as the deciding comparison (about 5 to 10% to pass). Our aim is a better system than the present one, so the simplest strong candidate is set against the recipe.

## 3. look100, final plan (fixed before the run; waits for the owner's yes)
**Part A, the score.** Three sets, one cut chosen on two, used on the third; 48 hours, average link.
| Arm | What |
|---|---|
| RECIPE | letters |
| TEXT | mean of letters and text, where both have it |
| **LEAD** | mean of letters, text and first sentences, where both have them |
| SHUFFLED | LEAD with the first sentences dealt to other articles |
| SMALL | rule: letters, words, names, numbers, GloVe, text, first sentences, hours, same paper, flag "both have text", flag x letters. The rule for choosing the cut is learned on the other training set (as look83) |
| SMALL without text | the same without text and first sentences |

**Deciding comparison:** LEAD minus RECIPE, 95% interval above 0 and better on two of three sets. All else is described. On `mid` and `fresh` first sentences were never tried: these two are also shown alone.

**Part B, does each old tool know something new?** SMALL frozen, **one** clue added at a time, learned on two sets, error (log-loss) on the third:
| Clue | From |
|---|---|
| entropy ladder: the earliest rung on which both are together | C40 |
| magnets: share of temperatures at which both stay together | C39 |
| rare phrases beyond their words | C62, the owner |
| rarity of the shared word combination | look88 |
| learned pairs, matching by meaning | C54, C56 |
| HBCL surprise | C52 |

*Kept only if* it lowers the error on all three sets **and** beats its own copy shuffled among pairs of like likeness.
**Part C, closure and splitting by bits:** finished groups of LEAD with 4 or more articles; does the split remove wrong pairs better than the same sizes drawn by lot?

**Predictions:** LEAD .655 to .685, passes 30%. SMALL within .02 of LEAD. At most two of the six clues are kept, most likely learned pairs and phrases. Closure and bits 0 to +.02.
**Pre-mortem:** .727 was luck of one set; `fresh` has text for only 60%; the excerpt already is the first sentence for many papers; near things with one agency text are joined.
**What it can prove:** nothing final, all sets are used. The winner is frozen and goes to new articles, whose text must be saved in time.

## Changes before the run (2026-12-25 01:36; the owner: *"yes build it and run it on kaggle, save the text too"*)
- **New clues, the owner's:** *"a sentence has more meaning if it has been added by vectors of words in that sentence"*. An n-gram was one node that matches only itself. Now **window** = 3 neighbouring content words, **sentence** = a whole sentence, each ONE vector: the sum of its word vectors, rare words weighing more; names, numbers and unknown words have a direction of their own. Each takes its best partner in the other article. Not the mistake of look92: there a whole article was averaged. *Prediction:* window lowers the error a little, sentence does not.
- **HBCL surprise left out:** its numbers do not fit into the same sending; it was level (look87).
- **Kept only if** the error falls on all three sets **and** at most 5% of 40 shuffled copies are as good (the first rule kept a clue of pure noise in the rehearsal).
- *Check on made-up sets:* a planted window clue was found (error -67, copies -5); noise clues were not kept by the new rule except where they held something by construction.
- **Part C compares equal words only** (no word vectors): Kaggle takes at most 1 MB.
- Seven clues at 5%: one may be kept by luck about every third time.

## Result of look100 (2026-12-25 01:39, valid; `results/look100/recount.txt`, `check.txt`)
**DECIDING COMPARISON PASSED: LEAD (letters + text + first sentences) .689 against the recipe .625, +.064 (+.013 to +.115), better on 3 of 3.** Used data, AI labels.
**But:** the recipe scored .625 here and .642 before. The archive has grown from 17,000 to 20,000 articles, so the rarity of all words moved. Against the **old** .642 LEAD is +.047 (-.006 to +.099): *not* shown.
| System | F1 | against recipe here | against recipe of before (.642) |
|---|---|---|---|
| **SMALL + entropy ladder** | **.720** | +.094 (+.045 to +.146) | **+.077 (+.027 to +.130)** |
| SMALL + rare combination | .716 | +.090 (+.047 to +.138) | +.074 (+.029 to +.121) |
| SMALL (one learned rule, 13 columns) | .699 | +.073 (+.024 to +.126) | +.057 (+.006 to +.109) |
| LEAD | .689 | +.064 (+.013 to +.115) | +.047 (-.006 to +.099) |
| TEXT | .666 | +.041 (+.002 to +.080) | |
| SMALL without text | .641 | +.016 (-.022 to +.057) | |
| LEAD with first sentences dealt out | .481 | -.145 | |

All but LEAD were described, not decided beforehand; .720 is the best of seven additions and will shrink. On `mid` and `fresh` alone, where first sentences were never tried: LEAD .665, TEXT .649, recipe .608.

### The old tools, each alone against its shuffled copies (error on the unseen set; lower is better)
| Clue | change on old, mid, fresh | copies as good | |
|---|---|---|---|
| **entropy ladder** | **-39, -12, -79** | 0% | **KEPT** |
| rare word combination | -10, -10, -7 | 2% | **KEPT** |
| magnets | -1, +1, 0 | 100% | no |
| rare phrases | -2, +7, -3 | 62% | no |
| learned pairs, matching by meaning | +1, +3, -1 | 88% | no |
| window of 3 as one vector (the owner) | -6, **+10**, -4 | 10% | no: helps two sets, harms one |
| sentence as one vector (the owner) | -5, **+11**, -5 | 50% | no: the same |

**Is the ladder more than a bend?** The rule is a straight line in the likeness; a curve in the likeness alone brings the error from 1,159 to 1,052, the ladder to 1,029, both to **986**. So most of the ladder's gain is that bend, and a real part (-66) is its own: *it says whether two articles are together among their neighbours, not only how alike they are.* In F1 curve .713, ladder .720, both .722. The step from SMALL to SMALL + ladder is not shown by itself: +.021 (-.014 to +.057).

### Closure and bits on finished groups of 4 or more (36 groups, 18 of them one event)
Closure fell for **every** split, so it says nothing here; halving all: 72 wrong and 97 right pairs removed, F1 .689 to .620. Bits split 1 group. **Neither is a use for events.**

*Predictions:* LEAD .655 to .685: a little higher (.689), passed though I gave 30%. SMALL near LEAD: right. "At most two clues kept": right, but I named the wrong two. Window helps, sentence not: wrong, both mixed. Closure and bits 0 to +.02: wrong for closure.

### Lesson
Text and first sentences are the gain; one small rule holds the clues together; the entropy ladder is the first of the old tools that adds something for events, as a **clue**, not as the judge. Next: freeze SMALL + ladder + combination and test it on new articles with saved text.
**Word rarities must be frozen with the system:** they alone moved the recipe by .017.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| look100 | text and first sentences; old tools one by one | **passed** (+.064 over the recipe of the same run); ladder and combination kept | SMALL + ladder .720, candidate |
