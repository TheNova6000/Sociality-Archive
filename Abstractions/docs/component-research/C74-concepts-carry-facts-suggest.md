# C74. Concepts carry, facts suggest: on a trained space that knows places, people and things

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25. The owner: *"why dont we use meaning vectors for all of them ... similar articles having different words but same concepts will be sitting together"*, *"one way suggestion works when when we r measuring high weighted items like date time location"*, *"we want already trained working system which has vector for places locations and things lets use some pre trained components dude"*. Trained **tables** of vectors only; no language model (the owner's rule stands).

## Sources
| Source | Finding | For us |
|---|---|---|
| **Wikipedia2Vec**, 1812.06280 [abstract] | words **and Wikipedia pages** in one space, trained by which words and links stand together; ready files | a place or person is one point |
| **Yamada, Shindo 1909.01259** [abstract] | things found in a text by a dictionary, their vectors, **attention** picks the few clear and relevant ones; best on two text sets then | closest published relative of the owner's idea; theirs learns its attention with labels, ours is a rule |
| word2vec on Google News (Mikolov 2013) | 3 million words and phrases from news | rival table |
| Arora 1601.03764 [abstract] | about 2,000 "discourse atoms" | concepts as directions |
| our own look, end of C71 | our GloVe cut lacks Warangal, godown, Revanth; Hyderabad and Chennai .79, Monday and Tuesday .99 | facts must be compared exactly |

## What we learned and what it changes
| We learned | Change |
|---|---|
| Attention was one more voice beside counted words | concepts are the **judge**, nothing counted beside them |
| Judge and hints saw the same words | hints are **facts**: day, place, people, numbers |
| About 85% of wrong pairs come from joining two groups **on the public stream** (trial of EX31). *Corrected after review: on our own news most arise when a single article joins; 20% when both sides have three or more* | facts speak at every join |
| Plural rule and ignored word *fire* damaged the input | repaired first |

## Step 1, a look: what do the tables know? (`code/real_data/tables.py`)
Fixed list of public names and pairs, no news of ours. Wikipedia2Vec of April 2018 (100 numbers), word2vec Google News (300 numbers). *Expected:* Wikipedia2Vec knows Warangal, Revanth Reddy, K. T. Rama Rao; not HYDRAA, BRS (founded later).
**The design, arms and bar of the test follow after this look, before any score.**

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| **tables** (2026-12-25 10:41) | which table knows our places and people | **both know Warangal, Karimnagar, godown; none knows Revanth, HYDRAA, BRS as a party, KTR as a person** | word2vec Google News for a voice of meaning, beside counted words |

## After the review (2026-12-25 10:39)
[Review](../../Abstractor/docs/REVIEW-DIRECTION-2026-12-25.md): concepts as the **only** judge is not supported by our tests or by papers; meaning **beside** counted words is. The design is not built in this form. The look at the tables may finish, as a possible source for a voice of meaning.

### The tables in detail (`results/real-data/log-kaggle-levels-dev-tables.txt`)
| | our GloVe cut | Wikipedia2Vec 2018 | word2vec Google News (first 1.2 million) |
|---|---|---|---|
| Warangal | missing | near Khammam, Karimnagar | near Vijayawada, Karimnagar, Rajahmundry |
| godown | missing | near warehouse, storehouse | near FCI godown, gunny bags |
| nearest to *fire* | fires, fired | fires, extinguisher | **blaze**, fires, flames |
| fire and blaze | .69 | .59 | **.75** |
| warehouse and godown | - | **.69** | .48 |
| Hyderabad and Chennai (should be told apart) | .79 | .82 | .66 |
| Monday and Tuesday (should be told apart) | .99 | .92 | .74 |
| fire and court (unlike) | - | .29 | **.08** |

*Expected:* Warangal yes: right. Revanth Reddy and K. T. Rama Rao yes: **half right**, only the second has a page. HYDRAA, BRS no: right.
**Reading:** the owner was right that a trained space knows our places. Google News keeps unlike words further apart. People and bodies of the last years need exact matching in any case. The cut of Wikipedia2Vec lies in the output of the Kaggle notebook (`w2v.npz`), not on the laptop. Terms of the Google table: "other", private use.
