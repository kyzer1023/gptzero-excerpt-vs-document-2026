#!/usr/bin/env python3
"""Plan or run the GPTZero 5.0b formal-prose study."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
from http.client import HTTPException
import json
import math
import os
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import uuid4


ROOT = Path(__file__).resolve().parents[1]
BASE = "https://api.gptzero.me"
PREDICT = "/v2/predict/text"
USAGE = "/v3/usage-stats"
MODEL = "2026-11-04-base"  # official API id for GPTZero 5.0b
MODEL_ALIAS = "5.0b"
DEFAULT_MAX_CREDITS = 600_000
WORD = re.compile(r"\S+")
SOURCE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}")
DOMAIN = re.compile(r"[a-z][a-z0-9_]{1,40}")  # "control" marks not-for-claim controls
HEADER_NAMES = {"x-api-key", "authorization", "proxy-authorization"}
HEADER_LINE = re.compile(r"(?i)\b(?:x[-_]api[-_]key|(?:proxy-)?authorization)\s*[:=]")


class ScanError(Exception):
    """An operator-facing error whose message contains no request details."""


@dataclass(frozen=True)
class Scan:
    source_id: str
    domain: str
    scheme: str
    size: int | None
    stride: int | None
    index: int
    start_word: int
    word_count: int
    estimated: bool


def plan(csv_path, texts_dir, dry_run, schemes=("non-overlap", "half-stride"), full_ids=None):
    """full_ids=None scans every full document; otherwise only listed source_ids."""
    scans = []
    texts = {}
    seen = set()
    with csv_path.open(encoding="utf-8-sig", newline="") as handle:
        rows = csv.DictReader(handle)
        required = {"source_id", "domain", "est_word_count"}
        if not required.issubset(rows.fieldnames or []):
            raise ScanError("CSV requires source_id, domain, and est_word_count columns.")
        for row in rows:
            source = row["source_id"] or ""
            domain = row["domain"]
            if not SOURCE_ID.fullmatch(source) or source in seen:
                raise ScanError(f"Invalid or duplicate source_id at CSV line {rows.line_num}.")
            if not DOMAIN.fullmatch(domain or ""):
                raise ScanError(f"Invalid domain at CSV line {rows.line_num}.")
            seen.add(source)
            path = texts_dir / f"{source}.txt"
            estimated = not path.exists()
            if estimated:
                if not dry_run:
                    raise ScanError(f"Missing extracted UTF-8 text for {source}.")
                try:
                    count = int(row["est_word_count"])
                except (TypeError, ValueError):
                    raise ScanError(f"Invalid est_word_count for {source}.") from None
            else:
                payload = path.read_bytes()
                expected = row.get("text_sha256")
                if not dry_run and expected and hashlib.sha256(payload).hexdigest() != expected:
                    raise ScanError(f"Extracted text for {source} differs from the verified corpus.")
                body = payload.decode("utf-8")
                words = [match.span() for match in WORD.finditer(body)]
                texts[source] = (body, words)
                count = len(words)
            if count <= 0:
                raise ScanError(f"Empty document for {source}.")
            if full_ids is None or source in full_ids:
                scans.append(Scan(source, domain, "full", None, None, 0, 0, count, estimated))
            for size in (300, 500, 750):
                for scheme, stride in (("non-overlap", size), ("half-stride", size // 2)):
                    if scheme not in schemes:
                        continue
                    for index, start in enumerate(range(0, count - size + 1, stride)):
                        scans.append(Scan(source, domain, scheme, size, stride,
                                          index, start, size, estimated))
    if not scans:
        raise ScanError("The corpus CSV has no documents.")
    return scans, texts


def get_key():
    key = os.environ.get("GPTZERO_API_KEY", "").strip()
    if key:
        return key
    env_file = ROOT / ".env"
    if env_file.is_file():
        for line in env_file.read_text(encoding="utf-8-sig").splitlines():
            if line.lstrip().startswith("#"):
                continue
            name, separator, value = line.partition("=")
            if separator and name.strip() == "GPTZERO_API_KEY":
                value = value.strip()
                if len(value) >= 2 and value[0] in ("'", '"') and value[-1] == value[0]:
                    value = value[1:-1]
                key = value.strip()
    if not key:
        raise ScanError("Set GPTZERO_API_KEY in the environment or in the project .env.")
    return key


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def send(opener, endpoint, key, document=None):
    headers = {"x-api-key": key, "User-Agent": "curl", "Accept": "application/json"}
    payload = None
    if document is not None:
        headers["Content-Type"] = "application/json"
        payload = json.dumps({"document": document, "modelVersion": MODEL}).encode("utf-8")
    request = Request(BASE + endpoint, data=payload, headers=headers)
    try:
        with opener.open(request, timeout=180) as response:
            return response.status, response.read()
    except HTTPError as error:
        with error:
            return error.code, error.read()


def redact(value, key):
    if isinstance(value, dict):
        return {redact(name, key): "[REDACTED]" if name.lower().replace("_", "-") in HEADER_NAMES
                else redact(item, key) for name, item in value.items()}
    if isinstance(value, list):
        if any(isinstance(item, str) and item.lower().replace("_", "-") in HEADER_NAMES
               for item in value):
            return "[REDACTED HEADERS]"
        return [redact(item, key) for item in value]
    if isinstance(value, str):
        if HEADER_LINE.search(value):
            return "[REDACTED HEADER]"
        return value.replace(key, "[REDACTED]")
    return value


def decoded_response(raw_body, key):
    """Return parsed JSON and the original body when no secret was embedded."""
    duplicate_keys = False

    def read_object(pairs):
        nonlocal duplicate_keys
        value = dict(pairs)
        duplicate_keys |= len(value) != len(pairs)
        return value

    try:
        body = raw_body.decode("utf-8")
        response = json.loads(body, object_pairs_hook=read_object)
        safe = redact(response, key)
    except (UnicodeError, ValueError, RecursionError):
        return None, None
    if duplicate_keys or safe != response or key in body:
        body = json.dumps(safe, ensure_ascii=True)
    return response, body


def write_log(run_dir, index, metadata, status, body):
    path = run_dir / f"{index:06d}.json"
    record = {"timestamp": datetime.now(timezone.utc).isoformat(), **metadata,
              "http_status": status, "response_body": body}
    with path.with_suffix(".tmp").open("x", encoding="utf-8") as handle:
        json.dump(record, handle, ensure_ascii=True)
        handle.write("\n")
    path.with_suffix(".tmp").replace(path)


TRANSPORT_TRIES = 5  # first attempt plus 4 retries
TRANSPORT_BACKOFF = (5, 15, 45, 90)  # seconds before retries 1-4


def request_and_log(opener, run_dir, index, endpoint, key, metadata, document=None,
                    skip_after_retries=False):
    """Send one request, log once, and never rewrite a completed log.

    Transport errors are retried with backoff. A log is written only after
    success or after retries are exhausted, so a completed HTTP 200 is never
    retried or re-billed. If skip_after_retries is true, a final transport
    failure is logged and skipped instead of aborting the run.
    """
    metadata = {"endpoint": BASE + endpoint, "modelVersion": MODEL, "modelAlias": MODEL_ALIAS, **metadata}
    raw_body = status = None
    last_error = None
    for attempt in range(1, TRANSPORT_TRIES + 1):
        try:
            status, raw_body = send(opener, endpoint, key, document)
            last_error = None
            break
        except (URLError, OSError, ValueError, HTTPException) as error:
            last_error = error
            if attempt < TRANSPORT_TRIES:
                wait = TRANSPORT_BACKOFF[attempt - 1]
                print(
                    f"Transport {type(error).__name__} on {endpoint} "
                    f"(attempt {attempt}/{TRANSPORT_TRIES}); retrying in {wait}s.",
                    flush=True,
                )
                time.sleep(wait)
    if last_error is not None:
        write_log(run_dir, index, {**metadata, "transport_error": type(last_error).__name__,
                                   "attempts": TRANSPORT_TRIES}, None, None)
        message = f"Transport failed for {endpoint} after {TRANSPORT_TRIES} attempts."
        if skip_after_retries:
            print(message + " Skipping this request and continuing.", flush=True)
            return None
        raise ScanError(message) from None
    response, body = decoded_response(raw_body, key)
    write_log(run_dir, index, metadata, status, body)
    if not 200 <= status < 300 or not isinstance(response, dict) or "error" in response:
        raise ScanError(f"Unsuccessful response for {endpoint} (HTTP {status}). See the run log.")
    return response


SCHEME_ORDER = ("full", "non-overlap", "half-stride")


def order_scans(scans):
    rank = {name: index for index, name in enumerate(SCHEME_ORDER)}
    return [scan for _, scan in sorted(enumerate(scans), key=lambda item: (rank[item[1].scheme], item[0]))]


def credits_left(usage):
    data = usage.get("data")
    remaining = data.get("credits_left", data.get("words_left")) if isinstance(data, dict) else None
    if (type(remaining) not in (int, float) or remaining < 0
            or (isinstance(remaining, float) and not math.isfinite(remaining))):
        raise ScanError("Usage stats did not provide a finite remaining credit balance.")
    return remaining


def run_live(scans, texts, planned_credits, key, min_credits_left):
    opener = build_opener(NoRedirect())
    run_dir = ROOT / "scans" / (
        datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex
    )
    run_dir.mkdir(parents=True)
    print(f"Run logs: scans/{run_dir.name}/", flush=True)
    log_index = 0
    usage = request_and_log(opener, run_dir, log_index, USAGE, key,
                            {"source_id": None, "word_count": 0, "scheme": "usage",
                             "usage_point": "start"})
    remaining = credits_left(usage)
    print(f"credits_left at start: {int(remaining):,}", flush=True)
    if remaining < planned_credits:
        raise ScanError("Remaining API credits are insufficient for the planned run.")

    completed = 0
    current_scheme = None
    stopped = None
    for scan in scans:
        if scan.scheme != current_scheme:
            if current_scheme is not None:
                log_index += 1
                usage = request_and_log(opener, run_dir, log_index, USAGE, key,
                                        {"source_id": None, "word_count": 0, "scheme": "usage",
                                         "usage_point": f"before-{scan.scheme}"})
                remaining = credits_left(usage)
                print(f"credits_left before {scan.scheme}: {int(remaining):,}", flush=True)
            current_scheme = scan.scheme
            print(f"Starting scheme {current_scheme}...", flush=True)
        if remaining < min_credits_left or remaining - scan.word_count < min_credits_left:
            stopped = {
                "reason": "credits_left floor",
                "min_credits_left": min_credits_left,
                "credits_left_before_request": remaining,
                "next_source_id": scan.source_id,
                "next_scheme": scan.scheme,
                "next_size": scan.size,
                "next_index": scan.index,
                "completed_predictions": completed,
            }
            (run_dir / "stopped.json").write_text(json.dumps(stopped, indent=2) + "\n", encoding="utf-8")
            print(
                f"Stopped before a {scan.scheme} request that would leave fewer than "
                f"{min_credits_left:,} credits (estimated remaining {int(remaining):,}).",
                flush=True,
            )
            break
        body, words = texts[scan.source_id]
        if scan.scheme != "full":
            first = words[scan.start_word][0]
            last = words[scan.start_word + scan.word_count - 1][1]
            body = body[first:last]
        metadata = {**asdict(scan), "input_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest()}
        log_index += 1
        result = request_and_log(opener, run_dir, log_index, PREDICT, key, metadata, body,
                                skip_after_retries=True)
        if result is None:
            continue
        if not isinstance(result.get("documents"), list) or not result["documents"]:
            raise ScanError("Predict response has no documents. See the run log.")
        remaining -= scan.word_count
        completed += 1
        if completed % 25 == 0 or completed == len(scans):
            print(
                f"progress: {completed}/{len(scans)} predictions, "
                f"estimated credits_left {int(remaining):,}",
                flush=True,
            )

    log_index += 1
    usage = request_and_log(opener, run_dir, log_index, USAGE, key,
                            {"source_id": None, "word_count": 0, "scheme": "usage",
                             "usage_point": "end"})
    remaining = credits_left(usage)
    print(f"credits_left at end: {int(remaining):,}", flush=True)
    if stopped:
        print(f"Completed {completed:,} predictions before the credits-left floor.")
    else:
        print(f"Completed {completed:,} predictions.")
    return run_dir


def completed_requests(run_dirs):
    """Keys of predictions already logged with HTTP 200 in earlier run directories."""
    done = set()
    for run_dir in run_dirs:
        for path in sorted(run_dir.glob("*.json")):
            log = json.loads(path.read_text(encoding="utf-8"))
            if log.get("http_status") == 200 and str(log.get("endpoint", "")).endswith(PREDICT):
                done.add((log["source_id"], log["scheme"], log["size"], log["start_word"]))
    return done


def print_plan(scans, total):
    for scan in scans:
        length = "estimate" if scan.estimated else "text"
        print(f"{scan.source_id} {scan.domain} {scan.scheme} index={scan.index} "
              f"size={scan.size or '-'} stride={scan.stride or '-'} start={scan.start_word} "
              f"credits={scan.word_count} ({length})")
    credits = Counter()
    requests = Counter()
    for scan in scans:
        credits[scan.scheme] += scan.word_count
        requests[scan.scheme] += 1
    for scheme in ("full", "non-overlap", "half-stride"):
        print(f"{scheme}: {requests[scheme]:,} scans, {credits[scheme]:,} credits")
    print(f"Total planned: {total:,} credits across {len(scans):,} prediction requests.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true",
                        help="Print the plan without reading credentials or making requests.")
    parser.add_argument("--csv", type=Path, default=ROOT / "research" / "corpus_candidates.csv")
    parser.add_argument("--texts-dir", type=Path, default=ROOT / "research" / "texts",
                        help="Directory containing <source_id>.txt files.")
    parser.add_argument("--max-credits", type=int, default=DEFAULT_MAX_CREDITS,
                        help="Per-invocation hard cap (default: %(default)s).")
    parser.add_argument("--skip-done", type=Path, action="append", default=[],
                        help="Earlier run directory: skip requests it already logged with HTTP 200 (resume).")
    parser.add_argument("--resume", action="store_true",
                        help="Skip any prediction already logged with HTTP 200 under scans/.")
    parser.add_argument("--min-credits-left", type=int, default=0,
                        help="Stop before a request that would leave fewer than this many credits.")
    parser.add_argument("--schemes", default="non-overlap,half-stride",
                        help="Comma-separated window schemes to scan (non-overlap, half-stride).")
    parser.add_argument("--full-docs", default="all",
                        help="'all', 'none', or a path to a file of source_ids whose full document is scanned.")
    parser.add_argument("--only-ids", type=Path,
                        help="Optional file of source_ids; restrict the plan to these documents.")
    parser.add_argument("--usage-only", action="store_true",
                        help="Log one usage-stats check under scans/ and print credits_left.")
    args = parser.parse_args()
    if args.max_credits < 0:
        parser.error("--max-credits must be nonnegative.")
    if args.min_credits_left < 0:
        parser.error("--min-credits-left must be nonnegative.")
    schemes = tuple(s.strip() for s in args.schemes.split(",") if s.strip())
    if not set(schemes) <= {"non-overlap", "half-stride"}:
        parser.error("--schemes accepts non-overlap and/or half-stride.")
    def read_ids(path):
        return {line.strip() for line in Path(path).read_text(encoding="utf-8").splitlines()
                if line.strip() and not line.startswith("#")}
    full_ids = None if args.full_docs == "all" else set() if args.full_docs == "none" else read_ids(args.full_docs)
    try:
        if args.usage_only:
            key = get_key()
            opener = build_opener(NoRedirect())
            run_dir = ROOT / "scans" / (
                datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-usage-" + uuid4().hex[:8]
            )
            run_dir.mkdir(parents=True)
            usage = request_and_log(opener, run_dir, 0, USAGE, key,
                                    {"source_id": None, "word_count": 0, "scheme": "usage",
                                     "usage_point": "check"})
            print(f"usage log: scans/{run_dir.name}/; credits_left {int(credits_left(usage)):,}")
            return 0
        if not args.dry_run:
            key = get_key()
        scans, texts = plan(args.csv, args.texts_dir, args.dry_run, schemes, full_ids)
        if args.only_ids:
            keep = read_ids(args.only_ids)
            scans = [scan for scan in scans if scan.source_id in keep]
        scans = order_scans(scans)
        skip_dirs = list(args.skip_done)
        if args.resume:
            skip_dirs.extend(sorted(p for p in (ROOT / "scans").glob("*") if p.is_dir()))
        if skip_dirs:
            done = completed_requests(skip_dirs)
            scans = [scan for scan in scans if (scan.source_id, scan.scheme, scan.size, scan.start_word) not in done]
            print(f"Resuming: {len(done):,} requests already logged; {len(scans):,} remain.", flush=True)
        total = sum(scan.word_count for scan in scans)
        if args.dry_run:
            print_plan(scans, total)
        if total > args.max_credits:
            raise ScanError(f"Planned {total:,} credits exceeds --max-credits {args.max_credits:,}.")
        if not args.dry_run:
            run_live(scans, texts, total, key, args.min_credits_left)
    except ScanError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        print(f"Error: {type(error).__name__} while reading input or writing logs.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
