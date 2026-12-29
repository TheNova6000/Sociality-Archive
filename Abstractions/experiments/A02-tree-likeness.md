# A02. How tree-like is our data?

Status: **draft, not locked, not run.** Index: [experiments](README.md).

- **Question.** How well does one tree fit the measured similarities between articles?
- **Measure.** Cophenetic correlation (Sokal & Rohlf 1962) for single, average and complete linkage and Ward, on the 555 seen articles with 012's four clues.
- **Baseline.** The same with shuffled article labels (500 times), as in [does-the-score-mean-anything](../../documentation/1-ds-math/1c-events/does-the-score-mean-anything.md).
- **Draft decision rule.** Report all four values; no pass or fail. It is descriptive, and it chooses the linkage for A04 on seen data only.
