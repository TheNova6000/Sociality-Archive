# Learn: one-minute answers for the viva

> **Guide.** *What:* One-minute answers for the viva. *Use it when* you practise. *Watch out:* plain words.

**What is an abstraction here?**
Treating different things as "the same" at some level. Copies of one text are the same *text*; different reports of one happening are the same *event*. Each level forgets detail and keeps what is shared.

**What is a partition?**
Splitting a set into groups that don't overlap and cover everything. "Same event" must be reflexive, symmetric and transitive, and such a relation always gives a partition.

**Why a tree?**
Our levels fit inside each other: copies sit inside an event, events inside a story. Nested partitions drawn as "group inside group" form a tree. Leaves are articles; going up means more abstract.

**What is an ultrametric?**
A distance with a stronger triangle rule: d(a, c) ≤ max(d(a, b), d(b, c)). Define d(a, b) as the lowest level where a and b are together, and you get one. Every tree gives an ultrametric and every ultrametric gives a tree (Johnson 1967). So the whole tree fits in one table.

**How do you count "papers per event" with linear algebra?**
Membership matrix H (articles × events, one 1 per row). For any number per article v, Hᵀv gives the total per event. Going up the tree is multiplying by Hᵀ; the whole tree is a product of 0/1 matrices.

**Why do copies not count as confirmations, in this maths?**
Count at the bundle level, not the article level. In the worked example an event has three articles but two bundles, so two independent texts.

**What is single linkage, and why does it chain?**
Join any two items whose similarity passes the cut-off, then take connected components. It is Kruskal's minimum spanning tree stopped early (Gower & Ross 1969). It chains because a≈b and b≈c joins a and c even when they are far apart, which is how follow-ups days apart ended up in one event.

**What did Kleinberg prove?**
No rule that outputs one flat grouping can have all three of scale invariance, richness and consistency. Carlsson and Mémoli showed that outputting a whole tree avoids this, with single linkage as the unique method under their axioms.

**Is news really a tree?**
Mostly, not always: round-ups cover several events, sub-events sit inside events, and facts are shared by many articles. The general structure is a partial order (a DAG). We keep a tree for simplicity and record exceptions as extra links; A03 measures how often they happen.

**What is the difference between the identity tree and the kind tree?**
Identity asks "is it the same happening?" (bundle, event, story). Kind asks "is it the same sort of happening?" (domain, pattern). An event belongs to both, like an individual and its class in an ontology.
