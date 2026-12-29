# Research 015: how good news websites are designed

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Date: 2026-12-21. Why: the first website (plan 014) works but looks weak. Before redesigning, look at what real news products, newsroom design systems, user studies and templates do, and why.

## 1. Products closest to ours: many sources, one story
| Product | What its story page does | What we take |
|---|---|---|
| **Ground News** ([story page](https://ground.news/article/us-senate-fails-to-vote-on-trumps-eeoc-pick)) | One headline + 4 bullet summary at the top. Then "38 Articles", split into tabs by side (Left 7 / Center 29). Every source is a row: outlet name, its lean, owner, place, "3 hours ago". Copies are folded: "+29 Reposted by 29 other sources … These 30 outlets ran identical copy. How many owners are behind them?" Then "More stories like this". | Our event page should look like this: **one event, the count of articles, the count of separate owners, copies folded under the original.** We already compute owners and copies. |
| **Google News Full Coverage** ([UX review](https://uxdesign.cc/google-news-the-full-coverage-feature-d83a9e92b714)) | Top headlines from different sources, then a **timeline** of the story, then opinion, then social posts. The reviewer's main complaint: the timeline mixed in unrelated stories (Apple Watch batteries next to Apple Watch screen size). | A timeline is wanted, but **a wrong timeline is worse than none.** Only show it once grouping passes its test (plan 012). |
| **Wikipedia Current events** ([portal](https://en.wikipedia.org/wiki/Portal:Current_events)) | Organised **by day**, each day split into fixed topics (Armed conflicts, Politics, Disasters, Sports…). Each line is one sentence with the sources in brackets: "(Reuters) (Al Jazeera)". A sidebar lists **ongoing events**, each with a timeline link. | Our day page: **group the day by domain, one line per event, sources listed after it.** The "ongoing events" sidebar = events still getting new articles. |
| **System design of a news aggregator** ([write-up](https://systemdesignschool.io/problems/news-aggregator/solution)) | "A reader's feed should show 'earthquake: 40 sources' as one entry, not forty separate rows." Rank down stories where many copies come from one outlet. | Our biggest mistake: **we list 1,825 articles, not events.** The home page should list events, with article counts. |
| **Particle, Semafor Signals** | Multi-perspective summaries of one story. | Same idea; nothing new to add. |

## 2. What a user study found (CHI 2023)
Laban et al., *Designing and Evaluating Interfaces that Highlight News Coverage Diversity* ([PDF](https://tingofurro.github.io/pdfs/chi2023_assembly.pdf), DOI 10.1145/3544548.3581569). They compared 5 ways to show one story from many sources: one article, a headline list, an article with notes added, an article recomposed from many, and a grid.
- One article showed the least variety of coverage.
- The densest view (the grid) showed the most variety but was hardest to follow.
- **The best balance was a normal article with short notes placed after the paragraphs they relate to.** It was rated easiest to follow and still showed differences. In their second study it led to a broader understanding.

What we take: **start from something familiar (one main article), and put the differences next to it, not in a separate complicated view.** This fits our bundles: core text + "this paper adds…".

## 3. How people read news pages
Nielsen Norman Group: people read about 20% of a page's words (28% at most); 79% of test users scanned and 16% read word by word. So headlines, counts and dates must be easy to scan. Long excerpts under every headline are mostly not read.

## 4. What real newspapers use
| Site | Fonts | Colours | Notes |
|---|---|---|---|
| The Hindu | Merriweather (serif) for headings and text | Red #B00020, black on white, grey #6C757D | Sections: India, World, Sport, Entertainment, Data, Health, Opinion, Science; a topic block per running story ("Bengal mine explosion": 4 headlines) |
| The Guardian | Own serif for headlines, own sans for text | Navy #052962, yellow #FFE500, near-black #121212 | 4 px spacing unit; section colours |

Both are: **white page, black text, one strong brand colour, a serif for headlines, thin rules between items instead of boxes with shadows.** Our current site has rounded cards with borders everywhere, which reads as an app, not a newspaper.

## 5. Templates
News templates found (Tailnews, WebberUI News Magazine, Fyrre, a Next.js + Ghost news template) share one layout: a big lead story, a grid of secondary stories, then section blocks. They are built for a newspaper publishing its own stories, with photos. We have **no photos** and our unit is an **event from many papers**, so copying a template would fight our data. We take the layout ideas (lead + secondary + section blocks, thin rules) and build them ourselves. That also needs no new packages.

## 6. What was wrong with our first website
1. It lists **articles**, not events. 1,825 rows for one day is a feed, the thing we said we're not building.
2. Three equal-looking columns of cards, so nothing stands out.
3. Cards with borders on every item: visual noise; newspapers use rules and white space.
4. Excerpts under every headline that nobody reads (§3).
5. The event page doesn't show what's special about us: owners, copies, differences.

## 7. Proposed redesign
- **Home (a day):** a lead event (the one with the most separate owners), then the day's events grouped by domain, Wikipedia-style: headline, "6 articles · 4 owners", times. A narrow side column: yesterday and tomorrow at a glance, and "ongoing" events. Single articles go to a plain "Other reports" list at the bottom.
- **Event page (Ground News + CHI 2023):** headline, first and last report, "N articles from M owners". The main article first, then the other articles as rows (paper, time), copies folded: "+3 papers ran the same text". Timeline only after plan 012 passes.
- **Look:** white page, near-black text, one brand blue kept from last year (#1a2752), serif headlines (Playfair, kept from last year), sans text (Open Sans, kept), thin grey rules, no shadows, no rounded cards. 4 px spacing unit.
- **Calendar:** kept; it already matches the archive idea.

## 8. What I couldn't check
- The Guardian's design system site (Source) only showed its index page, not the rules.
- I looked at The Hindu and the Guardian through their published styles, not by hand in a browser (the extension isn't connected).

## 9. Built (2026-12-21)
Sri Krishna chose: rebuild like Ground News, with the home page as **Today, then Yesterday, then earlier days, one under the other**, each with "Show more".
- Home: per day, stories (events with 2+ articles) ranked by number of separate papers, then size. The first story of today is the large "Most covered" lead. Each story shows a coloured bar of which papers covered it, and "7 articles · 6 papers · updated 14:20". Single-article events are folded into "N single reports". "Show earlier days" adds 3 days at a time.
- Event page: headline, coverage bar with legend, tabs by paper, one row per article (paper, time, hours after the first report), near-identical headlines folded under the first ("+2 with almost the same headline"), and a "Coverage details" side column.
- Look: white page, rules, Playfair headlines, Open Sans text, brand blue #1a2752; no cards or shadows.
- API: `GET /api/days/:day/events?kind=stories|singles&page=`; each event now carries `papers` (articles per paper). 13 of 13 tests pass. Re-imported to Atlas (1,079 events, 4,008 articles).
- Checked on Atlas: 20 Dec has 39 stories and 129 single reports; 19 Dec has 31 and 192. Today (21 Dec) is empty until the next import.
- Not yet seen in a browser by me (extension not connected). Not done: domains, timeline.
