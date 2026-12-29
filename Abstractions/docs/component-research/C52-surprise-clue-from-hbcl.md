# C52. The surprise clue: reading A, how much less surprising is B? (from HBCL)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-24 21:44. The owner's idea ("maybe use hbcl?", "u can use hbcl"). No neural network: allowed in version 1. HBCL itself is read only.

## Sources
| Source | How read | What we take |
|---|---|---|
| HBCL: `docs/Terminology.md`, `knowledge/memory.py`, `eval/memory_rescaling.py` | passages | mixed experts (cache, word classes); a memory of trigger links that **suggests**: P = experts x lift^strength / Z, strongest link counts |
| Ponte and Croft 1998, query likelihood; "Query likelihood, three decades later" 2612.25077 | abstract of the second | scoring a text by how well another text predicts it; large modern models do this better |
| Frej et al. 2018, 1801.03844 | abstract | a translation language model with word vectors: **no significant gain** over the plain one |
| Lavrenko 2002 (card C49) | search summary | language models were used for just this task, "do two stories report one event" |

## What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| Word vectors from outside show the topic, not the event | look83 | links and classes come from **our own** archive |
| Neighbours added to an article harm | look85 | nothing is added to an article; related words only become less surprising |
| A signal should suggest, not force | HBCL, EX24 | the memory multiplies, its strength is chosen by likelihood |
| Too many choices on few labels | E78 | all weights learned without labels, by predicting an article's excerpt from its own headline |

## look87 (plan, before any score on news)
Our 17,235 articles as word numbers (no words, no order, no links to pages); links, classes, weights and strength from the articles that are in no labelled set. Simpler than HBCL: no word order, no n-grams; classes by counts and k-means instead of its own method.
*Methods:* HBCL (all parts), CACHE (the article's own words only), MIX (mean of LETTERS and HBCL), against LETTERS. Same recipe around each: 48 hours, average link, one cut chosen on the other two sets.
*Bar:* `recount_bench.py ... LETTERS`: 98.3% interval above 0 and better on two of three sets.
*Predictions:* **W1** the parts of HBCL predict excerpts better than the cache alone (gain in log-likelihood per word). **W2** HBCL alone minus LETTERS -.06 to +.03. **W3** MIX minus LETTERS -.02 to +.04. **W4** HBCL above CACHE by 0 to +.04.
*Pre-mortem:* links join a topic, not an event (as GloVe did); 17,000 short texts are little; whole words lose the spelling variants that letter pieces catch; the clue rewards long shared texts.

**Result (2026-12-24 21:45, valid; `results/look87/`): none passes; HBCL's clue is level with the letters.**
| | Precision | Recall | F1 | against LETTERS (98.3%) | 555 / 379 / fresh |
|---|---|---|---|---|---|
| LETTERS | .661 | .625 | .642 | | .683 / .627 / .616 |
| HBCL, all parts | .622 | .654 | .638 | -.004 (-.062 to +.056) | .638 / .622 / .647 |
| CACHE only | .606 | .670 | .636 | -.006 (-.069 to +.049) | .627 / .662 / .632 |
| MIX | .639 | .625 | .632 | -.011 (-.050 to +.028) | .646 / .619 / .625 |

Learned without labels: background .68, cache .18, classes .14; memory strength .3; 58,762 links from 15,738 articles. Guessing excerpts from headlines: perplexity 5,979 with word frequencies only, 2,731 with the cache, **2,144 with all parts (-21%)**.
*Predictions:* W1 held. W2, W3 and W4 (+.002) are inside their ranges.
*Review.* The parts taken from HBCL do their own job: they predict words clearly better. That does not help to tell events apart: what follows a police word is known, *which* police case it is stays unknown. The same wall as GloVe, now with links from our own news. MIX does not gain either, so the clue sees much the same as the letters.

## Bay's Chat
Looked at because the owner named it: made for conversation, its knowledge is physics; its session memory (links with forgetting) is an idea for following a story over days, not for this clue. Not used.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| look87 | HBCL's cache, classes and trigger links as a clue | level with letters (-.004); predicts words 21% better than the cache alone | predicting words well is not telling events apart |
