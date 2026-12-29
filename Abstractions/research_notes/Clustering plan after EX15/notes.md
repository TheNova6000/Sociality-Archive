# Notes: Clustering plan after EX15 (2026-12-23, 14:03 to 14:15)

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

Written by the session alone. Abstracts unless marked [passages].

## Practice data
- TabClustPFN 2601.21656 [passages]: 2 to 10 groups (2 with chance .3), 2 to 64 features. 40% Gaussian mixtures with a set largest overlap, 60% "ZEUS": clouds sent through a random invertible map, some columns with few values. Table 7, median AR on real: .2270 / .3414 / .3853 (clouds / bent / both).
- ZEUS 2505.10704 [passages]: number of groups told. Groups kept apart by a smallest distance; 3 to 6 random layers; chance .3 of up to 3 category columns with 2 to 5 values. Table 5, mean AR x 100 on real: 40.59, 50.90, 52.00, 57.43.
- TabK 2611.28335 [passages]: five makers x 40,000. Error in the number: 1.04 with all; without networked 1.70, shells 1.84, elliptical 1.84, Gaussian 1.86, long thin 3.56. A quarter of the data: 1.72.
- PoAC 2409.16218 [passages]: .70 made-up, .22 on 22 UCI sets; ML2DAC .19 to .27 there.
- 2007.03304: more varied made-up domains help. DomainBed 2007.01434: plain training is hard to beat; the rule for choosing the model is part of the method.
- TabKDE 2605.17642: copies of real tables from kernel densities; needs real tables, so the owner's decision.

## Views of a table
- SHARK 2508.07952, Table 3 [passages], AR, number told, k-means++ then SHARK: blood -.006/.065, glass .170/.218, iris .716/.886, thyroid .583/.641, vowels .380/.411, wine .897/.822, yeast .157/.160.
- EDO PMC9202178 [passages]: FACS: EDO best; iris: pooled scaling best; Lsun with shuffled columns: pooled best on AR; another set: pooled among the poorest.
- 2604.22099 [passages]: 20 real sets, 4 methods.
- Wongoutong PMC11623793: with mixed units z-score and percentile best for k-means. 2012.00477, 1602.06989: weights help indices find the number. PMC2930825 sparse k-means; survey 1601.03483; 2503.11706.
- Skewed groups: 2305.16464, 2412.13572, PMC3223965, 1907.01938. Embedding first: 2207.00510, 2003.00381, 2406.02465 (UMAP is not in our libraries).

## Choosing
- CARVE 2606.00327 [passages], Tables S2 to S7. FIR 2503.00379, last table [passages]: Davies-Bouldin .59 to .92 (sign turned) with 80% useless columns.
- Lange 2004; reval PMC8085609; 2503.01097. Ranks as target: 2409.05461. MARCO-GE 2011.08225; CLAMS 2407.11286.
- Merging: 1508.04333, 2204.11062, 1605.05011, 2209.04117.
- Confidence under change: 1906.02530, 2207.08977, 2605.18045, 2607.12075.

## Not found or failed
- OpenAlex: made-up data makers, scaling of variables (twice stopped by the daily budget), learned judges: nothing new.
