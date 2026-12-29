# C72. Lower levels suggest to higher ones, one way; and is attention right in many subjects?

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25. The owner: *"what if use voices as suggestion? like only having one way suggestion low to high ... using the lower level heuristics as suggestion"*, then *"yes write the plan and build the one way suggestion test but we keep the attention in but lets check if the attention is actually right? i think attention is something which navigates us directly towards correct concepts ... in bigger dataset with differe domains and more this will help"*. Two helper agents build. No language model.

## Sources
| Source | Finding | For us |
|---|---|---|
| HBCL, card C43 | judge first, then odds x lift^strength; as a suggestion 2.5% better, forced 0.5% | the form of the hint |
| look101, card C63 | 12 hints on pairs: errors fewer, groups not better (.698 against .699) | hints on **groups**, not only on pairs |
| look107, card C71 | a sure voice pushing pairs up: .722 against .723 | hints may also lower |
| debug mode, card C69 | .862 is in the tree; 84% of wrong pairs are alike by themselves | the join of two groups is the place |
| look108, card C71 | attention finds meaning (.847 against .500), not events | test it where subjects mix |
| Arora and others 1601.03764 [abstract] | a word's vector is the sum of its meanings | why many subjects should need attention more |

No new paper search for this card: it joins findings of C43, C63, C69 and C71.

## What we learned and what it changes
| We learned | Change |
|---|---|
| A pair is little to judge from | the hint compares **whole groups**: which rare words does group A share inside that group B lacks? |
| Letters and words repeat each other | the strongest raise and the strongest lowering, never the sum |
| Without letters and words the judge falls to .691 | the bar is the equal mean **.723**, not the weaker judge |
| The highest number in look108 was a control | shuffled hints beside every arm |

## look109, one-way suggestions
**Order of levels:** letters, words, meaning (attention) -> sentences and text -> groups. A level finishes, then the level below may change its odds. Never back.
**Judge J:** mean of first sentences and text, x time, average link. **Hints:** letters, words, word meaning after attention (ATT); for groups also CORE = rare words that most of a group shares and the other group lacks, or shares too.
| Arm | What |
|---|---|
| E | equal mean, .723, the reference |
| J | judge alone |
| P | hints on pairs |
| G | hints when two groups are about to join |
| **PG** | both, one way: **the owner's system** |
| PG without ATT | what attention brings |
| E+G | the equal mean judges, hints only on groups |
| BACK | turned round: letters and words judge, sentences and text hint. Does the direction matter? |
| SHUFFLED | PG with hints dealt among cases the judge likes equally, 20 copies |

**Lift:** log((seen + 3) / (expected + 3)), at most 2 either way, expected = what the judge thought; learned with strength (0 allowed) and cut on four sets, read on the fifth.
**Bar, fixed now:** PG minus E, F1 over the five sets together: 95% interval above 0 **and** better on at least 3 of 5. E+G is reported beside it, not a second chance.
**Predictions:** J .69; PG .70 to .73, passes 15%; E+G .72 to .74; ATT within +-.005; BACK about the same as PG.
**Pre-mortem:** five used sets; joins to learn from are few and depend on each other; in groups of one article there is no shared core, and most joins start there.

