## Table 2. Windows at or above 75% AI by condition, and paired comparison

Event: AI probability ≥ 0.75 with class other than `mixed`. Cells are events/windows (rate; Wilson 95% interval). The mid-sentence member of every pair is the logged scan of the fixed-length window; trimmed and extended members are the same window cut back to its last full sentence or continued to the next sentence end.

| Sample | Mid-sentence | Sentence-trimmed | Sentence-extended |
| --- | --- | --- | --- |
| Score-blind sample S+N | 1/462 (0.22%; 0.04%–1.22%) | 0/462 (0.00%; 0.00%–0.82%) | 0/462 (0.00%; 0.00%–0.82%) |
|   of which S (reused mid scores) | 1/438 (0.23%; 0.04%–1.28%) | 0/438 (0.00%; 0.00%–0.87%) | 0/438 (0.00%; 0.00%–0.87%) |
|   of which N (new genres, all new scans) | 0/24 (0.00%; 0.00%–13.80%) | 0/24 (0.00%; 0.00%–13.80%) | 0/24 (0.00%; 0.00%–13.80%) |
|   study frames only | 0/219 (0.00%; 0.00%–1.72%) | 0/219 (0.00%; 0.00%–1.72%) | 0/219 (0.00%; 0.00%–1.72%) |
|   hunt frames only | 1/243 (0.41%; 0.07%–2.29%) | 0/243 (0.00%; 0.00%–1.56%) | 0/243 (0.00%; 0.00%–1.56%) |
| Tail census T (mid already ≥5% AI; score-selected) | 8/38 (21.05%; 11.07%–36.35%) | 0/38 (0.00%; 0.00%–9.18%) | 0/37 (0.00%; 0.00%–9.41%) |
|   T without the Lehman controls | 7/32 (21.88%; 11.02%–38.75%) | 0/32 (0.00%; 0.00%–10.72%) | 0/31 (0.00%; 0.00%–11.03%) |
| 500-word check (SEC500, trim only) | 0/16 (0.00%; 0.00%–19.36%) | 0/16 (0.00%; 0.00%–19.36%) | — |
| All pairs pooled (sensitivity; score-selected) | 9/516 (1.74%; 0.92%–3.28%) | 0/516 (0.00%; 0.00%–0.74%) | 0/499 (0.00%; 0.00%–0.76%) |

### Paired 2×2 (exact McNemar on discordant pairs)

| Sample | Comparison | Pairs | Event in both | Mid-sentence only | Other only | Neither | Exact McNemar p | Mid-sentence events still ≥75% (Wilson) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Score-blind sample S+N | mid vs trim | 462 | 0 | 1 | 0 | 461 | 1 | 0/1 (0.00%–79.35%) |
| Score-blind sample S+N | mid vs ext | 462 | 0 | 1 | 0 | 461 | 1 | 0/1 (0.00%–79.35%) |
|   of which S (reused mid scores) | mid vs trim | 438 | 0 | 1 | 0 | 437 | 1 | 0/1 (0.00%–79.35%) |
|   of which S (reused mid scores) | mid vs ext | 438 | 0 | 1 | 0 | 437 | 1 | 0/1 (0.00%–79.35%) |
|   of which N (new genres, all new scans) | mid vs trim | 24 | 0 | 0 | 0 | 24 | 1 | 0/0 |
|   of which N (new genres, all new scans) | mid vs ext | 24 | 0 | 0 | 0 | 24 | 1 | 0/0 |
|   study frames only | mid vs trim | 219 | 0 | 0 | 0 | 219 | 1 | 0/0 |
|   study frames only | mid vs ext | 219 | 0 | 0 | 0 | 219 | 1 | 0/0 |
|   hunt frames only | mid vs trim | 243 | 0 | 1 | 0 | 242 | 1 | 0/1 (0.00%–79.35%) |
|   hunt frames only | mid vs ext | 243 | 0 | 1 | 0 | 242 | 1 | 0/1 (0.00%–79.35%) |
| Tail census T (mid already ≥5% AI; score-selected) | mid vs trim | 38 | 0 | 8 | 0 | 30 | 0.008 | 0/8 (0.00%–32.44%) |
| Tail census T (mid already ≥5% AI; score-selected) | mid vs ext | 37 | 0 | 7 | 0 | 30 | 0.016 | 0/7 (0.00%–35.43%) |
|   T without the Lehman controls | mid vs trim | 32 | 0 | 7 | 0 | 25 | 0.016 | 0/7 (0.00%–35.43%) |
|   T without the Lehman controls | mid vs ext | 31 | 0 | 6 | 0 | 25 | 0.031 | 0/6 (0.00%–39.03%) |
| 500-word check (SEC500, trim only) | mid vs trim | 16 | 0 | 0 | 0 | 16 | 1 | 0/0 |
| All pairs pooled (sensitivity; score-selected) | mid vs trim | 516 | 0 | 9 | 0 | 507 | 0.004 | 0/9 (0.00%–29.91%) |
| All pairs pooled (sensitivity; score-selected) | mid vs ext | 499 | 0 | 8 | 0 | 491 | 0.008 | 0/8 (0.00%–32.44%) |

