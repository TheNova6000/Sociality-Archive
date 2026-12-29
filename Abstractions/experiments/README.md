# Experiments

Date: 2026-12-21; updated 2026-12-22 19:30. One row per experiment. Each is locked only after its pass mark is agreed ([rules](../LAB-RULES.md)). Start a new one with `code/lab.py new`.

**Data rule for A01 to A08.** Until the 2026-12-22 tests of 010/012 are labelled, these use only the **555 already-seen articles**, and never the new ones. That keeps the 22 Dec test clean.

| # | Question | State |
|---|---|---|
| [A01](A01-nesting.md) | Do our levels nest? | Draft |
| [A02](A02-tree-likeness.md) | How tree-like is our data? | Draft |
| [A03](A03-not-a-tree.md) | How often is news not a tree? | Draft |
| [A04](A04-one-tree-many-cuts.md) | One tree, many cuts, or one method per level? | Draft |
| [A05](A05-kind-tree.md) | Is "kind" a separate tree? | Draft |
| [A06](A06-boundary-scan.md) | Can we find the levels without being told how many? | Draft |
| [A07](A07-forgetting.md) | Does forgetting names reveal patterns? | Draft |
| [A08](A08-recurrence.md) | Do the boundaries come back over time? | Draft |
| [A09](A09-zoom-only/README.md) | Can we find the real levels of nested data, and say "none" when there are none? | **Passed** 2026-12-21, made-up data only: 94.6% right with levels, 0.7% false levels |
| [A10](A10-real-levels/README.md) | On real data with known nested labels, which levels does the data keep, and does our rule pick them? | In development on frog calls |
| [A11](A11-shared-levels/README.md) | Do levels found without labels in one branch hold in other branches? | Draft, waiting on the owner |
| [Loop 5 log](../docs/experiment-log-loop5.md) | Experiment loop on system v1.3 (X1 to X98): tweaks, real panels, transfer across branches, fresh sets. Development only; no lock | **Done** (X98 judged 19:20). One row per experiment [below](#loop-5-experiments-one-row-each-added-2026-12-22-1930) |
| [A12](A12-benchmark-battery/README.md) | **Done, development:** 2 of 32 solved, against 14 for HDBSCAN. 13 failures from the tree builder, 7 from stopping early. P3 not judged (our bug) |
<!-- new rows above this line -->

## EX experiments, one row each (the overnight loop, from 2026-12-22)

Predictions, results and verdicts: [EX log](../docs/experiment-log-ex.md). Rules and state: [LOOP-EX](../docs/LOOP-EX.md).

| Experiment | What it tested | Verdict |
|---|---|---|
| [EX1](../docs/experiment-log-ex.md) | Can a judge without labels choose between HDBSCAN, mixture + BIC and k-means + silhouette? | Best judge (near-neighbour Dunn) 16 of 32 against 14 for always HDBSCAN: +3, -1, not shown to be better. Groups found on 30 of 35 empty sets. Not adopted |
| [EX2](../docs/experiment-log-ex.md) | Does Lumbermark's tree, with the number of groups chosen without labels, beat always HDBSCAN? | 15 of 32 against 14: not shown. Told the number of groups it solves 22, so choosing that number is the bottleneck. Groups found on 35 of 35 empty sets. Tree kept, rules for k not adopted |
| [EX3](../docs/experiment-log-ex.md) | Can a luck cut-off on each split choose the number of groups, and say "no groups"? | Number of groups: no, 9 to 10 of 32 (always HDBSCAN 14); it breaks thin shapes. "No groups": yes on made-up data, false groups fall from 30 to 5 of 35, all 5 on single rings. Kept as a candidate gate; the pool with it solves 15, none lost |
| [EX4](../docs/experiment-log-ex.md) | Does the new tree find real levels when the groups are not round? (made-up data) | The tree holds all levels of rings and bars on 80 of 80 sets, Ward on 0 of 80. The rule that picks them finds them exactly on 46%, and gives false levels on 32 of 100 empty sets. Tree yes, rule no |
| [EX5](../docs/experiment-log-ex.md) | Is each side of a split real, compared with luck on ground of its own local dimension? | Alone 13 of 32 (always-HDBSCAN 14). In the pool 17, the highest so far, not shown to be better (p = .38). False groups 5 of 35 against 30. Levels: false ones gone on tailed data, but the rule that places them is poor. Not adopted |
| [EX6](../docs/experiment-log-ex.md) | Does merging many answers solve what no single answer solves? | No. 200 k-means runs merged: 11 of 32, nothing that HDBSCAN and the others had not solved. Added to the pool it lowers 17 to 15. Taking the answer most alike to the others: 16. Not adopted |
| [EX7](../docs/experiment-log-ex.md) | Do two trees that must agree place the levels better? (720 made-up sets) | On familiar shapes yes: 90% exact, Ward 68%, EX5's rule 77%. On shapes never used for design no: 32% on moons and mixed sets, no better than EX5's rule. Not adopted |
| [EX8](../docs/experiment-log-ex.md) | Does a judge that asks "is anything left to split?" pick better? (saved answers) | No: 14 of 32 with four answers against 17 for dunn, 13 against 15 with five. It believes false splits on stripes, target and windows. UniForCE's pair test as a judge failed already on made-up data. Not adopted |
| [EX9](../docs/experiment-log-ex.md) | Is the coarsest level the better single answer? (220 new made-up sets, 9 real) | For long, thick groups yes: 86% against 50%. With one group far away no: 0% against 100%. HDBSCAN is right on 97% of the sets with groups but finds groups in all 120 empty ones; ours in 30. Not adopted |
| [EX10](../docs/experiment-log-ex.md) | How does AuToMATo, a published method, do on our sets? | 11 of 32 alone (HDBSCAN 14); adds nothing to the pool (17). Best so far on empty data: groups in 1 of 35 and 8 of 72 (HDBSCAN 30 and 72). Candidate for the "no groups" gate; not adopted yet |
| [EX11](../docs/experiment-log-ex.md) | Can a judge learn from made-up data which answer is right? (1,500 made-up sets, 32 development, 9 real) | Partly. On kinds of shapes it never saw: .82 against .62 for HDBSCAN. On the 32 sets no better than before (.75 against .80). On the real sets the highest so far of our own (plain accuracy .77, AR .61), perhaps luck against k-means. Not adopted: rings .58, below the floor of .60 |
| [EX12](../docs/experiment-log-ex.md) | How do two published transformers for grouping do on our sets? | Below our judge on average everywhere: 32 sets .43 against .75, made-up .45 against .85, real sets .55 against .61 (the last may be luck). Good on clouds, near 0 on curves. They too mostly miss the number of groups |
| [EX13](../docs/experiment-log-ex.md) | Does cutting into small pieces and joining by overlap find the groups? | No: .49 and .53 on fresh made-up data against .64 for HDBSCAN; near .2 on real sets. The tree holds good answers (.90), the rule that picks one does not find them. Adds almost nothing to our list (.003) |
| [EX14](../docs/experiment-log-ex.md) | Does path distance repair the judge on thin shapes? | Hardly: rings .592 (floor .60), curves .698. Left-out families together .837 (EX11 .819), 32 sets .745, real sets plain accuracy .742 with AR .599. Not adopted. Largest loss now: it says "one group" too often |
| [EX15](../docs/experiment-log-ex.md) | Is it better to ask "one group or several?" first? | No: .025 worse than EX14's judge on the same sets (.826 against .852); boxes lose .140. A single cut-off does not fit unseen families. Component parked; EX14's judge stays the base |
| [EX16](../docs/experiment-log-ex.md) | Does practice on made-up tables carry over to unseen kinds of table? | Yes, +.061, but shapes lose .012 (allowed .01), so not adopted. The judge learns to split more easily, which breaks single groups with long tails |
| [EX17](../docs/experiment-log-ex.md) | Does the judge choose better when it sees whether an answer comes back? (small test, 900 sets) | A little: +.015 against shuffled columns (+.004 to +.027), mostly on tables; nothing on rings and curves. Goes into EX18 as one part; no full run |
| [EX18](../docs/experiment-log-ex.md) | Which of the parts that helped does the judge need? (small test, 960 sets) | Practice on tables + step C: unseen tables .536 to .675; shapes the same; single long-tailed groups harmed. Not sent to a long run before that is repaired |
| [EX19](../docs/experiment-log-ex.md) | Does a number of groups that knows long tails repair what practice on tables broke? (small test, 960 sets) | No: .785 to .768; it calls lopsided groups and rings one group. Dropped |
| [EX20](../docs/experiment-log-ex.md) | Does leaving category columns out help judge D without harm? (small test, 1,020 sets) | Yes: .763 to .803, all from tables with such columns; shapes unchanged. Goes to the long run EX21 |
| [EX21](../docs/experiment-log-ex.md) | How far is the system from .85 on all three collections? (long run) | Fresh made-up .802, 32 sets .776, nine real sets plain accuracy .733 with AR .592. The column repair helps made-up tables only |
| [EX22](../docs/experiment-log-ex.md) | Do magnets inside the judge stop thin shapes being cut in pieces? (small test, 960 sets) | No: -.002 overall; +.024 on rings and curves is not shown, `boxes` and `drops` lose |
| [EX23](../docs/experiment-log-ex.md) | Do hints help when they only suggest and never force? (small test, 960 sets) | Not shown for all hints together (+.006, interval holds 0). The entropy ladder as the only hint gives +.017, to be confirmed on fresh sets |
| [EX24](../docs/experiment-log-ex.md) | Is the entropy ladder worth it as the only hint? (960 new sets, four draws) | **Yes, a little:** +.007 (+.001 to +.013), passed; suggesting beats columns by +.011. Nothing gained on tables or real sets |
| [EX25](../docs/experiment-log-ex.md) | How good is our judge on life-like tables? (a check, 47 tables) | Level with k-means + silhouette (.171 against .155 AR); the ladder harms there (-.014); best listed .450. Loop stopped by the owner |
| [EX26](../docs/experiment-log-ex.md) | Is our system better than Sociality's own method on news? | Better than the live app (F1 .681 against .518); not shown better than the project's own simple recipe (.671). The unchanged system fails (.004) |
| [EX27](../docs/experiment-log-ex.md) | Does one fixed simple recipe beat the live app on fresh news? | **Yes:** F1 .616 against .417 (+.199, +.110 to +.280). About one joined pair in three is still wrong |
| [EX28](../docs/experiment-log-ex.md) | The news recipe unchanged on the Gun Violence Corpus, clean, once (card C50) | **NOT PASSED**: F1 .499 against .495 for the live way (-.053 to +.064); whole article text .654 |
| [EX30](../docs/experiment-log-ex.md) | Equal weights against the recipe and the live app, news of all subjects, clean, once (cards C64, C66) | **NOT PASSED**: F1 .704, .567, .515; without the largest event .674, .639, .623 |
| EX32 | attention on 32 subjects, public headlines **not passed:** .420 against .426, rare words .451 2026-12-25 10:37 |
| [EX33](../docs/experiment-log-ex.md) | Our frozen system on news sorted by people, Tokyo Olympics (card C76) | **PASSED**: F1 .448 against .372 for the live way |
| [EX34](../docs/experiment-log-ex.md) | Our system on large stories, Miranda news stream (card C77) | **A NOT PASSED** (.512, live .534), **B PASSED** narrowly (.505, .480) |
| [EX35](../docs/experiment-log-ex.md) | One machine, many translators: five kinds of data (card C78) | **G1 and G2 PASSED** 5 of 5, G3 not passed (1 of 5) |
| [EX36](../docs/experiment-log-ex.md) | The ladder: nothing, easy, medium, hard, very hard, not a tree (card C79) | words pass medium, numbers pass easy |
| [EX37](../docs/experiment-log-ex.md) | Luck dealt from the raw pieces (card C80) | **PASSED**, all three marks |
| [EX38](../docs/experiment-log-ex.md) | A less strict luck test (card C81) | three marks passed, **the fourth NOT**: old test stays |
| [EX40](../docs/experiment-log-ex.md) | Levels by looking ahead, after JEPA (card C92) | **NOT PASSED**, dropped by the owner after the trial; its control gave the lead for EX41 |
| [EX41](../docs/experiment-log-ex.md) | A luck test for data in the order of time (card C93) | **NOT PASSED**: random walks 20 of 40, slow signals 5; two of three marks passed |
| [EX42](../docs/experiment-log-ex.md) | Order minus ties torn, over the price (card C96) | **NOT PASSED**, dropped after the trial: invents nothing, misses most real groups |
| [EX43](../docs/experiment-log-ex.md) | The ladder both ways (card C97) | **NOT PASSED**, 3 of 4 marks: invents nothing in 160 empty sets, but the small groups fit .027 worse, too much by the mark |
| [EX44](../docs/experiment-log-ex.md) | The price of a place (card C99) | **PASSED**, 4 of 4 marks: invents nothing in 200 empty sets, finds small groups better than Abstractor (+.054); weak on bursts (9 of 40), not in a mark |
| [EX45](../docs/experiment-log-ex.md) | Real movement, 16 people (card C100) | **NOT PASSED**, 3 of 4 marks: invents nothing, far better than Abstractor (+.170), but behind a rival that is told the number of activities |
| [EX46](../docs/experiment-log-ex.md) | Every part its own spread (card C101) | **PASSED**, 4 of 4 marks: small groups of unequal width +.058, nothing invented; cost beside the marks: big groups -.049 there |
| [EX47](../docs/experiment-log-ex.md) | The two forces on news (card C102) | **NOT PASSED**, 2 of 4 marks: F1 .333 against .447; more precise, too careful with large events |
| [EX48](../docs/experiment-log-ex.md) | The shorter of two ways (card C103) | **PASSED**, 4 of 4 marks: big groups repaired, small ones +.052, nothing invented; bursts 36 of 40 |
| [EX49](../docs/experiment-log-ex.md) | The first moment after a gap (card C106) | **NOT PASSED**, dropped after the trial: no gain |
| [EX51](../docs/experiment-log-ex.md) | Pull stray articles back to their story (card C107) | **NOT PASSED**, 2 of 5 marks |
| [EX52](../docs/experiment-log-ex.md) | More than the headline: opening sentences (card C108) | **NOT PASSED**, 3 of 5 marks; a lead found (I166) |
<!-- new EX rows above this line -->

## Loop 5 experiments, one row each (added 2026-12-22 19:30)

Every loop-5 experiment (2026-12-22, development only, no lock), in log order. Each links to its entry in the [loop-5 log](../docs/experiment-log-loop5.md) (predictions, result, verdict). The figures are in its own row of the [ledger](../docs/Results-Ledger.md#loop-5-one-row-per-experiment-written-2026-12-22-from-1237-one-by-one-from-the-log).

| Experiment | What it tested | Verdict |
|---|---|---|
| [X1](../docs/experiment-log-loop5.md#x1-the-real-data-panel-first-4-sets-0529) | v1.1 on the first 4 real sets (iris, wine, breast cancer, digits), against Ward + CH and oracle k-means | Panel started; the separation measure overstates correlated data |
| [X2](../docs/experiment-log-loop5.md#x2-eight-variants-on-the-panel-0531) | 8 variants on the 4 sets, plus made-up controls and a trace | No variant wins everywhere. Digits fails on the tree (C2) and the bar (C7: p 0.057 against bar 0.016) |
| [X3](../docs/experiment-log-loop5.md#x3-k-way-splits-per-node-0532-to-0534-rejected) | k-way splits per node (k = 2 to 6, k-means, Gaussian luck) | **REJECTED**; error E25 (a best-of-k statistic needs a calibrated tail) |
| [X4](../docs/experiment-log-loop5.md#x4-four-more-real-data-sets-0535-to-0537) | 4 more real sets downloaded on Kaggle (seeds, ecoli, yeast, penguins); glass failed (404) | Panel grows to 8 |
| [X5](../docs/experiment-log-loop5.md#x5-a-better-separation-measure-0535) | Which separation measure predicts findability (k-means ARI on each pair) | Whitened measure kept as an instrument |
| [X6](../docs/experiment-log-loop5.md#x6-test-both-views-at-each-node-0536-to-0538-best-so-far) | "Both views" at each node (directions and all features, half bar each) | **BEST SO FAR**; candidate for v1.3 |
| [X7](../docs/experiment-log-loop5.md#x7-what-the-false-groups-on-planted-data-are-0538) | What the "false" groups on planted data are | Most planted "false" groups are binary-tree artefacts; only the flat bar makes real false cuts |
| [X8](../docs/experiment-log-loop5.md#x8-flatten-groups-that-do-not-last-0539-to-0540-a-trade) | Flatten groups that do not last (log height ratio < 0.3 or 0.7) | A TRADE; error E26 (ratio-4 made-up data flatters lasting) |
| [X10](../docs/experiment-log-loop5.md#x10-planted-data-with-realistic-ratios-x10-done-was-planted-data-with-realistic-scale-ratios-0541) | Planted data at realistic level ratios 2 and 1.5 | E26 confirmed; planted data reported at ratios 4, 2 and 1.5 from now on |
| [X9](../docs/experiment-log-loop5.md#x9-subsample-stability-as-a-label-0542-to-0545-promising) | Subsample stability (20 × 80% subsamples, mean best Jaccard) as a label | PROMISING; the 0.85 threshold was picked on these results and needs a fresh seed |
| [X11](../docs/experiment-log-loop5.md#x11-glass-added-0545-to-0547) | Glass added (UCI 42, CC BY 4.0, page summary), plus a fresh-seed check of X9 (seed 8400) | Glass is a negative control; the X9 reading holds |
| [X12](../docs/experiment-log-loop5.md#x12-stability-as-a-gate-0547-to-0550-rejected-as-built) | Stability ≥ 0.85 as a gate and as a drop | **REJECTED as built**; stability stays a label |
| [X13](../docs/experiment-log-loop5.md#x13-seed-robustness-0550-to-0552) | Seed robustness, 9-set panel, seeds 8101 to 8105 | "both" better on every seed; single seeds move ±3 classes; report several seeds from now on |
| [X14](../docs/experiment-log-loop5.md#x14-projected-statistic-0553-to-0558-most-power-so-far-more-false) | Projected statistic (spread along the line between the halves' centres) | Most power so far, more false |
| [X15](../docs/experiment-log-loop5.md#x15-projected-statistic--stability-drop-0558-to-0600) | Projected statistic + stability drop | No clean win |
| [X16](../docs/experiment-log-loop5.md#x16-why-are-2-feature-rings-labelled-bordered-0602-to-0604-reverted) | Border measured on all features (why 2-D rings are "bordered") | **REVERTED**; error E27 |
| [X17](../docs/experiment-log-loop5.md#x17-connectivity-across-the-cut-about-0605-rejected) | Cut conductance in a mutual 10-NN graph | **REJECTED** |
| [X18](../docs/experiment-log-loop5.md#x18-density-valley-between-the-halves-about-0607-rejected) | Density valley between halves | **REJECTED**; owner question: is a ring one level or two? |
| [X19](../docs/experiment-log-loop5.md#x19-ours-versus-published-methods-on-the-whole-real-panel-0608-to-0609) | Ours against published methods, 9-set panel, seed 8101 (pre-E31 code) | Ours: more classes than every published method without k, and the fewest false groups. Note (X90): the current default after E31 is 11, 8 |
| [X21](../docs/experiment-log-loop5.md#x21-both-statistics-in-both-views-4-tests-per-node-at-a-quarter-of-the-bar-0611) | Both statistics in both views, quarter bar | Confirms the one-Gaussian luck model is the bottleneck |
| [X22](../docs/experiment-log-loop5.md#x22-luck--one-hump-instead-of-one-gaussian-0612-to-0615-rejected) | Luck = one hump (held-out half, Silverman test) | **REJECTED** (weak, badly calibrated) |
| [X23](../docs/experiment-log-loop5.md#x23-tail-matched-luck-model-0616-to-0618-rejected) | Tail-matched luck (Gaussian scale mixture) | **REJECTED**: the opposite of the prediction |
| [X24](../docs/experiment-log-loop5.md#x24-fresh-seed-check-of-the-v13-candidate-both-0619) | Fresh-seed check of "both" (control seeds 7911 to 7913) | Holds on fresh seeds; v1.3 adopted at 06:19 |
| [X25](../docs/experiment-log-loop5.md#x25-a-third-sparse-view-0621-to-0623-not-adopted) | A third, sparse view (⌈√d⌉ features, Witten & Tibshirani 2010) | **NOT ADOPTED** |
| [X20](../docs/experiment-log-loop5.md#x20-zoo-and-the-frogs-on-the-new-variants-kaggle-levels-dev-x20-0615-to-0624) | Zoo and frogs on the new variants (Kaggle `levels-dev-x20`) | The luck-model bottleneck again on non-Gaussian data |
| [X26](../docs/experiment-log-loop5.md#x26-one-hump-veto-on-top-of-the-projected-statistic-0621-to-0626-the-key-trade-made-visible) | One-hump veto on top of the projected statistic | The key trade: "not one Gaussian" against "more than one hump" (owner decision (a)) |
| [X27](../docs/experiment-log-loop5.md#x27-island-or-tendency-as-a-label-on-every-kept-split-0626-to-0629-adopted-as-a-label-in-v13) | "Island" label (one-hump test, 20 draws) | **ADOPTED as a label in v1.3** |
| [X28](../docs/experiment-log-loop5.md#x28-split-half-replication-0629-to-0630-the-best-separator-so-far) | Split-half replication (Jaccard ≥ 0.7, 3 repeats) | The best separator so far |
| [X29](../docs/experiment-log-loop5.md#x29-replication-on-the-made-up-families-0631) | Replication on made-up families (480 items) | Shapes replicate more often than real-panel false groups |
| [X30](../docs/experiment-log-loop5.md#x30-replicated-as-a-label-on-full-data-groups-0631-to-0633-adopted-as-an-optional-label) | "Replicated" as a label on full-data groups | **ADOPTED as an optional label** |
| [X31](../docs/experiment-log-loop5.md#x31-cross-branch-levels-the-core-question-on-real-data-0632-to-0634-works) | Cross-branch levels on penguins (branches = sex or island) | **WORKS** |
| [X32](../docs/experiment-log-loop5.md#x32-the-cross-branch-tool-on-made-up-data-0635-to-0637) | The cross-branch tool on made-up data (nuisance shift) | High chance rate: transfer needs a baseline |
| [X33](../docs/experiment-log-loop5.md#x33-a-stricter-transfer-rule-against-the-chance-rate-0637-to-0639) | Stricter transfer rules against the chance rate | **Mutual rule ADOPTED** for cross-branch claims |
| [X34](../docs/experiment-log-loop5.md#x34-human-activity-recognition-branches--people-kaggle-levels-dev-har-0640-to-0644-the-core-question-answered-on-real-data) | HAR (UCI 240, CC BY 4.0 from secondary pages), 6 people, mutual transfer | The core question answered on real data |
| [X36](../docs/experiment-log-loop5.md#x36-centring-a-crossed-nuisance-on-made-up-data-0643) | Centring a crossed nuisance on made-up data (seed 8820) | Confirms X35 |
| [X35](../docs/experiment-log-loop5.md#x35-centring-a-known-branch-crossed-versus-nested-0641) | Centring a known branch: crossed against nested (penguins, 3 seeds) | Crossed/nested rule proposed (owner decision (c)) |
| [X38](../docs/experiment-log-loop5.md#x38-removing-an-unknown-nuisance-by-dropping-the-first-principal-component-0646-to-0647-rejected-clearly) | Drop the first principal component as an unknown nuisance | **REJECTED, clearly**; error E28 |
| [X37](../docs/experiment-log-loop5.md#x37-har-all-30-people-and-the-pooled-sample-kaggle-levels-dev-har2-0644-to-0651) | HAR, all 30 people, and a pooled sample (Kaggle `levels-dev-har2`) | Top level universal; the fine level is within-branch |
| [X39](../docs/experiment-log-loop5.md#x39-hartigans-dip-as-the-island-test-0648-to-0652) | Hartigan's dip against the one-hump test (1-D, n = 300, 30 draws) | The dip has more power at the same false rate |
| [X40](../docs/experiment-log-loop5.md#x40-the-island-label-with-the-dip-instead-of-the-one-hump-test-0652-to-0654-option-not-the-default) | Island label with the dip (`island_test='dip'`) | **OPTION, not the default** |
| [X41](../docs/experiment-log-loop5.md#x41-combining-the-evidence-labels-into-a-graded-score-0654-to-0655) | Combining island + replicated into a count (seed 8101) | Report an evidence count, not a yes/no |
| [X42](../docs/experiment-log-loop5.md#x42-20-newsgroups-text-with-nested-labels-kaggle-levels-dev-news20-0657-to-0705) | 20 Newsgroups (UCI 113, CC BY 4.0), TF-IDF + SVD 20/50 (Kaggle `levels-dev-news20`) | Topic nuclei found, but impure; text needs a softer score |
| [X43](../docs/experiment-log-loop5.md#x43-per-feature-standardising-hides-groups-that-sit-in-one-feature-0700-to-0703-a-component-error-e29) | Groups in one feature of many, sd scale (timing run) | **Component error E29** (scaling) |
| [X44](../docs/experiment-log-loop5.md#x44-a-nearest-neighbour-noise-scale-0703-to-0707) | Nearest-neighbour noise scale (`scale='nn'`) on the E29 cases | Fix candidate |
| [X45](../docs/experiment-log-loop5.md#x45-the-nearest-neighbour-scale-on-the-full-scoreboard-0658-to-0709-trade-kept-as-an-option) | nn scale on the full scoreboard | TRADE, kept as an option |
| [X46](../docs/experiment-log-loop5.md#x46-a-new-control-family-groups-in-one-feature-mixed-units-0710-to-0712) | New control family: groups in one feature, mixed units (seed 7920) | Control gap closed; nn far better on it |
| [X47](../docs/experiment-log-loop5.md#x47-where-the-nn-scales-extra-false-groups-come-from-0712-to-0714) | Where the nn scale's extra false groups come from (seed 7903) | nn removes a mask over the old ring error (E14); owner proposal: nn as default (not switched) |
| [X48, X49](../docs/experiment-log-loop5.md#x48-x49-the-scales-set-by-set-and-a-compromise-scale-0714-to-0716) | Scales set by set, and `scale='mix'` (seed 8101) | mix **REJECTED**; sd against nn is owner decision (e) |
| [X50](../docs/experiment-log-loop5.md#x50-penguins-by-sex-under-the-nn-scale-0717) | Penguins by sex under the nn scale | Same as sd |
| [X51](../docs/experiment-log-loop5.md#x51-a-soft-score-for-noisy-data-0718-to-0720-experiment-thresholds-not-agreed) | Soft score (purity ≥ 0.7 and coverage ≥ 0.5; thresholds NOT agreed) | Kept for text; owner decision (g) |
| [X52](../docs/experiment-log-loop5.md#x52-har-30-people-nn-scale-kaggle-levels-dev-har3-0716-to-0722) | HAR, 30 people, nn scale (Kaggle `levels-dev-har3`, seed 8902) | The two scales see different levels |
| [X53](../docs/experiment-log-loop5.md#x53-agreement-between-the-two-scales-as-evidence-0722-to-0724-strong-on-real-data) | Agreement between the sd and nn scales (seed 8101) | STRONG ON REAL DATA; "survives reasonable changes" proposed (owner decision (f)) |
| [X54](../docs/experiment-log-loop5.md#x54-agreement-between-ward-and-average-linkage-0724-to-0725-rejected) | Agreement between Ward and average linkage | **REJECTED**: the change must keep the method's power |
| [X55](../docs/experiment-log-loop5.md#x55-scale-agreement-on-a-fresh-seed-and-as-a-system-label-0725-to-0727) | Scale agreement on fresh seed 8102, and the `agree=True` label | Confirmed on a second seed (development) |
| [X56](../docs/experiment-log-loop5.md#x56-20-newsgroups-with-the-soft-score-and-both-scales-kaggle-levels-dev-news20b-0720-to-0727) | 20 Newsgroups with the soft score and both scales (Kaggle `levels-dev-news20b`) | Text groups are pure and small or big and mixed; corrects X42 |
| [X58](../docs/experiment-log-loop5.md#x58-what-agreement-costs-0728) | What agreement costs (seed 7940, d 10) | Agreement is evidence, not a filter |
| [X59](../docs/experiment-log-loop5.md#x59-surviving-the-loss-of-half-the-features-0728-to-0729-rejected-as-evidence) | Surviving the loss of half the features | **REJECTED as evidence** |
| [X60](../docs/experiment-log-loop5.md#x60-a-third-weighting-rank-normal-scores-scale-0729-to-0731) | Rank (normal scores) scale, primary and as the agreement partner | Rejected as primary; agreement again keeps no false groups |
| [X61](../docs/experiment-log-loop5.md#x61-one-evidence-count-agrees--island--replicated-0731-to-0732) | Evidence count = agrees + island + replicated (seed 8101) | Graded and monotone; report the count, no hard filter |
| [X57](../docs/experiment-log-loop5.md#x57-20-newsgroups-long-posts-only-kaggle-levels-dev-news20c-0724-to-0733) | 20 Newsgroups, long posts only (≥ 100 words; Kaggle `levels-dev-news20c`) | Longer posts help; for news, use full articles |
| [X62](../docs/experiment-log-loop5.md#x62-the-evidence-count-on-made-up-controls-0732-to-0736) | Evidence count on made-up controls (seed 7950) | Each evidence piece catches a different false kind |
| [X63](../docs/experiment-log-loop5.md#x63-the-evidence-count-on-a-fresh-seed-of-the-real-panel-0736-to-0737) | Evidence count, fresh seed 8102 | Confirmed (panel only; later overturned on fresh sets by X77) |
| [X65](../docs/experiment-log-loop5.md#x65-the-evidence-count-on-a-third-seed-0738) | Evidence count, third seed 8103 | `evidence` field added to find_levels |
| [X66](../docs/experiment-log-loop5.md#x66-the-evidence-count-for-one-feature-groups-and-a-bug-found-on-the-way-0738-to-0740-bug-fixed-e30) | Evidence count on one-feature groups (seed 7960) | **BUG FIXED (E30)**: switches missing from DEFAULT |
| [X67](../docs/experiment-log-loop5.md#x67-the-evidence-count-with-the-nn-scale-as-the-primary-scale-0740-to-0741) | Evidence count with nn as the primary scale (seeds 8101 + 8102) | The scale choice matters less once the count is used |
| [X68](../docs/experiment-log-loop5.md#x68-what-the-evidence-filter-costs-in-classes-0741-to-0742) | What the evidence ≥ 2 filter costs in classes (seed 8101) | Filter or ranking: owner's choice |
| [X64](../docs/experiment-log-loop5.md#x64-the-evidence-count-on-har-10-people-kaggle-levels-dev-har4-0737-to-0745) | Evidence count on HAR, 10 people (Kaggle `levels-dev-har4`) | All evidence ≥ 2 groups real on a third data set |
| [X69](../docs/experiment-log-loop5.md#x69-the-dip-inside-the-evidence-count-and-a-second-bug-0742-to-0745-bug-fixed-e31) | Dip inside the evidence count (seed 8101) | **BUG FIXED (E31)**: labels shared the tests' random stream |
| [X70](../docs/experiment-log-loop5.md#x70-re-baseline-of-v13-after-the-e31-fix-0746-to-0757) | Re-baseline of v1.3 after E31 (seed 8101) | The new v1.3 baseline |
| [X71](../docs/experiment-log-loop5.md#x71-dip-against-one-hump-in-the-evidence-count-clean-comparison-after-e31-0758-to-0802) | Dip against one-hump in the evidence count, after E31 | Dip recommended for the owner, not switched |
| [X72](../docs/experiment-log-loop5.md#x72-x71-on-a-fresh-seed-0803-to-0805) | X71 on fresh seed 8102 | Confirmed |
| [X73](../docs/experiment-log-loop5.md#x73-the-four-reporting-choices-side-by-side-0805-to-0807) | Four reporting choices (seeds 8101 + 8102, 86 classes) | Two operating points claimed (the nn one withdrawn by X74) |
| [X74](../docs/experiment-log-loop5.md#x74-the-cheap-option-on-a-third-seed-x73s-claim-does-not-hold-0807-to-0808) | The "cheap" nn option on seed 8103 | **X73's nn claim withdrawn**; report ≥ 3 seeds per claim |
| [X75](../docs/experiment-log-loop5.md#x75-the-careful-option-on-the-third-seed-0808-to-0810) | The careful option on seed 8103 | Held on the panel; **corrected by X77** on fresh sets |
| [X76](../docs/experiment-log-loop5.md#x76-the-careful-option-on-a-set-never-used-in-loop-5-dry-bean-kaggle-levels-dev-bean-sent-0811-read-at-0920) | Careful option on Dry Bean (UCI 602, CC BY 4.0; Kaggle `levels-dev-bean`, 3 seeds) | Same direction as the panel |
| [X78](../docs/experiment-log-loop5.md#x78-evidence-and-cross-branch-transfer-together-penguins-by-sex-0934-to-0935) | Evidence and cross-branch transfer together (penguins by sex, seeds 8101 to 8103, dip island) | Transfer proposed as a fourth piece of evidence |
| [X77](../docs/experiment-log-loop5.md#x77-the-careful-option-on-four-more-sets-never-used-in-loop-5-it-does-not-hold-kaggle-levels-dev-outpanel-0934-to-0950) | The careful option on 4 fresh sets: Raisin, Rice, Pen digits, Vehicle (UCI, CC BY 4.0; Kaggle `levels-dev-outpanel`, 3 seeds) | **DOES NOT HOLD**: corrects X61 to X75 |
| [X79](../docs/experiment-log-loop5.md#x79-transfer-as-evidence-on-har-kaggle-levels-dev-har5-0950-to-1005) | Transfer as evidence on HAR, 10 people (Kaggle `levels-dev-har5`) | Cleanest single signal on branch data; HAR seen before, needs fresh data |
| [X80](../docs/experiment-log-loop5.md#x80-the-four-fresh-sets-rescored-softly-kaggle-levels-dev-outpanel2-1005-to-1015) | The 4 fresh sets rescored softly (Kaggle `levels-dev-outpanel2`) | X77 stands with a qualification: about a third of fresh "false" groups are near-class tendencies |
| [X81](../docs/experiment-log-loop5.md#x81-transfer-as-evidence-on-a-fresh-branch-data-set-daily-and-sports-activities-prediction-written-1006-before-the-run) | Transfer as evidence on DSA (UCI 256, CC BY 4.0; Kaggle `levels-dev-dsa`); predictions P1 to P4 written 10:06 before the run | **INVALID**; predictions not judged |
| [X82](../docs/experiment-log-loop5.md#x82-why-dsa-people-gave-0-groups-e29-on-fresh-real-data-kaggle-levels-dev-dsadiag-1024-to-1031) | Why DSA people gave 0 groups (Kaggle `levels-dev-dsadiag`) | E29 on fresh real data; deviation stated: X81 re-run with nn |
| [X81b](../docs/experiment-log-loop5.md#x81b-transfer-as-evidence-on-dsa-with-the-nn-scale-all-four-predictions-pass-kaggle-levels-dev-dsa2-1032-to-1044) | DSA transfer with the nn scale (Kaggle `levels-dev-dsa2`) | **ALL FOUR PREDICTIONS PASS** (development; scale fix chosen after the invalid X81) |
| [X83](../docs/experiment-log-loop5.md#x83-transfer-across-time-gas-sensor-array-drift-predictions-written-1045-before-the-run) | Transfer across time: Gas Sensor Drift (UCI 224; licence link CC BY 4.0, text says non-commercial; Kaggle `levels-dev-gas`) | **P2 FAILS**; the failure is inside the batches |
| [X84](../docs/experiment-log-loop5.md#x84-gas-or-concentration-cannot-be-run-1058-to-1103) | Gas or concentration? | **Cannot be run**; the X83 explanation is not counted as a finding |
| [X85](../docs/experiment-log-loop5.md#x85-gas-rank-each-sensor-within-its-batch-drift-correction--rejected-kaggle-1106-to-1113) | Gas: rank each sensor within its batch (drift correction) | **REJECTED** |
| [X86](../docs/experiment-log-loop5.md#x86-e32-transfer-with-the-nn-scale-instead-of-sd-same-run) | E32: transfer with the nn scale instead of sd (gas) | **Inconclusive**; `transfer(scale=)` option added |
| [X87](../docs/experiment-log-loop5.md#x87-in-group-proportion-transfer-after-kapp--tibshirani-2007-card-c9-predictions-written-1114-before-the-run) | In-group proportion transfer (after Kapp & Tibshirani 2007, card C9; Kaggle `levels-dev-igp`), same groups as X81b and X83; predictions written 11:14 | **P1 FAILS**: traced to my luck model (replacing B's data), not the paper; E32 confirmed |
| [X87b](../docs/experiment-log-loop5.md#x87b-igp-with-the-papers-kind-of-luck-model-keep-b-random-regions-of-b-rejected-at-the-smoke-test-1138-to-1140) | IGP with region luck (keep B; random regions of B) | **REJECTED at the smoke test**; IGP lenient, mutual transfer strict: report both as tiers (owner decision (d)) |
| [X88](../docs/experiment-log-loop5.md#x88-henniglin-luck-model-one-hump-margins-card-c10-predictions-written-1116-before-the-run) | Hennig–Lin luck model, one-hump margins (`null='unicopula'`, card C10); predictions Q1 to Q4 written 11:16 | Too conservative on real data; kept as an option |
| [X88b](../docs/experiment-log-loop5.md#x88b-one-hump-copula-luck-with-the-margins-rescaled-to-the-datas-sd-predictions-written-1122-before-the-run) | unicopula with margins rescaled to the data's sd (`null_rescale=True`); predictions R1 to R3 written 11:22 | **REJECTED** |
| [X90](../docs/experiment-log-loop5.md#x90-the-missing-baseline-spectral-clustering-on-a-knn-graph-card-c11-predictions-written-1133-before-the-run) | The missing baseline: spectral clustering on a kNN graph (card C11); predictions S1 to S4 written 11:33 | Same class count, four times fewer false groups for ours; corrects X19's baseline (11, not 13) |
| [X91](../docs/experiment-log-loop5.md#x91-our-luck-test-on-spectral-knn-graph-splits-card-c12-predictions-written-1140-before-the-run) | Our luck test on spectral 2-way splits, CI statistic (card C12); T1 to T4 written 11:40 | Calibration robust to the split rule; too strict alone |
| [X91b](../docs/experiment-log-loop5.md#x91b-spectral-splits-tested-by-λ2-the-graphs-own-cut-quality-predictions-written-1142-before-the-run) | Spectral splits tested by λ2; U1 to U3 written 11:42 | **REJECTED** |
| [X92](../docs/experiment-log-loop5.md#x92-ours-decides-how-many-the-graph-decides-which-predictions-written-1146-before-the-run) | Ours decides how many (leaf k), spectral decides which; V1, V2 written 11:46 | Better on both counts by a small margin |
| [X92b](../docs/experiment-log-loop5.md#x92b-same-on-seeds-8102-and-8103-1148-to-1151) | X92 on seeds 8102, 8103 | Gain held on every seed; candidate [experiment] option, loses the nesting |
| [X93](../docs/experiment-log-loop5.md#x93-inheritance-procedure-instead-of-the-meinshausen-bar-card-c13-predictions-written-before-the-run) | Inheritance procedure (`bar='inherit'`, card C13); W1 to W4 written before the run | **REJECTED**; the limit is test power (E35), not the bar; corrects the X92 reading |
| [X94](../docs/experiment-log-loop5.md#x94-is-p--006-at-the-adelie--chinstrap-node-noise-prediction-written-1159-before-the-run) | Is p ≈ 0.06 at that node noise? B = 200, seeds 8101 to 8103; Y1 written 11:59 | **Y1 pass**: real, not Monte Carlo noise |
| [X95](../docs/experiment-log-loop5.md#x95-mixture-likelihood-ratio-statistic-in-the-luck-test-card-c14-predictions-written-1203-before-the-run) | Mixture likelihood-ratio statistic (`stat='gmm'`, card C14); Z1 to Z5 written 12:03 | **REJECTED, decisively**; E34/E35 lesson |
| [X96](../docs/experiment-log-loop5.md#x96-gmm-statistic-with-the-one-hump-margin-luck-model-c10--c14-predictions-written-1206-before-the-run) | gmm + unicopula; AA1, AA2 written 12:06 | MIXED; kept as an option |
| [X96b](../docs/experiment-log-loop5.md#x96b-gmm--unicopula--luck-draws-snapped-to-the-datas-ties-predictions-written-1209-before-the-run) | gmm + unicopula + luck draws snapped to ties (`snap=True`); AB1, AB2 written 12:09 | **REJECTED**; the ties explanation held only for iris |
| [X97](../docs/experiment-log-loop5.md#x97-label-not-gate-do-the-evidence-labels-sort-the-mixture-tests-extra-groups-predictions-written-1211-before-the-run) | Label, not gate: evidence count on the mixture test's extra groups; AC1, AC2 written 12:11 | Candidate "deeper tier" |
| [X97b](../docs/experiment-log-loop5.md#x97b-same-on-seeds-8102-and-8103-plus-made-up-controls-1214-to-1221) | X97 on seeds 8102, 8103 + made-up controls | AC1, AC2 hold on 3 seeds; owner decision (h) |
| [X98](../docs/experiment-log-loop5.md#x98-the-deeper-tier-on-the-4-fresh-sets-kaggle-predictions-written-1222-before-the-run-sent-to-kaggle-levels-dev-outpanel3-at-1222) | The deeper tier on the 4 fresh sets (Kaggle `levels-dev-outpanel3`, 3 seeds each); AD1 to AD3 written 12:22. Stop asked 13:39; could not be stopped; finished by itself; fetched 19:20 on the owner's "continue" | Deeper tier not safe as shown on fresh sets; panel result (X97b, 60% precision) did not carry over |

## Questions without a test yet
- Where should cuts go: a fixed threshold, or an information rule (MDL / information bottleneck)?
- Can time be part of the metric so that single linkage stops chaining? (A real gap in the survey.)
- How should the API expose the tree: node ids, level, parent, children, and aggregated counts per node?
