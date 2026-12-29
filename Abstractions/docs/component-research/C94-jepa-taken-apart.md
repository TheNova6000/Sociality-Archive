# C94. JEPA taken apart: its subsystems, and what each becomes without a network

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you choose the next part to build. *Watch out:* research only; the columns "for us" are our reading, not the authors' words.

Opened 2026-12-27. The owner: *"do a deep research and extract the sub systems from jepa"*. Builds on [C91](C91-jepa-prediction-as-the-ladder.md) (what JEPA is), [C92](C92-look-ahead.md) (first try, dropped) and [C93](C93-luck-with-memory.md) (luck). Loop: [LOOP-PREDICT](../LOOP-PREDICT.md).

## 1. The whole on one line
> data → **splitter** → **encoder** → **predictor** (told *where* or *when*, reading a **window**) → compare with the **target** → **guard** against collapse → again one **level** higher → use: **surprise** and **planning**

## 2. The parts
### A. The core: without these there is no JEPA
| # | Part | Its job | Proof that it matters | Without a network, for us |
|---|---|---|---|---|
| 1 | **Splitter** | decides what is seen and what must be predicted | I-JEPA: large blocks 54.2%, random small pieces 17.6%, one block 20.2%. The choice of the question matters more than most else | now against later; or half of the columns against the other half |
| 2 | **Encoder** | turns the seen part into a point, may drop what cannot be predicted | the heart of the model | our translators, then a turn of the axes (eigenvectors). It **cannot invent new features**; this is our largest loss |
| 3 | **Predictor** | from the point seen to the point hidden | removing it lets BYOL and SimSiam collapse. **Tian 2021: a linear predictor taken straight from the eigenvectors, not trained, reached 72.4% on ImageNet, the trained linear one 69.9%, a two-layer network 72.5%** | eigenvectors, as in C92. Best supported part for our way |
| 4 | **Guard** | stops "all points equal" | VICReg: with neither term **collapse**; with the variance term 57.5%; with variance and covariance 68.6%. In a world model each of the two is worth about 50 points | spread 1 in every direction and no two alike = whitening by SVD. Built in C92 |

### B. Parts that make it a world model
| # | Part | Its job | Proof | Without a network, for us |
|---|---|---|---|---|
| 5 | **Question token** | tells the predictor *where* (mask position), *when*, or *after which action* | I-JEPA predicts each block for its place; action-conditioned models plan with it | the number of steps t. For news: which matter, which day |
| 6 | **Window** | the predictor reads the last few states, not one | Terver 2026: enough steps to see speed are needed; **too many harm** | several past rows laid side by side. **Missing in EX40** and the likely reason a moving average kept up |
| 7 | **Rollout** | uses its own prediction to predict again | training on several steps helps in Terver 2026 | powers of a matrix, M, M², M³. Cheap |
| 8 | **Several answers (z)** | a hidden variable for what cannot be known: more than one future is right | in the blueprint (Dawid and LeCun); most built models leave it out; where it is missing, text collapses (Dinh 2026) | chances over groups instead of one point: "tomorrow 70% this matter, 30% that". **Needed for news** |
| 9 | **Level stack** | each level reads the one below and predicts farther | H-JEPA: 18% to 73% in one maze; about 2 real levels even at depth 5 (Foca 2026, one author, not reviewed) | the climb of C92; failed in its first form |

### C. What it is used for
| # | Part | Its job | Proof | For us |
|---|---|---|---|---|
| 10 | **Surprise** | a large prediction error means: something new happened | LeWorldModel notices physically impossible events | **a border between groups**, and "known or new" in news. We never tried it |
| 11 | Planner, cost, actor, configurator | choose actions that lead to a goal | the blueprint; robots | nothing to act on here. **Left out** |

### D. Training tricks, not needed by us
| Part | Why it exists | For us |
|---|---|---|
| Target encoder as a slow copy (EMA), stop-gradient | keeps a network from collapsing while it learns. LeJEPA and LeWorldModel work **without** it | we solve in one step, nothing is learned slowly: **left out** |
| Projector, normalisation layers | make the guard work inside a network | left out |
| Mask tokens, transformers, size | capacity | left out |

## 3. What this taught us
1. **Four parts make the core,** and three of them have a form in plain linear algebra with published support: predictor, guard, rollout.
2. **Our loss is the encoder.** Without a network no new features arise. So this can order the features we have, not find meaning. That should be said openly.
3. **Do not take the newest guard.** LeJEPA pushes all points towards **one round bell curve**. One bell has no groups, and "one bell" is exactly our picture of "nothing here". For finding groups the older guard (spread and no copies) fits; it leaves the shape free. *Our reasoning, not tested.*
4. **We built only part of it in EX40:** 2, 3, 4 and a rough 9. The window (6) was missing; the splitter (1) was the simplest one possible.
5. **One theory puts seven guards on one scale** (Drive vs. Decay 2026): a direction survives if what drives it is larger than what makes it decay, and the number of such directions can be counted beforehand. A possible exact rule for "how many directions".
6. **The most useful unused part is surprise.** It needs only parts 3 and 4.

## 4. What it changes: order of building
| Order | Part | Why now | Test it alone by |
|---|---|---|---|
| 0 | luck with memory (C93, EX41) | without honest luck nothing below can be judged | EX41 |
| 1 | **window** (6) with predictor (3) | known gap of EX40; SVD of past rows | does the prediction error fall, and by how many past steps? |
| 2 | **surprise** (10) as border | cheap, and close to the news goal | made-up states: are the changes found, and how many false alarms? |
| 3 | **splitter** (1) for data without time | would bring back tables and animals | half of the columns against the other half |
| 4 | **several answers** (8) | text needs it | which group comes next, with chances, against "the same again" |
| 5 | **level stack** (9) | only when 1 and 2 stand | C92 written anew |

Each step gets its own card, plan and marks from the owner; a step is dropped if its simple rival wins.

## 5. Sources
Read in passages for this card: Dawid and LeCun, 2306.02572 (blueprint); Tian and others 2021, 2102.06810 (untrained predictor); VICReg, 2105.04906; LeWorldModel, 2603.19312; Terver and others, 2512.24497 (which parts matter); EB-JEPA, 2602.03604 (parts as a library); V-JEPA 2, 2506.09985; Drive vs. Decay, 2610.02344. From C91: I-JEPA 2301.08243, LeJEPA 2511.08544, H-JEPA 2610.06805, language 2607.23531; abstract only: Foca 2026.
*Care:* the percentages come from different papers, data and training lengths. **Compare only inside one cell.** Tian's result is for a linear predictor beside a trained network encoder; it does not show that a whole system without a network works.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| EX40, trial | encoder turn, predictor, guard and a rough level stack together | behind Abstractor; dropped | nothing; the control's luck became C93 |
