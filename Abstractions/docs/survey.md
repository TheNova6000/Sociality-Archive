# Survey: abstraction trees in maths, clustering and news

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Date: 2026-12-21. Every source below was checked to exist on OpenAlex (title, authors, year).
Labels for how it was read:
- **[summary]**: a machine summary of the full paper (Firecrawl), not read line by line.
- **[known]**: a standard textbook result, stated from memory and checked against the summary where one exists.
- **[listed]**: existence checked only. Don't quote it until someone reads it.

## A. The maths of trees of groups
| Source | Result | How read | Use for us |
|---|---|---|---|
| [Johnson 1967, *Hierarchical clustering schemes*](https://doi.org/10.1007/bf02289588) | A dendrogram and an ultrametric are the same object | [known] | Store the whole tree as one matrix of levels |
| [Jardine & Sibson 1971, *Mathematical Taxonomy*](https://openalex.org/W7249034241) | Axioms for turning distances into trees | [listed] | Background |
| [Gower & Ross 1969](https://doi.org/10.2307/2346439) | Single linkage = minimum spanning tree | [known] | Kruskal + union-find build the whole tree in O(m log m) |
| [Sokal & Rohlf 1962](https://doi.org/10.2307/1217208) | Comparing a tree with the data: cophenetic correlation | [known] | Measure how tree-like our data is (A02) |
| [Ward 1963](https://doi.org/10.1080/01621459.1963.10500845) | Merge the pair that least increases within-group variance | [known] | A baseline linkage |
| [Murtagh & Contreras 2011/12](https://doi.org/10.1002/widm.53) | Overview of hierarchical clustering algorithms | [listed] | The reading list for methods |

## B. What theory says about grouping
| Source | Result | How read | Use for us |
|---|---|---|---|
| [Kleinberg 2002, *An impossibility theorem for clustering*](https://proceedings.neurips.cc/paper_files/paper/2002/file/43e4e6a6f341e00671e123714de019a8-Paper.pdf) | No flat clustering function has scale invariance, richness and consistency together; single linkage with different stopping rules meets subsets | [summary] | Why one threshold per level is fragile |
| [Carlsson & Mémoli 2010, JMLR](http://jmlr.csail.mit.edu/papers/volume11/carlsson10a/carlsson10a.pdf) | With trees as output the axioms can be met; single linkage is the unique such method, it is stable to small changes, and it converges as data grows | [summary] | Build the whole tree, then cut; but watch chaining |
| [Dasgupta 2016, STOC](https://doi.org/10.1145/2897518.2897527) | A cost for a whole tree; optimising it is NP-hard; a top-down split approximates it; the best tree is binary | [summary] | Score trees without picking a level (A04) |

## C. Choosing how abstract to be
| Source | Result | How read | Use for us |
|---|---|---|---|
| [Rissanen 1978, MDL](https://doi.org/10.1016/0005-1098(78)90005-5) | The best model gives the shortest description of the data | [known] | A rule for where to cut |
| [Slonim & Tishby 1999, *Agglomerative information bottleneck*](https://proceedings.neurips.cc/paper_files/paper/1999/file/be3e9d3f7d70537357c67bb3f4086846-Paper.pdf) | Merge documents that lose the least information about their words | [listed] | An information-based tree for news |
| [Ganter & Wille 1999, *Formal Concept Analysis*](https://doi.org/10.1007/978-3-642-59830-2) | Any items × properties table has a lattice of "concepts" (item sets that share property sets) | [known] | Structure for facts, which are shared rather than split |

## D. Events are not simple
| Source | Result | How read | Use for us |
|---|---|---|---|
| [Hovy, Mitamura, Verdejo, Philpot 2013](https://openalex.org/W2250335667) | Event identity has three levels: full identity, quasi-identity (membership, sub-event) and non-identity | [summary] | Where our tree needs "also part of" links |
| [Recasens, Hovy, Martí 2011](https://doi.org/10.1016/j.lingua.2011.02.004) | Near-identity in coreference | [listed] | The same idea for entities |
| [Glavaš et al. 2014, HiEve](http://www.lrec-conf.org/proceedings/lrec2014/pdf/1023_Paper.pdf) | A corpus of event hierarchies (super-event / sub-event) in news | [listed; already cited in the ladder] | A test set if we model sub-events |

## E. Trees and maps of news
| Source | Result | How read | Use for us |
|---|---|---|---|
| [Allan 2002, *Topic Detection and Tracking*](https://doi.org/10.1007/978-1-4615-0933-2) | The book of the TDT programme: events, topics, tracking | [listed] | Definitions of event vs topic |
| [Liu et al. 2017, Story Forest](https://doi.org/10.1145/3132847.3132852) | Grows story trees online from breaking news | [listed] | Level 3 (stories) as trees |
| [Shahaf & Guestrin 2010, *Connecting the dots*](https://doi.org/10.1145/1835804.1835884) | A coherent chain of articles between two given articles | [listed] | Paths through the tree for timelines |
| [Shahaf, Guestrin & Horvitz 2012, *Trains of thought*](https://doi.org/10.1145/2187836.2187957) | "Metro maps": stories as lines that split and merge | [listed] | When stories merge, the structure is not a tree |
| [Nothman et al. 2012, *Event linking*](https://openalex.org/W2103671634) | Link a mention of an event to the archive's first report | [listed] | Navigating down the tree to the origin |
| [Chambers & Jurafsky 2009](https://doi.org/10.3115/1690219.1690231) | Narrative schemas learned without labels | [listed; already in the ladder] | Level 5 (patterns) |

## What the survey says, in short
1. **The tree is a well-understood object.** Nested partitions = dendrogram = ultrametric. Nothing to invent there.
2. **Flat cuts are theoretically fragile; whole trees are not** (Kleinberg; Carlsson & Mémoli). But the stable method, single linkage, chains, and chaining is our known failure. Nobody in this list solves that for news with time; it is a real gap we can study.
3. **News is a tree only approximately.** Quasi-identity, sub-events, round-ups and merging stories all break single parents (Hovy; HiEve; metro maps). The literature's answer is a partial order or lattice.
4. **Two kinds of "up" are mixed in our ladder.** Bundle, event and story are *identity* (the same real happening). Pattern and domain are *kind* (similar, not the same). The type-versus-instance split is standard in ontologies; see [where-we-are.md](where-we-are.md).

## Not yet searched
Category theory views of abstraction; hierarchical topic models (e.g. hLDA); taxonomy induction; persistent homology (the topological form of single linkage). They are left out for now as beyond the syllabus, and can be added if a question needs them.
