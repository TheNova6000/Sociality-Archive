# Survey 8: is one single branch a real box?

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

2026-12-21. Research step before improving the A10 branch rule. All references below were found on OpenAlex or in the paper index. How each was read is in brackets: [passages] means selected parts of the full text, [abstract] the abstract only, [known] from general knowledge and not re-read.

## 1. The two questions
1. How do others decide that one branch of a tree is real?
2. How do they stop *how the data was collected* from hiding the pattern we want?

## 2. Ways to judge one branch
| Method | The question it asks | Luck data | Many tests at once | Read |
|---|---|---|---|---|
| **Kimes, Liu, Hayes & Marron 2017**, *Biometrics* | Are the items under this node one Gaussian cloud, or two? | A Gaussian fitted **only to the items under that node**, then clustered the same way | Start at the top; go down only through splits that passed; a node with N_j of N items must beat 0.05 · (N_j − 1)/(N − 1) (rule of Meinshausen 2008) | [passages, method in full] |
| **Helgeson, Vock & Bair 2021**, *Biometrics* | Same, but "one cloud" means one peak, not Gaussian | Each feature is smoothed until it has one peak, sampled, then given back the original correlations | One test | [passages of the arXiv version] |
| **Bongiorno, Miccichè & Mantegna 2022**, *Physica A* | Is the parent's joining height really above the branch's own? | Resampling the features | They discuss corrections and their cost | [passages] |
| **Wu, Bien & Panigrahi 2025**, arXiv 2512.06522 | Should these two be merged? | Adds a little randomness to the tree so that exact p-values exist | A budget of 0.05 shared over all merges | [passages] |
| **Gao, Bien & Witten 2022**, *JASA* | Do two found groups have different means, given that we used the same data to find them? | Exact theory | One pair | [abstract] |
| **Grabski, Street & Irizarry 2023**, *Nature Methods* | Kimes' idea for cell data, with batches | A count model per node | As Kimes | [passages] |
| **HDBSCAN**, Campello, Moulavi & Sander 2013 | Which branches last longest as density changes? | None | None | [known] |
| **Dynamic Tree Cut**, Langfelder, Zhang & Horvath 2008 | Does the branch have a good shape? | None | None | [abstract] |

**Warning from Tokuda, Comin & Costa 2022**, *Physica A* [passages]: Ward split single clouds into two in 82% of their one-cloud data sets, the worst of the methods tried. Single linkage did best on that count. So a Ward tree always needs a check, and "is there empty space between the two halves?" is a useful second opinion.

## 3. What this says about our rule
- **Our "how long a branch lasts" is not new.** Bongiorno et al. test the same comparison, parent height against own height. We should cite them and not claim it. [inference]
- **Our bar is probably too high for small boxes.** We compare every branch with the *best* branch in luck data made from the *whole* data set. Kimes makes new luck data inside each branch. This may explain the 4 in 10 boxes we miss. [inference, to be tested]
- **Our false boxes come from shapes that are not Gaussian or flat.** The one-peak luck data targets skewed data directly. It may not help with rings and curves: seen on one axis, a ring has two peaks. [inference, to be tested]
- **A problem in the published method for our purpose.** A tree joins things two at a time. If a parent holds three boxes, the tree first joins two of them, and that in-between pair passes Kimes' test although it is not a box. For counting clusters this does not matter. For naming boxes it does. Our "lasts long enough" idea can remove such pairs. **Combining the two is our candidate.** [inference]

## 4. When collection hides the pattern
| Way | What it does | Trouble | Read |
|---|---|---|---|
| Subtract each batch's mean | Removes the batch | **If every batch lies inside one group, it removes the group too** [inference from the arithmetic]. Nygaard, Rødland & Hovig 2016, *Biostatistics*: uneven designs shrink real differences or create false ones | [abstract and a passage] |
| Test inside each batch, take the middle value (Grabski) | Needs both halves of a split inside the same batch | If a split separates perfectly by batch, their method calls it one cluster | [passages] |
| **One point per collection unit** | Averages all items of a unit; the unit becomes the item | Far fewer points; a box needs several units | Standard answer to *pseudoreplication*: Hurlbert 1984 [known]; Lazic 2010, *BMC Neuroscience* [abstract and a passage]; Zimmerman et al. 2021, *Nature Communications*, find averaging too cautious [abstract] |

**On our frog data this effect is known and large.** Colonna, Gama & Nakamura 2016 [passages], partly the data's own authors, tested with syllables and got 99% accuracy; when a whole frog is held out, accuracy falls "considerably". They warn that some frogs do not help recognise others of their species.

**The gap.** Our recordings are *nested*: each lies in exactly one species. Subtracting removes the species, and Grabski's rule refuses the split. In the sources read, we found no method that finds boxes in this nested case and says which are only one collection unit. That is a limited search, not proof that none exists.

**A simple proposal [inference]:** when collection units are known, a box counts as *more than collection* only if it holds several units, nearly whole, and passes the test with one point per unit. A box that is one unit is reported as "a collection unit", not hidden.

## 5. What we will try
1. Kimes' test as published: the rival.
2. The same with three kinds of luck data (Gaussian, flat, one-peak).
3. Three measures of a split: share of spread explained (as Kimes), how long it lasts, and empty space between the halves.
4. Any of these plus "lasts long enough", to remove in-between pairs.
5. Next round: the nested collection case on made-up data.

## 6. Not done
Kimes' supplement, Wu et al. and Gao et al. were not read in full. Their exact tests assume Gaussian noise, so they would not fix the curved shapes. Bird data was not opened.