## look110, is attention right, and does it help where subjects mix?
**First, is it right?** The session's second check with own code is in `results/look108/second-check.txt`.
**Real meanings:** places of real words with several meanings, sense labelled by an AI reader that sees only the sentence and never the output; attention against no attention, against neighbours of another article.
**Many subjects:** the whole saved archive (about 20,800 articles), subject from the web address, never from the text. Task: find the subject of an article from its nearest articles, matching word by word. Arms: no attention, attention, all neighbours alike, another article's neighbours, plain rare words. Read as the mix grows from one subject to all.
**Bar, fixed now:** attention minus no attention, share of right subjects, 95% interval above 0 and above the control too.
**Predictions:** real meanings .60 to .75; subjects +.00 to +.02; the gain grows with the number of subjects 55%.
**Pre-mortem:** web addresses name sections, not subjects; one paper's style can give the section away, so neighbours from the same paper do not count; this is the kind of news, not the event.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| **look109, one-way suggestions** (2026-12-25 09:33) | do hints from low levels beat the equal mean? | **bar not passed:** .706 against .723 (-.017, -.048 to +.009), better on 1 of 5 | equal mean stays |
| **look110, attention where subjects mix** (2026-12-25 09:33) | right on real words, useful with many subjects? | **bar passed, on the edge:** .434 against .418 without and .423 with wrong neighbours; but all neighbours alike .446 | context as a step for subjects, not for events |

### look109 in detail (recounted by the session: the same)
| Arm | F1 |
|---|---|
| **E, equal mean of four** | **.723** |
| E + hints on groups | .722 |
| BACK, direction turned round | .711 |
| G, hints on groups only | .710 |
| **PG, the owner's system** | **.706** |
| PG without attention | .703 |
| P, hints on pairs only | .703 |
| J, judge alone | .691 |

1. Hints on groups help the weak judge a little (+.019, +.002 to +.042); the full system +.015 (-.002 to +.038). Letting all four vote is still better.
2. The direction shows no clear effect (PG minus BACK -.006, -.039 to +.027).
3. Attention as a hint: +.003 (-.004 to +.012), chance.
4. The hints mostly lower, and what they lower the judge had already placed under the cut: few joins cross it (PG: 50 lowered over the cut, 38 rightly).
5. **The hints are real, but not new:** 20 shuffled copies give .688 on average, .694 at best; PG is first of 21. On top of the equal mean they do nothing (E+G .722). The shuffled copies are somewhat handicapped, so first place says a little less than it seems (reported by the developer).
6. **"No" is useful, "yes" is not:** of 50 joins PG pushed under the cut 38 were rightly lowered; of 16 it raised over the cut 6 were right. CORE (shared rare words of a group) raised often and mostly wrongly (G: 847, 367 rightly).
7. Part of the lead of the equal mean is a few big events: without the largest of each set G and E are equal (.698), PG .692.

*Predictions:* J .69 right; PG in range, "passes 15%" did not happen; E+G .72 right; ATT within .005 right; BACK about the same right.

### look110 in detail (part 2 recounted by the session: the same; there the lower end against wrong neighbours is .0000)
| Real words, 28 words, 518 places, AI labels | same sense told from another (AUC) |
|---|---|
| no attention / wrong neighbours | .500 / .500 |
| **attention** | **.690** (.646 to .729) |
| all neighbours alike | .662 |
| the surroundings alone | .744 |

| Subject of an article among 7, whole archive | right |
|---|---|
| rare words only | .393 |
| no attention | .418 |
| wrong neighbours | .423 |
| **attention** | **.434** (+.016, +.006 to +.025 against none) |
| all neighbours alike | .446 |
| attention, longer step (chosen on half) | .452 |

1. **Context leads towards the right concept.** Choosing whom to listen to does not help over listening to all; for subjects it is worse (-.012, -.020 to -.004).
2. The bar is passed on the edge; when whole papers are redrawn the gain over wrong neighbours includes 0, and with equal-sized subjects it is not shown (+.003).
3. That the gain grows with the mix is **not shown** (+.007, -.003 to +.016).
4. Articles that share few words gain most (+.025, +.002 to +.048).

*Predictions:* real meanings .60 to .75 right; subjects +.00 to +.02 right; growth 55%: not shown.
*Not checked:* another source of subjects than web addresses; the AI's sense labels by a person.

## Next (the owner, 2026-12-25: test both, one-way suggestion and attention, on Kaggle on real data)
Our five sets are used up. Candidates: the Miranda news stream for events, the News Category headlines for subjects. Downloading needs the owner's yes.
