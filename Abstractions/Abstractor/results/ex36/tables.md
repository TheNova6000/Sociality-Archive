
**Numbers**

| Step | Climbed | Passed (80%) | Fit of each level, coarse to fine | Full tree without the luck test | Pieces | Rand, finest: Abstractor | k-means | HDBSCAN |
|---|---|---|---|---|---|---|---|---|
| 0 nothing | 40 of 40 | **yes** | - | - | - | - | - | - |
| 1 easy | 40 of 40 | **yes** | 1.00 | 1.00 | 0% | 1.00 | 1.00 | 0.96 |
| 2 medium | 14 of 40 | no | 1.00, 0.84 | 1.00, 0.99 | 0% | 0.74 | 0.39 | 0.41 |
| 3 hard | 0 of 40 | no | 1.00, 1.00, 0.54 | 1.00, 1.00, 0.94 | 0% | 0.46 | 0.22 | 0.31 |
| 4 very hard | 0 of 40 | no | 1.00, 0.72, 0.36 | 1.00, 0.88, 0.53 | 0% | 0.24 | 0.12 | 0.13 |
| 5 not a tree | 0 of 40 | no | 0.50, 0.58 | 0.69, 0.74 | 37% | 0.21 | 0.31 | 0.30 |

**Words**

| Step | Climbed | Passed (80%) | Fit of each level, coarse to fine | Full tree without the luck test | Pieces | Rand, finest: Abstractor | k-means | HDBSCAN |
|---|---|---|---|---|---|---|---|---|
| 0 nothing | 38 of 40 | **yes** | - | - | - | - | - | - |
| 1 easy | 40 of 40 | **yes** | 1.00 | 1.00 | 2% | 0.99 | 1.00 | 1.00 |
| 2 medium | 40 of 40 | **yes** | 1.00, 1.00 | 1.00, 1.00 | 7% | 0.98 | 1.00 | 0.61 |
| 3 hard | 1 of 40 | no | 1.00, 1.00, 0.72 | 1.00, 1.00, 0.87 | 13% | 0.59 | 0.43 | 0.16 |
| 4 very hard | 0 of 40 | no | 1.00, 0.97, 0.54 | 1.00, 0.97, 0.65 | 18% | 0.45 | 0.24 | 0.16 |
| 5 not a tree | 0 of 40 | no | 0.69, 0.68 | 0.69, 0.68 | 91% | 0.23 | 0.47 | 0.02 |

**Real data**

| Data | Items | Known groups | Fit of each level | Full tree | Nearest neighbour of the same group | Pieces | Rand, finest: Abstractor | k-means | HDBSCAN |
|---|---|---|---|---|---|---|---|---|---|
| iris | 150 | 3 | 0.77 | 0.77 | 85% | 0% | 0.54 | 0.55 | 0.54 |
| wine | 178 | 3 | 0.92 | 0.92 | 94% | 0% | 0.77 | 0.88 | 0.57 |
| breast cancer | 569 | 2 | 0.90 | 0.90 | 95% | 50% | 0.60 | 0.69 | 0.37 |
| python library | 500 | 15, 35 | 0.48, 0.46 | 0.54, 0.55 | 68% | 90% | 0.03 | 0.13 | 0.04 |
