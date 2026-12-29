# A03. How often is news not a tree?

Status: **draft, not locked, not run.** Index: [experiments](README.md).

- **Question.** What share of articles belong to more than one event (round-ups, "in brief" pages), or to an event that is part of another (sub-events)?
- **Method.** Hand-label 100 seen articles drawn at random: one event, several events, or part of a bigger event. Two people label separately; report agreement.
- **Draft decision rule.** If more than 5% need two parents, version 1 stores "also part of" links (a DAG). Otherwise it keeps a strict tree and lists exceptions.
