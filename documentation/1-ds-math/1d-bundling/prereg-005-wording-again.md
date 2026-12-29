# Pre-registration 005: shared wording, second attempt

> **Guide.** *What:* A plan written before its test, with the result added. *Use it when* you check what was promised and what came out. *Watch out:* locked: this line was added on 2026-12-25, nothing below was changed.

Status: **LOCKED on 2026-12-20**, before the new pairs were scored. Follows the failure of [004](prereg-004-wording.md).

## The change
Letter-piece cosine as before, plus:
1. hyphens, apostrophes and full stops inside words are removed first;
2. a pair is refused if each headline has a number the other lacks;
3. cut-off **0.85**, the best F1 with precision at least 0.90 on all 150 old pairs (0.92 / 0.86 / 0.89).

## Test
- 148 new pairs. No article from experiment 004 appears in them. Drawn from bands of the higher of letter-piece cosine and letter containment, shuffled, and labelled by AI (Claude) without the score.
- 19 are same wording, so one mistake moves recall by about 5 points.
- Borderline labels, decided before scoring: "hands over" / "to hand over" counts as same wording, though the tense differs.
- Run once. Same pass marks: precision at least 0.90, recall at least 0.80.

## Prediction
Precision passes. Recall is uncertain, because words added at one end still lower the cosine.

## Change log
(empty)

## Result
**FAILED, narrowly.** Run once on 2026-12-20: 15 right, 3 wrong, 4 missed. Precision 0.83 (mark 0.90), recall 0.79 (mark 0.80).

- *Wrong by our labels:* two headlines with the same words in a different order, and one with an extra place name. At least the "Dammam-Lucknow flight" pair may really be one agency report. The labels were not changed after seeing this.
- *Missed:* headlines where one paper added a whole clause.

**Decision: no third round of tuning.** Both failures have one cause: a headline is too short to show who copied whom. So:
1. Bundles are kept as a **"similar wording" hint**, with these measured error rates stated, never as proof of copying.
2. Confidence is given as a **range**. Low end: similar wording counts as one source. High end: each owner counts once.
3. Proper copy detection needs article text. That is a later version and needs its own pre-registration.
