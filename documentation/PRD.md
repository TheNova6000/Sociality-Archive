# PRD: Sociality Archive

> **Guide.** *What:* What the project must do and will not do. *Use it when* a new wish comes up. *Watch out:* changes only with the owner.

Version 1, 2026-12-20. Draft for Sri Krishna and the group to approve.

## Problem
News sites show pages, not events. One happening appears in many articles, many of them copies, so it looks more confirmed than it is. Later you can't easily see how the coverage changed. AI tools reading the web have the same problem.

## What we are building
A news archive arranged by **event**. For each event it shows who reported it, how many independent owners that is, what each paper worded differently, and how coverage changed. People use a website; AI uses the same data through an API.

## Who it is for
1. Students and researchers following a story in Telangana.
2. Fact-checkers asking "how many independent sources is this?"
3. AI tools that need events with sources, not loose pages.

## Version 1 must
| # | Requirement | Status on 2026-12-25 |
|---|---|---|
| 1 | Collect news automatically from 8 public sources, politely | Built; 48-hour test running |
| 2 | Group articles into events | Built anew; better than before on two clean tests, not shown on three |
| 3 | Show what is the same information, and what each paper adds | Built: pieces of information with names; test passed (72%, guessing 50%) |
| 4 | Give each event a support range, with reasons | Built |
| 5 | Show a timeline, and test whether wording changed | Built: day by day, what was new; repeats folded |
| 6 | Search with AND, OR, NOT, brackets and dates, ranked | Built |
| 7 | Serve events through an API | Built; passed on Atlas |
| 8 | Website: event list, event page, search | Built |
| 9 | Accept FIR entries added by hand, with names hidden | Not built |

## Version 1 won't
- Decide what is true, or call a paper biased.
- Use social media, profile people, or republish articles.
- Process Telugu or Hindi.
- Use neural networks or Discovery.AI.

## Success means
- Each part has a pre-registered test, with failures reported.
- Every number on an event page can be traced to its original links.
- Every group member can explain every part in the viva.

## Risks
| Risk | What we do |
|---|---|
| Headlines are too short for good grouping | Say so; test fuller text later |
| A site blocks us | Stop, and carry on with the others |
| Support is read as "truth" | Show a range, the owners and the reasons, never "% true" |
| The group can't explain AI-written code | `learn.md` per part; 2026-12-25 to 27 kept for learning |

## Later
More sources and languages, article text, claims inside events, social media, and links to official records.
