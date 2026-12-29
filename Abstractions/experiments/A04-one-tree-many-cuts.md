# A04. One tree, many cuts, or one method per level?

Status: **draft, not locked, not run.** Index: [experiments](README.md).

- **Question.** Does cutting **one** tree at several heights (bundle, event, story) do as well as our separate methods per level?
- **Measures.** Pairwise F1 per level against existing labels, and Dasgupta's cost for the whole tree.
- **Draft decision rule.** Use one tree if it is within 0.02 F1 of the separate methods at every level. Simpler and nested always wins a tie.
- **Depends on.** The 2026-12-22 results of 010/012.
