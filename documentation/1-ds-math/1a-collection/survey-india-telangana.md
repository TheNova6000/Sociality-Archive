# Survey 1a-2: Indian and Telangana news, and where to run the collector

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Date: 2026-12-20. Status: first pass, waiting for Sri Krishna's review.

**Labels:** **[tested]** = I requested it on 2026-12-20. **[read]** = I read the page or abstract. **[search]** = from a search summary; open the source before quoting it.

## 1. Which sources work [tested]

One request each, with an honest program name.

| Source | Language | RSS | News sitemap |
|---|---|---|---|
| The Hindu (Telangana) | English | 60 items | 440 URLs, all of India; 16 mention Telangana or Hyderabad in the link |
| Telangana Today | English | about 500, **full text included** | 1,000 URLs, about 8 days |
| Siasat Daily | English feed | about 40 | 177 URLs, about 2 days |
| Times of India (Hyderabad) | English | about 20 | Listed, format not worked out |
| New Indian Express (Telangana) | English | about 40 | 595 URLs, about 2 days |
| The Hans India | English | about 780 | Not checked |
| Indian Express (Hyderabad) | English | about 200, but newest seen was 10 Dec | Not checked |
| Eenadu | Telugu | Not found | 2,177 URLs, about 3 days |
| Namasthe Telangana | Telugu | about 200 | 1,000 URLs, about 4 days |
| Sakshi | Telugu | about 10 | Not checked |
| TV9 Telugu | Telugu | about 60 | Not checked |
| Andhra Jyothy | Telugu | 1,000, but the date seen was 2023 | Not checked |
| Factly, Alt News (fact-checkers) | English | about 10 each | Not checked |
| **Telangana government portal** | Telugu, English | 10 | Not checked |
| **RBI** | English | 10 | Not checked |
| **PIB Delhi** | Returned Hindi | 20 | None listed in robots.txt |

**Not usable now**
- **Refused (403):** Deccan Chronicle, NewsMeter, BOOM. We respect that.
- **PIB Hyderabad:** the feed exists but was empty.
- **No answer:** Telangana Police, Telangana open data, All India Radio news. This may be my connection, so retry.
- **NDMA disaster alerts:** returned a web page, not a feed.

**Volume:** Telangana Today alone publishes roughly 105 to 130 articles on a full day.

**What this shows:** Eenadu had no feed I could find but has a rich sitemap, while the state government has a feed. RSS alone would have missed Eenadu.

**Wrong clock found [tested]:** all 499 Telangana Today articles present in both lists had an RSS time exactly 5 h 30 min early. The article page agreed with the sitemap. The collector corrects this. The Hindu, Siasat, New Indian Express and Times of India had matching times.

**Section pages:** Times of India and The Hans India refuse them (403), so we don't request them.

## 2. Who owns the papers matters

Reporters Without Borders' study found links between business, politics and media are more prominent in regional media [search] [1].

| Paper | Owner, according to Wikipedia [read] |
|---|---|
| Namasthe Telangana, Telangana Today | A company owned by K. Chandrashekar Rao, former Chief Minister |
| Sakshi | Founded by Y. S. Jagan Mohan Reddy, former Andhra Pradesh Chief Minister |
| Eenadu | Ushodaya Enterprises, part of the Ramoji Group |

Wikipedia is a starting point. Check a stronger source before this goes in a report.

**Design consequences**
1. **Two papers with one owner aren't two independent sources.** Independence is counted by *owner*, not by website.
2. Store the owner as a fact. Don't label a paper "biased"; show how its coverage differs.
3. In a study of five Indian newspapers, more corporate advertising went with more, and more favourable, coverage [read: abstract] [2]. That is a correlation.

## 3. Official documents

- **FIRs.** In 2016 the Supreme Court directed that FIRs go online within 24 hours, except sensitive ones such as sexual offences, POCSO, insurgency and terrorism [search] [3].
- Telangana Police said in 2024 that FIRs can be downloaded from its site [search] [4]. A third-party guide says you need the district, station, FIR number and year. So **FIRs are looked up one at a time, not collected in bulk.**
- **Plan:** a person adds an FIR by hand when an article mentions one. Names are hidden.

