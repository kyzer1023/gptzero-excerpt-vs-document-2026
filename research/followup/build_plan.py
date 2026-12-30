#!/usr/bin/env python3
"""Dry run: build the exact paired-window list and an exact credit total from word counts.

No network, no credentials. Output: followup/plan.json (offsets and sha256 only, no passage text).
Selection is deterministic and score-blind for strata S, N and the secondary 500-word check;
stratum T is the tail census of every eligible mid-sentence window with AI >= 0.05.
"""
import argparse, csv, json, sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *  # noqa

STUDY_RUNS = [
    "20261201T185138Z-b3ff82b2d2074dd192eb0f62e832ce47", "20261201T194638Z-c3ad720e1e9e4dc1bd25f5a07f42f4b0",
    "20261201T200224Z-313ce72cd71440f2a9a2b9bc2d8b5715", "20261201T202002Z-94e5ab817f3641958fc1d7d0f787dd83",
    "20261204T071439Z-043631023ac74536b3729cbec5f77ba1", "20261204T073201Z-eb965184692148c9b42f38836cc0c012",
    "20261204T074301Z-5048aacb36254e0192346791527c4396"]
STUDY_FRAMES = ["univ_press_criticism", "academic_book_review", "congressional_record",
                "hansard_congressional", "lecture_catalogue", "ngo_report"]
HUNT_S_FRAMES = ["encyclopedic", "oe_anglo", "grants", "iep", "museum", "travelcorp", "webcopy"]
HUNT_N_DOMAINS = ["csr", "govreports", "intlorg", "intlpress", "nonnative", "pressrel", "standards", "students"]
SEC500 = {"univ_press_criticism": 3, "academic_book_review": 3, "congressional_record": 3,
          "hansard_congressional": 3, "lecture_catalogue": 2, "ngo_report": 2}


def rel(p):
    return str(Path(p).resolve().relative_to(ROOT))


def load_study_docs():
    docs, dom = {}, {}
    for f in ("corpus_candidates.csv", "corpus_expansion.csv", "corpus_expansion2.csv"):
        for r in csv.DictReader(open(ROOT / "research" / f, encoding="utf-8-sig")):
            dom[r["source_id"]] = r["domain"]
    for d in ("texts", "texts2"):
        for p in (ROOT / "research" / d).glob("*.txt"):
            if p.stem in dom:
                docs[p.stem] = (rel(p), StudyDoc(p))
    return docs, dom


