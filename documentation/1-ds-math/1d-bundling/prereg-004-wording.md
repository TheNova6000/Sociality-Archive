# Pre-registration 004: which method finds shared wording?

> **Guide.** *What:* A plan written before its test, with the result added. *Use it when* you check what was promised and what came out. *Watch out:* locked: this line was added on 2026-12-25, nothing below was changed.

Status: **LOCKED on 2026-12-20**, before any method was scored.

## Answer key
- 150 pairs of headlines from different papers, from all collected news, not only Telangana. Up to 25 were drawn from each of six similarity bands, then shuffled and read without the score.
- The bands used letter-piece cosine above 0.35. So **pairs below that are never seen, and the sample favours that method.** Precision and recall hold for this pool, not for all news.
- "Same wording" means the headline differs only by spelling, punctuation, one or two words, or words added at one end. Labelled by AI (Claude), one labeller.
- 28 of 150 are same wording. Even-numbered pairs are dev, odd are test.

## Methods
Letter-piece cosine; Jaccard of 2-word runs; containment of 2-word runs. Cut-offs 0.30 to 0.95 in steps of 0.05, chosen on dev by best F1 with precision at least 0.90.

## Pass marks on test
Precision at least 0.90 and recall at least 0.80. Precision matters more: a wrong bundle hides an independent report.

## Prediction
Containment has the best recall, and letter-piece cosine the best F1.

## Change log
(empty)

## Result
**FAILED.** Run on 2026-12-20.

| Method | Cut | Dev P / R / F1 | Test P / R / F1 |
|---|---|---|---|
| Letter-piece cosine | 0.90 | 0.91 / 0.71 / 0.80 | 1.00 / 0.71 / 0.83 |
| Jaccard, 2-word runs | 0.70 | 1.00 / 0.57 / 0.73 | 1.00 / 0.71 / 0.83 |
| Containment, 2-word runs | none reached 0.90 precision on dev | | |

Recall 0.71 is below the mark of 0.80. The prediction was wrong about containment.

**Why, from reading the mistakes**
- Hyphens: "byelection" and "by-election" share few pieces.
- Words added at one end pull the cosine down.
- Containment accepts a headline that contains another but adds new facts ("Israeli forces kill 11 as ...").

**Next:** [prereg-005-wording-again.md](prereg-005-wording-again.md), on new pairs. These 150 are now used up for testing.
