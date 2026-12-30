# Follow-up scan plan: sentence-boundary pairs

Planning record only. No prediction credits have been spent on this plan. One `GET /v3/usage-stats` was made to read the live balance. Model under test: GPTZero 5.0b, `modelVersion` `2026-11-04-base`. Cost is one credit per submitted word. Nothing in this plan is a bounty submission.

**Live balance (4 December 2026, 20:18 Asia/Kuala_Lumpur):** 501,216 credits left (usage log `scans/20261204T121852Z-usage-679259c1/`). The account is shared with earlier study waves and the paused false-positive hunt.

**Account rules for every option below.** Hard cap on this follow-up’s own logged HTTP 200 prediction words. Account safety floor `--min-credits-left 100000`. Maximum spendable above that floor: 401,216 credits. Leave a cash reserve inside the cap for retries, conditional parent scans, and verifier rescans. Use `--resume` and skip any request whose submitted text hash is already logged with HTTP 200, so already-scored mid-sentence windows and the two existing trim controls are not billed again.

## Hypothesis

GPTZero 5.0b is stable on pre-2020 human-written English: scores at or above 75% AI arise from fixed-length windows that end mid-sentence, not from the authors’ prose. Completing the same window to a sentence boundary — by trimming back to the last full sentence, or by extending forward to the next full sentence — should bring those scores below 75%.

The existing study supports this only weakly as a rate comparison. Both study flips are 300-word mid-sentence windows; their sentence-trimmed controls score 0.17% and 3.4% AI. But only 154 of 3,935 study windows happen to end on a sentence, so the within-study sentence-complete group is underpowered (0/154 at 75%, Wilson 95% upper bound 2.43%). This follow-up makes that comparison paired and large enough to be informative.

## Design

For each selected mid-sentence window, form a **pair** (or a **trio**, under the recommended and larger options):

| Condition | How the text is cut | Billing if the mid-sentence window is already logged |
| --- | --- | --- |
| Mid-sentence (fixed length) | The existing 300-, 500- or 750-word window, ending mid-sentence | 0 (reuse the log) |
| Sentence-trimmed | The same start, cut back to the last token that ends a sentence | About 285 / 485 / 735 credits at those lengths |
| Sentence-extended (optional, default in the recommended and larger options) | The same start, continued to the first sentence-ending token at or after the window’s end | About 316 credits for a 300-word window |

The mid-sentence member is the already-logged window wherever one exists. The trimmed and extended members are new labelled methodology controls, not study passages in the original flip-rate table. A window is eligible only if it currently ends mid-sentence, contains at least one sentence-ending token, drops at most 50 words when trimmed, and stays in band after the cut (trimmed length at least 250, 450 or 700 words for 300-, 500- and 750-word windows). Extended windows that would run off the end of the document are dropped from the extend comparison only. The sentence-ending rule is the same punctuation heuristic already used in `research/analysis.py` (`SENTENCE_END`).

Already-logged windows are selected as unique spans `(source_id, start_word, size)`, so a span logged on both the non-overlapping and half-stride grids is billed once. Selection is deterministic: first-fit of a per-domain quota in `sha256(source_id, start, size)` order, fixed before scanning. New windows, when needed, take the first eligible non-overlapping 300-word mid-sentence span in that same hash order.

Do not alter any word inside a span. Do not mix this follow-up’s denominators with the original 3,935-window flip table; report it as a new paired analysis. The hunt’s 821 sentence-aligned passages remain a cited exploratory result and are not added to the primary paired denominator (they were not paired to a mid-sentence cut of the same start).

Any window that scores at or above 75% AI in any condition, and whose parent has not already been scanned, gets a conditional parent scan so a flip can be defined. Every new 75% hit is verified before it counts: a fresh rescan of all members of that pair or trio, plus publication or delivery-date proof. No submissions.

## Statistics

Pre-register the following. Intervals are Wilson 95% intervals. The binary event is AI probability ≥ 0.75 with a returned class other than `mixed`.

**Primary rate comparison.** For each condition *C* ∈ {mid-sentence, sentence-trimmed}, and also sentence-extended when that condition is funded:

- *n_C* = number of eligible windows scanned in that condition in the **score-blind sample** (strata S and N below)
- *k_C* = number of those windows with the 75% event
- Rate *k_C* / *n_C* with a Wilson 95% interval

