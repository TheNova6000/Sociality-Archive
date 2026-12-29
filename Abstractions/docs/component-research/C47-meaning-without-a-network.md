# C47. Meaning without a neural network: word vectors made by counting

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-24 19:34. Component: how two articles are compared (E80: one event in other words stays apart). The owner, 19:33: *"try to take best option tbh idk the better option"*.

## The options and the choice
| Option | Evidence | Rules | Choice |
|---|---|---|---|
| SVD of our own articles | main project tried it twice on the 555: "SVD doesn't help"; in a TDT paper "significantly worse" instead of TF-IDF; novelty detection with LSI: "only a slight improvement" [search] | fits | **not repeated** |
| Small sentence model | strongest in the papers (reports of 2026-12-24) | breaks "no neural networks in version 1", and needs our headlines on Kaggle | not run; stays the owner's choice for a later version |
| **GloVe word vectors** (Pennington et al. 2014 [known]) | averaging word vectors with rare words weighing more beats plain means and TF-IDF on short texts (De Boom et al. 2016 [abstract]); common direction removed (Arora et al. 2017 [known]) | a weighted factorisation of a table of word counts: linear algebra; public domain; **no news text leaves the laptop**: Kaggle only shrinks the public file | **chosen** |

**Against it:** general English of 2014: Indian names and new words are missing or poorly placed; averaged vectors bring topics together, and near topics are our other error (E81); it may join more wrongly than it finds.

## Plan of look83 (before any result)
*Clue MEANING:* for headline and excerpt, the mean of the word vectors, rare words of our archive weighing more, the common direction taken out, cosine. One setting, no menu.
*Methods, all as in look82 (one cut, chosen on two sets, used on the third):* BASE (recipe of EX27); MIX (mean of letters and MEANING, 48 hours); RULE (as OWN of look82, with MEANING as one more clue); OWN again as the control for RULE.
*Predictions:* **W1** MIX minus BASE -.06 to +.03; **W2** RULE minus OWN -.01 to +.03; RULE minus BASE 0 to +.05.
*Bar:* 98.3% interval above 0 and better on two of three sets, as in look82; W1, W2, and RULE against BASE.

**Result (2026-12-24 20:12, valid; `results/look83/`): none passes.** 93% of our words are known to GloVe. MEANING was given only for pairs alike at all in letters or words (634 of 645 true pairs).
| | Precision | Recall | F1 | |
|---|---|---|---|---|
| BASE | .661 | .625 | .642 | |
| MIX | .498 | .536 | .516 | minus BASE -.126 (-.188 to -.064) |
| OWN | .653 | .653 | .653 | |
| RULE (OWN and MEANING) | .644 | .681 | .662 | minus OWN +.009 (-.041 to +.050); minus BASE +.019 (-.040 to +.073) |

*Predictions:* W1 failed (worse than -.06); W2 and RULE against BASE held.
*Review.* Averaged word vectors see the **topic**, not the event: two court orders look alike. Mixed equally into the score they harm; a trained rule makes a little use of them. As Sitikhu et al. (C49) said for short news.
*What it means:* the last clue allowed by the rules does not lift the score. Word counting and word vectors end at .67.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| look83 | GloVe meaning, mixed in or as a clue of the pair rule | mixed -.126; in the rule +.009 | vectors of single words show the topic, not the event |
