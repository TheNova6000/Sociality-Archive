# What is new, explained in detail

> **Guide.** *What:* Every new part of 27 December 2026: why, what, how, an example, how well, limits, viva. *Use it when* you present or explain the newest work. *Watch out:* parts marked "lab" are tested ideas, not part of the site.

## 0. Overview
| # | Part | State | Section |
|---|---|---|---|
| 1 | **"What ties it together"** on the story page | ✅ in Sociality, laptop and online | 1, 2 |
| 2 | **The ladder** for data in the order of time | ✅ in the library Abstractor 1.1 | 3 |
| 3 | The same equation as the maker of events | ❌ tested, lost, not used | 4 |
| 4 | **Torn stories:** why one matter becomes many stories | 🔎 found, two causes known | 5 |
| 5 | Repair 1: pull stray articles back | ❌ tested, not passed | 6 |
| 6 | Repair 2: let it read the opening sentences | 🟡 not passed as built today, a strong lead | 7 |
| 7 | Views, few labels, meaning | 💡 ideas for later | 9 |

**Important:** the grouping of the news did **not** change on this day. All 20,708 stories are the same as before; 2,081 of them got an explanation.

---

## 1. "What ties it together"
### Why
A story page showed 18 articles and said: *these belong together.* It did not say **why**. A reader could not check it, and neither could we. The owner asked: *"what pattern did it divide?"* A system that groups should be able to show its reason.

### What
Under the timeline of every story with **3 or more articles** stand up to five words or phrases with a bar. Example, the Christmas truce, 18 articles:
| Words | Said by | Bits |
|---|---|---|
| **Christmas truce** | 17 of 18 | 134.6 |
| Ukraine | 16 of 18 | 95.2 |
| violations | 14 of 18 | 93.0 |
| Russia | 13 of 18 | 69.0 |
| ceasefire | 10 of 18 | 52.0 |

The bar is longer if the word ties more strongly. The reader sees the words, the bar and "in 17 of 18", not the bits.

### The idea in one sentence
> A word ties a story together if it is **rare in the whole archive but common in this story.**

*Minister* stands in many stories, so it says little about this one. *Durgapur* stands almost nowhere else.

### How, step by step (`pipeline/process/why.py`)
1. **Words.** Take headline and excerpt of every article, small letters, plural and singular as one word (*fires* = *fire*). A word counts once in an article, however often it stands there.
2. **Share in the archive.** For each word: π = share of all articles that contain it.
3. **Two ways to write down who uses the word in this story:**
   - *alone:* every article follows the archive: it has the word with chance π;
   - *together:* the story has a **habit of its own** for this word. After some articles have used it, the next one is likely to use it too.
4. **Bits saved** = length of *alone* − length of *together*. That is the tie.
5. **Phrases.** Words that stand side by side nearly always (at least 60% of the time) are one phrase and count **once**. Else *Christmas* and *truce* would be counted as two reasons.
6. **Show** the five strongest that at least a third of the articles use. Left out: small words (*the, says*), and the names of the newspapers themselves.

### By hand
A story has 4 articles, and all 4 contain the word.
| | rare word, π = .002 | common word, π = .2 |
|---|---|---|
| **alone:** chance π⁴ | 4 · log₂(1/.002) = 35.9 bits | 4 · log₂(1/.2) = 9.3 bits |
| **together** (formula below) | 9.7 bits | 2.9 bits |
| **saved** | **26.2 bits** | **6.4 bits** |

*Together* is the beta-binomial formula: the chance is a product, one factor for each article. With A = .3 and π = .002:
> (.0006 / .3) · (1.0006 / 1.3) · (2.0006 / 2.3) · (3.0006 / 3.3) = .00122, and −log₂(.00122) = 9.7 bits

Look at the factors: .002, then .77, .87, .91. **The first use is a surprise, every further one is not.** That is what "habit" means. If only 2 of the 4 articles have the rare word, the saving falls to 4.3 bits.

*Where does A = .3 come from?* It says how quickly a story may form a habit of its own. It is the value that described a news set most briefly (experiment EX47), without labels.

### How it reaches the page
| Step | File | What |
|---|---|---|
| 1 | `pipeline/process/why.py` | calculates `[{"words", "in", "bits"}]` |
| 2 | `pipeline/process/analyse.py` | writes it as field `why` into `data/events.json` |
| 3 | MongoDB Atlas | field `why` of an event |
| 4 | `backend/src/controllers/eventController.js` | sent with **one** story, left out of lists to keep them light |
| 5 | `website/src/pages/Event.jsx`, `WhyTogether` | draws words, bars and "in 17 of 18" |

### Checked
- All 20,708 stories compared before and after: **only the new field differs.**
- 6 tests in `pipeline/tests/test_why.py`: the right words come first, a phrase counts once, stories of 2 get nothing.
- Looked at on a computer and at phone width.

