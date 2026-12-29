# Survey: more sources (2026-12-23)

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

**Why:** most stories on the site had one article. On 2026-12-23 the Sharjah bus crash showed one article, though three papers had it: two were dropped by the Telangana filter, and we only read 8 sources. Sri Krishna chose to go to **all news (India and world)** from many more sources, including government feeds, with the website letting readers choose area (state, national, international) and topic (sports, tech, ...).

**How:** `pipeline/collect/survey_feeds.py` asked each of 50 candidate feeds **once**, with the collector's rules (robots.txt, our name, a gap per site). Output: `data/feed-survey.csv`. Asked from the laptop **through Proton VPN**, so a 403 may be a refusal of the VPN address, not of us; those are re-asked from Kaggle before deciding.

## Works (200, a real feed, fresh items)
| Area | Sources |
|---|---|
| National | Hindustan Times (100 items), NDTV (20), India Today (133), Mint (35), Business Standard (100), Economic Times (76), Times of India top (46), Free Press Journal (55) |
| Government | RBI press releases (10), UN News (30); PIB answers but still in **Hindi** (same as before) |
| World | BBC (35), Al Jazeera (25), The Guardian (45), DW (132, no dates), France 24 (24), NPR (10), New York Times (56), ABC Australia (25) |
| Tech | TechCrunch (20), The Verge (10), Ars Technica (20), Wired (50), MediaNama (10) |
| Sports | BBC Sport (61), ESPNcricinfo (100), Sportstar (56) |
| State (Telugu) | NTV Telugu (60), TV9 Telugu (60): Telugu text, needs its own handling |

## Refused or broken (from the VPN address)
- **403:** Indian Express, Deccan Chronicle (both feeds), News18, Firstpost, all five The Hindu national/world/topic feeds, Tribune, MEA, Sakshi. The Hindu's Telangana feed works from Kaggle, so these may be the VPN. **Re-ask from Kaggle.**
- **Not a feed** (HTML or empty reply, likely a bot wall): The Print, Scroll, The Wire, WHO, Eenadu.
- **404 (address wrong):** Deccan Herald, ISRO. Need the right address.
- **Hacker News:** robots.txt could not be read in time (it asks for 30 s between requests). Its official API (hacker-news.firebaseio.com) is the better way in.

## Not decided yet
- Which of these go into `sources.json`, and whether all-news changes experiment 001's choice (it was measured on Telangana articles only).
- Telugu text: the cleaning, grouping and search work on English words only.
- Topic classes (sports, politics, accidents, ...): to be talked through first.

## Second round and the switch to all news, 2026-12-24 [experiment]
Sri Krishna (2026-12-24): *"we need to add 50 or more rss feeds … international national state and more … remove filter"*.

**Second survey:** 66 more candidates (`python pipeline/collect/survey_feeds.py --more` → `data/feed-survey-2.csv`), same rules, again through the VPN.
- **Work (200, items, newest under 48 h):** 52, among them HT world/cricket/business, NDTV India/world/sports, India Today world, TOI India/world/business/sports, ET tech, Mint markets, BusinessLine, DNA, Indian Express (all, 200 items: the main feed answers though the India section gave 403), Gadgets 360, Inc42, YourStory, Bar & Bench, Bollywood Hungama; Telugu360, 10TV, Namasthe Telangana, V6 Velugu, The Hindu Andhra Pradesh; Sky News, CBC, Washington Post, The Independent, SCMP, Japan Times, Straits Times, Gulf News, Khaleej Times, BBC India/business/science, NYT tech, Guardian tech, NASA, Engadget, MIT Technology Review, ESPN, Sky Sports, ScienceDaily, Variety.
- **Stale, left out** (newest item older than 48 h): India Today India (134 h), TOI tech (78 days), Moneycontrol, CNN world, Daily Star Bangladesh.
- **Not usable:** Outlook, Great Andhra, WHO (second address), UN Asia (404); The Quint, Down To Earth (empty); Scroll via Feedburner, The South First (not a feed); The Federal (403); LiveLaw (500); Zee News, Dawn, hnrss.org, The Register (robots.txt could not be read: kept out by our rule).
- Hacker News is still to come through its official API.

**What went into `pipeline/collect/sources.json`** (backup of the old file: `data/sources-2026-12-23-backup.json`):
- **62 sources, 83 RSS feeds** (was 8 sources, 8 feeds). By area: 30 international, 24 national, 8 state.
- Feeds of one publisher are **one source** with several feeds (BBC: world, India, business, science, sport), so a paper with five sections still counts as one voice in the support score. Sister titles carry `owner`: Economic Times → timesofindia, BusinessLine and Sportstar → thehindu, Gadgets 360 → ndtv.
- New sources have RSS only (no sitemap or section pages yet), `type` newspaper or government (RBI, UN News, NASA), an `area` hint, and `gdelt: false`: one GDELT question has room for the first 8 sites only.

**First round with them, 2026-12-24 09:34 (laptop, VPN):** 81 of 83 feeds answered. The Telangana portal's robots.txt could not be read (seen before), and UN News gave 404 (it worked on 2026-12-23). **+4,416 articles** (13,064 → 17,480). Log: `data/round-2026-12-24.log`.

**The Telangana filter is removed** (`pipeline/process/analyse.py`): all dated articles are grouped, not only those about Telangana. The `relevant` column is still stored. Grouping all articles needed a memory change: `events.CosineRows` computes the similarity table 256 rows at a time (about 27 MB) instead of the whole table (1.4 GB for 13,000 articles); `group_online` only looks at events still open. Same results: all 67 pipeline tests pass, and the row values are the same numbers as the full table.

| 2026-12-23 data (13,064 articles) | Telangana only | All news |
|---|---|---|
| Stories | 1,808 | 9,830 |
| With 2 or more articles | 235 | 1,304 |
| Only one article | 1,573 (87%) | 8,526 (87%) |

- The share of single-article stories did **not** fall: more sources also bring many stories only one paper covers. Five times as many stories now have several papers.
- **Sharjah crash, before and after:** before, 1 article. After: one story of 3 (Siasat ×2, Hans India, MEA's death toll), one of 2 (Telangana Today, Siasat), one alone, and NIE's report sits in an 8-article story of unrelated road accidents ("killed in road accident"). The filter was one cause; the grouping method (old method, cut 0.38, still what the site uses) is the other. That is what the stories plan addresses ([prompt-orchestration-for-stories.md](../1c-events/prompt-orchestration-for-stories.md)).
- **Not a test:** descriptions only. No pass mark was set and none is claimed.

**Website data rebuilt on 17,480 articles (2026-12-24):** 12,506 stories, 1,718 with 2+ articles, 10,788 single (86.3%); 16,541 searchable. Backend tests 16/16.

**Still open:** Telugu text (now 6 sources) is grouped and searched with English-letter methods; the 403 feeds to re-ask from Kaggle or the Oracle server; Hacker News API; experiment 001's choice (RSS alone) was measured on the old 8 sources.