def all_logs_index():
    """exact sha -> log path for every logged HTTP 200 prediction (resume/reconciliation)."""
    exact = {}
    for base in ("scans", "verify", "fphunt/scans", "followup/scans"):
        for p in (ROOT / base).rglob("*.json"):
            try:
                d = json.loads(p.read_text(encoding="utf-8"))
            except ValueError:
                continue
            if not isinstance(d, dict):
                continue
            if d.get("http_status") == 200 and d.get("input_sha256") and "predict" in str(d.get("endpoint", "predict")):
                exact.setdefault(d["input_sha256"], rel(p))
    return exact


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s-target", type=int, default=350)
    ap.add_argument("--n-per-domain", type=int, default=3)
    ap.add_argument("--cap", type=int, default=280_000)
    ap.add_argument("--reserve", type=int, default=10_266)
    ap.add_argument("--out", default=str(ROOT / "followup" / "plan.json"))
    a = ap.parse_args()

    sdocs, dom = load_study_docs()
    exact_idx = all_logs_index()

    # ---------- candidate windows already logged ----------
    recs, bad_sha = [], 0
    for run in STUDY_RUNS:
        for p in sorted((ROOT / "scans" / run).glob("*.json")):
            d = json.loads(p.read_text(encoding="utf-8"))
            if d.get("http_status") != 200 or d.get("scheme") not in ("non-overlap", "half-stride"):
                continue
            ai, cls = ai_of(d)
            if ai is None:
                continue
            sid = d["source_id"]; path, doc = sdocs[sid]
            start, n = d["start_word"], d["word_count"]
            if sha(doc.text(start, n)) != d["input_sha256"]:
                bad_sha += 1; continue
            frame = "control" if dom[sid] == "control" else dom[sid]
            recs.append(dict(corpus="study", frame=frame, sid=sid, seg=0, start=start, n=n, ai=ai, cls=cls,
                             tag=d["scheme"], log=rel(p), sha=d["input_sha256"], file=path, doc=doc))
    hunt_docs = {}
    for p in sorted((ROOT / "fphunt" / "scans").rglob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        tag = d.get("tag") or ""
        if d.get("http_status") != 200 or "aligned" in tag or tag.startswith("trunc_test") or tag in ("smoke", "verifier_fresh_rescan"):
            continue
        ai, cls = ai_of(d)
        if ai is None:
            continue
        dm, sid, seg = d["domain"], d["source_id"], d["segment"]
        key = (dm, sid)
        if key not in hunt_docs:
            f = ROOT / "fphunt" / "corpus" / dm / "texts" / f"{sid}.txt"
            hunt_docs[key] = (rel(f), [HuntSeg(t) for t in hunt_segments(f.read_text(encoding="utf-8"))])
        path, segs = hunt_docs[key]
        doc = segs[seg]; start, n = d["start_word_in_segment"], d["word_count"]
        if sha(doc.text(start, n)) != d["input_sha256"]:
            bad_sha += 1; continue
        recs.append(dict(corpus="hunt", frame=dm, sid=sid, seg=seg, start=start, n=n, ai=ai, cls=cls,
                         tag=tag, log=rel(p), sha=d["input_sha256"], file=path, doc=doc))

    # unique by exact text, then by whitespace-normalised text (study logs first, non-overlap preferred)
    recs.sort(key=lambda r: (r["corpus"] != "study", r["tag"] != "non-overlap"))
    seen, uniq = set(), []
    for r in recs:
        nk = norm_sha(r["doc"].text(r["start"], r["n"]))
        if nk in seen:
            continue
        seen.add(nk); uniq.append(r)
    for r in uniq:
        end_word = r["doc"].words[r["start"] + r["n"] - 1]
        r["mid"] = not is_end(end_word)
        r["trim_n"], r["ext_n"] = cuts(r["doc"], r["start"], r["n"]) if r["mid"] else (None, None)

    # hunt logs (with text) also give reusable existing variants by whitespace-normalised hash
    have_norm = {}
    for p in sorted((ROOT / "fphunt" / "scans").rglob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        if d.get("http_status") == 200 and d.get("input_text"):
            have_norm.setdefault(norm_sha(d["input_text"]), rel(p))

    def eligible(r, size, tmin):
        return (r["mid"] and r["n"] == size and r["trim_n"] and r["ext_n"] and r["trim_n"] >= tmin
                and r["n"] - r["trim_n"] <= 50 and r["ext_n"] - r["n"] <= 50)

    # ---------- stratum S: score-blind hash sample of reusable 300-word mid windows ----------
    def pool_for(frame):
        out = [r for r in uniq if r["frame"] == frame and eligible(r, 300, 250)
               and (r["corpus"] == "study" or r["tag"] == "probe")]
        out.sort(key=lambda r: hash_key(r["corpus"], r["sid"], r["seg"], r["start"], r["n"]))
        chosen, taken = [], defaultdict(list)
        for r in out:  # non-overlapping within a document
            if any(r["start"] < e and s < r["start"] + r["n"] for s, e in taken[(r["sid"], r["seg"])]):
                continue
            taken[(r["sid"], r["seg"])].append((r["start"], r["start"] + r["n"])); chosen.append(r)
        return chosen
    frames = STUDY_FRAMES + HUNT_S_FRAMES
    pools = {f: pool_for(f) for f in frames}
    remaining, quota, active = a.s_target, {f: 0 for f in frames}, list(frames)
    while remaining > 0 and active:  # water-filling under pool caps
        share = max(remaining // len(active), 1)
        for f in list(active):
            take = min(share, len(pools[f]) - quota[f], remaining)
            quota[f] += take; remaining -= take
            if quota[f] >= len(pools[f]):
                active.remove(f)
            if remaining == 0:
                break
    S = [r for f in frames for r in pools[f][:quota[f]]]
    S_keys = {(r["corpus"], r["sid"], r["seg"], r["start"], r["n"]) for r in S}

    # ---------- stratum T: tail census (AI >= 0.05), any size, not already in S ----------
    T = [r for r in uniq if r["mid"] and r["ai"] >= 0.05 and r["trim_n"] and r["trim_n"] >= 200
         and (r["corpus"], r["sid"], r["seg"], r["start"], r["n"]) not in S_keys]
    T_excluded = [r for r in uniq if r["mid"] and r["ai"] >= 0.05 and not (r["trim_n"] and r["trim_n"] >= 200)]

    # ---------- secondary: 500-word trim, study frames ----------
    used_spans = defaultdict(list)
    for r in S + T:
        used_spans[(r["sid"], r["seg"])].append((r["start"], r["start"] + r["n"]))
    sec = []
    for f, q in SEC500.items():
        cand = [r for r in uniq if r["frame"] == f and r["corpus"] == "study" and r["mid"] and r["n"] == 500
                and r["trim_n"] and r["ext_n"] and r["trim_n"] >= 450 and r["n"] - r["trim_n"] <= 50 and r["ext_n"] - r["n"] <= 50]
        cand.sort(key=lambda r: hash_key("sec500", r["sid"], r["seg"], r["start"], r["n"]))
        got = 0
        for r in cand:
            if got == q:
                break
            span = (r["start"], r["start"] + r["n"])
            if any(span[0] < e and s < span[1] for s, e in used_spans[(r["sid"], r["seg"])]):
                continue
            used_spans[(r["sid"], r["seg"])].append(span); sec.append(r); got += 1

    # ---------- stratum N: new 300-word windows in aligned-only hunt domains ----------
    N = []
    for dm in HUNT_N_DOMAINS:
        manifest = list(csv.DictReader(open(ROOT / "fphunt" / "corpus" / dm / "manifest.csv", encoding="utf-8-sig")))
        sids = sorted({m["source_id"] for m in manifest}, key=lambda s: hash_key("N", dm, s))
        got = 0
        for sid in sids:
            f = ROOT / "fphunt" / "corpus" / dm / "texts" / f"{sid}.txt"
            if not f.exists() or got == a.n_per_domain:
                continue
            segs = [HuntSeg(t) for t in hunt_segments(f.read_text(encoding="utf-8"))]
            cand = []
            for gi, seg in enumerate(segs):
                for st in range(0, len(seg.words) - 300 + 1, 300):
                    tn, en = cuts(seg, st, 300)
                    ok = (not is_end(seg.words[st + 299]) and tn and en and tn >= 250 and 300 - tn <= 50 and en - 300 <= 50)
                    if ok:
                        cand.append(dict(corpus="hunt", frame=dm, sid=sid, seg=gi, start=st, n=300, ai=None, cls=None,
                                         tag="new", log=None, file=rel(f), doc=seg, sha=sha(seg.text(st, 300)),
                                         mid=True, trim_n=tn, ext_n=en))
            cand.sort(key=lambda r: hash_key("N", r["sid"], r["seg"], r["start"]))
            if cand:
                N.append(cand[0]); got += 1

    # ---------- items ----------
    items, pid = [], 0

    def add(r, stratum, conds):
        nonlocal pid
        pid += 1
        base = dict(pair_id=f"p{pid:04d}", stratum=stratum, frame=r["frame"], corpus=r["corpus"], sid=r["sid"], seg=r["seg"],
                    start=r["start"], mid_words=r["n"], trim_words=r["trim_n"], ext_words=r["ext_n"], file=r["file"],
                    mid_ai=r["ai"], mid_class=r["cls"], mid_log=r["log"])
        for cond in conds:
            n = {"mid": r["n"], "trim": r["trim_n"], "ext": r["ext_n"]}[cond]
            if cond == "ext" and not n:
                continue
            text = r["doc"].text(r["start"], n)
            h, nk = sha(text), norm_sha(text)
            reuse = None
            if cond == "mid" and r["log"]:
                reuse = r["log"]
            elif h in exact_idx:
                reuse = exact_idx[h]
            elif nk in have_norm:
                reuse = have_norm[nk]
            items.append({**base, "item_id": f"{base['pair_id']}-{cond}", "condition": cond, "words": n, "sha256": h,
                          "reuse": reuse, "credits": 0 if reuse else n})

    for r in S:
        add(r, "S", ("mid", "trim", "ext"))
    for r in T:
        add(r, "T", ("mid", "trim", "ext"))
    for r in sec:
        add(r, "SEC500", ("mid", "trim"))
    for r in N:
        add(r, "N", ("mid", "trim", "ext"))

    billed = sum(i["credits"] for i in items)
    out = dict(cap=a.cap, reserve=a.reserve, planned_credits=billed, items=items,
               counts=dict(S=len(S), T=len(T), SEC500=len(sec), N=len(N), bad_sha=bad_sha, T_excluded_short_trim=len(T_excluded)),
               quotas=quota, pool_sizes={f: len(pools[f]) for f in frames})
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, indent=1))

    # ---------- report ----------
    print("pool sizes (non-overlapping, eligible):", {f: len(pools[f]) for f in frames})
    print("S quotas:", quota, "sum", sum(quota.values()))
    by = defaultdict(lambda: [0, 0, 0])
    for i in items:
        b = by[(i["stratum"], i["condition"])]
        b[0] += 1; b[1] += 0 if i["reuse"] else 1; b[2] += i["credits"]
    for k in sorted(by):
        print(f"{k[0]:7s} {k[1]:5s} items={by[k][0]:4d} billed_requests={by[k][1]:4d} credits={by[k][2]:7d}")
    print(f"T pairs={len(T)} (excluded for trim<200: {len(T_excluded)}), N pairs={len(N)}, SEC500={len(sec)}, bad_sha={bad_sha}")
    print(f"PLANNED BILLED CREDITS = {billed:,}  | cap {a.cap:,}  | cap minus reserve {a.cap - a.reserve:,}"
          f"  | {'FITS' if billed <= a.cap - a.reserve else 'OVER'}")
    print("reused existing logs:", sum(1 for i in items if i['reuse'] and i['condition'] != 'mid'), "non-mid items (trim/ext)")


if __name__ == "__main__":
    main()
