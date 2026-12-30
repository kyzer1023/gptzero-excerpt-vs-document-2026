# GPTZero 5.0b excerpt flips on pre-2020 prose came from windows cut mid-sentence

*Why two human excerpts scored 100% AI, and what happened when the same windows were cut at a sentence end*

**Kyzer Phneh** · December 31, 2026

## TL;DR

Across 269 human-written documents published before 2020, GPTZero 5.0b flagged **2 of 3,935 excerpts** (**0.051%**, Wilson 95% upper bound **0.185%**) whose full documents scored human. Both flips were 300-word windows from literary-criticism articles in the same journal, and **both windows end mid-sentence**. Trimmed back to their last complete sentence, the same passages scored **0.17%** and **3.4%** AI instead of 100%.

A paired follow-up tested that directly. It rescanned the same windows cut at a sentence end, either trimmed back to the last full sentence or extended to the next sentence end (516 pairs; 877 new scans). Of the 9 windows that scored 75% or more cut mid-sentence, **none** reached 75% in either completed-sentence version (exact McNemar *p* = 0.004 trimmed, 0.008 extended; the highest completed score outside a financial-release control was 23%). In a score-blind sample of 462 windows, the completed-sentence versions scored **0 of 462** at 75% or more (Wilson upper bound **0.82%**), and the mid-sentence window scored higher than its completed version in **88–90%** of pairs. A later size-matched control rescanned those 9 windows at two other mid-sentence cut points of the same lengths as the trimmed and extended versions. 5 of 9 shorter controls and 4 of 9 longer controls stayed at or above 75%, while none of the completed-sentence versions did. In every pair the mid-sentence control scored higher than the completed-sentence window of the same length (exact sign tests, *p* = 0.0039 and 0.0078). Completing the sentence is not the same as any similar-size edit: it dropped every flagged window further. A small mid-sentence edit can still lower a 100% score, and the control covers only these 9 already-flagged windows (see Limitations).

## Prior work

