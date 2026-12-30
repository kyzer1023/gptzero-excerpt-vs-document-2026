#!/usr/bin/env python3
"""Dry run: same-size mid-sentence controls for the 9 windows that scored >= 75% AI mid-sentence.

No network, no credentials. Writes followup/midctrl_plan.json (offsets and sha256 only, no passage text).

For each of those 9 windows the sentence-boundary follow-up already has a trimmed and (when it exists)
an extended completed-sentence version. This plan adds two more cuts of the same lengths that still
end mid-sentence, so the only planned difference from trim/ext is whether the last word closes a
sentence:

  alt_short  same length as the trim, same last word as the mid-sentence window
             (start moved later by n - trim_n).
  alt_long   same length as the extend, same last word as the mid-sentence window
             (start moved earlier by ext_n - n), when there are enough words before the start.

Fallbacks (documented in the plan, never alter passage text, only the window offsets):

  * If the start is too close to the beginning of the document or segment to keep the same last
    word and the extend length, take the smallest start k >= 0 such that a window of length ext_n
    ends mid-sentence.
  * If there is no later sentence end (no extend), lengthen by the same amount as the trim, keeping
    the same last word, when there are enough words before the start.

An item is marked reused (0 credits) when its exact sha256, or a whitespace-normalised hunt-log
hash, already has an HTTP 200 prediction.
"""
import json, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *  # noqa


def rel(p):
    return str(Path(p).resolve().relative_to(ROOT))


def load_docs(plan):
    cache = {}
    for it in plan["items"]:
        key = (it["corpus"], it["file"])
        if key in cache:
            continue
        path = ROOT / it["file"]
        cache[key] = StudyDoc(path) if it["corpus"] == "study" else \
            [HuntSeg(t) for t in hunt_segments(path.read_text(encoding="utf-8"))]
    return cache


def all_logs_index():
    exact, have_norm = {}, {}
    for base in ("scans", "verify", "fphunt/scans", "followup/scans"):
        for p in (ROOT / base).rglob("*.json"):
            try:
                d = json.loads(p.read_text(encoding="utf-8"))
            except ValueError:
                continue
            if not isinstance(d, dict) or d.get("http_status") != 200:
                continue
            if d.get("input_sha256") and "predict" in str(d.get("endpoint", "predict")):
                exact.setdefault(d["input_sha256"], rel(p))
            if d.get("input_text"):
                have_norm.setdefault(norm_sha(d["input_text"]), rel(p))
    return exact, have_norm


def doc_of(cache, mid):
    doc = cache[(mid["corpus"], mid["file"])]
    return doc[mid["seg"]] if mid["corpus"] == "hunt" else doc


def alts_for(mid, doc):
    """Return (alt_short, alt_long_or_none) dicts of start, words, rule."""
    start, n = mid["start"], mid["mid_words"]
    tn, en = mid["trim_words"], mid["ext_words"]
    N = len(doc.words)
    if not tn or start + n > N or is_end(doc.words[start + n - 1]):
        raise SystemExit(f"{mid['pair_id']} is not a mid-sentence window with a trim")
    d_trim = n - tn
    short = dict(start=start + d_trim, words=tn, rule="same_end_start_later",
                 d_words=d_trim, matched="trim")
    long = None
    if en:
        d_ext = en - n
        if start >= d_ext:
            long = dict(start=start - d_ext, words=en, rule="same_end_start_earlier",
                        d_words=d_ext, matched="ext")
        else:
            k_hit = None
            for k in range(0, N - en + 1):
                if not is_end(doc.words[k + en - 1]):
                    k_hit = k
                    break
            if k_hit is None:
                raise SystemExit(f"{mid['pair_id']} has no mid-sentence window of length {en}")
            long = dict(start=k_hit, words=en, rule="fallback_min_k_same_length",
                        d_words=d_ext, matched="ext", fallback_k=k_hit)
    elif start >= d_trim:
        long = dict(start=start - d_trim, words=n + d_trim, rule="no_ext_lengthen_by_trim_delta",
                    d_words=d_trim, matched="trim_delta")
    return short, long


