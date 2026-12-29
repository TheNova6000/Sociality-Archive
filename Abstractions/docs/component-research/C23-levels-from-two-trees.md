# C23. Levels from two trees that must agree (research card, 2026-12-23 00:25)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Tag: [experiment]. Component: **levels** (branch H, the core question). Follows [C20](C20-levels-on-the-new-tree.md), [C21](C21-each-side-against-its-own-ground.md) and [C8](C8-level-evidence.md). Aimed at E49 (right splits, wrong levels) and E47.

## Sources and how each was read
| Source | How read |
|---|---|
| Wheatley & Sornette, "Multiple outlier detection in samples with exponential and Pareto tails", arXiv 1507.08689v2 | [passages, through a page summary of the first four fifths]: statistics, inward and outward testing, conclusion |
| Sebastiani & Perls 2016, "Detection of significant groups in hierarchical clustering by resampling" | [search summary] |
| Bruzzese & Vistocco 2015, DESPOTA; Park et al. 2009, permutation test at each node | [search summary] |
| Schindler & Barahona, "Multiscale clustering filtration", arXiv 2305.04281 | [search summary] |
| A EuroVis 2024 paper on "robust" levels in a hierarchy | [search summary]; the page refused access |
| Bot et al., PLSCAN; our A09 | read for C20; own result |

## 1. Same component elsewhere
- Most published rules test **each split** (DESPOTA, Park, Sebastiani & Perls). That gives groups, not levels. We have such a test (own-strict).
- **Which jumps stand out** among many: test from the largest inward, compare each with the sum of the smaller ones (Wheatley & Sornette). Two big jumps can hide each other if the largest stay in the sum.
- No published rule was found that returns several levels **and** checks each against luck. This is a first look, not a full survey.

## 2. What we tried, on design data only (EX4's 280 sets, seed 8201; `try7.py`, `try7b.py`, `try7c.py`)
| Rule | Round, 60 | Rings and bars, 80 | No levels, 100 | One curve, one ring, 40 |
|---|---:|---:|---:|---:|
| Ward + A09's luck rule | 59 | 0 | 100 | 36 |
| Kept splits (own-strict), factor 2 (EX5's) | 34 | 44 | 100 | 37 |
| Kept splits, factor 1.2, 1.3, 1.4 or 1.5 | 6 to 20 | 57 | 100 | 37 |
| Kept splits, a jump that stands out (o3 to o6) | 22 to 25 | 50 to 54 | 100 | 37 |
| Ward if it finds any, else kept splits with 1.5 | 59 | 55 | 100 | 34 |
| **Ward if the kept splits confirm every one of its levels, else kept splits with 1.5** | **58** | **60** | **100** | **37** |

- **No single jump rule serves both.** Round groups at random places have uneven gaps inside one level; Ward averages over many points and does not mind. (The last row asks for matching groupings, AR at least .9. The rows with one factor also ask for the exact number of groups; counted like the last row, factor 1.5 gives 60 on shapes and 21 on round.)
- So: **a different tree for a different form of data**, and the second tree checks the first.
- The factor hardly matters between 1.2 and 1.7 on shapes; 1.5 is the middle.

## 3. The design
1. Ward's tree, A09's rule: levels W. 2. Lumbermark's tree, own-strict: kept splits. 3. If each level in W is also a grouping of the kept splits (AR at least .9): answer W. Otherwise: a level ends where the next kept split is more than 1.5 times shorter.

## 4. The check question, and what we expect to go wrong
Right piece? It joins two parts that each passed their own test on one form of data.
- Broken rings and bars lose fine splits before the level rule starts (13 and 7 of 20 on design data). Not repaired here.
- **It was chosen on EX4's makers.** New shapes may fall between the two trees, for example round groups and a ring in one set.
- Both trees see distances only; neither knows about levels across branches.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| EX7 | The design of section 3 on fresh draws, other sizes and new shapes | Known kinds 90% exact, 300 points 76%, 1,000 points 96%; moons and mixed 32%, even 78%; false levels 0 of 200 on five empty kinds | Two trees cover two forms of data. Confirmation must also ask whether Ward's levels are **all** of them. The factor 1.5 sits on the true jump of broken moons (1.37 to 1.66) |