**Primary paired comparison.** On the same score-blind sample, and separately on the tail census (stratum T), form the 2×2 table of (mid-sentence event) versus (trimmed event), and the same table versus the extended event when funded. Report:

- Counts of concordant and discordant pairs
- An exact McNemar test (binomial test on discordant pairs)
- Among windows with a mid-sentence event, the share that still have the event after trimming (and after extending), with a Wilson interval

**Secondary, pre-specified.** The same rates, pairs and intervals at the 10% and 50% AI thresholds; the distribution of signed score shifts (mid − trimmed, mid − extended): median, 95th percentile, and the share with mid > trimmed; breakdowns by domain and by window length. A sensitivity analysis may add stratum T to the rate denominator; that figure is labelled as score-selected and is not the primary rate.

## Sample construction

Three strata, assembled in this order so the rate sample is not chosen by looking at scores:

1. **Stratum S (cheap paired rescans).** Hash-stratified sample of already-logged eligible mid-sentence windows, drawn from the six study domains and from the hunt domains that already have fixed-length mid-sentence logs. Mid-sentence scores are reused; only the trimmed member, and the extended member when funded, is billed.
2. **Stratum N (new kinds of writing).** New 300-word mid-sentence windows from hunt corpora that so far have sentence-aligned scans only, so a mid-sentence member must be billed as well. Three documents per domain in the recommended option (see budgets).
3. **Stratum T (tail census).** Every unique already-logged eligible mid-sentence window with mid-sentence AI ≥ 0.05 in the study, the hunt, or the labelled Lehman controls, if it is not already in S. Both the trim and the extend are funded in every budget option. Lehman windows stay labelled controls and stay out of the study rate denominator. This stratum is the mechanism test: it is where mid-sentence 75% events actually sit. A score-blind sample of a few hundred windows is expected to contain well under one new 75% event at the study’s mid-sentence rate (2/3,781), so without T the paired test would likely have nothing to pair.

**Reusable pool (eligible unique mid-sentence spans already logged).** Mean costs below are empirical, from the source texts, and are the planning unit costs.