### Limits
- It explains, it does **not** prove that the story is right. A wrong story can have strong common words too.
- *truce* and *ceasefire* are two words for it. It knows no meaning.
- No reader has been asked yet whether it helps.

> **Viva:** *"For every word I compare two descriptions: the articles follow the archive, or the story has its own habit. The bits saved are the strength of the tie."*

---

## 2. Bringing it into the online database
**Why not the normal import?** It sends every record again and took 39 minutes; only one small field was new.
**What we did:** read all 20,708 stories first and compared them with the laptop, writing nothing. Then set **only the field `why`**. Then read all of them again: all equal. Two minutes, 0.5 MB more.
**The rule behind it:** *look, change as little as possible, look again.*

---

## 3. The ladder in Abstractor
**Why:** the library's first judge compares with shuffled copies. In a recording (pulse, movement) the order matters, and the copies destroy it, so the judge sees groups everywhere: in 7 of 10 random walks that have none.
**What:** one equation, in bits, instead of the copies:
> decomposability = (differentiation − integration) / boundary cost; above 1 = divide

**Example:** a pulse with rest and running gives 5.59: divide. A random walk cut into its high and low half gives .24: one whole. Both *look* divided.
**Full explanation, every term by hand:** [THE-LADDER.md](../Abstractor/THE-LADDER.md).
**The connection to section 1:** "What ties it together" **is** the integration of the equation, used on words: what do the parts know about each other?

---

## 4. Why the equation does not make the events (lab, EX47)
**Question:** if one equation finds groups in recordings, can it replace the fixed line of .22 in Sociality?
**How tested:** 4,009 headlines of the Tokyo Olympics that **people** had sorted into 729 events. The same likeness and the same tree; only the decision "join or not" was swapped.
| | F1 (1 is perfect) | of the joined pairs, right | of the true pairs, found |
|---|---|---|---|
| **Sociality, line .22** | **.447** | .814 | .308 |
| the equation | .333 | **.904** | .204 |

**What it means:** the equation makes fewer mistakes but misses too much. A headline is short; the equation wants more proof than eight words can give. It was not allowed into the site.
> **Viva:** *"My equation lost against the simple line, so the simple line stays."*

---

## 5. Torn stories
### What the owner saw
Searching *Sheikh Hasina* gives **76 stories** with her name in a headline. The four largest (27, 40, 50 and 28 articles) tell the same matter, her planned return, about a day apart. First thought: *that is a big event, so it breaks.* The owner did not believe it: *"its happening normally because of our system isnt that perfect."*

### How we tested the claim
Take news that people have sorted. For each true event: do its articles lie in one story, or in several?
| Size of the true event | torn |
|---|---|
| 2 articles | **17%** |
| 3 | 24% |
| 4 to 5 | 32% |
| 6 to 9 | 55% |
| 10 to 19 | 76% |
| 20 and more | 95% |

**The owner was right:** large ones break more often, but small ones break too. Of 378 articles left alone, 282 belonged to a larger event.

### Is it because of old data in the database?
The owner's next thought: old events, grouped by older methods, spoil the new ones. **Checked in the code: no.** `analyse.py` reads the raw articles and groups **all of them anew** every time. It never reads its old result.

### The two causes
**Cause 1: too little text.** Two headlines of our archive:
> "4 workers die of suspected **carbon monoxide** poisoning at West Bengal's Durgapur plant"
> "Four workers die in **toxic gas leak** at Durgapur steel plant"

A person sees one event. The program sees mostly different words. Their likeness was .19, and .22 is needed. Half of the articles since 23 December have **only** a headline.

**Cause 2: time.** Likeness is multiplied by e^(−hours/48).
| Hours apart | left of the likeness |
|---|---|
| 0 | 100% |
| 24 | 61% |
| 48 | 37% |
| 73 | 22%: even two equal articles are not joined directly |

Why does the fading exist? Without it, other events of the same kind get mixed: on the Olympics news stories with mixed events rose from 24% to 51%. So it cannot simply be switched off.
| News | How important is time? |
|---|---|
| Olympics | small: without fading as many events of 2 were torn (18% against 17%) |
| Gun violence | **large:** 30% of the true pairs lie three days or more apart, and **none** was found |

---

## 6. Repair 1: pull stray articles back (lab, EX51: not passed)
**Why:** the grouping joins the two most alike groups, again and again, and **never takes a join back.** Of the lost articles of small events 62% stood alone and 29% sat in a wrong story.
**What:** borrowed from the ladder: after the grouping every article is asked *"which story describes your headline in the fewest bits?"* and may move.
**How:** a shared rare word counts much, a common one little. Moving costs log₂(number of stories in reach): who may choose among 500 stories finds something similar by luck.
**Found while building:**
| Fault | Repair |
|---|---|
| when one article sat in a wrong story, its partners **followed it there** | the clearest move goes first, then everyone is asked again |
| a lone article joined the wrong story where its partner sat | it asks first: *would you rather come to me?* |

