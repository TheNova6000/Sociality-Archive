# Research card: C1, the unit of analysis (recordings as units), loop 3 task R3 (error E18, with E5)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Written 2026-12-22 before R3. Labels as in [C8-level-evidence](C8-level-evidence.md).

## The problem in other fields: pseudo-replication
All four sources below were confirmed in OpenAlex [resolved]; their content is from memory.
- **Hurlbert 1984** (Ecological Monographs, about 10,000 citations): treating sub-samples of one unit as independent replicates inflates significance. Here, frog syllables from one recording are sub-samples of one call.
- **Lazic 2010** (BMC Neuroscience): the same problem with cells from one animal.
- **Squair et al. 2021** (Nature Communications): in single-cell differential expression, methods that treat cells as independent give many false discoveries. **Pseudobulk** (adding up the cells of each replicate, then testing replicates) does best.
- **Zimmerman, Espeland & Langefeld 2021** (Nature Communications): mixed models with a random effect per individual fix the same bias.
- **sc-SHC and CHOIR** [passage]: test within each batch and treat batch-only splits as one population.

## What this means for our tree
Our syllable-level Kimes null treats 676 syllables as independent. It has two faults:
1. Splits that only separate recordings look significant. This is H15: 307 of 325 HDBSCAN boxes were single recordings, and round 6 had the same problem.
2. Recording-to-recording variation inside a species blurs the species, which E18 shows: no switching height.

## Candidate components
| Option | Status |
|---|---|
| **Pseudobulk:** one point per recording (the mean of its syllables), then the same rules on 60 recordings | Proven (Squair 2021) and syllabus-friendly. **Chosen for R3.** |
| A nested luck model: recordings drawn from one Gaussian, syllables around each recording | The realistic one-population null of sc-SHC. More work; a candidate after R3. |
| sc-SHC's within-batch statistic | **Not applicable:** each recording holds one species, so a within-recording test cannot see species. |

## Limits said in advance
- 60 recordings: 11, 11, 8, 5, 5, 5, 4, 4, 4, 3 per species.
- With kept groups of at least 5, only **6 of 10 species can be found at all**.
- The genus and family levels are partly the same groups as species (genus 0 has 19 recordings, family 2 has 27).

## What the experiments showed (written back 2026-12-22 19:26; from the loop plans' status tables and the [ledger](../Results-Ledger.md), all development)

| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| Loop 3 R3 | Recordings as units (pseudobulk, Squair 2021) on frogs | No rule finds any group on 60 recording means (T1, T2 failed). Frog species are 2.9 to 4.0 noise units from their nearest neighbour, below the 5 to 6 detection limit | The unit was not the main problem; the detection limit was (E19). Main job moved to C4 |
| Loop 5 X35, X36 | Centring a known branch (crossed against nested) | Penguins: removing sex reveals 3/3 species on every seed; removing island destroys them | The unit question returns as "crossed or nested": a factor the levels sit inside must not be removed (H18) |
