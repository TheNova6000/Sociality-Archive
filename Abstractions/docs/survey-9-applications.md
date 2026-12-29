# Survey 9: where an explicit "abstraction level finder" is needed

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Date: 2026-12-22. Question from the owner: LLMs already build abstractions inside, but only for text and only hidden. What more can an **explicit, tested, cross-validated** level finder do, across major fields?

Read labels: [passages] = read parts of the full text; [abstract] = abstract only; [known] = general knowledge, not re-read today. Identifiers came from the paper index (arXiv / DOI / PMID).

## 1. The main idea in one table

An LLM and our method do the same basic job: group things, then group the groups. They differ in what you get back.

| Question | LLM (hidden levels) | Our method (explicit levels) |
|---|---|---|
| Which groups exist? | Inside the model, not listed | A list of boxes with members |
| How many levels are real? | No answer | A count, each level tested against luck |
| Is a level real or just from how the data was collected? | No answer; it learns collection effects too | Confirmed / possible / collection |
| Do two branches share the same levels? | No answer | The cross-branch test (our core question) |
| What does each level hide? | No answer | The spread left inside each box |
| Where are the holes? | No answer | Empty regions and missing directions |
| Which kind of data? | Mostly text, images | Any table of numbers |

So the hidden potential is **not another model**. It is a **measuring tool for abstraction**: something that can be pointed at any data, *including the inside of an AI model*, and that says what levels exist, with evidence.

## 2. What the papers show, field by field

### 2.1 Inside AI models (the biggest opening)

| Paper | What it shows | Read |
|---|---|---|
| Park, Choe, Jiang & Veitch 2024, "The Geometry of Categorical and Hierarchical Concepts in LLMs" (arXiv 2406.01506) | In Gemma and LLaMA-3, 900+ WordNet concepts sit as vectors; a parent (animal) and the child-minus-parent difference (mammal − animal) are at right angles (Theorem 8). Hierarchy is real geometry inside the model | [passages] |
| Nava & Wyart 2026 (arXiv 2605.23821) | The leading eigenvectors of word co-occurrence first split broad branches, then finer sub-branches, mirroring the tree. Same pattern in Gemma 2B. The hierarchy comes from plain statistics, not a special mechanism | [abstract] |
| Li, Michaud, … Tegmark 2024, "The Geometry of Concepts" (arXiv 2410.19750) | Sparse-autoencoder features have structure at three scales ("crystal", "brain lobe", "galaxy") | [abstract] |
| Chanin et al. 2024, "A is for Absorption" (arXiv 2409.14507) | When features form a hierarchy, sparse autoencoders split them unreliably: parents vanish into children. Changing size or sparsity does not fix it | [abstract] |
| Bussmann, Nabeshima, Karvonen & Nanda 2025, Matryoshka SAEs (arXiv 2503.17547) | Forcing nested dictionaries gives general features at small sizes and specific ones at large sizes | [abstract] |
| Xiong 2026, Lattice Representation Hypothesis (arXiv 2603.01227) | Concept lattices (Formal Concept Analysis) can be read from LLM embeddings | [abstract] |

**What this means for us.** Interpretability researchers are trying to find which levels a model holds, and they fight "feature splitting" and "absorption", which is exactly our question "which level is real". There is no agreed test for "how many real levels" in a model's space, and no test of whether **two models (or two languages, or text and images) share the same levels**. That is our cross-branch test, with *model* as the branch. Nava & Wyart suggest the levels come from simple statistics, so a simple tool (ours) may be able to recover them without the model.

### 2.2 Science of complex systems: when is a level "real"?

| Paper | What it shows | Read |
|---|---|---|
| Hoel, Albantakis & Tononi 2013, PNAS (DOI 10.1073/pnas.1314922110) | Causal emergence: a coarse (macro) description can carry *more* causal information than the fine one | [abstract] |
| Rosas et al. 2024, "Software in the natural world" (arXiv 2402.09090) | A macro level is "closed" when knowing the micro detail does not help predict it. Closed levels form a lattice, a hierarchy of nested levels. Finding them reduces to finding "lumpable" groupings | [passages] |
| Yang et al. 2024, Natl Sci Rev (DOI 10.1093/nsr/nwae279) | Learns macro states from data by maximising effective information; finds a 1-D macro state in fMRI | [abstract] |
| Mehta & Schwab 2014 (arXiv 1410.3831) | Exact mapping between renormalisation (physics zoom-out) and a kind of deep learning | [abstract] |

**What this means for us.** Physics and complexity science ask our question ("which zoom levels are real?") but for systems that change over time. Our test is the *static* version: a level is real if the spread between boxes beats luck. Their test is the *dynamic* version: a level is real if it predicts itself. A later version of our project could combine both: boxes that are separate **and** that predict their own future. That would be an "ontology of a system": the levels at which it actually runs.

### 2.3 Biology: making ranks comparable across branches