**Result:** on made-up headlines .69 rose to .98. On the real Olympics news: **2 of 5 marks.** Lone articles that joined a story were right 20 times and wrong 24 times, like tossing a coin.
**Why it failed:** in made-up news every event had words of its own. In real news two swimming finals share swimmers, sport and day. **The headline does not hold the answer.**
> **Lesson:** made-up data shows that the code works. Only real data shows that the idea works.

---

## 7. Repair 2: read more than the headline (lab, EX52: 3 of 5 marks)
**Why:** if the headline is too short, give the program more text.
**A gap we found:** Sociality compares three things: pieces of letters, words, and **opening sentences**. The openings come from `pipeline/collect/capture.py`, which is started by hand and only reads articles about Telangana. Its last large run was on 22 December. When the site was widened to all of India and the world, nobody widened this step. Since 23 December **no** article has an opening.
**How tested:** two sets sorted by people: 510 articles on gun violence, 8,065 of a news stream. The app's own function, unchanged; only its input differs.

| F1 | headline only | opening in **one** of three comparisons (as built) | opening in **all three** |
|---|---|---|---|
| gun violence | .429 | .462 | **.571** |
| news stream | .369 | .400 | **.508** |

- **As built today** openings help too little: the marks for small events were missed.
- **In all three comparisons** they help much, with fewer wrong joins. Of the pairs from the same day in the gun news 85% were found instead of 59%.
- **Why this difference?** With the opening in one comparison, the two others still see only the headline and pull the mean down.

**Why it is not in the site yet:** we saw it *after* the marks were set, on the same news. Such finds often shrink. First it must hold on stories we have not looked at. Then: a small change in `analyse.py`, and reading 4,881 pages, with the owner's yes.

---

## 8. How we test, and why so strictly
| Rule | Why | Example |
|---|---|---|
| **Marks before the run** | afterwards one finds a reason for every number | EX51: five marks, two reached, so: not passed |
| **A simple rival** | is the clever idea better than turning one knob? | "just lower the line" was as good as EX51 |
| **Data without groups** | a method that always finds something is worthless | words shuffled: 0.5% moved |
| **Range, not only a number** | +.033 may be luck | EX52: −.004 to +.070 contains 0, so not shown |
| **News sorted by people** | our own labels were made by an AI | Olympics, gun violence, news stream |
| **Failures are written down** | else someone tries the same again | the lab's ledger lists them all |

*Mistakes of the session, found and repaired the same day:* a list of similar stories compared letters instead of words (seen because the neighbours were nonsense); ten "near misses" had been picked among near stories, so they proved nothing; one range was calculated lopsided, found before the real run.

---

## 9. Ideas for later
| Idea | In plain words | Whose |
|---|---|---|
| **Views** | one archive, many ways to look: all fires, all of one place, one person, one matter over weeks. Events are the base, a view lies over them | the owner |
| **A few labels choose the level** | the program offers several levels; a person shows a few examples, and it takes the level that fits. From unsupervised to **semi-supervised** | the owner |
| **Meaning** | *truce* and *ceasefire* as one. Word vectors suggest, a person confirms. On their own they told "same" from "only near" in .72 of cases (.50 is guessing) | the owner |
| **One long timeline** | link events that share names and places, without a limit of hours. This is the repair for cause 2 | the owner |

All ideas: `../Abstractions/docs/IDEA-BOOK.md`.

---

## 10. Questions a teacher may ask
**Did you change how stories are made?** No. Three repairs were tested and none passed. The site only explains more.

**Why show words and not a percentage of certainty?** We have no measured certainty. The words are what the program really used in its explanation, and a reader can judge them.

**Is "What ties it together" the reason why the articles were joined?** Nearly. The joining uses letters, words, openings and time. The explanation looks at the finished story and asks which words hold it. It is a reason *for* the story, not a protocol of the joining.

**Why did you not simply lower the line of .22?** We looked: at .18 fewer events are torn (14% instead of 17%), but more stories mix events (27% instead of 24%).

**What is F1?** One number from two: how many of the joined pairs are right, and how many of the true pairs were found. Both must be high.

**What would you do next?** Confirm the openings in all three comparisons on fresh stories, then the long timeline.

**Who did the work?** The ideas and decisions named here are the owner's; an AI assistant (Claude) wrote most of the code and these texts.

## 11. Words to know
| Word | Meaning |
|---|---|
| bit | one yes-or-no answer; the unit for the length of a description |
| habit (beta-binomial) | after some articles used a word, the next one is more likely to use it |
| integration, differentiation | what ties parts together; what makes them different |
| torn | one true event lies in several stories |
| mixed | one story holds several true events |
| precision, recall | of the joined pairs, how many are right; of the true pairs, how many are found |
| fading | likeness shrinks with the hours between two articles |
| opening | the first sentences of an article |
| arm | one of several ways compared in a test |