### Same comparison at the 50% AI threshold

| Sample | Mid-sentence | Sentence-trimmed | Sentence-extended |
| --- | --- | --- | --- |
| Score-blind sample S+N | 2/462 (0.43%; 0.12%–1.56%) | 0/462 (0.00%; 0.00%–0.82%) | 0/462 (0.00%; 0.00%–0.82%) |
| Tail census T (mid already ≥5% AI; score-selected) | 8/38 (21.05%; 11.07%–36.35%) | 2/38 (5.26%; 1.46%–17.29%) | 1/37 (2.70%; 0.48%–13.82%) |
| All pairs pooled (sensitivity; score-selected) | 10/516 (1.94%; 1.06%–3.53%) | 2/516 (0.39%; 0.11%–1.40%) | 1/499 (0.20%; 0.04%–1.13%) |

### Same comparison at the 10% AI threshold

| Sample | Mid-sentence | Sentence-trimmed | Sentence-extended |
| --- | --- | --- | --- |
| Score-blind sample S+N | 2/462 (0.43%; 0.12%–1.56%) | 0/462 (0.00%; 0.00%–0.82%) | 0/462 (0.00%; 0.00%–0.82%) |
| Tail census T (mid already ≥5% AI; score-selected) | 25/38 (65.79%; 49.89%–78.79%) | 5/38 (13.16%; 5.75%–27.33%) | 5/37 (13.51%; 5.91%–27.98%) |
| All pairs pooled (sensitivity; score-selected) | 27/516 (5.23%; 3.62%–7.51%) | 5/516 (0.97%; 0.41%–2.25%) | 5/499 (1.00%; 0.43%–2.32%) |

### Signed score shift (mid-sentence minus completed-sentence AI probability)

