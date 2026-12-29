# Survey 1a: how do real systems find and collect news?

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Date: 2026-12-20. Status: first pass, waiting for Sri Krishna's review.

**Question:** what are all the ways a system can discover new articles, and which should Sociality Archive test?

**Evidence labels**
- **[read]**: I read the passage in the paper, documentation or abstract itself.
- **[search]**: it comes from a search-result summary. Open the source before quoting it to a professor.

## 1. The short answer

No large system in this survey relies on one method alone where its methods are documented. They split the job into two:

1. **Discovery:** finding out that a new article exists (its URL).
2. **Capture:** downloading, dating, hashing and storing it.

RSS is only one discovery method. The Internet Archive mainly follows links. News-specific systems mainly use feeds and news sitemaps, and Media Cloud adds link-following for chosen topics.

## 2. How existing systems do it

| System | How it discovers pages | What it keeps | Lesson for us |
|---|---|---|---|
| **Internet Archive** | Starts from seed URLs and follows links (Heritrix; Brozzler for dynamic pages). Also takes user saves, partner crawls, Common Crawl, Wikipedia links and GDELT's daily URL list [search] [1][2] | Page copies in WARC files | An archive has many entrances, not one |
| **Common Crawl CC-NEWS** | RSS/Atom feeds **and** news sitemaps. Sites with neither are an open issue [read] [3] | WARC files | Feeds and sitemaps together are the standard base |
| **Media Cloud** | Finds feeds by searching two levels from a site's home page, then reads them. For a topic, it also follows links inside stories for 15 rounds [read] [4] | Text for indexing, but shares only metadata because of copyright | Find feeds automatically. Don't republish full text |
| **GDELT** | Monitors news in 100+ languages, updating every 15 minutes [search] [5]. I found no full description of its discovery method | Events, people, places, tone, URLs | A free outside source to compare ours against |
| **Event Registry** | About 100,000 RSS feeds and 300,000 articles a day [search] [6] | Events with date, place and entities | Closest to our idea. Uses online clustering, and closes clusters after a few days [read] [7] |
| **Europe Media Monitor** (EU) | About 300,000 articles a day, updated every 10 minutes [search] [8]. Discovery method not confirmed | Clusters, people, places, quotations | A public institution already runs news monitoring. It groups news in a sliding 4-hour window, and clusters stay open while articles keep arriving [read] [9] |

## 3. All the discovery methods

| Method | How it works | Strength | Weakness |
|---|---|---|---|
| **RSS/Atom** | Publisher lists its latest items | Light, dated, built for programs | Recent items only; some sites have none |
| **News sitemap** | Publisher lists article URLs for search engines | Made for discovery; Google's format covers the last two days [search] [10] | URLs and titles, little text |
| **Homepage or section scan** | Fetch a listing page, look for new links | Works without a feed | Breaks when the design changes; more junk |
| **Link following** | Follow links from known pages | Finds unlisted pages, such as a cited government order | Grows fast; needs limits |
| **Outside index** | Ask GDELT, Common Crawl or the Wayback Machine | Can reach back in time | Their gaps become our gaps |
| **Push (WebSub)** | The feed's hub notifies us | Fast, no polling | Needs a public server; publisher must support it |
| **Official portals** | Government releases, court and police sites | Closest to the source | Forms, PDFs, captchas. Often manual |
| **Manual add** | A person pastes a URL, like Save Page Now | Always possible | Doesn't scale |

## 4. Not getting blocked

The standards describe how to behave:

- **robots.txt (RFC 9309) [read] [11].**
  - If it returns a 4xx error, crawling is allowed.
  - If it fails with a server or network error, the crawler **must** assume everything is disallowed.
  - A cached copy shouldn't be used for more than 24 hours.
- **HTTP (RFC 9110) [read] [12].**
  - Identify the program with a User-Agent.
  - `304 Not Modified` means nothing changed, so nothing is sent again.
  - `Retry-After` says how long to wait.

**Good behaviour doesn't guarantee access.** Even the Internet Archive is being blocked. By May 2026 more than 340 US local news sites were limiting it, largely over fears of AI scraping [search] [13]. We are also building a tool for AI, so we should expect the same concern. If a site refuses, we record that and stop.

