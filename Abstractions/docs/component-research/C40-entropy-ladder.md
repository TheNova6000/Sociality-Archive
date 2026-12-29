# C40. The entropy ladder: build the groups by balancing order and disorder

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-24 01:01, from the owner's idea. Component: the proposer (makes answers) and its own stopping rule. Related: [C39](C39-which-columns-matter.md) (closure, order), [C30](C30-hbcl-tree-averaging.md), [survey 11](../survey-11-closure.md).

## 1. The owner's words (2026-12-24, about 00:58)
*"what if we make a algorithm for working with order and disorder in a way its just entropy ... taken from thermodynamics ... guide in system in spliting the classes and have a stopping condition which balances both not making individual classes for every articles and also keeping them all in one class but something in between but stable ... lets take one paper and add another check order or not and loop over and over going up the ladder of abstraction and collecting more until it becomes order somehow ... its a heuristic too but inside the system"*

## 2. In research terms, and who built it
| Way | The balance | Stops | Shown, or weak at | Read |
|---|---|---|---|---|
| **Map equation, Infomap** (review 2311.04036; Rosvall and Bergstrom) | entropy of moving between groups + entropy of moving inside them; one group "maximally underfits", one per point "maximally overfits" | when no join shortens the description | over-splits long and lattice-like groups; finds groups in sparse random networks | [passages, web version through a summary] |
| The same with **Markov time** (Schaub, Lambiotte and Barahona 2012) | a slower walker sees larger groups: a ladder of scales | a good level is one that compresses well over a range of times | repairs the over-splitting | [abstract] |
| **Bayesian hierarchical clustering** (Heller and Ghahramani 2005) | is this pair one group or two? start from single points | when "one group" is less likely than not (.5, from a second source) | needs a shape for a group (e.g. normal clouds); same recursion as HBCL (card C30) | [sections 1 to 3, card C30] |
| Shortest description with cloud models (k*-means 2505.11904; co-clustering) | cost of the groups + cost of the points given the groups | no further saving | shape fixed beforehand | [abstract] |
| Free energy (Rose 1990) | spread - temperature x entropy | temperature is chosen | look71: fails on rings | [passages] |

**Is it the right component?** It makes answers with a reason to stop inside, instead of judging finished ones. The judge loses most by the wrong number, so an answer that carries its own number may help. **Choice:** map equation with a rising Markov time: no shape assumed, one formula, starts from single points and joins, exactly the owner's description. Not Bayesian clustering first, because it assumes a shape.

## 3. First test: `code/ex/look75.py` (plan written 2026-12-24 01:01, before the run)
*Method:* 10-neighbour graph, link weight exp(-d squared / (s_i s_j)), s = distance to the 10th neighbour. Start: every point alone. Join the linked pair that shortens the description most; stop when none does (**`first`**). Then raise the time by 1.25 and go on joining, up to time 1,000: the ladder. **`stable`** = the rung with two or more groups that lives longest in log time; if none lives for a doubling (log 2), the answer is one group. All numbers fixed here, none tuned.
*Sets:* 10 of each of 15 made-up kinds, one-group sets kept, up to 1,500 points, fresh design seed 7791. *Beside it:* HDBSCAN 1%, k-means with silhouette, and the best rung picked with the labels (ceiling, not a result).
- **S1.** `first` has too many groups on more than half of the sets.
- **S2.** `stable` is at least .10 above `first` in mean AR.
- **S3.** `stable` is within .05 of HDBSCAN on all sets.
- **S4.** The best rung reaches .85 on shapes.
- **S5.** On sets with one group, `stable` says one on fewer than half.
*Goes on if* `stable` beats HDBSCAN with its interval above 0, or the best rung is .80 or more on all: then its rungs are offered as extra answers and the rise of the best answer in the list is measured. *Pre-mortem:* overlapping tables have no gap for a walker to feel; unequal density; greedy joining never takes back a wrong join.