| Frame | Eligible 300-word mid-sentence windows | Mean trim credits | Mean extend credits |
| --- | ---: | ---: | ---: |
| Literary criticism | 440 | 283 | 318 |
| H-Net book reviews | 253 | 284 | 315 |
| Congressional Record | 227 | 286 | 316 |
| Hansard | 220 | 285 | 317 |
| Nobel lectures | 219 | 286 | 314 |
| Carnegie commentary | 210 | 288 | 315 |
| Encyclopedic (IEP / SEP / state) | 171 | 287 | 314 |
| OpenEdition anglophone (not the study's literary-criticism journal set) | 134 | 282 | 319 |
| Grant abstracts | 108 | 285 | 318 |
| IEP entries | 106 | 285 | 315 |
| Museum catalogues and guides | 84 | 288 | 316 |
| Travel and corporate pages | 26 | 287 | 316 |
| Older web copy | 13 | 288 | 308 |
| **Total cheap 300-word pool** | **2,211** | **285** | **316** |

The study pool also has 867 eligible 500-word and 520 eligible 750-word mid-sentence spans (mean trim 485 and 735). Those are used only in a small secondary length check, and in T when a high-scoring window happens to be longer than 300 words.

**New-genre frames for stratum N** (aligned scans exist; fixed mid-sentence windows mostly do not): university CSR narratives, official government reports, international-organisation prose, international press, non-native academic English, university press releases, technical standards (RFC / W3C / style guides), and student writing. All of these documents are already on the box, pre-2020, and hash-verified.

The two study trim controls already logged (litcrit-A at 284 words, litcrit-B at 297 words) are reused, not rebilled. Skip any other trim or extend whose text hash is already in the logs (a few hunt truncation probes).

## Power

With zero events, a Wilson 95% upper bound of 1.00% needs *n* = 381; 0.75% needs 509; 0.50% needs 765; 0.30% needs 1,277; 0.10% needs 3,838. With one event those figures become 563, 752, 1,130, 1,885 and 5,662. Today’s accidental sentence-ending group is *n* = 154, upper bound 2.43%.

A trim-only 300-word rescan costs about 285 credits. A trim-and-extend rescan of an already-logged 300-word window costs about 601 credits. A new 300-word trio (mid + trim + extend) costs about 901 credits. Under the 401,216-credit ceiling, trim-and-extend cannot reach the 765 pairs that would put a 0-event upper bound at 0.50% (765 × 601 = 459,765, over the ceiling). It can put both the trimmed and the extended conditions near a 1% 0-event bound, which is a clear improvement on 2.43%. A trim-only design could go tighter on the trimmed condition alone, but would leave the extend comparison only on the tail. The budgets below choose among those trade-offs.

The paired test on known 75% hits does not need a large *n*. If every mid-sentence 75% event in T (two study flips, one labelled Lehman flip, and the handful of hunt hits, after unique-span collapsing) disappears when the sentence is completed, the exact binomial test on discordant pairs is already decisive for those cases. The rate sample is what bounds how often a *completed* sentence reaches 75%.

## Budget options

Unit costs used in the arithmetic: 285 (300-word trim), 316 (300-word extend), 601 (both, mid already logged), 901 (new 300-word trio), 485 (500-word trim), 735 (750-word trim). T is costed at 30,000 in every option, covering trim and extend for the unique mid-sentence spans already at or above 5% AI (14 study, 22 hunt, 6 Lehman) after subtracting the two already-logged study trims; actual T spend will be slightly lower if more of those trims are already in the hunt logs.

### Smaller option — hard cap 150,000 credits

Trim-only on the rate sample; extend only on the tail. This is the cheapest way to push the sentence-complete 0-event upper bound to about 1%.

| Item | *n* | Credits |
| --- | ---: | ---: |
| T: trim + extend, all unique mid-sentence windows with AI ≥ 0.05 | ~42 spans | 30,000 |
| S: 300-word trim of already-logged mid-sentence windows, quota-balanced across the 13 frames above | 373 | 106,305 |
| N: new 300-word trios, one in each of the eight aligned-only domains | 8 | 7,208 |
| Reserve (retries, conditional parents, verifier rescans) | — | 6,487 |
| **Hard cap** | | **150,000** |

Score-blind sentence-trimmed *n* = 373 + 8 = 381. If those yield zero 75% events, the Wilson upper bound is 1.00%. The extend comparison is funded only for T. Secondary length variation is not funded except where T already includes a longer high-scoring window. Account left after a full spend: about 351,000, of which 100,000 is the floor.

### Recommended option — hard cap 280,000 credits

Trim and extend on every window in the rate sample, so the main claim is tested with a control that *completes* the sentence without shortening it. A short 500-word trim series checks that the pattern is not special to 300-word cuts.

| Item | *n* | Credits |
| --- | ---: | ---: |
| T: trim + extend, all unique mid-sentence windows with AI ≥ 0.05 | ~42 spans | 30,000 |
| S: 300-word trim + extend, quota-balanced across the 13 frames (web copy and travel caps at their pool sizes of 13 and 26; leftover quota goes to the larger frames) | 350 | 210,350 |
| N: new 300-word trios, three in each of the eight aligned-only domains | 24 | 21,624 |
| Secondary: 500-word trim of already-logged mid-sentence windows, two per study domain plus a small hunt remainder | 16 | 7,760 |
| Reserve (retries, conditional parents, verifier rescans) | — | 10,266 |
| **Hard cap** | | **280,000** |

Score-blind *n* = 350 + 24 = 374 in both the trimmed and the extended conditions. If both yield zero 75% events, each Wilson upper bound is about 1.02%. A sensitivity that adds T’s 300-word members moves *n* near 400 (upper bound about 0.95%). Mid-sentence members of S are reused at no cost; N bills all three members. Account left after a full spend: about 221,000, of which 100,000 is the floor, leaving about 121,000 for a later revision scan or verifier surprise before 31 December.

### Larger option — hard cap 390,000 credits

The same paired design, closer to the spendable ceiling, for tighter bounds on both conditions. Still 11,216 credits under the 401,216 maximum, so the 100,000 floor is not kissed.

| Item | *n* | Credits |
| --- | ---: | ---: |
| T: trim + extend, all unique mid-sentence windows with AI ≥ 0.05 | ~42 spans | 30,000 |
| S: 300-word trim + extend, quota-balanced across the 13 frames | 500 | 300,500 |
| N: new 300-word trios, five in each of the eight aligned-only domains | 40 | 36,040 |
| Secondary: 500-word trim of already-logged mid-sentence windows | 20 | 9,700 |
| Secondary: 750-word trim of already-logged mid-sentence windows | 8 | 5,880 |
| Reserve (retries, conditional parents, verifier rescans) | — | 7,880 |
| **Hard cap** | | **390,000** |

Score-blind *n* = 500 + 40 = 540 in both the trimmed and the extended conditions. If both yield zero 75% events, each Wilson upper bound is about 0.71% (0.99% if one event occurs). Account left after a full spend: about 111,000, only 11,000 above the floor.

A trim-only variant of this cap could buy about 1,100 score-blind 300-word trims (0-event upper bound about 0.33%) but would fund extend only on T. Use that variant only if the tighter trimmed-rate bound is preferred to a balanced extend control. It is not the recommended reading of this option.

## Recommendation

Use the **280,000-credit** option.

The paper’s claim is about completing a sentence, not about making a window shorter. The smaller option can tighten the trimmed-condition bound to 1%, but it leaves the extend comparison only on the tail, so a critic can still say the flag disappeared because the passage got shorter. The recommended option puts about 374 pre-registered windows through both controls, which is enough to bring each 0-event upper bound to about 1%, and it still spends the tail census on the known high scores. The larger option is statistically nicer (540 pairs, upper bound about 0.71%) but spends almost everything above the floor, leaving little room for a failed request that was billed, a verifier batch, or a small clean-up run while the draft is in review. Mid-December is the writeup target, not 31 December itself.

## What this adds to the draft

- **Table 2.** Flip-or-75% rates by condition (mid-sentence, trimmed, extended) with Wilson intervals; the two 2×2 paired tables; McNemar / exact *p*-values; the share of mid-sentence 75% hits that survive each control; domain and length rows. Stratum T is shown as a separate mechanism block.
- **Figure 4.** A paired scatter (or two panels) of mid-sentence AI versus trimmed AI and versus extended AI, with the diagonal and the 75% reference lines drawn, and the known tail points marked. A companion CCDF by condition, in the same style as Figure 3, can sit beside it. Captions state *n*, the 75% counts, and that mid-sentence scores for stratum S are reused from existing logs.

The original Table 1 and Figures 1–3 stay the study’s main flip-rate results. This follow-up is a new subsection under Results, with a sentence in Limitations that the sentence-ending rule is still a punctuation heuristic and that hunt documents are an out-of-sample genre panel, reported pooled and separately from the original six domains. The two literary-criticism articles behind the study flips are named only by the neutral ids litcrit-A and litcrit-B.

## Timeline (Asia/Kuala_Lumpur)

All of this finishes well before 31 December. Scanning is short; the writeup is the long pole.

| Date | Work |
| --- | --- |
| 4–5 December | This plan, locked after owner review of the three caps |
| 5–6 December | Implement a resumable paired scanner (eligibility, hash selection, `--max-credits`, `--min-credits-left 100000`, `--resume`) and a dry run that prints the exact selected spans and the exact planned credit total. No live predictions until the dry-run total is at or under the chosen cap |
| 7–8 December | Live scan in one session; usage-stats at start and end; conditional parents as needed |
| Same day, if any new 75% hit appears | Fresh verifier rescan of the pair or trio, plus date proof. No submission |
| By 12 December | Analysis, Table 2, Figure 4, draft and `RESULTS.md` update |
| By 20 December | Draft freeze for owner review, leaving a week of slack before 31 December |

## Operational constraints

- Count only this follow-up’s own spend toward the hard cap. Do not treat the shared-account usage-stats drop as this study’s spend.
- `--resume` on every live call. Never rebill a hash already logged with HTTP 200.
- Requests specify `2026-11-04-base`. Log every response, including failures.
- Any T3 work uses Codex models only, with reasoning effort High at minimum. Settle each T3 thread as soon as it is finished.
- The repository stays private. Do not print or commit the API key.

## Execution record (4 December 2026, Asia/Kuala_Lumpur)

Kyzer chose the 280,000-credit option. Dry run, then live scan in the same session (20:38–20:58). Scripts: `research/followup/` (`build_plan.py`, `run_scan.py`, `analyze.py`, `make_outputs.py`). Outputs: `followup/plan.json`, `followup/LEDGER.jsonl`, `followup/followup_pairs.json`, `followup/followup_stats.json`, `research/followup_tables.md`, `research/charts/fig4-paired-endings.png`.

**Changes from the plan above, with reasons**

1. **Sample size.** The exact dry run at S = 350 cost 222,364 credits, not about 260,000, because 162 trimmed or extended passages already had identical logged scans (hunt sentence-aligned scans start at segment starts and coincide with the extended window) and mean costs were lower. S was raised to **438** pairs, which brought the dry-run total to **268,890** credits (cap minus the 10,266 reserve is 269,734). Nothing needed trimming.
2. **Sentence-end rule.** The follow-up excludes common abbreviations and initials (the hunt's rule), so a trimmed window cannot end at "Mr." or "J.". The plan said to reuse `analysis.py`'s simpler tag.
3. **S pool.** Hunt windows are limited to the systematic `probe` scans (the `refine`, `lisa150` and `iep150` scans were chosen after seeing scores) and a document contributes only non-overlapping windows. T uses `class_probabilities.ai` ≥ 0.05, the same score `analysis.py` reads, and any trimmed length of at least 200 words (none were excluded). T has **38** pairs, not about 42.
4. **N.** 24 new 300-word windows, three per domain, taken in hash order from documents already in the hunt corpora. One document per window.
5. **SEC500.** 16 study 500-word windows, trim only, as planned. No 750-word pairs were scanned (the recommended option did not fund them).

**Result against the plan.** 516 pairs scanned and scored (0 missing); 877 billed predictions, 268,890 credits; ledger 269,204 including one HTTP 502 attempt; balance 501,216 to 232,326; floor never approached. No trimmed or extended passage scored 75% or more, so no verifier rescan was triggered. Numbers are in `DRAFT.md` (Table 2, Figure 4) and `research/followup_tables.md`.

**Recommended next control.** Scan, for the 9 windows that scored 75% or more cut mid-sentence, two same-size cuts that still end mid-sentence (end moved earlier, and later, by the same number of words as the sentence-boundary cuts). That separates "completing the sentence" from "any small edit". Approved and run as recorded below.

### Size-matched mid-sentence control (4 December 2026, 21:25–21:26 Asia/Kuala_Lumpur)

Kyzer approved the extra control under a 6,000-credit cap and the 100,000-credit account floor. Dry run first, then live in the same session. Scripts: `research/followup/build_midctrl_plan.py`, `run_midctrl.py`, `analyze_midctrl.py`, `make_midctrl.py`. Outputs: `followup/midctrl_plan.json`, `followup/LEDGER_MIDCTRL.jsonl`, `followup/midctrl_pairs.json`, `followup/midctrl_stats.json`, Table 3 in `research/followup_tables.md`, `research/charts/fig5-midctrl.png`.

**Construction.** For each of the 9 mid-sentence windows at or above 75% AI:

- *alt_short:* same length as the trim, same last word as the mid-sentence window (start moved later by *n* − trim_*n*). All 9 used this rule.
- *alt_long:* same length as the extend, same last word (start moved earlier by ext_*n* − *n*), when there are enough words before the start (6 of 9).
- Fallback if the window starts at the beginning of its source (2 of 9, ficino and lisa_7016 words 1–300): the smallest start *k* ≥ 0 such that a window of the extend length ends mid-sentence (both used *k* = 1).
- Fallback if there is no later sentence end (1 of 9, lisa_7016 words 179–478): lengthen by the trim amount and keep the same last word.

Passage text was not edited; only window offsets changed. Every passage was rebuilt and its sha256, word count and mid-sentence ending were checked against the plan before any request. None of the 18 passages had an already-logged scan.

**Spend.** Planned and billed 5,470 credits (18 successful predictions, no failed attempts, no reuse). Usage-stats 232,326 to 226,856, matching the ledger. 530 under the cap; 126,856 above the floor.

**Result.** Same-size mid-sentence controls: 5/9 shorter and 4/9 longer still at or above 75% AI. Completed-sentence versions: 0/9 trimmed, 0/8 extended. Exact McNemar *p* = 0.0625 and 0.25. Exact sign test on scores: the mid-sentence control was higher than the completed-sentence window of the same length in 9/9 and 8/8 pairs (*p* = 0.0039 and 0.0078). Median ratio 15 and 14. 6 of 9 windows stayed at or above 75% in at least one mid-sentence control. No full-sentence passage reached 75%, so no verifier rescan was triggered. Numbers are in `DRAFT.md` (Table 3, Figure 5) and `research/followup_tables.md`.
