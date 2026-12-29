# Research 016: frontend, round 2 (looking at our own pages)

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Date: 2026-12-21. Round 1 (research 015) chose the Ground News direction. This round: take real screenshots of our pages, compare with the references, and research the gaps. Screenshots are in `shots/`.

## 1. How the pages were looked at
- Headless Microsoft Edge (built into Windows) takes screenshots of the running site. Desktop at 1366 px wide.
- **Trap found:** at "390 px" headless Edge really lays the page out 492 px wide and crops the picture, so the page *looked* cut off on a phone. A tiny test page showed `innerWidth=492`. The real phone check loads the site inside a 390 px frame served from the site itself. **In that real check nothing is cut off.**

## 2. What our pages get wrong (from the screenshots)
| # | Problem | Seen in |
|---|---|---|
| 1 | On a phone the top bar takes 3 rows (~170 px), then the big title, then an empty "Today": the first story starts halfway down the screen | `home-phone.png` |
| 2 | An empty "Today" is the first thing anyone sees (Atlas ends 20 Dec) | `home-desktop.png` |
| 3 | Every story looks the same; the lead-story style only applies to *today*, which is empty, so it never shows | `home-desktop.png` |
| 4 | "4 separate wordings" is jargon | all story rows |
| 5 | The bar has colours but no words; a reader must learn the colours | story rows |
| 6 | The Nipah story (13 → 20 Dec, 12 articles) is really a **timeline** of daily updates but is shown as a flat list | `event-desktop.png` |
| 7 | Two greys fail the contrast rule: fine print and tab counts are 3.25 : 1; WCAG needs 4.5 : 1 | measured |
| 8 | Home stories run in 2 columns; headlines fit, but the right column often has 1 fewer item and looks unfinished | `home-desktop.png` |