## 4. Result of look75 (2026-12-24 01:03; second draw, seed 7792, 01:05)
| | `first` | **`stable`** | Best rung (labels) | HDBSCAN 1% | k-means + silhouette |
|---|---|---|---|---|---|
| First draw, 150 sets | .310 | **.611** | .828 | .516 | .481 |
| shapes, 100 | .349 | .734 | .906 | .636 | .535 |
| tables, 50 | .234 | .366 | .672 | .275 | .374 |
| Second draw, 150 sets | | **.684** | .873 | .551 | .418 |
| Both, only sets with several groups (219) | | .522 | .795 | **.589** | **.616** |
| Both, one group: says one | | **80 of 81** | | 31 of 81 | |

`stable` minus HDBSCAN: +.096 (+.021 to +.172) and +.132 (+.063 to +.203). **On sets with several groups it is worse: -.067 (-.102 to -.033).**
**S1, S2, S4 held. S3 failed upwards** (better than "within .05"). **S5 failed upwards** (says one on 80 of 81). *Checked a second way (rule 6):* the fast code joins exactly like the slow formula on 6 of 6 small sets; the gain came back on a fresh draw.
*Reading, honest:* the whole lead comes from sets with **one** group. With several, it stops too late: it says "one" on 67 of 219 and is otherwise too low on 72; too many on only 8. Where it does not say one (152 sets) it is level with HDBSCAN (.752 and .763). The right rung is usually on the ladder (.795); the choice of the rung is what fails.
*Why it is still worth having:* our judge's unmoved fault is "too many"; the ladder almost never makes it. *Next, if the owner agrees:* its rungs as extra answers and its number as a measure, small test first.

## 5. Dissipative structures (the owner, about 01:05)
*"entropy of a system always increases ... but we have a way to by pass it by constructing disapative structures ... thats what our cells do"*
- **The physics:** the total never falls, but an **open** system can lower its own entropy by passing it to its surroundings (2026 Springer article on living systems [passages]; Prigogine [known]). Not a bypass of the law: the bill is paid outside. Four needs: open, far from balance, nonlinear with feedback, dissipating [passages].
- **No clustering method built on it by name was found** (one search in the thorough mode, five others). Close relatives:

| Method | The part that spreads (entropy up) | The part that sharpens (entropy out) | Weak at | Read |
|---|---|---|---|---|
| **Markov clustering, MCL** (van Dongen 2000) | expansion: the walk spreads | inflation: strong links up, weak ones down, small ones cut away | result depends on the inflation value; slow on some graphs | [passages] |
| Diffusion condensation (1907.04463) | points move to the mean of their neighbours | joins what has met | no rule which level is real; no benchmark numbers | [passages] |
| Attention / blurring mean shift (case study) | averaging | sharp weights | sharpness must be set | part |
| Synchronising (Sync) | noise | pull between neighbours | not opened | [abstract] |

The two middle columns are **our reading**, not the authors' words. *Seen this way:* the ladder of section 3 only spreads. It has no force that pays to keep a real group apart, so with time everything melts into one: just the owner's point. MCL has both forces.

## 6. Corrections after the outside review (2026-12-24 01:51; [review](../review-2026-12-24.md))
- HDBSCAN was run in its usual setting, which hardly allows "one group". Allowed, it says one on 43 of 43 sets here (81 of 81 by the reviewer), but is then worse with several groups (.388). So knowing "one group" is **not** special to the ladder. Its lead over that version is +.094 (+.053 to +.133) on 300 sets [reviewer's figure].
- Stray points counted as a group on 19 of 300 sets: "too many" 9, not 8 [reviewer's figure].

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| look75, two draws | the ladder alone, no training, 300 made-up sets | .648, HDBSCAN .533; with several groups only .522 against .589 | knows "one group" and rarely says too many; stops too late |
| EX23 | the ladder as a hint for judge DW, 960 sets | right number on 55% (judge 47%); judge .788 to .806 with the hint; over a better trained judge only +.004 (-.003 to +.012) | first use of the ladder inside the system; to be confirmed on fresh sets |
| EX24 | the ladder as the only hint, 960 new sets | right number on 56% (judge 51%); +.020 where right, -.010 where wrong | confirmed, small; joins the system |
| EX25 | the ladder as a hint on 47 life-like tables | -.014 (-.029 to -.003) | harms on such tables |
