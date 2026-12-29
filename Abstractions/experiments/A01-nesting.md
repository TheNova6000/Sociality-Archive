# A01. Do our levels nest?

Status: **draft, not locked, not run.** Index: [experiments](README.md).

- **Question.** If copies are found across all articles (the 009 method, run globally rather than inside events), how many copy pairs end up in *different* events under 012?
- **Why.** Right now bundles are only searched for inside events ([where-we-are.md](../docs/where-we-are.md)), so nesting holds by construction and is never checked. A copy split across two events means one level contradicts the other.
- **Measure.** Share of copy pairs whose two articles are in different events, using the nesting check C = H_bundleᵀ H_event ([the-tree.md](../docs/the-tree.md) §4).
- **Baseline.** The same share for random pairs with the same time gaps.
- **Draft decision rule.** Nesting is "good enough" if at most 5% of copy pairs cross events. If more do, events and bundles must be built together (one tree), not separately.
- **Cost.** Minutes; existing code (009 fingerprints, 012 grouping).
