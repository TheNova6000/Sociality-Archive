# C75. An AI checks our groups on new news, one group at a time

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

> **Corrected 2026-12-25 15:33: the answers to the 40 pairs came from ChatGPT, not from the owner.** Wherever this card says "owner" for these answers, read "ChatGPT". The exam compared two AIs.
Opened 2026-12-25. The owner: *"lets use llm agent to look for this like use a api key to look using google ai studio api key and lets report each of them take a new dataset run our model on it and use ai to test if its accurate or not ai will get connection by events and classes and checks one class at a time"*. The AI is a **judge of the test only**; the system itself stays without a language model.

## Sources [abstracts]
| Source | Finding | For us |
|---|---|---|
| **AutoRankCS 2612.04124** | an AI answers two questions, does a group belong together and was something split off; the order of systems agrees with real labels (tau .76 for the first, .57 for the second); 5 to 10% of the articles are enough | the design; the second question is the weaker one |
| Gu and others 2503.06778 | for events AI labels beat TF-IDF but are not as reliable as experts; good helpers, not good alone | check the judge against the owner first |
| our own note, 2026-12-23 | the owner found a Gemini agent marking paired items wrong and contradicting itself | repeats and planted mistakes are built in |

## What we learned and what it changes
| We learned | Change |
|---|---|
| Two AI readers agreed at .927 but not with the owner (5 of 20 on arguable pairs) | the judge gets the **owner's** rule and must pass an exam on the owner's 40 answers |
| Showing a group invites "yes, they fit" | planted intruders: one foreign, similar article in every tenth group |
| Looking only at groups never shows what was missed | second question: the nearest articles outside the group |
| F1 hides mixed cards | share of clean cards is reported first |

## The rule given to the judge (from the owner's 40 answers; the owner may change it)
One event = one single happening, with reports, reactions, answers and explanations of it from about the same days; reviews of one film; previews of one match. Its own event: a later new step of a story; a side topic with another subject.

## Step 1, the exam (`code/ai_judge/judge.py exam`)
The 40 pairs, each asked twice, in both orders. **Pass mark, fixed now:** (1) sides with the owner on at least 80% of the 38 sure pairs, "same story, other event" counted as different; (2) gives the same answer in both orders on at least 90%. *Limit:* the rule was read off the same 40 answers, so (1) is flattering; 20 new pairs by the owner follow at the end.
*To beat:* always answering "same" already gives .68 on these pairs.
*Prediction:* agreement .70 to .85, passes 45%; same answer twice 85 to 95%.
**If it fails, the AI's numbers are not used as a score.**

**Changed 2026-12-25 11:12, before any answer:** Google's key had no credit left; the owner: *"use groq"*. Judge: `openai/gpt-oss-120b` at Groq, an open model by OpenAI; Groq's page lists 100 questions a day. Rule, pairs and pass marks unchanged. What is written below about Google holds for Groq; its terms on the use of data are not read yet.

## Step 2, new news (only after the exam)
All English articles published 2026-12-24 19:00 to 2026-12-25 05:00 UTC (`results/news-ai/pool.json`), not seen by any method. Systems: ours (equal mean, frozen cut .22) and the live app's way. Groups of both are mixed and shown without a name. Report: clean cards, articles that do not belong, articles missed, planted intruders found, repeats. **Bar and size are fixed in this card before the first question about new news.**
**Leaves the laptop:** headline, short description, paper and time of public news, to Google. In the free tier Google may use them to improve its products. No names, no data of the owner, no full text.
*Pre-mortem:* limits per day; the judge knows topics better than events; the rule is young; headlines only.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| **exam** (2026-12-25 11:25, gpt-oss-120b) | does the judge judge like the owner | with the owner **32 of 38 (.84, mark .80: reached)**; same answer in both orders **35 of 40 (.88, mark .90: missed)** -> **NOT PASSED** | its numbers are not used as a score |

### What the exam showed
| The owner said | the AI said the same |
|---|---|
| same event | 26 of 26 |
| different | 5 of 6 |
| **same story, other event** | **1 of 6**, five times it said "same event" |

1. It is close to the owner, and closer than the old labels are (.63 of its answers fit the labels).
2. **It joins too easily:** later steps of a story count as one event for it. As a judge it would overlook just the wrong joins of our system and flatter it.
3. It contradicts itself in 5 of 40 pairs when the order changes; one of these five is only "different" against "unsure".
4. The second mark is missed by one answer. **The mark stays.** Before the AI may judge, it needs an exam on **new** pairs, with the two orders asked and only agreeing answers counted; these 40 are used up.

*Prediction:* agreement .70 to .85 right; same answer twice 85 to 95% right; passes 45%: did not.
