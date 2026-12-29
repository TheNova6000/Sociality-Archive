# Survey 15: why big groups break, and what a zoom must be

> **Guide.** *What:* What others found about big groups falling apart, the known cures, and how the owner's zoom fits. *Use it when* a big group or a big event is cut into pieces. *Watch out:* section 6 is a design, nothing in it has been tested.

2026-12-27, 15:45. The owner: *"we have been seeing this again and again it is always going something with bigger events bigger groups ... is it a phenomenon? or is it something issue with our implementation"*, then *"do a deep research on this"*. Builds on [C102](component-research/C102-two-forces-on-news.md) section 6 and [C103](component-research/C103-the-shorter-of-two.md).

## 1. Answer in short
**It is a known phenomenon with five causes. One of ours was a fault of our method, and it is found.** It is not in every experiment: in EX43 and EX44 the big groups fitted better than Abstractor's.

## 2. The five causes
| # | Cause | Who found it | Read | Seen with us? |
|---|---|---|---|---|
| 1 | **More items, more evidence.** A model is never exactly right; with enough items the small error itself looks like groups. Two groups that are not quite bells: the usual method adds "more and more components" as items grow | Miller and Dunson 2015, 1506.06101; the same in Malsiner-Walli 2014, PMC4750551; Wade 2023, PMC10041359 | [passages] | news, EX47: likely, not proven |
| 2 | **One dial for all sizes cannot be right.** A finer setting splits the big, a coarser one merges the small; in networks with very unequal sizes no setting avoids both | Lancichinetti and Fortunato 2011, 1107.1155; Xiang and Hu 2011, 1108.4244 | [passages]; [abstract] | the live cut .22 and our bits both |
| 3 | **Methods with middles like equal sizes** (k-means, and Ward is of that family) | Xiong, Wu, Chen 2009, doi 10.1109/TSMCB.2008.2004559; de Craen 2006 | [abstract] | not visible: Ward's start lost 1 of 720 (look43) |
| 4 | **Big things have real parts.** Events contain sub-stories | Srijith 2016, 1606.03561; Liu 2018, 1803.00189 (story trees); Hanley 2025, 2506.00277 (story, narrative, theme) | [abstract] | EX47: the pieces of events of 30 and more articles are 96% pure |
| 5 | **A mixture looks like one wide group**, and draws in what is wide | our look46 | own numbers | **EX46: yes, our fault;** repair in C103 |

And the **score** makes it louder: 14 of 729 events hold 80% of all pairs (EX47).

## 3. The formula: size alone moves the height
Two halves, 20 columns, no time (equation E4). Real inner difference in bits an item:
| Difference | 30 items | 100 | 300 | 1,000 | 10,000 |
|---|---|---|---|---|---|
| 1.2 | .61 | .82 | .99 | **1.11** | **1.19** |
| 2.0 | 1.02 | 1.37 | 1.66 | 1.85 | 1.98 |

The cost of a place protects small boxes; for big ones it is nothing. **The border then stands or falls with the difference an item alone.**

## 4. Why one zoom number for everything fails
A small **real** group (30 items, 2.0 bits) stands at 1.02. A small inner difference in a **big** box (10,000 items, 1.2 bits) stands at 1.19, higher.
| Zoom z | small real border | big inner difference |
|---|---|---|
| 1.0 | 1.02 kept | 1.19 cut |
| 1.1 | **.92 lost** | 1.08 still cut |
| 1.2 | .85 lost | .99 whole |

To make the big one whole, the small one dies first. This is cause 2, in our own equation. **So equation E6 with one z for the whole ladder is the wrong form of the owner's idea.** The idea itself stands: see section 6.

## 5. Known cures
| Cure | How | Good | Bad for us |
|---|---|---|---|
| **Coarsening** (Miller and Dunson) | count the evidence of n items as if there were at most α: power 1 / (1 + n/α) | two groups stay two at any size; turning α shows the data at several levels | one more number to choose; at α = 300 the big inner difference falls from 1.19 to .99, but the small real one from 1.02 to .99 too |
| **Local choice in the tree** (HDBSCAN; Campello 2013) [known; passages of Malzer 2021, PMC8153611] | every branch is cut at its own height; a group is worth more the longer it lives | no common dial | needs a "how long it lives" for our boxes: section 6 |
| **Persistence** (Srivastava 2018, 1811.00102 [passages]; Delvenne 2010, PMC2919907 [abstract]) | natural groups survive a long change of resolution | says which level is most natural, and that two levels can both be natural | tried so far for flat groups or networks |
| Sizes that grow slowly (microclustering; Miller 2015, 1512.00792 [abstract]) | change the price of a name | for many tiny groups | the opposite of our trouble |

## 6. A better form of the zoom: every box has a life of its own
Every box of the ladder already has two heights, and we save both:
> **born at** = decomposability of the cut that made it (how clearly it stands out)
> **dies at** = decomposability of the best cut inside it (how easily it falls apart)
> **life = log₂( born / dies )**

