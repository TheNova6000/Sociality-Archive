# Learn: the C++ search engine, for the viva

> **Guide.** *What:* Study notes for the C++ search. *Use it when* you prepare for the viva. *Watch out:* keep examples small enough to do by hand.

Files: `search/structures.hpp` (stack, heap, AVL tree), `search/engine.hpp` (index, query, ranking), `search/main.cpp` (input and output).

## Follow one search: `flood and not (hyderabad or delhi)`
1. **Tokenise:** `flood`, `and`, `not`, `(`, `hyderabad`, `or`, `delhi`, `)`
2. **Infix to postfix, with a stack:** `flood hyderabad delhi or not and`
3. **Evaluate, with a stack of lists:** words push their article list; `or`, `not` and `and` combine lists
4. **Date filter:** the AVL tree gives ids in the range; keep those in both lists
5. **Score** each article with BM25
6. **Keep the best 10** with a heap

## Structures and costs
| Structure | Used for | Cost | Why not the simple way? |
|---|---|---|---|
| Hash table | Word to article list | O(1) on average | Reading every article is O(all words) |
| Stack | Brackets and operator order | O(tokens) | Left to right gets `a or b and c` wrong |
| Two pointers | AND, OR, NOT on sorted lists | O(N + M) | `find` inside a loop is O(N x M) |
| Min-heap of 10 | Best results | O(N log 10) | Sorting everything is O(N log N) |
| AVL tree | Date range | O(log N + found), then sorting the ids found | Checking every date is O(N) |

## Likely questions
- **Why are article lists already sorted?** Ids are given 0, 1, 2 and so on, and each is added at the end.
- **Why a *min*-heap for the *best* results?** The worst of our ten sits on top, so a new article is compared with just that one.
- **Why AVL and not a plain tree?** Dates arrive almost in order, so a plain tree becomes nearly a line. 1,000 ordered dates give a height of at most 14 instead of 1,000.
- **What is a rotation?** A child moves up and its parent moves down, keeping left < parent < right. It is done when one side is 2 levels taller.
- **BM25 in one sentence?** Rare words count more, repeats count less each time, and long articles get no free advantage.
- **How do you know it's right?** 2,000 random searches gave exactly the same answers as a separate Python version that reads every article.

## Limits
- It doesn't know that "flood" and "floods" are related.
- The index is in memory, and is rebuilt each time the program starts.
- `and`, `or` and `not` can't be searched as words.
- No one has judged whether the ranking feels right.