| Sample | Variant | Pairs | Median shift | 95th pct | Mid > variant | Mid < variant | Exact sign-test p |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Score-blind sample S+N | trim | 462 | 1.54e-05 | 2.03e-03 | 405 | 57 | 1.0e-65 |
| Score-blind sample S+N | ext | 462 | 1.69e-05 | 2.05e-03 | 418 | 44 | 1.5e-77 |
|   of which S (reused mid scores) | trim | 438 | 1.58e-05 | 1.87e-03 | 384 | 54 | 2.0e-62 |
|   of which S (reused mid scores) | ext | 438 | 1.69e-05 | 1.91e-03 | 396 | 42 | 2.6e-73 |
|   of which N (new genres, all new scans) | trim | 24 | 1.29e-05 | 5.63e-03 | 21 | 3 | 2.8e-04 |
|   of which N (new genres, all new scans) | ext | 24 | 1.56e-05 | 5.63e-03 | 22 | 2 | 3.6e-05 |
|   study frames only | trim | 219 | 1.26e-05 | 1.19e-03 | 192 | 27 | 7.4e-32 |
|   study frames only | ext | 219 | 1.29e-05 | 9.75e-04 | 201 | 18 | 2.7e-40 |
|   hunt frames only | trim | 243 | 2.47e-05 | 6.49e-03 | 213 | 30 | 3.5e-35 |
|   hunt frames only | ext | 243 | 2.47e-05 | 6.49e-03 | 217 | 26 | 1.1e-38 |
| Tail census T (mid already ≥5% AI; score-selected) | trim | 38 | 1.40e-01 | 9.96e-01 | 35 | 3 | 6.7e-08 |
| Tail census T (mid already ≥5% AI; score-selected) | ext | 37 | 1.31e-01 | 9.89e-01 | 34 | 3 | 1.2e-07 |
|   T without the Lehman controls | trim | 32 | 1.95e-01 | 9.96e-01 | 32 | 0 | 4.7e-10 |
|   T without the Lehman controls | ext | 31 | 1.58e-01 | 9.91e-01 | 31 | 0 | 9.3e-10 |
| 500-word check (SEC500, trim only) | trim | 16 | 7.89e-07 | 1.64e-05 | 12 | 4 | 7.7e-02 |
| All pairs pooled (sensitivity; score-selected) | trim | 516 | 1.81e-05 | 8.24e-02 | 452 | 64 | 5.9e-73 |
| All pairs pooled (sensitivity; score-selected) | ext | 499 | 2.27e-05 | 8.23e-02 | 452 | 47 | 3.6e-84 |

### Score-blind sample by genre frame (events at ≥75% / windows)

| Frame | Pairs | Mid-sentence | Trimmed | Extended | Mid ≥10% | Trimmed ≥10% | Extended ≥10% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| academic_book_review | 37 | 0 | 0 | 0 | 0 | 0 | 0 |
| congressional_record | 37 | 0 | 0 | 0 | 0 | 0 | 0 |
| csr | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| encyclopedic | 36 | 1 | 0 | 0 | 1 | 0 | 0 |
| govreports | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| grants | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| hansard_congressional | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| iep | 36 | 0 | 0 | 0 | 1 | 0 | 0 |
| intlorg | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| intlpress | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| lecture_catalogue | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| museum | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| ngo_report | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| nonnative | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| oe_anglo | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| pressrel | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| standards | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| students | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| travelcorp | 26 | 0 | 0 | 0 | 0 | 0 | 0 |
| univ_press_criticism | 37 | 0 | 0 | 0 | 0 | 0 | 0 |
| webcopy | 13 | 0 | 0 | 0 | 0 | 0 | 0 |

### Mid-sentence windows at or above 75% AI, and their completed-sentence versions

| Stratum | Frame | Window | Mid-sentence AI | Trimmed AI | Extended AI |
| --- | --- | --- | ---: | ---: | ---: |
| S | encyclopedic | iep_renaissa words 601–900 | 1.0000 | 0.0658 | 0.0827 |
| T | univ_press_criticism | litcrit-B words 3301–3600 | 1.0000 | 0.0339 | 0.0060 |
| T | univ_press_criticism | litcrit-A words 1651–1950 | 1.0000 | 0.0017 | 0.0123 |
| T | control | lehman-2008-q2 words 751–1050 | 1.0000 | 0.6444 | 0.4217 |
| T | encyclopedic | iep_renaissa words 551–850 | 1.0000 | 0.1226 | 0.1689 |
| T | iep | ficino words 1–300 | 1.0000 | 0.0031 | 0.0005 |
| T | oe_anglo | lisa_7016 words 1–300 | 1.0000 | 0.0044 | 0.0276 |
| T | oe_anglo | lisa_7016 words 179–478 | 1.0000 | 0.0773 | no later sentence end |
| T | oe_anglo | lisa_7016 words 51–350 | 1.0000 | 0.2296 | 0.0326 |

Full-sentence (trimmed or extended) passages at or above 75% AI: **0**.