def main():
    fu = json.loads((ROOT / "followup" / "plan.json").read_text())
    pairs = json.loads((ROOT / "followup" / "followup_pairs.json").read_text())
    mid_items = {i["pair_id"]: i for i in fu["items"] if i["condition"] == "mid"}
    events = [r for r in pairs if r.get("mid") and r["mid"][0] >= 0.75 and r["mid"][1] in ("ai", "human")]
    if len(events) != 9:
        raise SystemExit(f"expected 9 mid-sentence events, found {len(events)}")
    cache = load_docs(fu)
    exact, have_norm = all_logs_index()
    items, notes = [], []
    # sha of the original mid/trim/ext, so we never re-bill or mislabel them as controls
    known = {i["sha256"]: (i["pair_id"], i["condition"]) for i in fu["items"]}

    for ev in events:
        mid = mid_items[ev["pair_id"]]
        doc = doc_of(cache, mid)
        # confirm mid text still matches the follow-up plan
        mid_text = doc.text(mid["start"], mid["words"])
        if sha(mid_text) != mid["sha256"]:
            raise SystemExit(f"mid text for {mid['pair_id']} no longer matches the follow-up plan")
        short, long = alts_for(mid, doc)
        for cond, cut in (("alt_short", short), ("alt_long", long)):
            if cut is None:
                notes.append(f"{mid['pair_id']} has no {cond}")
                continue
            text = doc.text(cut["start"], cut["words"])
            h, nk = sha(text), norm_sha(text)
            last = doc.words[cut["start"] + cut["words"] - 1]
            if is_end(last):
                raise SystemExit(f"{mid['pair_id']} {cond} ends on a sentence-ending token")
            if len(text.split()) != cut["words"]:
                raise SystemExit(f"{mid['pair_id']} {cond} word-count mismatch")
            if h in known:
                raise SystemExit(f"{mid['pair_id']} {cond} is identical to {known[h]}")
            reuse = exact.get(h) or have_norm.get(nk)
            item = dict(
                item_id=f"{mid['pair_id']}-{cond}", pair_id=mid["pair_id"], condition=cond,
                stratum=mid["stratum"], frame=mid["frame"], corpus=mid["corpus"], sid=mid["sid"],
                seg=mid["seg"], file=mid["file"], mid_start=mid["start"], mid_words=mid["mid_words"],
                trim_words=mid["trim_words"], ext_words=mid["ext_words"], mid_ai=ev["mid"][0],
                mid_class=ev["mid"][1], start=cut["start"], words=cut["words"], sha256=h,
                rule=cut["rule"], d_words=cut["d_words"], matched=cut["matched"],
                reuse=reuse, credits=0 if reuse else cut["words"],
            )
            if "fallback_k" in cut:
                item["fallback_k"] = cut["fallback_k"]
            items.append(item)
            notes.append(f"{item['item_id']}: start={cut['start']} words={cut['words']} "
                         f"rule={cut['rule']} reuse={reuse or '-'} credits={item['credits']}")

    billed = sum(i["credits"] for i in items)
    out = dict(
        purpose="same-size mid-sentence controls for the 9 mid-sentence windows at >= 75% AI",
        cap=6000, min_credits_left=100_000, planned_credits=billed, n_events=len(events),
        n_items=len(items), n_billed=sum(1 for i in items if not i["reuse"]),
        items=items, notes=notes,
    )
    dest = ROOT / "followup" / "midctrl_plan.json"
    dest.write_text(json.dumps(out, indent=1))
    print("events:", len(events), "items:", len(items), "billed requests:", out["n_billed"])
    print("by rule:", dict(Counter(i["rule"] for i in items)))
    print("reused:", sum(1 for i in items if i["reuse"]))
    for line in notes:
        print(" ", line)
    print(f"PLANNED BILLED CREDITS = {billed:,}  | cap 6,000  | "
          f"{'FITS' if billed <= 6000 else 'OVER'}")
    print("wrote", dest)


if __name__ == "__main__":
    main()
