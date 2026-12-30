#!/usr/bin/env python3
"""Copy follow-up results into the release repo with passage text removed.

Removes `inputText`, `input_text` and per-sentence `sentence` strings from every log; scores, classes,
versions and input_sha256 are unchanged. Also copies the already-logged hunt scans the plan reuses, at the
same relative path, so research/followup/analyze.py reproduces the numbers from the repo alone.
Usage: python3 research/followup/sanitize_for_repo.py <repo_dir>
"""
import json, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPO = Path(sys.argv[1]).resolve()
DROP = {"inputText", "input_text", "sentence"}
NOTE = "passage text removed for release; scores, classes, versions and input_sha256 are unchanged. Raw log kept offline."


def scrub(v):
    if isinstance(v, dict):
        return {k: scrub(x) for k, x in v.items() if k not in DROP}
    if isinstance(v, list):
        return [scrub(x) for x in v]
    return v


def clean(src, dst):
    log = json.loads(src.read_text(encoding="utf-8"))
    body = log.get("response_body")
    if isinstance(body, str):
        try:
            body = json.loads(body)
            log["response_body"] = json.dumps(scrub(body), ensure_ascii=True)
        except ValueError:
            pass
    log = {k: v for k, v in log.items() if k not in DROP}
    log["release_note"] = NOTE
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(log, ensure_ascii=True) + "\n", encoding="utf-8")


n = 0
for run in (ROOT / "followup" / "scans").iterdir():
    for p in sorted(run.glob("*.json")):
        clean(p, REPO / "followup" / "scans" / run.name / p.name); n += 1
for name in ("plan.json", "LEDGER.jsonl", "followup_pairs.json", "followup_stats.json", "run1.log",
            "midctrl_plan.json", "LEDGER_MIDCTRL.jsonl", "midctrl_pairs.json", "midctrl_stats.json"):
    shutil.copy(ROOT / "followup" / name, REPO / "followup" / name)
plan = json.loads((ROOT / "followup" / "plan.json").read_text())
refs = {i["mid_log"] for i in plan["items"] if i.get("mid_log")} | {i["reuse"] for i in plan["items"] if i.get("reuse")}
m = 0
for rel in sorted(refs):
    if rel.startswith("fphunt/scans/"):
        clean(ROOT / rel, REPO / rel); m += 1
print(f"{n} follow-up logs and {m} reused hunt logs written under {REPO}")
