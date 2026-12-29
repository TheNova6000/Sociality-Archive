# Pre-registration 010: events again, with text and fading time

> **Guide.** *What:* A plan written before its test, with the result added. *Use it when* you check what was promised and what came out. *Watch out:* locked: this line was added on 2026-12-25, nothing below was changed.

Status: **LOCKED on 2026-12-20**, before any of the test articles were published. Follows the correction to [003](prereg-003-events.md).

## Question
Can we group a full archive into events, not just half of one?

## The method, fixed now
1. Similarity = average of two cosines: headline + excerpt (letter pieces) and article text (words). Papers without text use the headline only.
2. Multiply by e^(−hours apart ÷ 24). Two articles one day apart keep 37% of their similarity.
3. Group online as before, with cut-off **0.32**.

## How it was chosen
Best of 15 combinations (3 recipes × 5 fades) on all 555 articles already seen, taking the best F1 with precision of at least 0.80. Run: `pipeline/validate/compare_time_fading.py`.

| On the seen articles | Precision | Recall | F1 |
|---|---|---|---|
| Old method, cut 0.38, as in the program today | 0.66 | 0.52 | 0.58 |
| Old method, best cut | 0.83 | 0.35 | 0.49 |
| **New method** | **0.86** | **0.48** | **0.61** |

Picking the best of 15 flatters it, so expect less on new articles.

## Test
- All cleaned Telangana articles published from 2026-12-21 00:00 to 2026-12-22 12:00 UTC, **grouped all at once**. If there are more than 600, take the earliest 600.
- Labelled from headline and opening before any method runs on them. A person should check a sample.
- Run once. The old method (cut 0.38) runs beside it for comparison.

## Pass marks
1. Pairwise precision at least 0.80
2. Pairwise recall at least 0.50
3. F1 higher than the old method's

## Predictions
1. It beats the old method.
2. Precision passes.
3. Recall is uncertain. It was 0.48 even on the articles used for choosing.

## Change log
- 2026-12-22, before any test article was read or labelled: the collector was down from 2026-12-21 10:07 to 2026-12-22 01:39 IST. The first round after it raised the test window from 59 to 263 articles (counts only). Some articles may be missing, most likely from Times of India and The Hans India. The same applies to 012. Method, test window and marks are unchanged.
- 2026-12-22 02:15 IST, Sri Krishna's choice: an **early look** before the window closes, on the about 260 articles collected so far (published 2026-12-21 00:00 UTC to the time of the run), labelled and scored once. It is reported as an early look, not the final test. **So the 17:30 test is no longer clean**: most of its articles will have been labelled and scored already. It still runs as planned and is reported with this warning. Method and marks are unchanged.
- 2026-12-22 02:40 IST, **early look result** (264 articles to 02:00 IST, 215 events, 79 true pairs; labels `pipeline/labels/events-early-2026-12-22.json`, made by AI before any method ran, not yet checked by a person; run `pipeline/validate/early_look_events.py`). Old P 0.938 R 0.380 F1 0.541. 010 P 0.854 R 0.443 F1 0.583, fails recall. **012 P 0.812 R 0.494 F1 0.614, fails recall by one pair** (39 of 79; 40 would pass). Side experiment P 0.730 R 0.684 F1 0.706. Wrong joins were the same kind of news, not the same happening (Ekadashi prayers, Khelo India medals). Misses were mostly rewordings across papers, articles 5 to 12 h apart, and Times of India articles with headline only. Not the final result.

## Result
Run once on 2026-12-23 ~08:45 IST (`pipeline/validate/test_events_final.py`, output saved in `data/review/final-test-output.txt`). 379 articles, 290 events, 158 true pairs. **Not a clean test**: the 264 early-look articles had been scored before (see change log), and the labels are AI-made, with only the 9 doubtful cards checked by a second AI.

| method | P | R | F1 | B-Cubed | 95% range of F1 |
|---|---|---|---|---|---|
| old (headline, cut 0.38) | 0.879 | 0.367 | 0.518 | 0.917 | 0.38-0.66 |
| 010 (headline+text, fading, one by one) | 0.889 | 0.354 | 0.507 | 0.916 | |
| 012 (four clues, whole window) | 0.881 | 0.468 | 0.612 | 0.928 | 0.49-0.74 |
| side experiment (not judged) | 0.782 | 0.589 | 0.671 | 0.928 | 0.54-0.79 |

Ranges: resampling whole events, 2000 rounds (`review_events.ranges`), worked out after the scores.

**010: FAIL.** Precision passes (0.889 >= 0.80) but recall 0.354 < 0.50 and F1 0.507 is below the old method's 0.518.

