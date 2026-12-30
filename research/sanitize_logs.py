#!/usr/bin/env python3
"""Copy raw scan logs without the scanned text, for public release.

GPTZero echoes the submitted text in each response (`inputText` and each
sentence's `sentence`). For copyrighted sources, a public repo should not
republish that text. This script removes only those text fields and keeps all
scores, classes, versions and the logged `input_sha256`. Raw logs stay local.

Usage: python3 research/sanitize_logs.py scans/<run> [scans/<run> ...] --out repo/logs
"""
import argparse
import json
from pathlib import Path

NOTE = ("inputText and per-sentence text removed for release; scores, classes, "
        "versions and input_sha256 are unchanged. Raw log is kept offline.")


def scrub(value):
    if isinstance(value, dict):
        return {k: scrub(v) for k, v in value.items() if k not in ("inputText", "sentence")}
    if isinstance(value, list):
        return [scrub(v) for v in value]
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", nargs="+", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    count = 0
    for run in args.runs:
        dest = args.out / run.name
        dest.mkdir(parents=True, exist_ok=True)
        for path in sorted(run.glob("*.json")):
            log = json.loads(path.read_text(encoding="utf-8"))
            body = log.get("response_body")
            as_text = isinstance(body, str)
            parsed = json.loads(body) if as_text else body
            if isinstance(parsed, dict):
                parsed = scrub(parsed)
                log["response_body"] = json.dumps(parsed, ensure_ascii=True) if as_text else parsed
                log["release_note"] = NOTE
            (dest / path.name).write_text(json.dumps(log, ensure_ascii=True) + "\n", encoding="utf-8")
            count += 1
    print(f"Wrote {count} sanitized logs to {args.out}")


if __name__ == "__main__":
    main()
