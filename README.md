# Excerpting vs full-document scores on GPTZero 5.0b

Research materials for a December 2026 note by Kyzer Phneh. The note measures how often unmodified 300-, 500- and 750-word windows of pre-2020 formal English prose flip GPTZero 5.0b (`modelVersion` `2026-11-04-base`) to an AI label when the parent document does not.

This repository is under the account **kyzer1023**. It stays private until the owner reviews it and changes visibility as a separate step. The publication decisions are settled; see [NOTES-BEFORE-PUBLIC.md](NOTES-BEFORE-PUBLIC.md).

The draft is [research/DRAFT.md](research/DRAFT.md). `PUBLISH/` holds the Substack version of the note, draft form answers, and the publication checklist.

## What is in this folder

- `research/` — scanner, extractors, analysis script, corpus manifests, methodology, the draft, charts, and numeric tables.
- `scans/` — HTTP logs of the live GPTZero requests, with the submitted document text and per-sentence strings removed. Scores, classes, model versions and `input_sha256` are unchanged. Raw logs that still contain the scanned text are kept off this bundle.
- Source texts are **not** included. Rebuild them from the recorded URLs if you need them.

License: the programs in this repository are under the MIT License. The research note, methodology, tables, original charts, the corpus-manifest compilation, and the sanitized scan logs are under Creative Commons Attribution 4.0 International (CC BY 4.0). See [LICENSE](LICENSE).

## Reproduce the tables and figures

No API key or network access is required. The sentence-boundary tags need the extracted source texts in `research/texts` and `research/texts2` (see the next section).

```sh
python3 -m venv .analysis-venv
.analysis-venv/bin/python -m pip install matplotlib==3.11.2
PYTHON=.analysis-venv/bin/python research/run_analysis.sh
```

`run_analysis.sh` passes all seven study run directories under `scans/` and the three manifests (`corpus_candidates.csv`, `corpus_expansion.csv`, `corpus_expansion2.csv`) to `research/analysis.py`. It writes `research/analysis_stats.json`, `research/analysis_tables.md` (including the publication flip-rate table with Wilson and rule-of-three upper bounds, and breakdowns by wave and sentence ending), and three figures under `research/charts/`: `fig1-excerpt-ai-ccdf.png`, `fig2-score-shift-ccdf.png` and `fig3-ending-ccdf.png` (`fig4-paired-endings.png` and `fig5-midctrl.png` come from the follow-up below).

## Rebuild the extracted texts

This step fetches the original public pages and checks them against the hashes in the manifests. It needs Beautiful Soup and network access. It does not call the GPTZero API.

```sh
.venv/bin/python -m pip install beautifulsoup4
.venv/bin/python research/extract.py --csv research/corpus_candidates.csv --texts-dir research/texts
.venv/bin/python research/extract_expansion.py --csv research/corpus_expansion.csv --texts-dir research/texts
.venv/bin/python research/extract_expansion.py --csv research/corpus_expansion2.csv --texts-dir research/texts2
```

Expansion-2 collection and selection scripts are in `research/collect2/`, and its per-domain manifests and logs are in `research/expansion2_parts/`.

## Inspect or repeat a scan

Dry-run (no credentials):

```sh
.venv/bin/python research/scan.py --dry-run --csv research/corpus_candidates.csv --max-credits 600000
.venv/bin/python research/scan.py --dry-run --csv research/corpus_expansion.csv --max-credits 700000
```

A live rerun needs `GPTZERO_API_KEY` in the environment, costs one credit per word, and should pass `--min-credits-left` to protect a remaining balance. `--resume` skips any prediction already logged with HTTP 200 under `scans/`, so a completed item is not billed again. Transport errors are retried with bounded backoff.

The first wave used `--max-credits 600000` and `--min-credits-left 1350000`. The expansion used `--max-credits 700000` and `--min-credits-left 650000`. Combined official usage after both waves: 1,098,752 credits used, 901,248 left, on a sponsored 2,000,000-credit plan. Expansion 2 (4 December 2026, after the account was reset to 2,000,000) ran with a cumulative `--max-credits` cap of 925,000 on its own spend and `--min-credits-left 100000`, because other jobs share the account. Its logged spend is 839,972 credits; see `research/METHODOLOGY_EXPANSION2.md`. The flip verification and sentence-trimmed control logs are in `verify/`. The two literary-criticism articles behind the study flips are identified only as `litcrit-A` and `litcrit-B`; their bibliographic records and URLs are redacted, as are the URLs of the other articles from the same journal. Because those URLs are redacted, those texts cannot be rebuilt from the manifests alone.

## Follow-up: paired sentence-boundary scans

`research/FOLLOWUP_PLAN.md` is the plan and execution record. `research/followup/` has the dry-run planner (`build_plan.py`), the resume-safe live scanner (`run_scan.py`), the analysis (`analyze.py`, `make_outputs.py`), the log sanitizer, and the size-matched mid-sentence control (`build_midctrl_plan.py`, `run_midctrl.py`, `analyze_midctrl.py`, `make_midctrl.py`). `followup/` has the plans (offsets and hashes, no passage text), the credit ledgers, the per-pair scores, the statistics and the sanitized scan logs. `fphunt/scans/` holds sanitized copies of the earlier false-positive-hunt logs that the pairs reuse. Reproduce Table 2, Table 3, Figure 4 and Figure 5 from this repository alone, without credentials or network access:

```sh
python3 research/followup/analyze.py
.analysis-venv/bin/python research/followup/make_outputs.py
python3 research/followup/analyze_midctrl.py
.analysis-venv/bin/python research/followup/make_midctrl.py
```

This writes `followup/followup_stats.json`, `followup/midctrl_stats.json`, `research/followup_tables.md`, `research/charts/fig4-paired-endings.png` and `research/charts/fig5-midctrl.png`. Rebuilding a plan or rescanning needs the source texts (`research/texts`, `research/texts2`) and the hunt corpora, which are not in this repository.

## Corpus counts

Study documents only (269 parents, 446,098 words, three waves), all dated 2019 or earlier:

| Domain | Documents | Words |
| --- | ---: | ---: |
| UK Hansard | 32 | 60,480 |
| Literary criticism | 29 | 125,142 |
| Nobel lectures | 15 | 57,087 |
| US Congressional Record | 67 | 67,774 |
| H-Net book reviews | 63 | 71,560 |
| Carnegie Endowment commentary | 63 | 64,055 |

Three Lehman Brothers earnings releases are labeled controls and are not used for a bounty claim.

## Headline result

On this corpus, GPTZero 5.0b flipped **2 of 3,935** study windows (0.051%, Wilson 95% upper bound 0.185%). Both flips are 300-word windows that end mid-sentence. Trimmed back to the last full sentence, they score 0.17% and 3.4% AI. Mixed class counts were zero. See the draft for limitations and the Lehman control comparison.