Sugam Panthi reported that GPTZero 5.0b scored both whole Lehman Brothers releases as human while giving an unmodified 322-word excerpt from Q2 2007 and an unmodified 301-word excerpt from Q2 2008 an AI score of 100%. Panthi varied the starting positions in passages that had already scored high. [Panthi’s writeup](https://spanthi.com/blog/gptzero-human-writing/)

GPTZero’s bounty page directs researchers away from already documented cases. The project’s snapshot of the official list records quarterly financial reports, patent summaries, minimally varied repetitions, statutory definitions, public-domain religious translations, and contract or license boilerplate. Those patterns informed corpus selection. Earnings releases served as controls outside the main study. [GPTZero’s bounty page](https://gptzero.me/bounty) · [Official known-cases list](https://docs.superhuman.com/d/Known-bounty-cases_dfrgBSA4zO5/GPTZero-known-bounties_suTxgvQ0)

## Corpus and method

The study covered 269 documents published or delivered before 2020, totalling 446,098 words. They were collected in three waves: a first wave (26 documents), expansion 1 (69) and expansion 2 (174, added 4 December 2026).

| Domain | Documents | Words | Years |
| --- | ---: | ---: | --- |
| UK Hansard contributions | 32 | 60,480 | 1902–2002 |
| Literary criticism articles (OpenEdition journals) | 29 | 125,142 | 2005–2019 |
| Nobel lectures | 15 | 57,087 | 1983–2017 |
| US Congressional Record floor speeches | 67 | 67,774 | 1995–2019 |
| Scholarly book reviews (H-Net) | 63 | 71,560 | 1997–2019 |
| Think-tank commentary (Carnegie Endowment) | 63 | 64,055 | 2008–2019 |

The separate controls were 3 Lehman Brothers earnings releases (4,424 words). Each manifest row records the source, date, extraction method, word count and text hash. Every document was fetched in this project and has a visible publication or delivery date in 2019 or earlier; the set was not padded. Expansion 2 oversampled literary criticism. It added 20 English-language OpenEdition articles, 10 of them from the journal of the first study flip, to test whether that flip was a one-off. It also added 22 Hansard contributions, 43 Congressional Record speeches, 8 Nobel lectures, 39 H-Net reviews and 42 Carnegie pieces. Selection rules were fixed before scanning and filled a per-domain credit quota in hash order; they are listed in `METHODOLOGY_EXPANSION2.md`.

I scanned unmodified, consecutive 300-, 500- and 750-word windows, starting at the first word, and dropped short trailing segments. The first wave and expansion 1 used a non-overlapping grid and a 50%-stride grid. Expansion 2 used the non-overlapping grid only. The first two waves scanned every full document. Expansion 2, to fit its 925,000-credit cap, scanned the full document for (a) a stratified subsample of 17 documents fixed before scanning and (b) every document with any window at or above 75% AI, which is what a flip requires. For the other 156 expansion-2 documents every window scored below 75%, so none of them can be a flip whatever the parent scores. Those windows enter the denominator as non-flips. Restricted to windows whose parent was scanned, the rate is 2 of 2,355 (0.085%, upper bound 0.309%).

A **flip** required a window AI probability of at least 75%, a returned class other than `mixed`, and a parent AI probability below 75%. Flip rates use windows with a usable score and class. Each window was also tagged by how it ends: at a **sentence boundary** if its last whitespace-delimited token ends in `.`, `!` or `?` (optionally followed by a closing quote or bracket), otherwise **mid-sentence**. Fixed-length windows almost always end mid-sentence (3,781 of 3,935). For each flip I also scanned a **sentence-trimmed control**: the same window cut back to its last complete sentence. It is logged separately as a methodology control, not as a study passage. The requests specified `2026-11-04-base`, the API model ID for GPTZero 5.0b, and the responses reported the same version. [GPTZero’s API release notes](https://gptzero.me/news/ai-detection-model-api-updates)

### Follow-up: paired sentence-boundary scans

The follow-up (planned in `FOLLOWUP_PLAN.md`, run on 4 December 2026, 20:38–20:58 Asia/Kuala_Lumpur) pairs every selected window with itself cut at a sentence end. The **mid-sentence** member is the already-logged fixed-length window. The **sentence-trimmed** member is the same start cut back to its last sentence-ending token. The **sentence-extended** member is the same start continued to the first sentence-ending token after the window. No word inside a passage was changed. Each passage was rebuilt from the corpus file and its sha256 and word count were checked against the plan before any request. A sentence end is a token ending in `.`, `!` or `?` (optionally followed by a closing quote or bracket), excluding common abbreviations and initials; this is stricter than the tag used for Figure 3. A window was eligible if it ended mid-sentence, trimming dropped at most 50 words, extending added at most 50 words, and the trimmed 300-word version kept at least 250 words.

Four samples were fixed before scanning. **S (438 pairs)** is a hash-ordered, non-overlapping sample of already-logged 300-word windows, balanced across 13 frames: the six study domains and seven genres from the earlier false-positive hunt (encyclopedia articles, OpenEdition anglophone journals, grant pages, philosophy-encyclopedia entries, museum catalogues, travel and corporate pages, older web copy). Its mid-sentence scores are reused from the logs. **N (24 pairs)** is three new 300-word windows from each of eight further hunt genres (corporate sustainability reports, government reports, international organisations, international press, non-native academic English, university press releases, technical standards, student writing). All three of its members were newly scanned. S and N together are the **score-blind sample** (462 pairs). **T (38 pairs)** is a census of every already-logged mid-sentence window at or above 5% AI (any length, including six Lehman Brothers control windows); it is score-selected and reported separately. **SEC500 (16 pairs)** is a small 500-word trim check on study windows. A further 162 trimmed or extended passages already had an identical logged scan (161 exact matches and one that differs only in whitespace) and were not billed again, so 877 scans were billed.

After those scans, the 9 windows that had scored 75% or more mid-sentence were each rescanned at two further cut points that still ended mid-sentence and matched the trim and extend lengths (4 December 2026, 21:25–21:26 Asia/Kuala_Lumpur). The shorter control starts later by the number of words the trim dropped and keeps the same last word. The longer control starts earlier by the number of words the extend added, again keeping the same last word, except in two cases where the original window begins at the start of its source: those fall back to the smallest start that keeps the extend length and a mid-sentence end. One window has no later sentence end; its longer control is lengthened by the trim amount and keeps the same last word. Passage text was not edited. All 18 scans were billed, totalling 5,470 credits.

## Results

GPTZero labeled all 113 scanned study parents human (median AI probability 0.00016%, maximum 0.926%). Both study flips were 300-word windows from literary-criticism articles. One came from the first wave (half-stride grid). The other came from expansion 2 (non-overlapping grid, a 300-word window of a literary-criticism article). A fresh rescan reproduced the new flip exactly (window AI 100%, parent 0.0048%), and the fetched text matched the manifest hash. The 500- and 750-word windows produced no flips. Other domains produced no flips across 2,851 windows.

**Table 1.** Flip counts and upper bounds on the study set (all waves).

| | Eligible windows | Flips | Observed rate | Wilson 95% upper bound | Rule-of-three upper bound | Documents with ≥1 flip / documents |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Overall | 3,935 | 2 | 0.051% | 0.185% | — | 2 / 269 |
| 300-word windows | 2,094 | 2 | 0.096% | 0.348% | — | 2 / 269 |
| 500-word windows | 1,142 | 0 | 0.000% | 0.335% | 0.263% | 0 / 269 |
| 750-word windows | 699 | 0 | 0.000% | 0.547% | 0.429% | 0 / 269 |
| Hansard | 568 | 0 | 0.000% | 0.672% | 0.528% | 0 / 32 |
| Literary criticism | 1,084 | 2 | 0.185% | 0.670% | — | 2 / 29 |
| Public lectures | 593 | 0 | 0.000% | 0.644% | 0.506% | 0 / 15 |
| Congressional Record | 563 | 0 | 0.000% | 0.678% | 0.533% | 0 / 67 |
| Book reviews | 613 | 0 | 0.000% | 0.623% | 0.489% | 0 / 63 |
| NGO/think-tank reports | 514 | 0 | 0.000% | 0.742% | 0.584% | 0 / 63 |
| Window ends at a sentence boundary | 154 | 0 | 0.000% | 2.434% | 1.948% | 0 / 85 |
| Window ends mid-sentence | 3,781 | 2 | 0.053% | 0.193% | — | 2 / 269 |
| Non-overlapping grid only (all waves) | 2,561 | 1 | 0.039% | 0.221% | — | 1 / 269 |
| Expansion 2 only (new, non-overlapping) | 1,802 | 1 | 0.055% | 0.314% | — | 1 / 174 |

*Windows on the 50%-stride grid overlap, and all windows share parent documents, so the Wilson and rule-of-three bounds treat windows as independent trials and are descriptive, not a population estimate. The last column counts documents with at least one flip. In expansion 2, 1,580 of 1,802 windows come from documents whose full text was not scanned; all of them scored below 75%.*

### Mid-sentence truncation

Both flips end in the middle of a sentence, and in both cases the flag disappears when that dangling fragment is removed:

| Flip | Window | Ends with | AI (window) | Sentence-trimmed control | AI (control) | Parent AI |
| --- | --- | --- | ---: | --- | ---: | ---: |
| First wave | 300 words | an unfinished clause | 100% | 284 words, cut at the last full stop | 0.17% | 0.084% |
| Expansion 2 | 300 words | “… The possibility to” | 100% | 297 words, cut at the last full stop | 3.4% | 0.0048% |

The same pattern holds across the score tail. All 16 study windows that scored at least 5% AI end mid-sentence, as do all 8 at 10% or more. Of the 154 windows that happen to end at a sentence boundary, 1 reached 1% AI and none reached 10%. Within this study that comparison is weak, because only 3.9% of fixed windows end at a sentence boundary: 16 of 16 mid-sentence endings is roughly what chance alone would give (about 15.4 expected). The paired controls are the stronger evidence.

A separate exploratory scan on the same account, outside this study's denominators, points the same way. It covered other public pre-2020 sources in 11 genres and is logged in the project's false-positive-hunt workspace. There, 0 of 821 sentence-aligned passages of 300–473 words reached 50% AI (maximum 28%). Every fixed 300-word window that reached 75% ended mid-sentence. In one journal article, the window ending on a full sentence scored 0.4%. Adding the next two words (“It was”) raised it to 64%, and extending the window to “… It was managed with no” raised it to 100%. GPTZero's own list of known cases mentions passages “clipped mid-clause”.

Literary criticism had both flips, and both came from the same journal. Of that journal's 11 articles in the study (416 windows), 2 had a flip. Expansion 2 added 10 articles from it, and one of them flipped, so the first flip was not a one-off at the document level. But both are the same truncation case.

![Figure 1. Complementary cumulative distribution of excerpt AI probabilities by window length](images/fig1-excerpt-ai-ccdf.png)

**Figure 1.** Complementary cumulative distribution of excerpt AI probabilities, by window length (log–log scale). Each curve is the share of excerpts scoring at least as high as the value on the horizontal axis. Dashed lines mark 1% AI, 10% AI and the 75% flip threshold. Of 3,935 study excerpts, 49 (1.25%) scored at least 1% AI, 8 (0.20%) at least 10%, and 2 (0.05%) at least 75%. The marked points are the two flips, both 300-word windows ending mid-sentence.

![Figure 2. Complementary cumulative distribution of the absolute AI-score shift between excerpt and parent, by window length](images/fig2-score-shift-ccdf.png)

**Figure 2.** Complementary cumulative distribution of the absolute AI-score shift between each excerpt and its parent document, in percentage points, by window length (2,355 excerpts whose parent was scanned). Shorter windows have a heavier right tail. For 300-, 500- and 750-word windows, the median absolute shifts were 0.00166, 0.00045 and 0.00043 percentage points, the 95th percentiles 0.183, 0.091 and 0.082, and the maxima 100, 8.55 and 5.08.

![Figure 3. Complementary cumulative distribution of excerpt AI probabilities by how the window ends](images/fig3-ending-ccdf.png)

**Figure 3.** Complementary cumulative distribution of excerpt AI probabilities, split by whether the window's last word ends a sentence. All lengths are pooled (log–log scale). Of the 154 windows ending at a sentence boundary, none reached 10% AI. Of the 3,781 ending mid-sentence, 8 reached 10% and 2 reached 75%. The sentence-boundary curve rests on few windows; see the text for the paired controls.

Scores were otherwise concentrated far below the threshold. Excerpt scores rose above their parent's more often than they fell. GPTZero returned `mixed` for 0 of 3,935 study windows and 0 of 113 scanned study parents.

### Paired follow-up: completing the sentence

**Table 2.** Windows at or above 75% AI by how the window ends, with the paired comparison. Cells are events/windows (rate; Wilson 95% interval). The full table, the 50% and 10% thresholds, and the by-frame breakdown are in `followup_tables.md`.

| Sample | Mid-sentence ≥75% | Sentence-trimmed ≥75% | Sentence-extended ≥75% | Exact McNemar p, mid vs trimmed / vs extended | Mid-sentence events still ≥75% after trim / extend |
| --- | --- | --- | --- | --- | --- |
| Score-blind sample (S+N) | 1/462 (0.22%; 0.04%–1.22%) | 0/462 (0.00%; 0.00%–0.82%) | 0/462 (0.00%; 0.00%–0.82%) | 1 / 1 | 0/1 / 0/1 |
| Tail census T (mid ≥5% AI; score-selected) | 8/38 (21.05%; 11.07%–36.35%) | 0/38 (0.00%; 0.00%–9.18%) | 0/37 (0.00%; 0.00%–9.41%) | 0.008 / 0.016 | 0/8 / 0/7 |
| T without the Lehman controls | 7/32 (21.88%; 11.02%–38.75%) | 0/32 (0.00%; 0.00%–10.72%) | 0/31 (0.00%; 0.00%–11.03%) | 0.016 / 0.031 | 0/7 / 0/6 |
| 500-word check | 0/16 (0.00%; 0.00%–19.36%) | 0/16 (0.00%; 0.00%–19.36%) | — | 1 / — | 0/0 / — |
| All pairs pooled (sensitivity) | 9/516 (1.74%; 0.92%–3.28%) | 0/516 (0.00%; 0.00%–0.74%) | 0/499 (0.00%; 0.00%–0.76%) | 0.004 / 0.008 | 0/9 / 0/8 |

*Event: AI probability at or above 0.75 with a class other than `mixed`. The McNemar test is exact and uses only the pairs that disagree. T and the pooled row select windows because they already scored high when cut mid-sentence, so their rates describe those windows, not the population.*

**Score-blind sample.** Of 462 windows, 1 scored 75% or more cut mid-sentence (0.22%, Wilson 0.04%–1.22%); a second reached 57%. Neither completed version of any window reached 75%: 0 of 462 trimmed and 0 of 462 extended (upper bound 0.82% each). The highest completed-sentence scores in this sample were 6.6% (trimmed) and 8.3% (extended), both for the one window that was at 100% mid-sentence. With one mid-sentence event the paired test has nothing to work with (*p* = 1). The paired score shift does. The mid-sentence window scored higher than its trimmed version in 405 of 462 pairs (87.7%) and higher than its extended version in 418 (90.5%) (exact sign tests, *p* = 1.0e-65 and 1.5e-77). The median ratio was 5.9 (trimmed) and 7.6 (extended), and 13 windows (2.8%) were at 1% AI or more cut mid-sentence against 2 (0.43%) in each completed version. The absolute shift is small for most windows (median 0.002 percentage points); nearly all of the movement sits in the right tail.

**Tail census.** Of the 38 windows already at 5% AI or more, 8 scored 75% or more cut mid-sentence. All 8 fell below 75% when trimmed (0/38, upper bound 9.2%) and below 75% when extended (0/37, upper bound 9.4%; one window has no later sentence end in its source). All 8 pairs disagree in the same direction, so the exact McNemar *p* is 0.0078 for trimming and 0.0156 for extending (7 pairs). Excluding the six Lehman control windows, 7 of 32 windows were at 75% or more cut mid-sentence and 0 after completion (*p* = 0.016 trimmed, 0.031 extended). At the 10% threshold, 25 of 38 windows were affected cut mid-sentence against 5 trimmed and 5 extended (*p* = 1.9e-6 and 3.8e-6). The 9 windows at 75% or more, across both samples, come from 6 documents: two literary-criticism articles from one journal, two philosophy-encyclopedia entries, one anglophone journal article (3 overlapping windows) and the Lehman Q2 2008 release. Among the seven non-control windows at 75% or more, the highest completed-sentence scores were 23% (trimmed) and 17% (extended). The 500-word check (16 pairs) had no events and shifts near zero (maximum 4e-5).

The Lehman controls did not follow the same pattern. The Q2 2008 window that scored 100% cut mid-sentence scored 64% trimmed and 42% extended, and a Q2 2007 window moved the other way, from 26% mid-sentence to 65% trimmed and 55% extended. Neither crossed 75%, but completing the sentence did not clear them. These are financial-release boilerplate and stay out of the claim.

![Figure 4. Paired mid-sentence and completed-sentence AI probabilities, and the score-blind distribution](images/fig4-paired-endings.png)

**Figure 4.** (a, b) Each point is one window: its AI probability cut mid-sentence (horizontal axis) against the same window trimmed to its last full sentence (a) or extended to the next sentence end (b), on log–log axes. Points below the diagonal scored lower once the sentence was completed. Dashed lines mark the 75% threshold. Blue circles are the 462-window score-blind sample, green squares the 500-word check, orange triangles the 32 non-control tail-census windows, and purple diamonds the six Lehman control windows. Mid-sentence scores for the blind sample are reused from earlier logs. (c) Complementary cumulative distribution of AI probability in the score-blind sample for the three conditions. The mid-sentence curve lies to the right of both completed-sentence curves across its range; only the mid-sentence curve reaches the 75% line.

### Same-size mid-sentence control

If a similar-size edit were enough to take a 75% score below the threshold, the new mid-sentence cuts should have fallen like the completed-sentence versions. They did not.

**Table 3.** Same-size mid-sentence controls for the 9 windows that scored 75% or more cut mid-sentence. Cells are events/windows (rate; Wilson 95% interval). The per-window scores are in `followup_tables.md`.

| Condition | ≥75% AI |
| --- | --- |
| Original mid-sentence window | 9/9 (100%; 70.1%–100%) |
| Same-size mid-sentence, shorter | 5/9 (55.6%; 26.7%–81.1%) |
| Sentence-trimmed (same length) | 0/9 (0.00%; 0.00%–29.9%) |
| Same-size mid-sentence, longer | 4/9 (44.4%; 18.9%–73.3%) |
| Sentence-extended (same length) | 0/8 (0.00%; 0.00%–32.4%) |

The exact McNemar test on the 75% event is not informative at this sample size (*p* = 0.0625 shorter, 0.25 longer). The scores are. The mid-sentence control scored higher than the completed-sentence window of the same length in all 9 shorter pairs and all 8 longer pairs (exact sign tests, *p* = 0.0039 and 0.0078). The median ratio was 15 (shorter) and 14 (longer). 6 of the 9 windows stayed at or above 75% in at least one mid-sentence control; 3 fell below 75% in both, but even those three remained above their completed-sentence scores (highest completed-sentence scores among them: 12% trimmed and 17% extended). Two longer controls could not keep the same last word and fell to 0.82% and 5.9%; the preferred same-end longer controls still scored higher than the extended version in all 6 comparable pairs. The Lehman Q2 2008 control stayed at 100% on both mid-sentence controls and at 64% trimmed and 42% extended, so a length-matched mid-sentence cut did not move it, while completing the sentence did.

![Figure 5. Same-size mid-sentence controls versus completed-sentence scores for the 9 windows at or above 75% AI mid-sentence](images/fig5-midctrl.png)

**Figure 5.** Each row is one of the 9 windows that scored 75% or more cut mid-sentence. The open vermillion circle is that original score (drawn slightly above the row so it is not hidden when the control is also at 100%). The orange square is a same-size cut that still ends mid-sentence; the triangle is the completed-sentence window of that same length, trimmed in (a) and extended in (b). Open orange squares mark the two longer controls that could not keep the same last word. The dashed line is the 75% threshold. The shaded row is the Lehman Q2 2008 control. One window has no later sentence end (labelled “no ext”).


### Lehman controls

All three full releases returned `human`. The only control flip was from Q2 2008 on the 300-word half-stride grid, words 751–1,050. GPTZero returned `ai` with an AI probability of 1.0.

| Release | Full-document class | Full-document AI probability | Flips / eligible windows |
| --- | --- | ---: | ---: |
| Q1 2007 | Human | 0.7967% | 0 / 20 |
| Q2 2007 | Human | 4.5830% | 0 / 21 |
| Q2 2008 | Human | 1.7886% | 1 / 27 |

The fixed grid found the same kind of full-document-to-excerpt flip in Q2 2008. The Q2 2007 grid produced zero flips. Panthi selected excerpt boundaries by score and used different lengths for the flagged passages, so this scan compares the behavior under a different protocol. The Lehman releases are controls and are excluded from claim consideration. [Panthi’s writeup](https://spanthi.com/blog/gptzero-human-writing/)

## Limitations

The 269 study documents were selected for genre, provenance and length under credit caps. They are not a random sample of pre-2020 English prose. Each domain comes from one or two fixed sampling frames (UK Hansard and the US Congressional Record; OpenEdition journals; Nobel lectures; H-Net; the Carnegie Endowment archive). Expansion 2 dropped six Carnegie pages: five credited a non-English original and one duplicated a first-wave item. The study tested one model version.

The extraction recipes select the page body and omit navigation, page markers, notes and editorial inserts. Those boundaries and the choice of whitespace-delimited windows affect which passages the scanner sees. They also determine where windows end, which turned out to matter. The sentence-boundary tag is a punctuation heuristic. It treats abbreviations such as “Mr.” as sentence ends and misses sentences ending in a colon or in closing punctuation it does not list.

Expansion 2 did not scan most of its parent documents. Its windows enter the denominator as non-flips because none reached 75%. That assumes each window's verdict is what matters for a flip, which holds under the flip definition, but those windows do not contribute to the score-shift analysis (Figure 2).

With 0, 1 or 2 flips, the defensible claim is an upper bound, not a precise estimate. Under the rule of three, zero events in *n* trials give a 95% upper bound of 3/*n*, so a bound below 0.1% needs *n* ≥ 3,000. The Wilson upper bound needs *n* ≥ 3,838 with no flips, *n* ≥ 5,662 with one, and *n* ≥ 7,289 with two. The expansion aimed for about 3,838 new non-overlapping windows, but under a 925,000-credit cap a three-length non-overlapping grid buys about 1,800–2,000 new windows. Even a 300-word-only grid would cap near 3,100. Expansion 2 delivered 1,802 new windows with one flip (upper bound 0.314%). The combined study has 3,935 eligible windows with two flips (upper bound 0.185%). These calculations treat windows as independent. Windows cluster within documents and partly overlap, so the effective number of trials is smaller.

Before the follow-up, the truncation result rested on two paired controls in this study and on an exploratory scan outside it. The follow-up is the dedicated test: the same spans with and without a dangling fragment, across documents chosen in advance. Its weaknesses follow.

The follow-up has four weaknesses. First, the size-matched mid-sentence control covers only the 9 windows already at 75% or more, all of them at 100%, so it tests the mechanism on the flagged tail and cannot speak to the 461 unflagged windows in the score-blind sample. Two of the nine longer controls could not keep the same last word, because the original window starts at the beginning of its source; those two fell to 0.82% and 5.9%. A same-size mid-sentence edit can still lower a score: 4 of 9 shorter and 5 of 9 longer controls fell below 75%. Ending mid-sentence is not enough to keep a flag. What the control does show is that completing the sentence dropped every one of these nine windows further than a length-matched mid-sentence cut. Earlier exploratory scans of one journal article had already shown that shifting a window's start by 5 or 10 words, while still ending mid-sentence, moved a 100% score to 28% and 6.6%. Second, T selects windows because their mid-sentence score was high, so its drop is partly what selection predicts when a score is sensitive to small edits; the blind sample is the unselected evidence, and it has only one 75% event. Third, 243 of the 462 blind pairs come from genres collected for the earlier false-positive hunt, whose goal was text from 2020 or earlier, not 2019 or earlier: 20 of the 462 pairs come from documents dated 2020 or 2021, and 39 from undated pages (mostly philosophy-encyclopedia entries from snapshots before 2021). The blind sample's mid-sentence rate (0.22%) is higher than the study's (0.053%) and should not be read as a population rate. Fourth, the sentence-end rule is a punctuation heuristic, and the Lehman controls show that completing a sentence did not always lower the score.

## Credits

The first wave and expansion 1 used 1,094,652 credits of logged prediction words, with usage-stats showing 1,098,752 used, before the account was reset to a new 2,000,000-credit sponsored allocation on 4 December 2026. Expansion 2 ran under a hard cap of 925,000 credits, counting only this study's own requests, because a false-positive hunt and a reference job ran on the same account. Its logged successful requests total **839,972 credits** (1,823 predictions), broken down as follows:

| Requests | Credits |
| --- | ---: |
| Windows | 797,450 |
| Stratified full-document subsample | 32,911 |
| Conditional parent scan | 4,507 |
| Fresh verifier rescan | 4,807 |
| Sentence-trimmed control | 297 |

One window request returned HTTP 502 and was later completed. If that first attempt was billed, spend rises by at most 300–750 credits. Because the account is shared, usage-stats before and after the scan (2,000,000 then 619,079 credits left, 14:21–15:46 Asia/Kuala_Lumpur) include the other jobs and do not isolate this study.

The follow-up (4 December 2026) ran under a hard cap of 280,000 credits and an account floor of 100,000. Its ledger, which counts every request attempt including one that failed, totals **269,204 credits**. The 877 successful predictions total **268,890 credits** (score-blind S 220,098; tail census 23,785; 500-word check 7,747; new genres N 17,260), matching the drop in the usage-stats balance (501,216 to 232,326 credits left). The one HTTP 502 (314 words) was retried and does not appear to have been billed. That left 10,796 credits under the cap and 132,326 above the floor. A planned 350-pair sample would have cost 222,364 credits because 162 of its trimmed or extended passages already had identical logged scans; the score-blind sample was raised to 438 pairs to use the approved cap.

The size-matched mid-sentence control (same day, 21:25–21:26 Asia/Kuala_Lumpur) ran under a hard cap of 6,000 credits and the same 100,000-credit account floor. Its ledger and its 18 successful predictions both total **5,470 credits**, matching the drop in the usage-stats balance (232,326 to 226,856 credits left). That left 530 credits under the cap and 126,856 above the floor. There were no failed attempts and no reused passages.

## Reproducibility

From the project root, install Matplotlib in a local environment and run `research/run_analysis.sh`. It runs `research/analysis.py` with every study run directory and the three corpus manifests, and it needs the source texts in `research/texts` and `research/texts2`, which it uses for the sentence-boundary tags. The script regenerates the stats, tables and figures without credentials or network access.

To rebuild the source texts, install Beautiful Soup and run `python3 research/extract.py` for the first wave and `python3 research/extract_expansion.py --csv <manifest> --texts-dir <dir>` for each expansion. Each extractor checks text hashes against its CSV. To inspect a scan plan without calling the API, run `python3 research/scan.py --dry-run` with the same `--csv`, `--texts-dir`, `--schemes` and `--full-docs` options as the live run (see `METHODOLOGY_EXPANSION2.md`). For an authorized live rerun, set `GPTZERO_API_KEY` in the environment. The scanner accepts `--max-credits`, `--min-credits-left` and `--resume`, which skips any prediction already logged with HTTP 200.

## Reproducibility note for readers

The tables and figures in this post are generated from the logged API responses in the repository. From the repository root, after rebuilding the source texts as the README describes:

```sh
PYTHON=.analysis-venv/bin/python research/run_analysis.sh
python3 research/followup/analyze.py
.analysis-venv/bin/python research/followup/make_outputs.py
python3 research/followup/analyze_midctrl.py
.analysis-venv/bin/python research/followup/make_midctrl.py
```

These commands need no API key and make no GPTZero requests. The scan logs in the repository have the submitted passage text removed; scores, classes, model versions and input hashes are unchanged. Code is MIT licensed. This note, the methodology, tables, charts, manifests and sanitized logs are CC BY 4.0.

## Data and code availability

The data and code for this note are in the GitHub repository [kyzer1023/gptzero-excerpt-vs-document-2026](https://github.com/kyzer1023/gptzero-excerpt-vs-document-2026). The bundle includes the manifests, selection scripts, extractors, scanner, analysis code, figures, and scan logs with the submitted text fields removed. `analysis_stats.json` has the unrounded scores, denominators and intervals. `analysis_tables.md` gives the publication flip-rate table and the domain, scheme, length, wave and sentence-ending breakdowns.

The follow-up scripts are in `research/followup/`. `build_plan.py` is the dry run: it rebuilds every passage, checks hashes against the original scan logs, and prints the exact credit total without calling the API. `run_scan.py` is the live scanner; it checks each passage hash again, writes a ledger line before each request, skips any text already logged with HTTP 200, and stops at the cap or the balance floor. `analyze.py` and `make_outputs.py` compute the pairs, statistics, `followup_tables.md` and Figure 4 from the logs, with no credentials or network access. `build_midctrl_plan.py`, `run_midctrl.py`, `analyze_midctrl.py` and `make_midctrl.py` do the same for the size-matched mid-sentence control (Table 3, Figure 5). The plans, ledgers, pair tables and statistics are in `followup/` with the scan logs (passage text removed).

## References

Adam, G. A., Cui, A., Thomas, E., Napier, E., Shmatko, N., Gao, Y., Chen, Z., Schnell, J., Tian, J. J., Dronavalli, A., Tian, E., and Lee, D. (2026). GPTZero: Robust Detection of LLM-Generated Texts. arXiv:2602.13042. https://arxiv.org/abs/2602.13042