## 3. What the references do
| Source | Finding | For us |
|---|---|---|
| Ground News home ([screenshot](shots/ref-groundnews.png)) | Each headline has a small label above it ("South Korea Politics · South Korea"); the bar has words on it ("72% Center coverage: 7 sources"); a daily summary line ("8 stories • 1722 articles • 8m read"); a special side column (Blindspot) for one kind of story; left menu with sections and trending topics | Put words on the bar ("Telangana Today 58% · 4 papers"); a one-line day summary; a side column for a special kind of story |
| Guardian live blogs ([Reuters Institute / NGN case studies](https://www.next-gen-news.com/case-studies)) | "Key events" and "What we know so far" cards at the top ground the reader before the stream of updates | A story page that grows over days should open with a short **"How it developed"** list: one line per day |
| Guardian 2015 redesign ([Guardian](https://www.theguardian.com/help/insideguardian/2015/jan/28/welcome-to-the-new-guardian-website)) | "A bullet point list gives you the essence … a separate list of key events lets you scan what has happened since" | Same: key events by day |
| Baymard ([line length](https://baymard.com/research-articles/line-length-readability)) | Body text 50–75 characters per line; WCAG 1.4.8 says at most 80; use `max-width: ~70ch` | Our event list is ~95 characters wide on desktop: cap it |
| Hidden vs visible menus (NN/g, cited in [Zalman](https://medium.com/enterprise-ux/all-time-visible-navigation-f346d9320d52)) | Hiding the main menu behind a hamburger cuts discoverability almost in half | Keep News / Calendar / Search visible on phones, but in **one** compact row, with log in as a small icon-sized link |
| Empty states ([Orange design system](https://system.design.orange.com/0c1af118d/p/69b934-empty-states)) | Say what is happening, why, and what to do | Empty today: one line, "No stories yet today. The archive was last updated on 20 Dec," and lead with the newest day that has stories |

## 4. Can we label stories with a topic and place, like Ground News?
Test: run our fact extractor (`pipeline/process/facts.py`, study 013) on all 117 stories with 2+ articles.
- A topic was found for 58%, a place for 59%.
- **But many labels are wrong**: "Telangana wins women's basketball gold at Khelo India" → *protest*; places "khelo india", "oocyte", "bharat future", "lb".
- **Decision: don't show these labels.** A wrong label misleads, like Google's wrong timelines (research 015). Topic labels wait for the domains study (plan step 3), which must measure how often labels are right before they go on the site.

## 5. Proposed changes (not built yet)
1. **Lead with the newest day that has stories.** If today is empty, one quiet line, then the newest day's top story as the big lead.
2. **Words on the bar**: "Telangana Today 58% · The Hindu 17% · +2 more", and in plain words "4 papers" instead of "4 separate wordings" (move wordings to the story page, explained).
3. **One-line day summary**, Ground News style: "39 stories · 168 articles · 6 papers".
4. **Side column on the home page (desktop)**: "Only one paper" = stories with several articles but a single paper, our own honest version of Blindspot: who isn't covering this?
5. **Story page "How it developed"**: one line per day, the first headline of that day, for stories spread over 2+ days. Built only from real article dates and headlines, no guessing, so it is safe to show now (unlike the merged timeline Google got wrong, it can't mix in another story unless grouping already did).
6. **Phone header in one row**: logo, News, Calendar, a search icon that opens the box, and a small account link.
7. **Contrast**: darken the two failing greys to pass 4.5 : 1.
8. **Line length**: cap the story page list at ~70 characters.
9. **Home in one column** of stories with the side column, instead of two uneven columns.

## 6. The user's two design files (D:\Downloads, read as design data)
- **Art Direction Board** (101 sites; the user's pick is Léo Parpeix): dark warm background, very large editorial serif headline with one *italic accent word* in orange, small mono capital labels ("REFERENCE BOARD · COLLECTED …"), one giant number with a small caption, pill filters with counts, cards with labelled rows.
- **Rebuild Recipe part 1** (24 motion recipes on GSAP + Lenis). Taken: R1 smooth scroll base (Lenis on GSAP's clock, ScrollTrigger kept in step), R2/R3 rise-and-blur reveal, a count-up for big numbers, R11 marquee (done in plain CSS), R16-like sticky day headings, R24 line draw. Not taken: video scrub, WebGL, custom cursors, preloaders, page transitions; they slow a news page and add nothing to reading.
- The user chose (21 Dec): **both themes with a switch**, and **install GSAP + Lenis** (GSAP 3.15.1, free standard licence; Lenis 1.3.32, MIT).

## 7. Built (21 Dec 2026): the art-directed version
All of §5 is built, on top of the Ground News structure.

| §5 change | How |
|---|---|
| 1 newest day leads | new `GET /api/latest` gives the newest Indian day with a story; that day gets the big "Most covered" lead; an empty today is one mono line |
| 2 words on the bar | `PaperBar` writes the top two shares, then "+N more"; "papers" replaces "separate wordings" on the home page |
| 3 day summary | `/api/days/:day/events` now returns `summary {articles, papers}` |
| 4 "Only one paper" column | `kind=onepaper` (2+ articles, `support.owners == 1`); numbered side column |
| 5 "How it developed" | story page, one line per Indian day, from article dates only; the line draws as you scroll |
| 6 one-row phone header | logo, News, Calendar, search icon (opens a search row), theme switch, log in |
| 7 contrast | all text colours pass 4.5 : 1 in both themes (checked: lowest is the light-theme orange, 4.67) |
| 8–9 width, one column | story page list max ~760 px; home is one story column plus the side column |

**Look.** Instrument Serif for headlines (italic orange accent words), Inter for text, JetBrains Mono for labels. Dark: #161513 background, cream text, #ff6a3d orange. Light: #f6f3ec "bone", near-black text, #c2410c orange. The theme is set in `index.html` before the page draws (saved choice, else the system's), so it never flashes; `?theme=light|dark` in the address shows one theme without saving it (used for screenshots).

**Logo.** The user's Sociality logo (black blackletter S on white, 600×600, `website/public/logo.jpg`) is used unchanged, in the header and as the tab icon, on a white tile in both themes. The image has a small "lettergenerator.net" mark in one corner; it was not cropped, because the user said not to change the logo.

**Motion** (`website/src/motion.jsx`) is skipped entirely when the system asks for reduced motion; the marquee then becomes a plain scrollable row. Count-up numbers give screen readers the real value at once.

**Checks.** Backend tests 13/13 (new: `onepaper`, `summary`, `/api/latest`). `vite build` passes. Screenshots: [home dark](shots/v3-home-dark.png), [home light](shots/v3-home-light.png), [story dark](shots/v3-event-dark.png), [story light](shots/v3-event-light.png), [phone, 390 px iframes](shots/v3-phone.png). On 20 Dec: 39 stories, 134 articles in them, 6 papers, 129 single reports, 16 "only one paper" stories.

**Screenshot trap 2.** Headless screenshots can catch the count-up mid-way and show 0; a normal browser finishes it in about a second.

## 8. Correction (21 Dec 2026): looking at the sites themselves
The user's feedback: the colours must be **light blue with dark or white**, and the §7 look copied the board page's own style (dark + orange) without opening the sites on it. Both true. §7's look is replaced.

What the sites actually look like (screenshots taken with Firecrawl):

| Site | What it really is | Taken |
|---|---|---|
| Léo Parpeix, the user's pick ([shot](shots/ref-leoparpeix.png)) | pure white, mostly empty, a modest plain sans headline, near-black text, menu as plain words; no serif, no labels, no accent colour | white theme, plain sans headlines set smaller, a calmer hero |
| Making Software ([shot](shots/ref-makingsoftware.png)) | paper white with a faint grid, blue mono labels and blue line drawings | blue as the one colour, blue mono labels, the faint paper grid (light theme) |
| Linear ([shot](shots/ref-linear.png)) | near-black, clean sans, quiet grey pill buttons | the dark theme |
| Grids, Obys ([shot](shots/ref-grids.png)) | a numbered index: number · title · length, with thin rules | stories are numbered rows (01 is the big lead) |

**Built.** Fonts: Inter Tight (headlines) + Inter (text) + JetBrains Mono (labels); the serif and the orange are gone. Light: white #ffffff, ink #0d1620, blue #1a5fd0 for text, light blue #8cc8ff for fills. Dark: #0b0d10, ink #eef3f8, light blue #7cc4ff. Paper colours are now shades of blue and grey set per theme (`--p1`…`--p7`); the names written beside the bars tell them apart. Contrast: every text colour passes 4.5 : 1 in both themes (lowest: faint grey on a light card, 4.95). Screenshots: [home light](shots/v4-home-light.png), [home dark](shots/v4-home-dark.png), [story light](shots/v4-event-light.png), [story dark](shots/v4-event-dark.png).

**Lesson for the method:** a reference board is a list of sites to open, not a style to copy. Open the chosen sites and write down what each one does before building.
