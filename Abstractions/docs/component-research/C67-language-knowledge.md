# C67. Is knowledge of language the missing part? A comparison, not a new version 1

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

**Closed, 2026-12-25 08:20: the owner wants no language model in any version. This card is a measurement only.**
Opened 2026-12-25 after EX30. **The owner said yes on 2026-12-25 ("yes download the small sentence model and run the comparison").** A comparison only; it does not enter version 1 (Rules.md, 4 and 8: no neural networks in version 1; ask before downloading). Sources: [survey above-80](../../Abstractor/docs/surveys/above-80.md), [audit](../../Abstractor/docs/AUDIT-2026-12-25.md), card C51.

## What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| Matching, ladder, suggestions, judge of groups, adjusted space: all end near .70 | look84 to look103, EX30 | no further mixture of counted words |
| What is joined wrongly is one story with several events; what is missed is one fact in other words | audit, EX30 | both need the meaning of a sentence |
| On public headline pairs our word rule has .671, the best network in the paper .828, one person .900 | survey | the size of the gap that language knowledge can close, on pairs |
| We only **think** understanding is missing | audit | measure it once |

## The question
On the used sets (old, mid, fresh, learning set 1, clean set 3; 2,761 true pairs): how much better do the groups get if a small ready-made sentence model adds one more likeness to EQUAL?
| Arm | What |
|---|---|
| EQUAL | as it is |
| MODEL | likeness of a small sentence model on headline and excerpt, alone |
| EQUAL + MODEL | five equal parts |

Same way of grouping; one cut from the other sets; each set left out once.
*If the gain is .05 or more:* the limit is language, and the owner has a measured reason for a version 2. *If under .02:* it is not, and the search goes elsewhere (labels, the rule of an event, more days).
**Privacy:** the model would run on Kaggle; for it, **headlines and excerpts must leave the laptop** to a private notebook (up to now only numbers did). Or it runs on the laptop, about 5,500 short texts, some minutes, once. This too is for the owner to decide.

## look104 (plan, fixed 2026-12-25 08:01, before any score)
*Model:* all-MiniLM-L6-v2 (sentence-transformers; 22.7 million numbers, 91 MB, 384 directions; its page says it was trained on more than a billion sentence pairs, mostly web and science texts). **It was already in the laptop's cache: no download, no installation.** Computed with NumPy alone (`code/news_local/minilm.py`), checked against three example values of an older version of the makers' documentation, known from memory (equal to four digits; the page of today shows another model). Everything stays on the laptop.
*Input:* headline and excerpt, at most 128 pieces of words. Likeness = cosine, negative = 0, fading over 48 hours.
*Data:* old, mid, fresh, learning set 1, clean set 3: five used sets. Each is left out once; the cut comes from the other four (best mean over three neighbouring cuts).
*Arms:* RECIPE; EQUAL; MODEL; EQUAL + MODEL (one more equal part).
*Reading, fixed:* gain of EQUAL + MODEL over EQUAL of **.05 or more**, better on 4 of 5 sets: language is the limit. **Under .02:** it is not. Between: open.
*Predictions:* MODEL alone .62 to .72; EQUAL + MODEL +.02 to +.06 over EQUAL; .05 or more 35%; .80 reached under 3%.
*Pre-mortem:* a sentence model knows topics better than events, so stories may be joined even more; it never saw names of 2026; headlines are short; excerpts are missing for nearly half.

## Result of look104 (2026-12-25 08:07; `results/look104/recount.txt`; run on the laptop, 5 minutes)
**READING: OPEN. The sentence model adds +.038 (+.012 to +.066), better on 4 of 5 sets.** Between the two marks (.02 and .05).
| | P | R | F1 | without the largest events | old | mid | fresh | learning set 1 | clean set 3 |
|---|---|---|---|---|---|---|---|---|---|
| **EQUAL + MODEL** | .716 | .761 | **.738** | **.715** | .774 | .698 | .682 | .740 | .750 |
| EQUAL | .653 | .753 | .700 | .670 | .716 | .747 | .654 | .698 | .704 |
| MODEL alone | .635 | .698 | .665 | .622 | .606 | .474 | .519 | .688 | .716 |
| RECIPE | .613 | .647 | .629 | .618 | .667 | .598 | .617 | .652 | .567 |

1. **It helps where it is one voice among five, not alone.** Alone it is below EQUAL and very weak on the news of one state (.47 to .61), where all articles share a subject.
2. The gain is mostly **precision** (.653 to .716): it separates news that shares words, not only joins news told differently.
3. Its cut is .28 on every set and lies within .03 of the best one: it travels better than all before.
4. It is worse on `mid` (-.049).
5. On five sets EQUAL is above RECIPE by .070 (.009 to .121) (used data; on the clean test this was not shown).

*Predictions:* MODEL alone .62 to .72: right. +.02 to +.06: right. .80: not near.
**Outside review:** the numbers hold; the reference values stand in the makers' documentation v3.0.0. With the frozen cut .22 for EQUAL the fair gain is **+.031 (+.007 to +.061)**. A fifth voice of another kind (GloVe, body map, letters twice) gives .668 to .704.
**Lesson:** a small model that knows language closes about a tenth of the gap to 1, no more. .80 does not come from this model.
**Not for version 1.** For the presentation: a measured reason for a version 2.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| look104 | sentence model as one more likeness | **+.038 (+.012 to +.066)**, .738; reading: open | as comparison; version 2 |
