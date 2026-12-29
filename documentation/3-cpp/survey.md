# Survey: the search engine (C++)

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Date: 2026-12-20. Starting point: Sri Krishna's own inverted-index program.
References read: Wikipedia on [BM25](https://en.wikipedia.org/wiki/Okapi_BM25), [shunting yard](https://en.wikipedia.org/wiki/Shunting_yard_algorithm) and [AVL trees](https://en.wikipedia.org/wiki/AVL_tree); cppreference on [set_intersection](https://en.cppreference.com/w/cpp/algorithm/set_intersection). Stanford's IR book site was unreachable, so it was **not read**.

## What the original does well
An inverted index: each word points to the list of articles containing it. Searching looks up a word instead of reading every article.

## What needed changing
| Original | Problem | Now | Structure |
|---|---|---|---|
| `NOT` is skipped | `flood not hyderabad` returns articles **with** both | Real NOT | Stack |
| Left to right, no brackets | `a or b and c` is read as `(a or b) and c` | Infix to postfix, then evaluate | Stack |
| AND uses `find` for every item | N x M steps | Both lists are sorted, so walk them together: N + M steps | Two pointers |
| No ranking | Best result may be last | BM25 score, keep the best 10 | Min-heap |
| No dates | Can't ask "this week" | Date range | AVL tree |
| Only full stop, comma, semicolon and bar removed | `"KTR's` doesn't match `ktr` | Every ASCII symbol splits words | none |

## Choices
- **BM25** with the usual k1 = 1.2 and b = 0.75. A rare word counts more, repeats count less and less, and long articles don't win by length. A title word counts twice; that is our choice.
- **AVL tree, not a plain binary search tree:** articles arrive roughly in date order, which turns a plain tree into nearly a straight line. AVL stays balanced.
- **Heap, not a full sort:** keeping 10 of N costs N log 10, not N log N.
- `unordered_map` stays for the word lookup. Stack, heap and AVL tree are written by us.
