# Survey: grouping again inside a group (2026-12-25)

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Read: Yang 2002 in its results and method sections, passages of 2306.00833; all others only as abstracts. "Ours" marks our own reading.

## 1. News: this was done, and it helped
| Paper | What it says |
|---|---|
| **Yang, Zhang, Carbonell, Jin 2002, Topic-conditioned novelty detection** (10.1145/775047.775150) | two stages: first sort news into broad topics, then find new events **inside each topic**, using names; "substantial performance gains over the traditional one-level approach" |
| **Kumaran, Allan 2004, Text classification and named entities for new event detection** (10.1145/1008992.1009044) | text classification, changed document vectors and names used in a new way; several stages "much better than baseline single-stage"; but preferring names "is useful only in certain situations" |
| Skvorc and others 2025, 2508.08272 | stories must be grouped by events, places and people, not by general likeness: the same problem we met in look97 |

**Which part helped (Yang 2002, table 2; cost of missed and false alarms, lower is better):**
| Case | Change of cost |
|---|---|
| perfect topics alone | -3% ("no big difference") |
| perfect topics + names weighted + dull words of the topic removed | -35% |
| the same with topics found by a classifier | -17% |

So **the room alone does almost nothing; what is done inside it does.** Dull words were those present in more than a set share of the topic's articles: the same thought as our weight inside the room. Names and dull words were not tested apart, so which of the two helped is unknown.

**Differences to the owner's idea (ours):** in 2002 the topics were fixed beforehand and learned from labelled examples, and the task was to notice the *first* report of an event. Here the rooms are found without labels, and the same step is repeated downwards with a test for every split.

## 2. Biology: the same recursion, in daily use
| Paper | What it says |
|---|---|
| Squires, Qiu 2025 (10.1089/cmb.2024.0625) | cells: choose the telling features again **inside each found group**, group again, recursively |
| IDclust 2024 (10.1093/nargab/lqae174) | groups subsets again and again; every group must differ significantly; stops when no meaningful group is left |
| Grabski and others 2023 (10.1038/s41592-023-01933-9); DenAdel and others 2025 (10.1016/j.ajhg.2025.02.014) | without a proper test such methods are over-confident and find groups that are not there; made-up control features help |

This is the nearest match to "take the group, change the space, group again".

## 3. Own directions for every group
Subspace clustering gives each group its own weights for the features, some with an entropy term (10.3390/e21070683, 1912.11209). Vaithyanathan and Dom (1301.3899) do it for a **tree of documents**: at each node some words are common to all below and some tell the branches apart, and the best shape and depth follow from the probability. That is close to the owner's idea in one formula.
Contrastive PCA (1709.06716): remove the directions that a background has too; what is left shows the subgroups. Here the background would be the shared court language.

## 4. Up or down?
| Paper | What it says |
|---|---|
| Dreveton and others, 2306.00833 | in their network model going **up** works under weaker conditions than going down; when going down, wrong decisions are "increasingly locked in" |
| Li and others, 1810.01509 | splitting again and again with a stopping rule can beat one flat grouping |
| Zhang, Moore 2014 (10.1073/pnas.1409770111) | split until no significant part is left: finds real hierarchies |

**Conclusion (ours):** up first, then down inside the found rooms, each split against chance.

## 5. Not found
No paper in this short search that combines: rooms found without labels, weights counted again inside each room, word matching, and an entropy test for each split of news. That does not mean nobody did it. The parts are all known; do not call the idea new.