## 4. Law (not legal advice; ask a professor)

- **Copyright.** On 24 July 2026 the Delhi High Court refused ANI an interim injunction against OpenAI, treating training as fair dealing at that stage. The main case is still pending [search] [5]. It doesn't settle our case.
- **Personal data.** India's data protection rules exempt research and archiving under set standards, and not for decisions about a specific person [search] [6]. This fits our "events, not people" rule.
- **AI crawlers.** The Hindu's robots.txt disallows AI crawlers and the Internet Archive's old crawler. The News Minute disallows "Claude" and "Open AI". Telangana Today, Siasat, Eenadu and Namasthe Telangana also name AI crawlers in theirs [tested]. Our collector isn't one of those named, but our archive is meant for AI use. So we store links, short excerpts and our own analysis, and don't hand full articles to AI.

## 5. Language

Telugu and English articles on one event share almost no words, so TF-IDF can't match them. Version 1 should be **English only**, with Telugu links collected but not processed. Telugu datasets exist for topic classification [7]; I found no Telugu event-detection benchmark.

## 6. Keeping more than the bundle (your idea)

Others study this too. One group of researchers looks for the same event told with different framing [read: abstract] [8]. A 2026 Hindi dataset labels selection, framing, clickbait and **omission** bias [read: abstract] [9].

A bundle therefore has two layers:
- **Shared core:** what most articles say.
- **Differences:** for each article, what it adds, leaves out or words differently.

Originals stay linked, so a bundle can always be broken open and analysed more deeply later.

## 7. Where to run it

| Option | Facts | Fit |
|---|---|---|
| **Kaggle** | Sessions limited to 12 hours; made for analysis [search]. I couldn't find its official scheduling rules | **Analysis**, not always-on collecting |
| **GitHub Actions** | Runs on a schedule, every 5 minutes at most. Free on standard machines for public repositories. Runs can be late or dropped; stops after 60 days without repository activity [read] [10] | **Collecting** every 30 minutes |
| **Own laptop** | Free, but only runs when it's on | Backup |

An always-on machine isn't needed: feeds and sitemaps here hold hours to days of articles, so a late run usually loses nothing.

**Proposed:** GitHub Actions collects → MongoDB Atlas stores → Kaggle or the laptop analyses → Express serves.

**Caution:** files in a public repository are public. Never save full articles or passwords there. The database password goes in GitHub's encrypted secrets.

## Sources

1. https://rsf.org/en/news/media-ownership-monitor-who-owns-media-india
2. Vardhan et al. (2025): https://doi.org/10.1145/3715335.3735468
3. *Youth Bar Association of India v. Union of India*: https://scconline.com/blog/post/2016/09/08/firs-to-be-uploaded-on-the-police-website-or-official-website-of-the-government-concerned-from-15th-november-2016
4. https://x.com/TelanganaCOPs/status/1807404704940601374 ; guide: https://www.lawdadi.in/fir/telangana-police-view-fir-copy-online-check-status-track-first-information-report-telangana.html
5. https://cms.law/en/int/publication/artificial-intelligence-and-copyright-case-tracker/ani-media-pvt-ltd-v.-openai-opco-llc
6. https://www.dsci.in/files/content/knowledge-centre/2025/Insight-Brief-on-DPDP-Rules.pdf
7. https://aclanthology.org/2023.icon-1.35 ; https://data.mendeley.com/datasets/hjwh7swvbb
8. Zhao et al. (2025): https://doi.org/10.18653/v1/2025.emnlp-main.1440
9. Trivedi et al. (2026): https://doi.org/10.48550/arxiv.2611.13686
10. https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows

Ownership: https://en.wikipedia.org/wiki/Namasthe_Telangana , https://en.wikipedia.org/wiki/Telangana_Today , https://en.wikipedia.org/wiki/Sakshi_(newspaper) , https://en.wikipedia.org/wiki/Eenadu