| Paper | What it shows | Read |
|---|---|---|
| Parks et al. 2018, Nat Biotech (DOI 10.1038/nbt.4229); GTDB methods page | Bacterial taxonomy was rebuilt so that a "genus" means the same depth in every branch, using relative evolutionary divergence: ranks are set at the median depth ± 0.1 | [abstract]; methods page [passages] |
| Parks et al. 2026, GTDB release 10 (DOI 10.1093/nar/gkaf1040) | 715,230 bacterial genomes, all rank-normalised | [abstract] |
| Aliabadian et al. 2009, PLoS One (DOI 10.1371/journal.pone.0004119) | DNA "barcode gap": the distance within species is smaller than between species in 98% of bird pairs; it fails for hybridising neighbours | [passages] |
| Stefani et al. 2025, New Phytol (DOI 10.1111/nph.70557) | In some fungi there is **no** barcode gap | [passages] |

**What this means for us.** Biology already needed "the same level across branches" so badly that it rebuilt bacterial taxonomy by hand-chosen rules. The barcode gap is our order/disorder idea at one level. Nobody has a general, tested way to ask: is "family" the same kind of level in birds and in frogs? That is still open, and it is our core question.

### 2.4 Medicine: subtypes that do or don't replicate

| Paper | What it shows | Read |
|---|---|---|
| Castaldi et al. 2017, Thorax (DOI 10.1136/thoraxjnl-2016-209846), "Do COPD subtypes really exist?" | Clustering across 10 separate cohorts to test whether subtypes repeat | [abstract, cut short] |
| Banerjee et al. 2023, Lancet Digit Health (DOI 10.1016/S2589-7500(23)00065-1) | 5 heart-failure subtypes, checked across three UK databases | [abstract] |
| Lian et al. 2026, Nat Aging (DOI 10.1038/s43587-026-01085-3) | 5 subtypes each for Alzheimer's and Parkinson's; some subtypes shared across the two diseases | [abstract] |

**What this means for us.** "Do these subtypes really exist, and do they repeat in another hospital?" is our question: box real or luck, and box shared across branches (cohorts). Hospitals are a collection effect (our "collection" boxes). Medicine checks this one study at a time, with no shared method for counting levels.

### 2.5 Data for training AI

| Paper | What it shows | Read |
|---|---|---|
| Vo et al. 2024 (arXiv 2405.15613) | Meta's automatic data curation: repeated k-means builds levels of concepts, then sampling is balanced across them. Models trained on it match hand-curated data | [abstract] |
| OntologyBench, Gao et al. 2026 (arXiv 2612.10226) | Ontologies built automatically by LLM agents score at most 0.59 and give no clear gain; human-checked ones add 8 to 13 points | [abstract] |

**What this means for us.** Big AI labs already use "find the levels, then balance" to choose training data, but with a fixed number of levels, not tested ones. Knowing the *real* levels and the *holes* tells you what data is over-represented and what is missing. Separately, ontologies written by LLMs from text are still weak; an ontology built from data with evidence for each level could be checked, not just trusted.

### 2.6 Agents and planning

| Paper | What it shows | Read |
|---|---|---|
| Abel, Hershkowitz & Littman 2017 (arXiv 1701.04113) | Grouping nearly identical situations makes planning easier with bounded loss | [abstract] |
| Dietterich 1999, MAXQ (arXiv cs/9905014) | Hierarchical tasks with safe state abstraction | [abstract] |
| Zhang, … LeCun, Balestriero 2026, H-JEPA (arXiv 2610.06805) | A three-level world model raises a planning success rate from 18% to 73% when factors change at separated speeds | [abstract] |

**What this means for us.** An agent plans better when it knows which levels exist. Today the number of levels is chosen by hand.

### 2.7 Fields where the single-branch part is already well solved (honest list)

| Field | Existing method | Read |
|---|---|---|
| Networks | Peixoto 2014 nested stochastic block model (arXiv 1310.4377): finds the whole hierarchy and how many levels, with a guard against noise | [abstract] |
| Finance | Tumminello, Lillo & Mantegna 2008 (arXiv 0809.4615): hierarchical trees from stock correlations; Marti et al. 2017 review (arXiv 1703.00485) | [abstract] |
| Brain | Murray et al. 2014 (DOI 10.1038/nn.3862): a hierarchy of time scales across cortex | [abstract] |
| Materials | Kim, Lesser & Chowdhury 2026 (arXiv 2606.12520): no "periodic table" for crystals yet; a low-dimensional map separates superconductor families | [abstract] |

## 3. Where our method is actually needed

The pattern across fields is the same. **Finding levels in one data set is often solved. Saying whether levels are real, how many there are, whether they are shared across branches, and which are only collection effects is not.**

| Field | What they have | What they lack that we target |
|---|---|---|
| AI interpretability | Hierarchy inside LLMs (Park 2024), SAE features | A count of real levels; whether models/languages/modalities share levels |
| Biology | GTDB rank rules; barcode gap | A general test that "family" means the same in two branches |
| Medicine | Subtypes per disease | Shared method for "real and repeats in another cohort, not a hospital effect" |
| AI training data | Hierarchical k-means curation | Tested levels, and holes that say what data to collect |
| Ontologies | LLM-written ontologies (weak) | Levels backed by statistics, each with evidence |
| Complex systems | Closure / causal emergence (dynamic) | A cheap static first pass to propose candidate levels |
| News (Sociality) | Copies → events → stories | Same levels across topics, countries, outlets |

