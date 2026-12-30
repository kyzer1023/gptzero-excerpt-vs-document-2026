# December 2026 research methodology

## Research question

How often do unmodified, consecutive 300-, 500-, or 750-word windows of pre-2020 formal English prose score at least 75% AI on GPTZero with `modelVersion: "5.0b"` when the full parent document scores below 75% AI? The study covers three genres outside the six official known false-positive patterns.

Sugam Panthi’s 24 November 2026 analysis covered 500 scans of pre-2020 human writing and about 253,000 words. Panthi reported that 300-word windows from the Lehman Brothers Q2 2007 and Q2 2008 releases scored 100% AI while the full releases scored human. This study tests for that behavior in formal parliamentary oratory, literary criticism or philosophy, and public lectures or catalogue essays. It compares three lengths and two strides, reports flip rates by domain, requires publication proof for every parent, and records the raw JSON behind every score. Earnings are used as controls. Government reports, science writing, South Asian newspapers, court judgments, corporate pages, and student or ESL essays are outside the main study corpus. [Panthi’s study](https://spanthi.com/blog/gptzero-human-writing/)

## Corpus design and publication proof

The original recruitment target is about 50 study parents, approximately 17 parliamentary, 17 criticism or philosophy, and 16 lecture or catalogue texts, plus 3–5 controls. Include only human-authored formal English prose with a named speaker or author, an official publication or delivery date earlier than 1 January 2020, and an accessible complete text. The bounty’s separate date rule allows writing from 2020 or earlier. Study parents need at least 1,500 extracted words to yield two non-overlapping 750-word windows. Prefer several thousand words where the budget permits. Choose distinct works, authors and speakers, and avoid near-duplicate sessions or republications.

| Domain | Study unit | Verified parents |
| --- | --- | ---: |
| `hansard_congressional` | A single uninterrupted contribution from Hansard or the Congressional Record. Include formal oratory even when it discusses legislation. Exclude statutory drafting, written answers and brief interjections. | 10 |
| `univ_press_criticism` | A university-press monograph or a complete scholarly journal article in literary criticism or philosophy. Exclude novels, book notices, interviews and introductory editorials. | 9 |
| `lecture_catalogue` | A named and dated public lecture or museum exhibition catalogue essay with continuous prose. Exclude caption lists and interviews. | 7 |
| `control` | Known-pattern earnings releases, labeled **CONTROL / NOT-FOR-CLAIM**. | 3 |

Exclude patent summaries, quarterly earnings releases, statutory definitions, Bible/Quran/sutta translations, contract/license boilerplate, and near-duplicate litanies from the study set. For the controls, the Panthi-cited Wayback snapshots of the Q2 2007 and Q2 2008 Lehman releases fetched successfully. The Q1 2007 release is a same-publisher comparison. The unit is the complete prose release on the archived HTML page, including inline bullets and the forward-looking caution. Linked financial exhibits are separate. Report separately whether the two Q2 controls produce a 300-word flip under this protocol. Exact replication of Panthi’s input boundaries or formatting would require confirming those inputs. [Q2 2007](https://web.archive.org/web/20071010161135/http://www.lehman.com/press/qe/past/2_07qe.htm) · [Q2 2008](https://web.archive.org/web/20080915002734/http://www.lehman.com:80/press/qe/past/2_08qe.htm) · [Q1 2007](https://web.archive.org/web/20071010161135/http://www.lehman.com/press/qe/past/1_07qe.htm)

Use a Wayback snapshot, a publication page with full text, or a checkable official archive edition. Each row in [corpus_candidates.csv](corpus_candidates.csv) records the proof URL, the verification timestamp in UTC, the date and attribution from the source, the extraction method, and the SHA-256 of the resulting UTF-8 text. Hansard URLs point directly to the contribution anchor in the digitized official report. Journal years refer to the dated issues. Nobel years refer to the lecture date, which can differ from the prize year. [Historic Hansard archive](https://api.parliament.uk/historic-hansard/index.html) · [Commonwealth Essays and Studies](https://journals.openedition.org/ces/268)

The planned cohort is 24 study parents below the original target. Fifty parents at the 1,500-word minimum would cost at least 672,500 credits before controls. The selected set keeps both strides at all three sizes and prioritizes complete, eligible parents with date and text proof. Several alternate Gresham College lecture pages returned HTTP 403 on direct retrieval, and Michigan’s Ergo HTML returned an access challenge. The resulting lecture sample consists of Nobel lectures, the parliamentary sample is UK Hansard, and the articles are literary criticism from three journals. Treat domain estimates as descriptive of this purposive corpus.

## Extraction and windowing

[extract.py](extract.py) recreates the canonical UTF-8 files as `research/texts/<source_id>.txt` using Beautiful Soup 4 with the `html.parser` backend (verified with `beautifulsoup4==4.15.0`). It checks each count and hash against the CSV and stops if the served text differs. The CSV word counts come from the complete extracted units. Extracting selects the named body and removes page furniture such as navigation, parliamentary column markers, and journal footnote links and sidenotes. In-body quotations and original punctuation are retained. The release and lecture boundaries are recorded by recipe and, for lectures, by the zero-based block slice. HTML entities are decoded and block boundaries are separated with newlines. There is no rewriting, synonym substitution, punctuation editing, sentence stitching, or joining of separate contributions. Source spellings and transcription artifacts in the body are retained.

For a parent of length `L`, count each maximal run of non-whitespace characters as a word, using Python’s Unicode whitespace rules (`str.split()` for counts and `\S+` for character spans). An abbreviation or hyphenated compound without internal whitespace counts as one word. Send the entire extracted parent once. For each size `W` in 300, 500 and 750, start at word index zero, then advance by the indicated stride. Take the exact substring from the first word’s start through the last word’s end, preserving all intervening whitespace. Drop any trailing segment shorter than `W`.

| Window size | Non-overlapping stride | 50% stride |
| ---: | ---: | ---: |
| 300 | 300 | 150 |
| 500 | 500 | 250 |
| 750 | 750 | 375 |

Run the two schemes independently. Identical offsets in the two schemes, including the first window, are separate requests and contribute once to each scheme’s results and budget. Window indices and starting word offsets are zero-based.

## Outcomes and bounty tracks

Use the documented document-level probability `documents[0].class_probabilities.ai` on its 0–1 scale. A parent is in the operational “human” group when its AI probability is below 0.75. Use the unrounded values for threshold comparisons. Record the returned class and version separately. A scan lacking a usable probability is a missing outcome. A window whose parent lacks a usable score cannot be classified as a flip. [GPTZero text prediction response schema](https://docs.gptzero.me/api-reference/#POST/v2/predict/text)

For each study domain, window size, and scheme, report:

- Flip rate: windows scoring at least 0.75 AI whose parent scored below 0.75, divided by windows with a valid score whose parent scored below 0.75. Report numerator and denominator, and mark a zero denominator as unavailable.
- The raw counts of parents and windows, including missing results and parents at or above 0.75 AI. Report the number of windows from those high-scoring parents separately.
- Each valid window’s `window AI probability − parent AI probability` in percentage points, plus the median and range per group. Windows within the same parent are correlated, especially at 50% stride. Any uncertainty interval should resample complete parents within domain.
- The same counts and deltas for each control outside the study estimates.

A verifiable, unmodified, individually flagged window at or above 75% AI can serve both the study and the false-positive hunt. Under the campaign’s track-2 / track-3 terminology, a published passage of at least 300 words may qualify for Challenge 02 ($100 per accepted example). A passage of at least 750 consecutive words, written in 2020 or earlier, with publication proof may qualify for Challenge 01 ($1,000 first to redeem). Verify that the result is AI rather than mixed and check the campaign exclusions before classifying a window as a candidate. Controls are **CONTROL / NOT-FOR-CLAIM**. Submission requires a later explicit request from the owner. [Campaign rules snapshot](../TRACKER.md#rules-summary)

## Credit budget

The operator supplied the sponsored balance of 2,000,000 credits and the December study cap of 600,000 credits. GPTZero lists basic/advanced detection at one credit per word. Apply that rate to all full parents and every complete window. For a document of length `L`, each size and stride pair contributes `W × max(0, 1 + floor((L − W) / stride))` credits in addition to the full document’s `L` credits. [GPTZero credit calculation](https://support.gptzero.me/articles/8011707113-how-are-credits-used-calculated)

For example, the verified 1,612-word Acland contribution costs 1,612 for the parent, 4,500 for the five 300-word, three 500-word and two 750-word non-overlapping windows, and 7,450 for the nine 300-word, five 500-word and three 750-word half-stride windows. The total is 13,562 credits.

| Corpus | Parents | Full-document words | All planned credits |
| --- | ---: | ---: | ---: |
| Hansard | 10 | 19,062 | 162,912 |
| Literary criticism | 9 | 25,223 | 223,123 |
| Public lectures | 7 | 20,243 | 177,343 |
| Lehman controls | 3 | 4,424 | 33,774 |
| **Total** | **29** | **68,952** | **597,152** |

The dry-run schedules 29 full scans (68,952 credits), 414 non-overlapping windows (183,000 credits), and 786 half-stride windows (345,200 credits). The estimate is 2,848 under the study cap and would leave 1,402,848 of the operator-provided sponsored credits if the full sponsored balance were available. Usage stats were unavailable on this host, so these figures are estimates. If a revised manifest or the service’s billing count would exceed the cap, remove whole parents before collecting scores, record the revised cohort and rerun the dry-run. Leave both windowing schemes intact.

## Execution and reproducibility

From the project root, the credential-free baseline is:

```sh
python3 research/scan.py --dry-run
```

The standard-library scanner uses extracted UTF-8 files where available and falls back to CSV counts only in dry-run. To recreate the text on the operator’s machine with Beautiful Soup 4 installed, then check the exact text-based plan:

```sh
python3 research/extract.py
python3 research/scan.py --dry-run --max-credits 600000
```

Use `--csv` and `--texts-dir` for another manifest and text directory. Live mode requires all text files and checks the manifest hashes where present. `--max-credits` is a per-invocation hard limit with a default of 600,000. Check the entire plan against this limit before making any request. A live invocation first sends a GET to `https://api.gptzero.me/v3/usage-stats` with the `x-api-key` header. It stops before predictions if the request fails or the reported remaining credits are unknown or insufficient. Send each planned scan using POST `https://api.gptzero.me/v2/predict/text` with `x-api-key`, `Content-Type: application/json`, and this JSON body. [GPTZero usage stats](https://docs.gptzero.me/api-reference/#GET/v3/usage-stats) · [GPTZero request schema](https://docs.gptzero.me/api-reference/#POST/v2/predict/text)

```json
{"document":"<exact extracted full text or exact window substring>","modelVersion":"5.0b"}
```

Every live run writes one log per attempt under `scans/<run-id>/`. Each prediction record has the UTC timestamp, endpoint, requested model version, source ID, domain, window scheme, size, stride, index and starting word (or full), word count, input SHA-256, HTTP status, and raw JSON response body. The scanner omits HTTP headers and scrubs any echoed credential fields or key value. An invalid or unavailable JSON body is logged as null. The usage response is logged too. The scanner stops on HTTP or transport errors without automatic retries. If a request fails ambiguously, reconcile the logs and credit usage before retrying so a potentially billed request is accounted for. Use a single live invocation at a time on the sponsored account. Only add scores or candidates to the tracker with a corresponding `scans/` API log.

Setup and dry-runs occurred in `/home/kyzer/gptzero-bounty` on the T3 host. A later authorized live run belongs in `/workspace/gptzero-bounty` on the operator’s box, where the scanner reads `GPTZERO_API_KEY` from the process environment first, then from that checkout’s root `.env` if needed. Copy the resulting run directories back to the T3 project’s `scans/` so the source manifest and evidence can be checked together. This setup performed dry-runs only, including a second dry-run on all 29 independently rebuilt texts. No live GPTZero usage or predictions have been collected. The unofficial public writeup target is before the end of December 2026 in Asia/Kuala_Lumpur.
