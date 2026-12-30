# Table images for the Substack post

Images are numbered in the order the tables appear in `substack.md`. Table captions are not part of the images; keep them as text in the post.

## images/table1.png

- Text just before the table: The study covered 269 documents published or delivered before 2020, totalling 446,098 words. They were collected in three waves: a first wave (26 documents), expansion 1 (69) and expansion 2 (174, added 4 December 2026).
- Section heading: ## Corpus and method
- First row, first cell: UK Hansard contributions
- Last row, first cell: Think-tank commentary (Carnegie Endowment)
- Alt text: Corpus documents, word counts and publication years in six domains.

## images/table2.png

- Text just before the table: **Table 1.** Flip counts and upper bounds on the study set (all waves).
- First row, first cell: Overall
- Last row, first cell: Expansion 2 only (new, non-overlapping)
- Alt text: Flip counts and upper bounds on the study set across all waves, by window length, domain, sentence ending and sampling grid.

## images/table3.png

- Text just before the table: Both flips end in the middle of a sentence, and in both cases the flag disappears when that dangling fragment is removed:
- Section heading: ### Mid-sentence truncation
- First row, first cell: First wave
- Last row, first cell: Expansion 2
- Alt text: The two flipped 300-word windows and their sentence-trimmed controls, with window, control and parent AI scores.

## images/table4.png

- Text just before the table: **Table 2.** Windows at or above 75% AI by how the window ends, with the paired comparison. Cells are events/windows (rate; Wilson 95% interval). The full table, the 50% and 10% thresholds, and the by-frame breakdown are in `followup_tables.md`.
- First row, first cell: Score-blind sample (S+N)
- Last row, first cell: All pairs pooled (sensitivity)
- Alt text: Windows at or above 75% AI when cut mid-sentence, trimmed or extended to a sentence end, with exact McNemar comparisons.

## images/table5.png

- Text just before the table: **Table 3.** Same-size mid-sentence controls for the 9 windows that scored 75% or more cut mid-sentence. Cells are events/windows (rate; Wilson 95% interval). The per-window scores are in `followup_tables.md`.
- First row, first cell: Original mid-sentence window
- Last row, first cell: Sentence-extended (same length)
- Alt text: Rate of scores at or above 75% AI for the original mid-sentence windows, same-size mid-sentence controls and completed-sentence versions.

## images/table6.png

- Text just before the table: All three full releases returned `human`. The only control flip was from Q2 2008 on the 300-word half-stride grid, words 751–1,050. GPTZero returned `ai` with an AI probability of 1.0.
- Section heading: ### Lehman controls
- First row, first cell: Q1 2007
- Last row, first cell: Q2 2008
- Alt text: Full-document classes, AI probabilities and flip counts for the three Lehman Brothers control releases.

## images/table7.png

- Text just before the table: The first wave and expansion 1 used 1,094,652 credits of logged prediction words, with usage-stats showing 1,098,752 used, before the account was reset to a new 2,000,000-credit sponsored allocation on 4 December 2026. Expansion 2 ran under a hard cap of 925,000 credits, counting only this study's own requests, because a false-positive hunt and a reference job ran on the same account. Its logged successful requests total **839,972 credits** (1,823 predictions), broken down as follows:
- Section heading: ## Credits
- First row, first cell: Windows
- Last row, first cell: Sentence-trimmed control
- Alt text: Expansion 2 credit usage broken down by request type.