## Table 3. Same-size mid-sentence controls for the 9 windows at or above 75% AI mid-sentence

Each flagged window is paired with two further cuts of the same lengths as its sentence-trimmed and sentence-extended versions, still ending mid-sentence. In 15 of 18 controls the last word is the same as the original mid-sentence window (only the start moves). Two longer controls (ficino 1–300, lisa_7016 1–300) start at the beginning of their source, so they use the smallest start that keeps the extend length and a mid-sentence end. One window has no later sentence end; its longer control is lengthened by the trim amount, still with the same last word. Event: AI probability ≥ 0.75 with class other than `mixed`.

| Condition | ≥75% AI (Wilson 95%) |
| --- | --- |
| Original mid-sentence window | 9/9 (100.00%; 70.09%–100.00%) |
| Same-size mid-sentence, shorter (alt_short) | 5/9 (55.56%; 26.67%–81.12%) |
| Sentence-trimmed (same length as alt_short) | 0/9 (0.00%; 0.00%–29.91%) |
| Same-size mid-sentence, longer (alt_long) | 4/9 (44.44%; 18.88%–73.33%) |
| Sentence-extended (same length as alt_long) | 0/8 (0.00%; 0.00%–32.44%) |

Exact McNemar on the 75% event (discordant pairs only): alt_short vs trimmed 5 vs 0 of 9, *p* = 0.0625; alt_long vs extended 3 vs 0 of 8, *p* = 0.25. Exact sign test on the raw scores: alt_short > trimmed in 9/9 (*p* = 3.91e-03); alt_long > extended in 8/8 (*p* = 7.81e-03). Median score ratio alt / completed-sentence: 15.2 (shorter) and 14.2 (longer). 6 of 9 windows stayed at or above 75% in at least one mid-sentence control; 3 fell below 75% in both.

| Window | Mid-sentence AI | Same-size mid-sentence, shorter | Sentence-trimmed | Same-size mid-sentence, longer | Sentence-extended |
| --- | ---: | ---: | ---: | ---: | ---: |
| iep_renaissa words 601–900 | 1.0000 | 1.0000 (words 610–900) | 0.0658 | 1.0000 (words 596–900) | 0.0827 |
| litcrit-B words 3301–3600 | 1.0000 | 1.0000 (words 3304–3600) | 0.0339 | 0.2310 (words 3276–3600) | 0.0060 |
| litcrit-A words 1651–1950 | 1.0000 | 0.5852 (words 1667–1950) | 0.0017 | 0.3929 (words 1635–1950) | 0.0123 |
| lehman-2008-q2 words 751–1050 (control) | 1.0000 | 1.0000 (words 758–1050) | 0.6444 | 1.0000 (words 738–1050) | 0.4217 |
| iep_renaissa words 551–850 | 1.0000 | 0.4855 (words 558–850) | 0.1226 | 0.5133 (words 510–850) | 0.1689 |
| ficino words 1–300 | 1.0000 | 0.3528 (words 23–300) | 0.0031 | 0.0082† (words 2–313) | 0.0005 |
| lisa_7016 words 1–300 | 1.0000 | 1.0000 (words 6–300) | 0.0044 | 0.0592† (words 2–337) | 0.0276 |
| lisa_7016 words 179–478 | 1.0000 | 1.0000 (words 184–478) | 0.0773 | 1.0000‡ (words 174–478) | no later sentence end |
| lisa_7016 words 51–350 | 1.0000 | 0.3962 (words 65–350) | 0.2296 | 1.0000 (words 46–350) | 0.0326 |

† Longer control could not keep the same last word (document or segment starts at the original window); fallback is the smallest start giving the extend length and a mid-sentence end.
‡ No later sentence end; longer control is lengthened by the trim amount and keeps the same last word.

Full-sentence (trimmed or extended) passages at or above 75% AI in this control: **0**. Same-size mid-sentence controls at or above 75% AI: **5 of 9** shorter and **4 of 9** longer.