**What we store:** URL, title, publisher, date, short excerpt, features and a hash. We link to the original and don't republish full articles.

## 5. Three findings that shape the design

1. **Copies are not confirmations.** In 200,000 CC-News articles, 18.9% were detected as copies linked to another outlet, and the authors call that a lower bound. Showing an AI three identical reprints instead of one report raised the false claims accepted by one model from 0.06 to 0.71 [read: abstract of a 2026 preprint] [14]. This supports **bundling**, and it's a strong reason for AI to need our archive. An earlier paper makes the same point for data in general: false values spread through copying [read: abstract] [15].
2. **Simple maths is respectable here.** TF-IDF with cosine similarity, plus network clustering, performed "very well" at detecting news events, tested on a 45,000-article case study [read: abstract] [16].
3. **Big free datasets have hidden gaps.** Researchers who checked GDELT for protest data say it "should not be taken at face value" [read: abstract] [17]. So GDELT is a comparison, not our truth.

## 6. Recommendation

Use layers, and test each one:

1. **Base:** RSS plus news sitemaps.
2. **Gap filler:** section-page scan, only for important sources with neither.
3. **Evidence link:** follow one link outward when an article cites an official document.
4. **Outside check:** GDELT, to see what we missed.
5. **Manual add:** FIRs, court orders and PDFs.

Not for version 1: following links across the whole web, push, and rendering pages in a browser.

The experiment is in [prereg-001-discovery.md](prereg-001-discovery.md).

## 7. What I still don't know

- Which Telangana sources have working feeds or sitemaps. Not tested.
- How Telangana FIRs are published, and the rules on reusing them. My search found nothing.
- Whether PIB's Hyderabad office has its own feed. PIB does list RSS feeds, but the region codes need checking.
- How GDELT and Europe Media Monitor discover pages in detail.

## Sources

1. Internet Archive, Save Page Now: https://blog.archive.org/2019/10/23/the-wayback-machines-save-page-now-is-new-and-improved/ ; GDELT partnership: https://blog.gdeltproject.org/gdelt-internet-archives-collaboration-to-archive-the-worlds-online-journalism/
2. Archivarix (third party, not the Archive itself): https://archivarix.com/en/blog/inside-archive-org/
3. Common Crawl news-crawl: https://github.com/commoncrawl/news-crawl
4. Roberts et al. (2021), *Media Cloud*, ICWSM: https://arxiv.org/abs/2104.03702
5. GDELT: https://gdeltproject.org/ ; DOC 2.0 API: https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/
6. Leban, Event Registry slides: https://iframe-www.clarin.eu/sites/default/files/Leban_EventRegistry_CLARINPLUS_0.pdf
7. Leban et al. (2014), *Event Registry*, WWW Companion: https://archives.iw3c2.org/www2014/proceedings/companion/p107.pdf
8. EU data portal: https://data.europa.eu/en/publications/use-cases/europe-media-monitor-newsbrief
9. Steinberger et al. (2015), *Observing Trends in Automated Multilingual Media Analysis*: https://arxiv.org/abs/1603.02604
10. Google news sitemaps: https://developers.google.com/search/docs/crawling-indexing/sitemaps/news-sitemap
11. RFC 9309: https://www.rfc-editor.org/rfc/rfc9309
12. RFC 9110: https://www.rfc-editor.org/rfc/rfc9110
13. Nieman Lab (May 2026): https://www.niemanlab.org/2026/05/more-than-340-local-news-outlets-are-limiting-the-internet-archives-access-to-their-journalism/
14. Metales and Grabenheinrich (2026, preprint), *Copies Are Not Confirmations*: https://doi.org/10.48550/arxiv.2611.09203
15. Dong, Berti-Équille and Srivastava (2009), *Integrating conflicting data: the role of source dependence*: https://doi.org/10.14778/1687627.1687690
16. Trilling and van Hoof (2020), *Between Article and Topic*, Digital Journalism: https://doi.org/10.1080/21670811.2020.1839352
17. Hoffmann, Santos, Neumayer and Mercea (2022), *Lifting the Veil on the Use of Big Data News Repositories*: https://doi.org/10.1080/19312458.2022.2128099
