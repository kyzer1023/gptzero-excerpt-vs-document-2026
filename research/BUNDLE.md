# December GPTZero analysis bundle

`repro-bundle.tgz` unpacks to the original relative layout:

- `research/` contains `scan.py`, `extract.py`, `analysis.py`, `METHODOLOGY.md`, `DRAFT.md`, this guide, and `corpus_candidates.csv`.
- `research/analysis_stats.json`, `research/analysis_tables.md`, and `research/charts/` contain the generated statistics, tables, and PNGs.
- `scans/20261201T185138Z-b3ff82b2d2074dd192eb0f62e832ce47/` contains the complete live-run prediction and usage-stats JSON.

`draft-and-charts.tgz` contains only the draft, stats JSON, analysis script, this guide, and PNGs under `research/`. Use the full bundle for the raw inputs.

## Regenerate the analysis

Run these commands from a directory where you can unpack the archive. Replace the archive path with its location.

```sh
mkdir gptzero-repro
tar -xzf /path/to/repro-bundle.tgz -C gptzero-repro
cd gptzero-repro
python3 -m venv .venv
.venv/bin/python -m pip install matplotlib==3.11.2
.venv/bin/python research/analysis.py
```

Analysis uses local JSON and CSV files and requires no API credentials or network access. It decodes the response bodies, reads `documents[0]`, and matches each window to its parent by `source_id`. Use `--output-dir` to write the regenerated files elsewhere. Paths stored under `log` in the stats are filenames relative to `run_dir`.

In `analysis_stats.json`, use `cohorts.study.windows` and `cohorts.control.windows` for denominators, intervals, class counts, score distributions and deltas. The matching `full_documents` and `flips` entries have individual parent and flip scores. The top-level `usage_checkpoints`, `credits_used_this_run`, model fields, and `window_design` are derived from the logs. The corpus manifest supplies publication metadata. The original recruitment target and spending cap come from the protocol. Panthi’s reported scores and excerpt lengths come from his cited writeup.

## Rebuild texts or inspect the scan plan

`METHODOLOGY.md` records the original protocol and setup dry runs. The live-run model, credit use and outcomes are recorded in the JSON and draft.

Install Beautiful Soup in the same environment and run `.venv/bin/python research/extract.py` to rebuild `research/texts/` from the publication URLs and validate the hashes in the manifest. This requires access to the source pages. The archives include the manifest and prediction logs. The analysis does not require separate extracted text files.

Run `.venv/bin/python research/scan.py --dry-run --max-credits 600000` to inspect the scan schedule without credentials. An authorized live rerun uses the rebuilt texts and `GPTZERO_API_KEY` in the environment, with `--max-credits 600000` and, if needed, `--min-credits-left FLOOR`.