| Box | Meaning |
|---|---|
| born high, dies low | a strong whole: show it |
| born high, dies a little above 1 | a strong whole **with** parts: show the whole first, the parts on opening it. *This is the big news event* |
| born a little above 1, dies high | only a step on the way: skip it |

No common dial, so causes 1 and 2 lose their grip: a big event is compared with its own parts, not with small events far away. It is the owner's company again: company, department, team, each a whole at its own height; and Koestler's holon.
**Persistence as such is known. Not found in this short search:** a life counted from a height that has both forces in it. *Not tested. Nothing is claimed.*
**It can fail:** a height near 1 is noisy for small boxes; a big event whose parts differ more than it differs from others will still lose.

## 7. What it changes
| We learned | Change |
|---|---|
| cause 5 is ours and separate from the others | **EX48 stays as planned (C103)**; nothing in this survey speaks against it |
| one z for all is the wrong form | E6 is marked so; idea I145 is replaced by I146, the life of a box |
| flat scores punish a ladder that shows whole and parts | a test of I146 must score both levels, as our two-level sets do |

## 8. What must not be claimed
That we discovered that big groups break (known at least since 2011 and 2015). That the life of a box is new. That it works.

**For the viva:** *"With many items even a small inner difference becomes strong evidence, so big groups are cut. One zoom for everything can't repair that; Fortunato showed it for networks. So each box should get its own life: how clearly it is born, and how easily it falls apart."*

*Searches: seven in papers, two in OpenAlex without a hit. Campello 2013 itself was not opened.*

## 9. The owner's idea: there is no single ladder (15:46)
> *"maybe its because there is no pure single ladder they r many but we choose one and thats why bigger data has more ways to be clustered in many differen possible ways of dividing and that can make it complex ... in a way our system is showing there is something complex existing which we didnt measure or thought about"*

*The owner had the thought already on 2026-12-22 (idea I14): several structures are stacked in one data set, and one tree makes the crossing ones look like noise. It was lost in the list; see the [idea book](IDEA-BOOK.md).*

**Example:** the Olympics can be divided by day, by sport or by country. Each is a true ladder. They cross each other, so no single tree holds all three. Our tree keeps one.

**Others found the same, and gave it names:**
| Who | What | Read |
|---|---|---|
| Shafto, Kemp, Mansinghka, Tenenbaum 2011, pmid 21377146, **cross-categorization** | foods by nutrition or by social role, animals by family or by where they live: "most natural domains can be represented in multiple ways" | [abstract] |
| Mansinghka and others 2015, 1512.01272, **CrossCat** | finds by itself which columns belong together, and one grouping for each such set. **Nearest relative of the idea** | [abstract] |
| Niu, Dy, Jordan 2014, doi 10.1109/TPAMI.2013.180, alternative clusterings | several groupings, each in its own directions of the space | [abstract] |
| Good, de Montjoye, Clauset 2010, 0910.0165 | the best division is not one: there are typically **exponentially many** nearly as good, and they can disagree most about the **largest** groups | [abstract] |
| Mangold and Roth 2023, doi 10.1103/PhysRevE.108.054308 | networks built with two true divisions: methods mostly find only the stronger one | [abstract, a passage] |
| Peixoto 2021, 2005.13977 | when the answers are too different, no single one can stand for all; show the agreement **and** the disagreement | [abstract] |
| Leskovec and others 2008, 0810.1355 | in over 100 large networks, big groups are less and less clearly separate | [abstract] |

**Why size matters:** a group of 10 can be cut in two in about 10³ ways, one of 100 in 10³⁰. And by section 3 a second, weaker ladder needs many items before it pays: **in small groups it is there but cannot be seen.**

**A first look at our own numbers** (EX47, saved groups and hours, `results/ex47/many-ladders-look.txt`): along what were the big events cut? The **day** explains only 12% of the cutting of events with 30 and more articles (LIVE 16%), above mixed-up days. So most of it runs along something else. *This fits "another ladder that we do not measure". It fits an equation that cuts too readily just as well. It proves neither.*

**How to tell the two apart: idea I147, several ladders**
1. Climb the first ladder as now.
2. Take away what it explains (every item minus the middle of its box).
3. Climb again on what is left. **The same equation says whether a second ladder pays.** Stop when none does.

| If | then |
|---|---|
| there are several true ladders | the second one pays, holds on half of the items when learned on the other half, and runs across the first |
| the equation only cuts too readily | what comes second does not come back on the other half |

First on made-up data with two crossing ladders and with one only; the prediction from the owner's idea: **the second ladder is found from a certain size on, and more often the bigger the data.** *Taking away and looking again is known (alternative clusterings); that the number of ladders comes from an equation with both forces was not found in this short search. Nothing is tested.*

**Its place in the plan:** it joins the owner's first idea, the space with many directions ([OWNERS-VISION](OWNERS-VISION.md)): every ladder lives in its own directions.
