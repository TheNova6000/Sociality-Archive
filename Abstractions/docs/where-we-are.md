# Where we are on the tree

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

Date: 2026-12-21. Our existing work, placed on the general structure.

## Two trees, not one
The [ladder](../../documentation/1-ds-math/ladder.md) puts six rungs on one line. They answer two different questions:

| Tree | Question | Levels | Relation |
|---|---|---|---|
| **Identity tree** (instances) | Is this *the same* real thing? | article → bundle → event → story | equivalence, gets coarser |
| **Kind tree** (types) | Is this *the same kind* of thing? | event type → domain (sport, politics…) → pattern ("murder → arrests → bail") | similarity, a taxonomy |

An event sits in both: it *is* one happening (identity), and it *is a* political murder in the crime domain (kind). Ontologies call these individuals and classes. The ladder study placed "other story, same kind" between story and unrelated on one tree, where it got the weakest separation (AUC 0.72). That fits this view: kind is not a coarser identity, it is a different axis.

## Our work, node by node
| Level | Our work | Status | What the tree view adds |
|---|---|---|---|
| 0 → facts | 013 facts first, `facts.py` | Built; labels often wrong | Facts are many-to-many: a lattice, not a tree |
| 1 bundle | [009 copies from text](../../documentation/1-ds-math/1d-bundling/prereg-009-copies-from-text.md) | Failed on precision | One cut of the identity tree at the lowest height |
| 2 event | 003, [010](../../documentation/1-ds-math/1c-events/prereg-010-events-again.md), [012](../../documentation/1-ds-math/1c-events/prereg-012-whole-window.md) | 010/012 locked, tested 2026-12-22 | 012 already builds an average-link tree and cuts it at 0.30 |
| 3 story | Ladder study; "How it developed" on the site | Explored only | The next cut up the same tree |
| kind: domain | Planned domains study | Not started | A separate tree, not a higher cut |
| kind: pattern | Ladder rung 5 | Idea only | Needs years of data |
| scoring | 006 support (owners), 007 drift | Passed | Both are aggregations up the tree: Hᵀ times a per-article vector |

## Where our current method breaks the tree
1. **Levels are built separately.** The app finds bundles only *inside* each event (`pipeline/process/bundles.py`), so nesting holds by construction, but a copy that landed in a different event is simply never seen as a copy. The 009 method compares across all articles, so the two could disagree. We have never measured it (A01). Bundles join only when an article matches **every** member (complete linkage, which can't chain); events use average linkage (012).
2. **Chaining.** Follow-ups joined days later ([deep-dive-miranda](../../documentation/1-ds-math/1c-events/deep-dive-miranda.md)) is the classic weakness of linkage methods. Fading similarity with time is our repair.
3. **Round-ups and sub-events** have no place: each article gets one event (A03).
4. **One cut-off per level** is the fragility Kleinberg's theorem predicts; Carlsson & Mémoli suggest keeping the whole tree and choosing cuts afterwards.

## What already fits
- The ladder study found the rungs **in order on one tree**, with 96% of labelled events whole inside a low cut.
- Support counts ("N papers", "independent texts") are already aggregations up the tree; the matrix form in [the-tree.md](the-tree.md) §4 makes them one formula.
- The website's story page already shows a level-3 view ("How it developed") without claiming a story tree exists.

## Update 2026-12-22 19:35: the level finder
Since this page was written, the thread built a general level finder (system v1 to v1.3, [SYSTEM.md](SYSTEM.md)) and tested it on public data, not yet on the news archive:
- It builds one tree (Ward), keeps a split only when it beats a named luck model, and labels each level (island, replicated, agrees).
- On 9 real sets it finds 11 of 43 classes with 8 false groups (seed 8101); on 4 fresh sets 5 of 54 with 38 false.
- Levels found in one branch carry to another with no false group carried (0 of 64).
- Text is not solved (20 Newsgroups, X42, X56, X57): a warning before applying it to articles.
- Point 4 above (one cut-off per level) is what the luck test replaces: the tree is kept and each cut is tested.
- Next: the benchmark target (99% of the Gagolewski battery without k); the archive comes after the system passes it.
