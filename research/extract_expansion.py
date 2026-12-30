#!/usr/bin/env python3
"""Rebuild the expansion corpus texts from public source pages.

Each domain has a module research/ex_<domain>.py exposing
    HOSTS: set[str]            # allowed hostnames (https only), incl. any redirect targets
    extract(html: bytes, row: dict) -> str   # deterministic; no text rewriting beyond
                                             # whitespace joining of paragraphs
Optional module attribute USER_AGENT (default "curl").

Usage:
  python3 research/extract_expansion.py --fill     # compute est_word_count + text_sha256 into the CSV
  python3 research/extract_expansion.py            # verify every row against the CSV, write texts/
"""
import argparse
import csv
import hashlib
import importlib.util
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent


def load_module(domain):
    path = HERE / f"ex_{domain}.py"
    spec = importlib.util.spec_from_file_location(f"ex_{domain}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def make_opener(hosts):
    class SourceRedirects(HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            parsed = urlsplit(newurl)
            if parsed.scheme != "https" or parsed.netloc not in hosts:
                raise ValueError("Redirect left the allowed source hosts.")
            return super().redirect_request(req, fp, code, msg, headers, newurl)
    return build_opener(SourceRedirects())


def fetch(opener, url, user_agent):
    last = None
    for attempt in range(1, 7):
        try:
            with opener.open(Request(url, headers={"User-Agent": user_agent}), timeout=60) as r:
                return r.read()
        except OSError as error:
            last = error
            time.sleep(min(2 * attempt, 10))
    raise RuntimeError(f"fetch failed ({type(last).__name__})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=HERE / "corpus_expansion.csv")
    parser.add_argument("--texts-dir", type=Path, default=HERE / "texts")
    parser.add_argument("--fill", action="store_true")
    args = parser.parse_args()
    with args.csv.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames
        rows = list(reader)
    modules, openers, failures = {}, {}, []
    args.texts_dir.mkdir(parents=True, exist_ok=True)
    for row in rows:
        source, domain, url = row["source_id"], row["domain"], row["url"]
        if Path(source).name != source or source in (".", ".."):
            sys.exit("Invalid source_id.")
        try:
            module = modules.setdefault(domain, load_module(domain))
            hosts = set(module.HOSTS)
            parsed = urlsplit(url)
            if parsed.scheme != "https" or parsed.netloc not in hosts:
                raise ValueError("URL host not allowed")
            opener = openers.setdefault(domain, make_opener(hosts))
            time.sleep(1.0)  # be polite to public hosts
            html = fetch(opener, url, getattr(module, "USER_AGENT", "curl"))
            body = module.extract(html, row)
            payload = body.encode("utf-8")
            words = len(body.split())
            digest = hashlib.sha256(payload).hexdigest()
            if args.fill:
                row["est_word_count"], row["text_sha256"] = str(words), digest
            elif words != int(row["est_word_count"]) or digest != row["text_sha256"]:
                raise ValueError(f"differs from manifest (words={words})")
            (args.texts_dir / f"{source}.txt").write_bytes(payload)
        except Exception as error:  # report every failure, keep going
            failures.append((source, f"{type(error).__name__}: {error}"))
    if args.fill:
        ok = [r for r in rows if r["source_id"] not in {s for s, _ in failures}]
        with args.csv.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
            writer.writeheader()
            writer.writerows(ok)
    for source, message in failures:
        print(f"FAILED {source}: {message}", file=sys.stderr)
    print(f"{len(rows) - len(failures)} ok, {len(failures)} failed.")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
