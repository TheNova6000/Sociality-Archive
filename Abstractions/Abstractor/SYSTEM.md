# How the parts fit together

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

Everything meets in **one table K**: how alike is item *i* to item *j*, from 0 (strangers) to 1 (the same), time included. What the items are does not matter to the tools: articles, frogs, rows of a table.

```
 TEXT                                  POINTS AND TABLES
  | words, names, actions                | columns, scaled
  | (Bay's tagger, learned pieces)       | nearest neighbours
  v                                      v
 MATCH word with word  --------->   K, the table of likenesses   <--------- time fades it
 (meaning + learned pairs)               |
                                         v
        FORM GROUPS, from alone to together, at every zoom
        recipe | climb | pull and push | entropy ladder | magnets
                                         |
                                         v
        WHICH ZOOMS ARE LEVELS?
        lasting (how long do groups stay) | closure, stay | against shuffled data
                                         |
                                         v
        events -> stories -> topics      |
                                         v
        ADJUST the space, check on other data, start again        (not built)
```

## The steps and their programs
| Step | Program | State |
|---|---|---|
| Words of an article | `code/matching/bay_tagger.py`, `bay_prepare.py`; `code/space/pieces.py` | works |
| Learned pairs with one meaning | `code/matching/same_info_prepare.py` | works, 705 pairs, some wrong |
| Matching | `code/matching/match_prepare.py` | works, .643 |
| Time | `fade()` in `code/tools.py`; as rotation in `code/space/space.py` | works |
| Groups at every zoom | `recipe`, `climb`, `pushpull`, `rungs`, `magnets` in `code/tools.py` | work on made-up news |
| Is a zoom a level? | `lasting`, `closure`, `stay` in `code/tools.py` | work on made-up news, **not measured on real levels** |
| Against chance | | to build |
| Adjusting the space | | to build |
| Checking on other branches | card C9, IGP and transfer tests for points | to build for K |

## The three older systems and their place
| System | For what | Best figures | Place here |
|---|---|---|---|
| **Normal news recipe** (EX27) | articles into events | clean test .616 against .417 for the live app | the yardstick for events; `recipe()` |
| **Many answers, one judge** (EX11 to EX25) | points and tables | 32 sets AR .796; nine real tables .589 | chooses among finished answers; does not fit hundreds of tiny groups (at most about 55) |
| **Level finder v1** (`levels_v1.py`) | nested groups in one tree, tested against luck | see `docs/SYSTEM.md` | gives the idea of the luck test for every level |
