# Design: how the website should look and behave

> **Guide.** *What:* How the website should look. *Use it when* you touch the website. *Watch out:* light blue, white, near-black; the logo stays unchanged.

Draft, 2026-12-20. Nothing here is built yet. Survey and user feedback come in phase 4.

## Three pages
1. **Events** (home): newest first. Each row: title, time, number of owners, support range, small activity chart. Date filter and search box on top.
2. **Event page**, top to bottom:
   - Title, first and last report
   - **Support**: the range, then the reason in words: "4 owners. 2 used similar wording."
   - **Timeline**: articles per 6 hours
   - **Articles**: paper, time, headline, link to the original
   - **Wording**: shared words, and what each paper added
   - **Change**: "Wording changed (p = 0.03)", "No clear change", or "Too few articles to tell"
3. **Search results**: ranked articles, each linking to its event.

## Wording rules
| Write | Don't write |
|---|---|
| Support 0.60 to 0.84 | 84% true |
| Similar wording | Copied |
| Owned by ... | Biased |
| FIR filed | Guilty |
| Too few articles to tell | (an empty space) |

## Style
- Plain and calm, like a library catalogue. Text first, few colours.
- Colour never carries meaning alone; a word always goes with it.
- Works on a phone. Readable contrast. Every control works from the keyboard.
- Dates shown in Indian time, stored in UTC.

## States every page needs
Loading, nothing found, an error in plain words, and "last updated" so old data isn't mistaken for new.
