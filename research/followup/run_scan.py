#!/usr/bin/env python3
"""Resume-safe live scanner for the paired follow-up plan (followup/plan.json).

* Rebuilds every passage from the corpus files and aborts unless sha256 and word count match the plan,
  so the only difference between conditions is where the last word falls.
* Ledger followup/LEDGER.jsonl: one line is written BEFORE every request attempt (conservative: a failed or
  retried attempt counts as possibly billed). The run stops before any attempt that would push the ledger
  total over --max-credits, or the live balance below --min-credits-left.
* Resume: an item is skipped if its text sha256 is already logged with HTTP 200 anywhere under scans/,
  verify/, fphunt/scans/ or followup/scans/, so nothing is billed twice.
* Every response (success or failure) is logged under followup/scans/<run>/. Passage text is not stored.
* Never prints or logs the API key.
"""
import argparse, hashlib, json, sys, time
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import scan as S  # research/scan.py: send(), decoded_response(), credits_left(), get_key()
from common import *  # noqa

LEDGER = ROOT / "followup" / "LEDGER.jsonl"
RETRY_WAIT = (5, 15, 45, 90)
RETRY_STATUS = {429, 500, 502, 503, 504}


def ledger_total():
    return sum(json.loads(l)["words"] for l in LEDGER.open() if l.strip()) if LEDGER.exists() else 0


def logged_ok_hashes():
    done = {}
    for base in ("scans", "verify", "fphunt/scans", "followup/scans"):
        for p in (ROOT / base).rglob("*.json"):
            try:
                d = json.loads(p.read_text(encoding="utf-8"))
            except ValueError:
                continue
            if isinstance(d, dict) and d.get("http_status") == 200 and d.get("input_sha256"):
                done.setdefault(d["input_sha256"], str(p.relative_to(ROOT)))
    return done


def build_text(item, cache):
    key = (item["corpus"], item["file"])
    if key not in cache:
        path = ROOT / item["file"]
        cache[key] = StudyDoc(path) if item["corpus"] == "study" else \
            [HuntSeg(t) for t in hunt_segments(path.read_text(encoding="utf-8"))]
    doc = cache[key]
    if item["corpus"] == "hunt":
        doc = doc[item["seg"]]
    text = doc.text(item["start"], item["words"])
    if sha(text) != item["sha256"] or len(text.split()) != item["words"]:
        raise SystemExit(f"Passage for {item['item_id']} no longer matches the plan; aborting.")
    return text


