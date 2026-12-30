#!/bin/sh
# Regenerate stats, tables and figures from every study run (first wave, expansion 1, expansion 2).
set -e
cd "$(dirname "$0")/.."
PY=${PYTHON:-python3}
$PY research/analysis.py \
  --run-dir scans/20261201T185138Z-b3ff82b2d2074dd192eb0f62e832ce47 \
  --run-dir scans/20261201T194638Z-c3ad720e1e9e4dc1bd25f5a07f42f4b0 \
  --run-dir scans/20261201T200224Z-313ce72cd71440f2a9a2b9bc2d8b5715 \
  --run-dir scans/20261201T202002Z-94e5ab817f3641958fc1d7d0f787dd83 \
  --run-dir scans/20261204T071439Z-043631023ac74536b3729cbec5f77ba1 \
  --run-dir scans/20261204T073201Z-eb965184692148c9b42f38836cc0c012 \
  --run-dir scans/20261204T074301Z-5048aacb36254e0192346791527c4396 \
  --csv research/corpus_candidates.csv --csv research/corpus_expansion.csv --csv research/corpus_expansion2.csv \
  --output-dir research "$@"
