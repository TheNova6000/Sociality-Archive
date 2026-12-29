# Pre-registration 012: events from the whole window at once

> **Guide.** *What:* A plan written before its test, with the result added. *Use it when* you check what was promised and what came out. *Watch out:* locked: this line was added on 2026-12-25, nothing below was changed.

Status: **LOCKED on 2026-12-21**, before any test article was read. How we got here: [deep-dive-miranda.md](deep-dive-miranda.md).

## The method, fixed now
1. **Four clues per pair:** cosine of headline + excerpt (letter pieces), title words, article text, names. Take the average of those we have.
2. **Time fades it:** multiply by e^(−hours apart ÷ 48).
3. **Average linking:** join the two closest groups, again and again, while their average pair scores at least **0.30**.

## On the 555 articles already seen
| Method | Precision | Recall | F1 |
|---|---|---|---|
| Old, as in the program today | 0.69 | 0.50 | 0.58 |
| 010: fading, one by one | 0.86 | 0.48 | 0.61 |
| **012: whole window** | **0.85** | **0.55** | **0.67** |

About 50 versions were tried on these labels, so expect less on new articles.

**One choice was a judgement.** Our rule (best F1 with precision of at least 0.80) picks cut-off 0.28, with precision 0.81. Cut-off 0.30 has the same F1 and precision 0.85, so it has room to slip. We took 0.30.

## Test
The same articles and labels as [010](prereg-010-events-again.md): published 2026-12-21 00:00 to 2026-12-22 12:00 UTC, at most 600, grouped all at once, labelled before any method runs. Run once with `pipeline/validate/test_events_final.py`.

**012 is the method we will judge.** 010 and the old method are reported beside it. If only 010 passes, we say so, and don't call it a success for 012.

## Pass marks (unchanged)
Precision at least 0.80, recall at least 0.50, and F1 above the old method.

## Predictions
1. 012 beats 010, and 010 beats the old method.
2. Precision passes.
3. Recall lands near 0.50 and could miss. The 95% range for F1 on seen articles is wide: 0.55 to 0.79.

## Change log
- 2026-12-21, before any test article was read: added a side experiment to the report, headline + text with cut-off 0.24. It is not judged. The method and marks above are unchanged. Reason: [does-the-score-mean-anything.md](does-the-score-mean-anything.md).
- 2026-12-22 02:15 IST, Sri Krishna's choice: an **early look** before the window closes, on the about 260 articles collected so far (published 2026-12-21 00:00 UTC to the time of the run), labelled and scored once. It is reported as an early look, not the final test. **So the 17:30 test is no longer clean**: most of its articles will have been labelled and scored already. It still runs as planned and is reported with this warning. Method and marks are unchanged.
- 2026-12-22 02:40 IST, **early look result** (264 articles to 02:00 IST, 215 events, 79 true pairs; labels `pipeline/labels/events-early-2026-12-22.json`, made by AI before any method ran, not yet checked by a person; run `pipeline/validate/early_look_events.py`). Old P 0.938 R 0.380 F1 0.541. 010 P 0.854 R 0.443 F1 0.583, fails recall. **012 P 0.812 R 0.494 F1 0.614, fails recall by one pair** (39 of 79; 40 would pass). Side experiment P 0.730 R 0.684 F1 0.706. Wrong joins were the same kind of news, not the same happening (Ekadashi prayers, Khelo India medals). Misses were mostly rewordings across papers, articles 5 to 12 h apart, and Times of India articles with headline only. Not the final result.
- 2026-12-22 ~19:45 IST, **official labels written, before scoring**. Pool `data/events_pool.json`: 379 articles (window to 17:30 IST; collection had a gap from 15:45 to 19:21 IST, filled by one catch-up round, see 001). Labels `pipeline/labels/events-2026-12-22.json`, made by AI: the 264 early-look labels kept **unchanged** (split "early"; not corrected after seeing the early errors, so they stay blind), and the 115 new articles labelled without running any method (split "final"). 379 articles, 287 events, 51 with 2+ articles, 179 true pairs. Doubtful calls, decided before scoring: Kumaraswamy murder, the Tuesday arrest of five and the plot (4 articles) kept apart from Monday's custody of the wife (5014) as a new development; Tuesday's cold-morning report kept apart from Monday's (5011); the US storm moving east joined to 6017; WTC-standings piece kept apart from the NZ win (6089); KTR's reply on "personal remarks" joined to his drugs-party reply (6176), not the debate (5012); the council drug speeches (Jupally, Sridhar Babu ×2) joined to the debate (5012); Congress women MLAs' demand joined to their protest (6163); the final roll "to be published" and "released" joined.
- 2026-12-23 ~08:40 IST, **labels checked before scoring** by a second AI (Gemini agent in Chrome, run by Sri Krishna, checking real news; not a person), on the 9 doubtful cards in `data/review/events-final.html` (blind page: no method run). Corrections file `review-final.json`. 7 right, 2 wrong, both applied: the drug-debate card mixed in the Council speech (#284, now its own event) and Sridhar Babu's statements (#285, #307, now one event of their own); the Congress women MLAs' demand for a debate (#278) split from their protest. Early labels unchanged. Now 379 articles, 290 events, 51 with 2+ articles, 158 true pairs. The other 42 groups and the single articles were not checked.

## Result
Run once on 2026-12-23 ~08:45 IST (`pipeline/validate/test_events_final.py`, output saved in `data/review/final-test-output.txt`). 379 articles, 290 events, 158 true pairs. **Not a clean test**: the 264 early-look articles had been scored before (see change log), and the labels are AI-made, with only the 9 doubtful cards checked by a second AI.

| method | P | R | F1 | B-Cubed | 95% range of F1 |
|---|---|---|---|---|---|
| old (headline, cut 0.38) | 0.879 | 0.367 | 0.518 | 0.917 | 0.38-0.66 |
| 010 (headline+text, fading, one by one) | 0.889 | 0.354 | 0.507 | 0.916 | |
| 012 (four clues, whole window) | 0.881 | 0.468 | 0.612 | 0.928 | 0.49-0.74 |
| side experiment (not judged) | 0.782 | 0.589 | 0.671 | 0.928 | 0.54-0.79 |

Ranges: resampling whole events, 2000 rounds (`review_events.ranges`), worked out after the scores.

**012: FAIL on recall.** Precision 0.881 >= 0.80 and F1 0.612 > old 0.518 pass; recall 0.468 < 0.50 (74 of 158 pairs; 79 needed). In 35% of resamples recall reached 0.50, so the miss is not far, but the mark is not lowered after the fact. The early look said the same (0.494). 012 is the best judged method and clearly beats the old one on F1; it is not good enough on recall. The side experiment (not judged) found the most pairs (93) at lower precision (0.78).

Check of the labels (after scoring): Sri Krishna found the Gemini checker unreliable (it marked already-paired items wrong). Scored again with the labels as they were before its two corrections (179 true pairs): old P 0.894 R 0.330 F1 0.482; 012 P 0.893 R 0.419 F1 0.570; side P 0.790 R 0.525 F1 0.631. **012 fails on recall with either label set**, so the verdict does not depend on the Gemini check. The official numbers above stay as run.