def order_items(plan):
    by_pair = {}
    for it in plan["items"]:
        by_pair.setdefault(it["pair_id"], []).append(it)
    rank = {"mid": 0, "trim": 1, "ext": 2}
    groups = {"T": [], "N": [], "SEC500": [], "S": {}}
    for pid, its in by_pair.items():
        its.sort(key=lambda i: rank[i["condition"]])
        st = its[0]["stratum"]
        if st == "S":
            groups["S"].setdefault(its[0]["frame"], []).append(its)
        else:
            groups[st].append(its)
    s_rr, queues = [], list(groups["S"].values())
    while any(queues):
        for q in queues:
            if q:
                s_rr.append(q.pop(0))
    out = []
    for pairs in (groups["T"], groups["N"], groups["SEC500"], s_rr):
        for its in pairs:
            out.extend(its)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plan", default=str(ROOT / "followup" / "plan.json"))
    ap.add_argument("--max-credits", type=int, default=280_000, help="cumulative ledger cap for this follow-up")
    ap.add_argument("--min-credits-left", type=int, default=100_000, help="account safety floor")
    ap.add_argument("--usage-every", type=int, default=25)
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--only-stratum", default="")
    a = ap.parse_args()

    plan = json.loads(Path(a.plan).read_text())
    done = logged_ok_hashes()
    todo, seen = [], set()
    for it in order_items(plan):
        if a.only_stratum and it["stratum"] != a.only_stratum:
            continue
        if it["reuse"] or it["sha256"] in done or it["sha256"] in seen:
            continue
        seen.add(it["sha256"]); todo.append(it)
    planned = sum(i["words"] for i in todo)
    spent_ledger = ledger_total()
    print(f"items to bill: {len(todo)}; planned credits {planned:,}; ledger so far {spent_ledger:,}; "
          f"cap {a.max_credits:,}; remaining cap {a.max_credits - spent_ledger:,}")
    cache = {}
    for it in todo:  # verify every passage before any request
        build_text(it, cache)
    print("all passages rebuilt and matched to plan sha256/word counts")
    if planned + spent_ledger > a.max_credits:
        raise SystemExit("Plan exceeds the cumulative cap; trim the sample first.")
    if not a.live:
        print("dry run only"); return 0

    key = S.get_key()
    opener = S.build_opener(S.NoRedirect())
    run_dir = ROOT / "followup" / "scans" / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex)
    run_dir.mkdir(parents=True)
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    print(f"Run logs: followup/scans/{run_dir.name}/", flush=True)
    idx = 0

    def usage(point):
        nonlocal idx
        idx += 1
        resp = S.request_and_log(opener, run_dir, idx, S.USAGE, key,
                                 {"source_id": None, "word_count": 0, "scheme": "usage", "usage_point": point})
        return S.credits_left(resp)

    remaining = usage("start")
    print(f"credits_left at start: {int(remaining):,}", flush=True)
    start_balance, ok, since_check, stopped = remaining, 0, 0, None
    for it in todo:
        words = it["words"]
        if since_check >= a.usage_every:
            remaining = usage(f"check-{ok}"); since_check = 0
        if remaining - words < a.min_credits_left:
            stopped = f"account floor: {int(remaining):,} left, next request {words}"; break
        status = body = None
        text = build_text(it, cache)
        meta = {"endpoint": S.BASE + S.PREDICT, "modelVersion": S.MODEL, "modelAlias": S.MODEL_ALIAS,
                **{k: it[k] for k in ("item_id", "pair_id", "stratum", "condition", "frame", "corpus", "sid", "seg",
                                      "start", "mid_words", "trim_words", "ext_words")},
                "word_count": words, "input_sha256": it["sha256"], "source_id": it["sid"], "scheme": "followup"}
        for attempt in range(1, 6):
            if ledger_total() + words > a.max_credits:
                stopped = "ledger cap reached"; break
            with LEDGER.open("a") as f:  # written before the request: possibly billed
                f.write(json.dumps({"ts": datetime.now(timezone.utc).isoformat(), "item_id": it["item_id"],
                                    "sha256": it["sha256"], "words": words, "attempt": attempt}) + "\n")
            try:
                status, raw = S.send(opener, S.PREDICT, key, text)
            except (OSError, ValueError, S.HTTPException, S.URLError) as e:
                idx += 1
                S.write_log(run_dir, idx, {**meta, "transport_error": type(e).__name__, "attempt": attempt}, None, None)
                if attempt < 5:
                    time.sleep(RETRY_WAIT[attempt - 1])
                continue
            response, body = S.decoded_response(raw, key)
            idx += 1
            S.write_log(run_dir, idx, {**meta, "attempt": attempt}, status, body)
            if status == 200 and isinstance(response, dict) and response.get("documents"):
                break
            if status in RETRY_STATUS and attempt < 5:
                time.sleep(RETRY_WAIT[attempt - 1]); continue
            break
        if stopped:
            break
        if status != 200:
            print(f"HTTP {status} for {it['item_id']} after retries; stopping.", flush=True)
            stopped = f"HTTP {status}"; break
        ok += 1; since_check += 1; remaining -= words
        if ok % 25 == 0:
            print(f"progress: {ok}/{len(todo)} predictions; ledger {ledger_total():,}; est. credits_left {int(remaining):,}", flush=True)
    end = usage("end")
    print(f"credits_left at end: {int(end):,}; completed {ok}/{len(todo)}; ledger {ledger_total():,}; "
          f"balance drop {int(start_balance - end):,}", flush=True)
    if stopped:
        (run_dir / "stopped.json").write_text(json.dumps({"reason": stopped, "completed": ok}) + "\n")
        print("STOPPED:", stopped, flush=True)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
