# Notes: choosing clusterings without labels (2026-12-23, 18:21 to 18:36)

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

Done by the session alone, no helpers. Tool: Firecrawl paper search and reading.

## Read in passages
- **2509.25289 ClustRecNet:** 34,000 made-up sets, 10 methods. 20 real UCI sets: mean AR .252 (with CH), .227 (with silhouette); medians .18, .17. In 17% of the made-up sets no method reached AR .8. The gain of .497 over CH on made-up sets is from the abstract.
- **2511.05983 Simpson, Campello, Stojanovski:** 26 indexes, 16,177 sets, 8 methods. Best overall: DBCV, point-biserial, silhouette, VRC (= CH), WB, Wemmert-Gancarski. CDbw for single, complete, average linkage. Advice: a collection of indexes.
- **2208.01261 Gagolewski and others:** number of groups told, index used as the aim of the search. WCNN_25 mean .71, median 1.00; DuNN_25_Min_Const .72; silhouette .44; CH .49; Davies-Bouldin .31; Genie .78; mixtures .63. They say that choosing the number was not tested.
- **2505.04464 DISCOTEC:** AR lost against the best answer: FCPS .22 (silhouette .31, CH .27, mean agreement .41), UCI .10 (silhouette .41, CH .12). Kendall tau .73 and .52. Needs varied answers.
- **2002.01822 Akhanli and Hennig:** two sums of measures, put on one scale by random groupings.
- **2006.08530 Stadion:** 73 sets; right number with k-means 50 to 56, Wemmert-Gancarski 53, silhouette 46, gap 26 to 29, Dunn 26; Ward 54 against 54.
- **2612.30845 Cluster count conundrum:** 25 + 25 methods. Mean ranks: Eigengap 6.1, HDBSCAN 7.3 (5.8 on 11 real sets), pDipMeans 8.1, BayesianKMeans 8.7, BIC 8.9; silhouette 13.1, DBCV 14.6, DISCO 20.6. Made-up part mostly Gaussian, which they name as a limit. Their Eigengap: largest (l[k+1] - l[k]) - (l[k] - l[1]).
- **2211.01834 ELECT, 2009.10606 MetaOD, 2210.01078, 2311.05473:** choosing models that find outliers.
- **2606.05230 CDL:** right number on 5 shape sets (AR .81 to .91); few sets. **2407.11286 CLAMS:** text garbled, not used. **2011.08225 MARCO-GE:** scored by internal indexes, not by labels.
- **2207.01294:** density index, 145 sets in 2 or 3 features; the true answer is itself added to the list; results mostly as pictures. Uses the same public collection as our benchmark; no sets or figures of single sets were taken from it.
- **1906.04555:** for networks: make a made-up network like the given one, tune on it, use the setting on the real one. Clear gains, small networks noisy. For us: practice sets made to look like the given table.

## Abstracts only
PMC9200537 (VIASCKDE), PMC12453699 (DBCV study), PMC4652212 (COMMUNAL), PMC11127396 (Dune), pmid 17483500 (weighted rank aggregation), 2404.10351, 2102.03645, 2104.01422, 2208.11727 (HPOD), 2611.28488 (AMP-OD), 2111.02302, 2605.16320, 2505.11904, 2511.09211, 2604.13816, PMC8085609 (reval), 2503.09134, 1909.02688, 1907.00533, 2005.13977 (one summary answer can mislead when the answers differ a lot), 1508.04333 and 2204.11062 (choosing members for a merge), PMC3411440 (several rules as a vote: "fairly well" on 15 UCI sets), 1007.1075 (stability, overview), 1609.07272 (a few labelled pairs pick the answer well).
