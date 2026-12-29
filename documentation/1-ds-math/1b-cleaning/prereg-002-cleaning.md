# Pre-registration 002: does cleaning set aside the right articles?

> **Guide.** *What:* A plan written before its test, with the result added. *Use it when* you check what was promised and what came out. *Watch out:* locked: this line was added on 2026-12-25, nothing below was changed.

Status: **LOCKED on 2026-12-20**, before the cleaner was run. I had already seen the data summary in [survey.md](survey.md), and the rules were written from it, so this checks for mistakes; it isn't a test on unseen data.

## Rules being tested
1. **not English:** over 30% of the title's letters aren't Latin. Romanised Telugu would slip through.
2. **routine:** daily horoscope, panchang, city weather, or gold, silver or fuel price page, matched by title pattern.
3. **repeat:** same cleaned title, same paper, within 48 hours. The earliest is kept.
4. **no title.**

## Checks, by reading titles
| Check | Pass mark |
|---|---|
| Set aside as routine, and truly routine (up to 100 random) | at least 95% |
| Routine pages left among 100 random kept articles | at most 5 |
| Kept titles mostly in another script | 0 |
| Same input gives same output twice | yes |

Labels are read by AI (Claude), so Sri Krishna should spot-check them.

## Prediction
All four pass. The likeliest failure is real news wrongly called routine, such as a theft of gold.

## Change log
(empty)

## Result
Run on 2026-12-20 over 4,089 articles: 4,008 kept, 48 routine, 24 not English, 9 repeats.

| Check | Result | Pass? |
|---|---|---|
| Routine pages correct | 48 of 48 | yes |
| Routine pages left among 100 kept | 1 (a "lucky number this week" column) | yes |
| Kept titles in another script | 0 | yes |
| Same output twice | yes | yes |

The prediction held. No real news was wrongly set aside in this data. The rules were written from the same data, so check again on later days. The missed astrology column was left alone rather than patched after seeing the result.
