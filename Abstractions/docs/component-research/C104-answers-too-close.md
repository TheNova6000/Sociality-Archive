# C104. Answers too close: what H-JEPA solved, and our word vectors

> **Guide.** *What:* Card of one component: what others found, our look, what we take. *Use it when* you compare things by vectors. *Watch out:* our pair list was written by an AI and has 64 pairs; a look, not a test.

Opened 2026-12-27 16:23. The owner: *"we must work on vectors and using vector embeddings so similar words can cluster and be used in jurdging together"*; *"can u extract information from actual research on h jepa i heard they solved this problem somehow"*; *"they solved the issue of answers being too close so they used some method to solve this"*.

## 1. What H-JEPA is
Zhang, Terver, Rabbat, LeCun, Balestriero, 2610.06805, October 2026, preprint. A stack of predictors; each level predicts twice as far ahead **in a space of its own**. In a maze, success rises from 18% to 73% with three levels.

## 2. "Answers too close" is two problems
| Problem | What happens | Their cure | Read |
|---|---|---|---|
| **Collapse** | the easiest way to predict well is to give everything the same answer | **SIGReg:** look at the answers from many random sides; from each side they must spread like a bell. Without it the space shrinks to 1 to 14 useful directions of 384, and planning is worse than doing nothing | [passages, 2610.06805] |
| **Slow collapse** | the answers spread well, but only tell the background, which never changes | SIGReg **cannot** stop this; they prove that no rule about the spread alone can. They add a second question: *what was done between these two moments?* | [passages, same] |
| **Far things look near** | in many directions all large distances become alike | a second, higher space only for far comparisons: agreement with true distance .56 against .32 in the low one and .19 with one space (Reacher) | [passages, 2609.37644] |

## 3. Did they solve the levels? No
| Question | Answer |
|---|---|
| Who chooses how many levels, and how far each looks? | a person; each level a factor of 2. Lengths that fit the data are named as future work |
| Do higher levels keep what is slow and drop what is fast? | only where the two differ enough: gaps of 3 to 13 yes, 1.2 to 1.6 hardly |
| Are the levels the true ones? | a study with known levels (Foca 2026, zenodo 25596278; one author, not reviewed; 3,125 models): with 5 levels only about 2 are really different, and planning is best with 2 |

**So the question of this lab, which levels are real, is open there too.** Our equation asks exactly that, on much simpler data and without planning or pictures.

## 4. The same trouble in our word vectors
Words of like use lie close, whether they mean the same or not: truce-ceasefire .92, but father-wife over .7, Iran-Iraq .77, Monday-Tuesday .99. On the page of ten events, joining words above .7 gave *debate / discussion* and also *father / wife*, *early / later*, *victim / woman*.
**Look** (`code/newsbits/too_close.py`): 32 pairs that say the same, 32 that are only related.
| Vectors | told apart (1 = always, .5 = chance) |
|---|---|
| as they are | **.57** |
| ten strongest common directions taken away (Mu, Bhat, Viswanath 2017, 1702.01417 [abstract]) | .71 |
| every direction the same spread ("round", the plain relative of SIGReg; Su 2021, 2103.15316 [abstract]) | .67 |
| round, and *near to everybody is near to nobody* | **.72** |

Better, not good. **With a line that lets one false pair in 32 through, only 3 of 32 true pairs remain:** truce-ceasefire, blast-explosion, quits-resigns.
**What papers do about it:** they add word lists made by people; vectors alone cannot tell synonyms from opposites or neighbours (Faruqui 2014, 1411.4166; Nguyen 2016, 1605.07766; Mrkšić 2017, 1706.00374) [abstracts].

## 5. And attention? What we measured before
| Test | Result |
|---|---|
| look92, 24 December: articles as sets of word vectors, matched word by word | .643, the great step of that night |
| look108: does attention find the right meaning of a word? | **yes**, .847 against .500 |
| look108: does it find events? | no, .716 against .723 |
| look110, then EX32 with five times more questions | small gain, then **none** (.420 against .426) |
| EX32: vectors **beside** counted words | best neighbours of all (.289 against .245) |

**Vectors beside words, never instead of them.**

## 6. What we take
| From | Idea | State |
|---|---|---|
| SIGReg and "round" | take away common directions before comparing word vectors | in the copy `code/newsbits/meaning.py`, with a strict line; names, days, numbers and opposites never meet |
| word lists by people | **a small news dictionary:** vectors propose pairs, a person says yes or no, the list stays readable | I160 |
| a space of its own for every level | the owner's step 4, *adjust the space at every level*: make the space round again inside every box | I161 |
| what was done between two moments | - | nothing for us yet |

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| too_close.py, 2026-12-27 | do the cures part "same" from "near"? | .57 to .72; 3 of 32 at a strict line | vectors suggest, they do not decide |