## 4. The "hidden potential" in three steps

1. **A measuring tool, not a model.** Point it at any table: species traits, patients, stocks, news, or **an AI model's internal vectors**.
2. **Compare worlds through their levels.** Cross-branch testing generalises to cross-*anything*: two cohorts, two countries, two models, text vs images, the world vs a model trained on it. Where the levels of the world and the levels inside the model differ, the model has **missed** or **invented** structure.
3. **Know what is missing.** Holes and collection-only boxes tell you which data to collect next.

## 5. Honest limits

- Our current tool works on one table of numbers with Ward trees. It finds boxes of 20+ items well (round 5) and failed on the frogs (round 9: one species of 10).
- Dynamic "real levels" (closure, causal emergence) are a different, harder test; we do not do it.
- The applications above are where the need is; none is shown by us yet.
- Using AI model vectors as data does not train a neural network, but the project rule is "no neural networks in version 1"; the owner should decide whether reading model vectors counts.

## 6. Suggested direction (to discuss, not decided)

Keep the core question. Pick two showcase branches-of-branches:
- **Birds** (already reserved as the locked test).
- **WordNet concepts in word vectors** (public, small, cheap): do "animal", "plant" and "artefact" sub-trees share the same number and spacing of levels? This connects directly to Park 2024 and Nava & Wyart 2026, and it is the LLM link the owner asked about.

## 7. Addendum (same day): a "navigator" over any data, plus economics and history

Owner's framing: an LLM uses attention to move around a text embedding space. Can a level map do the same for any data?

| Paper | What it shows | Read |
|---|---|---|
| Sarthi et al. 2024, RAPTOR (arXiv 2401.18059) | Recursively cluster and summarise text into a tree; an LLM that retrieves from the tree gains 20 points (absolute) on QuALITY with GPT-4 | [abstract] |
| Edge et al. 2024, GraphRAG (arXiv 2404.16130) | Hierarchical communities in a knowledge graph, each summarised, answer "what are the main themes?" questions that plain retrieval fails | [abstract] |
| Hidalgo et al. 2007, product space (DOI 10.1126/science.1144581); O'Clery, Yıldırım & Hausmann 2021 (DOI 10.1038/s41467-021-21689-0) | Products form a network with modules; countries move from simple to advanced product communities over time | [abstract] |
| Ormerod 2008 (arXiv 0807.1771) | Before 1914, cross-country GDP correlations look like a random matrix; an international business cycle only appears clearly after 1973 | [abstract] |
| Gkotsis, Pugliese & Vezzani 2018 (DOI 10.3390/e20110887) | Clustering firms by patents groups firms that official industry codes keep apart | [abstract] |
| Turchin et al. 2018, Seshat (DOI 10.1073/pnas.1708800115) | One main dimension of social complexity across world history | [abstract] |
| Shin et al. 2020 (DOI 10.1038/s41467-020-16035-9) | Societies grow in scale, then in information processing; they diverge below an "information threshold" and come back together above it. One main dimension does not rule out finer structure | [passages] |

Readings:
- RAPTOR and GraphRAG show that giving a model an explicit tree of levels helps it. Their trees are not tested; ours would be.
- Ormerod is our luck test applied to economics: a level ("an international cycle") that is not there, then is.
- Shin et al. show levels that appear, split and merge over time across regions: a cross-branch, over-time question.

### 7b. Public development data with many branches (loop task T7, 2026-12-22; licence and file names only, no data opened)

| Data set | Licence | Shape | Why it fits A11 | Read |
|---|---|---|---|---|
| **Harvard Growth Lab, "International Trade Data (HS, 92)"**, Harvard Dataverse, DOI 10.7910/DVN/T4CHWJ | **CC0 1.0** (public domain) | Country × product × year export files at product-code depth 1, 2, 4 and 6 digits (`hs92_country_product_year_1.csv` 3.9 MB, `_2` 36.4 MB, `_4` 430.8 MB, `_6` 968 MB), plus bilateral files (1.8 to 5.2 GB) and a data dictionary. 1995 to 2024 | Product codes are a **given nested tree** (section → 2 → 4 → 6 digits) to check found levels against; countries and years give many branches | Dataverse page [passages] |
| **CEPII BACI**, https://www.cepii.fr (BACI page) | **Etalab 2.0** (open) | Bilateral flows, 200 countries, about 5,000 HS6 products, 1995 to 2024, one zip per HS edition | Same, reconciled flows; bigger | Page [passages] |
| Seshat Global History Databank | Not checked: the search returned blocked pages | Polities × variables over thousands of years | History branch (regions, eras) | Not read |

Plan, if the owner agrees: the 2-digit file (36 MB) on Kaggle as a first real branch set. Items = products, features = export shares across countries in one year; branches = HS sections; candidate tree = the code digits. No data has been downloaded.
