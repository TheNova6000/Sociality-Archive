# Notes behind the report (2026-12-23 10:05)

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

- Searches (Firecrawl papers): isolation kernels; made-up data generators; tests on trees; parameter-free since 2025; attention as clustering; averaging over trees; number of cell types. OpenAlex: three short searches, 0 + 3 + 3 results; one useful (Jeon et al., 2503.01097).
- Averages: from the papers' tables by script. Real data tables 26 and 27: 11 sets, missing = 0. CNS Table 4: 48 tasks, "60.781.81" read as 60.7 and 81.81, "94.936.77" as 94.9 and 36.77. Its AR table lost figures in two rows and was not used.
- k-means on eight matching tasks there: iris .667, wine .966, wdbc .910, optdigits .709 (ours is the small digits set), seeds .657, glass .472, ecoli .771, yeast .419; mean .696.
- ClusBench names to exclude, at least: iris, wine_recognition, breast_cancer_wisconsin_diagnostic, optdigits, seeds, Glass Identification, glass2, ecoli, yeast, penguins; to be safe also breast_cancer_wisconsin_original, Breast Cancer Wisconsin (Prognostic), pendigits, all mfeat.
- No ClusBench data was downloaded, only its README, name list and source list.
