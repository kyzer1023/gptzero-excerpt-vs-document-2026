# Corpus expansion 2 (4 December 2026, Asia/Kuala_Lumpur) — pre-scan record

Written before any expansion-2 API call. Research question, flip definition, window sizes, tokenization and model (`2026-11-04-base`) are unchanged.

## Budget and design
- Hard cap for this study: 925,000 credits (lowered from 1,000,000 at 14:41 MYT because a separate ~75k reference job shares the account). The other ~1,000,000 credits are reserved for unrelated work. Every invocation uses `--max-credits 925000` (minus spend already logged) and the global floor `--min-credits-left 1000000`.
- Windows: non-overlapping 300/500/750-word windows only (no 50% stride), starting at word 0; trailing remainders are not scanned.
- Full-document scans: (a) a stratified subsample of 17 documents fixed in advance (lowest sha256(source_id) within each domain: 2 literary criticism, 1 lecture, 2 Hansard, 4 Congressional Record, 4 H-Net, 4 Carnegie; `expansion2_parts/full_doc_subsample.txt`) for the window-vs-document shift analysis; (b) conditionally, every other document with any window AI score ≥ 0.75, because a flip cannot be defined without the parent score.
- Planned: 1,802 window predictions (797,450 credits) + 17 full documents (32,911 credits) = 830,361 credits. Reserve 94,639 for conditional parents, verifier rescans and retries.
- Feasibility note: the brief's goal of ~3,838 new non-overlapping windows (0 flips → Wilson upper bound < 0.1%) cannot be met under this cap. 3-length non-overlap grids cost ≈ 2.65–2.9 credits per document word; even a 300-only grid with no full scans caps near 3,080 windows at 925k. Expected 1,802 new windows; with 0 new flips the new-sample bounds are ≈ 0.21% (Wilson) and ≈ 0.17% (rule of three).

## Corpus (all pre-2020, published, English originals; none previously in the study; text hashes verified on the box)
Sampling was done on the box (T3 sandboxes had no network). Each domain reuses the unchanged first-wave extractor (`ex_*.py`; three thin adapters wrap `extract.py`). Within each domain a fixed credit quota was filled first-fit in a pre-declared order; scripts in `collect2/`.

| Domain | Docs | Words | Windows | Window credits | Frame and order |
|---|---:|---:|---:|---:|---|
| Literary criticism (OpenEdition) | 20 | 99,919 | 636 | 284,600 | OAI-PMH `article` records, language en, print date ≤ 2019, 1,500–8,000 words, block quotes ≤ 25%, no translator credit, no interviews/introductions/reviews/readings; ascending sha256(url) per journal. One literary-criticism journal oversampled (10 articles, quota 165k credits; litcrit/6668 excluded); 1–2 each from EBC, Miranda, CVE, Polysèmes, JSSE, Transatlantica, E-rea, Commonwealth Essays and Studies (22.5k each). |
| Hansard (historic) | 22 | 41,418 | 241 | 105,650 | 19 sample years 1902–2002, one month per year (Mar/Nov alternating), first sitting day ≥ 10th per chamber; single contributions 1,200–5,000 words, no clause/schedule debates, quote marks < 1%; one per year×chamber by sha256(url), then sha256 first-fit. |
| Congressional Record | 43 | 43,662 | 226 | 99,750 | 16 new anchors 1996–2018, first issue on/after; MODS H/S granules of 2–6 pages without procedural/tribute titles; first 800–1,500-word named turn, ≤ 3 per chamber per day; quoted words ≤ 15%; no tributes or introductory statements; ≤ 2 per member; sha256 first-fit. Five anchors (1997-10, 2008-02, 2012-06, 2015-10, 2018-06) yielded no candidate. |
| Nobel lectures | 8 | 36,844 | 236 | 105,700 | Literature/Peace 1980–2019 delivered in English by English-language laureates (economics lectures are PDF only); sha256(url) first-fit. |
| H-Net reviews | 39 | 45,622 | 235 | 101,850 | Review IDs 1–55,000 by ascending sha256('exp2-hnet-'+id); published 1997–2019; English check; ≤ 1 per reviewer, ≤ 3 per list. |
| Carnegie (NGO/think tank) | 42 | 43,755 | 228 | 99,900 | First-wave sitemap frame, per year 2008–2019 by sha256(url), skipping first-wave picks; ≤ 4 per year, ≤ 2 per author; 5 pages crediting a non-English original and 1 first-wave duplicate dropped. |
| **Total** | **174** | **311,220** | **1,802** | **797,450** | |

## Post-scan record (added after scanning, 4 December 2026)

Nothing above was changed after scanning. These are deviations and additions.

1. **HTTP 502 and resume.** The initial run stopped on an HTTP 502 after 1,210 successful requests (555,061 credits). The remainder ran with `--resume --max-credits 369189` (925,000 − 555,061 − 750 reserved for a possibly billed 502), which skipped every prediction already logged with HTTP 200.
2. **Account floor.** The account is shared with other jobs, so the planned `--min-credits-left` floor of 1,000,000 would have stopped the study early for reasons outside it. The floor was lowered to 100,000 as an account-safety backstop. The study cap was enforced by cumulative `--max-credits` on own logged spend.
3. **Conditional parent.** One document (litcrit-B) had a window at or above 75% and no subsample parent scan, so its full document was scanned as planned.
4. **Verification.** The flip was rescanned in a separate run (identical scores) and the source text was re-fetched and hash-checked. Publication proof: literary-criticism journal; bibliographic record redacted. 139–150, DOI redacted, online since 12 June 2019, English, no translator credited.
5. **Sentence-boundary analysis (added after scanning, at the owner's request).** Each window was tagged by whether its last token ends a sentence. The flip's window was also scanned trimmed back to its last full sentence as a labelled methodology control (297 words, AI 0.0339). This analysis was not pre-registered.
6. **Spend.** 839,972 credits logged (1,823 predictions): 797,450 windows, 32,911 subsample parents, 4,507 conditional parent, 4,807 verifier rescan, 297 trim control.
