# Survey: measuring how coverage changes

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Date: 2026-12-20. Labels as before.

## What to measure
| Measure | Question | Syllabus |
|---|---|---|
| Articles and owners per 6 hours | Is attention rising or fading? | Counting, pandas |
| First paper, and how long others took | Who led? | Time differences |
| **Drift** | Did the wording change? | Mean vectors, cosine |
| Rising words | What changed? | Difference of two vectors |

**Others:** [Chen et al. 2003](https://doi.org/10.1007/978-3-540-39857-8_7) model a news event's life cycle [record only]. [Trilling and van Hoof 2020](https://doi.org/10.1080/21670811.2020.1839352) group articles into events before analysing coverage; see the [1a survey](../1a-collection/survey.md).

## Drift
Split the articles at the middle of the time order. Average the vectors in each half. `drift = 1 - cosine(early average, late average)`.

**The problem:** two small groups of headlines always differ a little, so drift is never 0. A number alone means nothing.

**The fix, a permutation test:** shuffle the articles' order many times and compute drift each time. If the real drift is larger than 95% of the shuffled ones, time order matters. This uses only counting, with no assumption about distributions.

**Limits:** drift shows that the *wording* changed. It can't say why, or whether anyone intended it. It needs several articles, so small events get "too few to tell".
