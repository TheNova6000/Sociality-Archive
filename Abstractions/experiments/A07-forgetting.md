# A07. Does forgetting names reveal patterns?

Status: **draft, not locked, not run.** Index: [experiments](README.md). Background: [survey-2](../docs/survey-2-boundaries.md) §7, §8.

- **Question.** If names, places, dates and numbers are hidden, do events of the same kind become easier to tell from unrelated ones?
- **Method.** Compute similarity twice: normal text, and text with those details replaced by PERSON, PLACE, DATE, NUMBER.
- **Measure.** AUC for "other story, same kind" vs "unrelated" (0.72 in the ladder study) and AUC for "same event" vs the rest.
- **Prediction, written before running.** Hiding details raises the kind AUC and lowers the event AUC. Both moving that way supports "a level is what you forget". Kind not rising counts against it.
- **Draft pass mark.** Kind AUC up by at least 0.05, with a bootstrap 95% interval (resampling events, not pairs) that excludes 0.
- **Blocker.** The "same kind" labels in `study_ladder.py` are computed from the headline by `facts.kinds`, not made by hand. Shared headline words create both the label and the similarity, so the 0.72 baseline and this test are partly circular. **Two people must hand-label the kind of a sample of events first**, and the baseline AUC must be recomputed on those labels.
- **Cost.** Labelling first, then under an hour of compute.
