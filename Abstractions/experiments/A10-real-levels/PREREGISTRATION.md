# A10-real-levels: On real data with known nested labels, which levels does the data keep, and does our rule pick them?

Drafted 2026-12-21. **Early draft, not locked.** Development on the frog data has started; the bird data has not been opened.

## Question
1. For each known level (family, genus, species), does **any** cut of the tree match it? This asks what the data keeps.
2. When a cut does match, does our A09 rule pick it? This asks whether the method works.
3. When our rule picks a level that matches no label, what does it group by?

## Where it comes from
A09 passed on made-up data only. [Survey 7](../../docs/survey-7-real-data.md) explains why labels cannot simply be treated as the truth.

## What was already seen
Only the published descriptions, including the group sizes of the frog data.

## Method
The A09 method unchanged: Ward tree, strength of each grouping, luck check, cutoff 0.85, both rules. Features are standardised first. Changes that development shows are needed are logged in the README, and settled before the lock.

## Data
- **Development:** Anuran Calls (frogs), UCI.
- **Test:** AVONET (birds). Not opened until the lock, apart from checking the licence and the column names.

## Baselines
- Fixed cutoff alone, luck check alone, gap statistic.
- **Labels shuffled within the level above:** how well would a cut match by chance?
- **A flat method told the true number of groups** (k-means). It has an unfair advantage, so it marks how much the data allows.

## Predictions
First beliefs, to be sharpened after development and before the lock.
- **P1.** Frogs: the best cut matches species better than it matches family, because calls differ by species and family is about ancestry.
- **P2.** Our rule finds at least one level that agrees well with a label, but **not** all three.
- **P3.** Very unequal group sizes hurt: small species are swallowed by larger boxes.
- **P4.** Some levels we find follow the recording (place and background noise) and not the animal.

## Pass marks
To be proposed to the owner after development.

## What each outcome means
- Cuts match and our rule picks them: the method carries over to this data.
- Cuts match and our rule misses them: the rule is weak. Fix it (ideas I3, I9).
- No cut matches: these measurements forgot that level. That is a finding about the data, and leads to stage 4, "which feature is missing?"

## Critic: how could this pass and still be wrong?
- Recordings may explain the groups. Check agreement with species **within** and **across** recordings.
- A handful of groups can match by chance, so the shuffled baseline is reported for every level.

## Cost
Frogs: about 7,200 items need roughly 200 MB for the tree distances [estimated]. Runs on Kaggle once the owner allows this public data there.
