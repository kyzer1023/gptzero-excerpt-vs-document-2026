# Corpus expansion (2 December 2026, Asia/Kuala_Lumpur)

This addendum records the second wave of documents added after the first-wave results. The research question, flip definition, window sizes, strides, tokenization, and model (`2026-11-04-base` / GPTZero 5.0b) are unchanged. See [METHODOLOGY.md](METHODOLOGY.md).

## Recruitment

The aim was about 100 verified pre-2020 study documents, up from 26, without padding. New documents were included only if their pages were fetched in this project and a publication or delivery date in 2019 or earlier was visible on the page or in its stable metadata. Known official false-positive patterns were excluded, as were bill text, tables, procedural motions, and pages that are mostly quotations.

Three domains were added:

- `congressional_record`: one member’s continuous US Congressional Record floor remarks, from GovInfo HTML granules. Sampling used a fixed list of sitting-date anchors from 1995 to 2019 and a published MODS ranking rule (see [selection_congressional_record.md](selection_congressional_record.md)). 24 documents, 24,112 words.
- `academic_book_review`: one English scholarly book review from H-Net, body only. Sampling used a fixed year-and-network search order (see [selection_academic_book_review.md](selection_academic_book_review.md)). 24 documents, 25,938 words.
- `ngo_report`: one Carnegie Endowment archival commentary or analysis with a named author and a visible date. Sampling hashed and ranked each year’s public sitemap URLs (see [selection_ngo_report.md](selection_ngo_report.md)). 21 documents, 20,300 words. Three additional fetched items were dropped because the archive credited a non-English original.

Target length per document was 800–1,500 whitespace-delimited words. Combined with the first wave, the study set is 95 documents and 134,878 words, plus the same 3 Lehman controls.

## Extraction and scanning

[extract_expansion.py](extract_expansion.py) and the domain modules `ex_*.py` rebuild expansion texts and check hashes. [scan.py](scan.py) accepts any `domain` slug, `--resume` (skip predictions already logged with HTTP 200), `--max-credits`, and `--min-credits-left`. Transport errors are retried up to four times with 5/15/45/90-second backoff. A completed HTTP 200 log is never retried.

The expansion used `--max-credits 700000` and `--min-credits-left 650000`. All 1,070 planned expansion predictions have HTTP 200 logs (some after a client timeout and a later resume). Raw run directories:

- `scans/20261201T194638Z-c3ad720e1e9e4dc1bd25f5a07f42f4b0/`
- `scans/20261201T200224Z-313ce72cd71440f2a9a2b9bc2d8b5715/`
- `scans/20261201T202002Z-94e5ab817f3641958fc1d7d0f787dd83/`

## Credits

Usage-stats after the combined scans: 1,098,752 used, 901,248 left, on the sponsored 2,000,000-credit plan. The word counts of the 2,299 successful prediction requests (first wave plus expansion) sum to 1,094,652.
