# Survey 14: the two forces of a ladder, their names and their laws

> **Guide.** *What:* What others found, with sources, and the names we use from now on. *Use it when* you need a term for the viva or a report. *Watch out:* it says how much of each source was read; do not claim more.

2026-12-27, at the owner's word: *"study all the things which r related to entropy ladder, abstraction, near decomposibility theorem, forces and lets name the forces ... from real research terms and real names which other scientist may given"*. Builds on cards [C95](component-research/C95-the-entropy-ladder-as-one-equation.md), [C96](component-research/C96-two-forces-one-equation.md), [C97](component-research/C97-the-ladder-both-ways.md).

## 1. The names
> **Differentiation** divides. **Integration** holds together.

Lawrence and Lorsch used this pair in 1967 for **companies**: sales, research and production differ from each other (differentiation) and must work as one (integration). They call the two states **antagonistic**, found them inversely related inside each of six companies, and found that the best companies had much of **both**. That is the owner's own example of a company with teams.

| Field | The force that divides | The force that holds | Who | Read |
|---|---|---|---|---|
| **Companies** | **differentiation** | **integration** | Lawrence and Lorsch 1967, doi 10.2307/2391211 | [abstract] |
| **Brain** | segregation; later also differentiation | **integration** | Tononi, Sporns, Edelman 1994, doi 10.1073/pnas.91.11.5033; Tononi and Edelman 1998 | [abstract]; [passages of Sarasso 2021, PMC10941977] |
| Any system of parts within parts | self-assertive tendency | integrative tendency | Koestler 1967, the **holon**: a whole and a part at once | [abstracts of works about it] |
| Programs | low **coupling** between modules | high **cohesion** inside | structured design, 1970s | [known; abstracts of later works] |
| Networks, clusters | separation | cohesion | many | [abstract] |
| Physics | entropy, times temperature | energy | free energy; for clusters Rose 1990 | [abstract, C40] |

**Why not "segregation"?** In the brain papers it means *how independent the parts are*, so it is only integration seen from the other end. Our dividing force is something else: *how different the parts are*. That is differentiation.

## 2. The words in our equation
> **decomposability of a cut = ( differentiation − integration ) / boundary cost**

| New name | Until now | Meaning, in bits |
|---|---|---|
| **differentiation** D | order | what the name of the part tells about an item |
| **integration** I | ties torn | what the parts tell about each other, lost by the cut |
| **boundary cost** C | price | naming the part whenever it changes |
| **decomposability** | height | above 1: decomposable. Below 1 for every cut: an **indecomposable whole** |
| **resolution** | zoom z | multiplies the cost: high = far away, low = near |
| **nearly decomposable** | "real border" | strong integration inside, weak across (Simon and Ando 1961) |
| **holon** | box | a whole for its parts, a part for its whole |

"Integration" is also the exact word for the sum of all ties in the papers since 1994; elsewhere it is called *total correlation* [passages, 2206.06477].

## 3. A law of the ladder
Integration of a whole = sum of the entropies of its parts − entropy of the whole.

> **Down any ladder, the integration torn at all cuts adds up to the same total.**

Each cut takes its share, *I(whole) = I(A) + I(B) + I(A with B)*, and so on down to single parts. The way does not matter.
*Checked with numbers:* three parts, total **1.206** bits: cutting c first .008 + 1.198; cutting a first 1.198 + .007. Six parts with random ties, five random ladders: **3.0181** each time.

The other force has the same law: naming in two steps costs and tells as much as naming at once (chain rule of entropy; checked: 2.366 both ways).

**So a ladder makes nothing and loses nothing; it only decides at which rung each bit is spent.** A good ladder tears little at the top and much at the bottom. That is near-decomposability, as a sum.
*Known, not ours:* the split of integration is used by Kraskov and Grassberger 2008 as the "grouping property" of mutual information [abstract]. Siegenfeld and Bar-Yam 2025 (PMC12385218) build a **complexity profile** on it: what appears at each scale is the tie between the two parts just cut, and the sum over all scales is fixed: more order at large scale means less freedom at small scale [passages].
*It holds* for parts of a system (columns, sensors, people). For items in time our "integration" is the tie to the past; there the law has not been worked out.

## 4. Near-decomposability and the fine line
| Question | What is known | Read |
|---|---|---|
| What is it? | matrices with strong blocks and nearly nothing between them; the short run inside the blocks and the long run between them come apart | Simon and Ando 1961 [abstract] |
| Why is it everywhere? | what is built from stable parts comes about faster (the two watchmakers); evolution favours it | Simon 1962 [through Seeley 1989, abstract]; Simon 2002 [abstract] |
| How good is the simplification? | the error of treating blocks as one can be bounded | Michel and Siegle 2024, 2403.07618 [abstract] |
| When is a level a thing "in its own right"? | when it predicts itself and the detail below adds nothing: **dynamical independence**; near relative: informational closure. The authors want a picture of all scales, an **emergence portrait** | Barnett and Seth 2021, 2106.06511 [passages] |
| Is the box in the world or in us? | "in the eye of a beholder": a way of looking. This is the owner's "a boundary which humans make" | the same [passages] |
| How close may groups lie? | hard groups are found from about **4** spreads on, soft ones (shares instead of one name) from about **3**. Our line: 3.5 without time | Dalmaijer 2020, 2003.00381 [passages] |

## 5. What it changes in our system
| We learned | Change |
|---|---|
| the names have a long history | used from now on; older cards keep their words |
| the sum of integration is fixed | a free check for the code when it works on columns; and a way to draw the ladder: how many bits at each rung |
| soft names see groups 3 apart, hard ones 4 | the next step if EX43 misses close groups: items on the border belong to two boxes in shares |
| dynamical independence is computed for linear systems, exactly | a second, independent way to test a level, for later |
| the best companies had much of both forces | a level is most worth drawing where differentiation **and** inner integration are high; not only where the cut is cheap |

EX43 (C97) stays as planned; nothing here speaks against it.

## 6. What must not be claimed
- That we found the two forces. The pair is almost 60 years old.
- That the law of section 3 is ours.
- That one equation with both forces, a boundary cost and a ladder is new: **not found** in about twenty searches on 2026-12-27, which is not proof.
- That it works on data: EX42 missed, EX43 has not run.
- That everything is entropy. That is a view, not a result.

**For the viva:** *"Two forces act on every whole. Differentiation makes its parts different, integration ties them together. Lawrence and Lorsch described them for companies in 1967, Tononi for the brain in 1994. I measure both in bits. Where differentiation wins by more than the cost of a boundary, I draw one. Where it never wins, the whole cannot be divided."*
