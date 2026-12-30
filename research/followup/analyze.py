#!/usr/bin/env python3
"""Paired analysis of the sentence-boundary follow-up. Every number is read from a logged API response.

Event: AI probability (documents[0].class_probabilities.ai) >= 0.75 with predicted_class != mixed,
the same reading as research/analysis.py. Primary sample = strata S + N (score-blind). Stratum T (tail
census of windows already at >= 5% AI) is reported separately and never enters the primary rate.
"""
import json, math, sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median, quantiles

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *  # noqa

Z = 1.959963984540054
OUT = ROOT / "followup"


def wilson(k, n):
    if not n:
        return None
    p = k / n
    c = p + Z * Z / (2 * n)
    m = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n))
    s = 1 + Z * Z / n
    return [0.0 if not k else (c - m) / s, 1.0 if k == n else (c + m) / s]


def binom_two_sided(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def load_scores():
    plan = json.loads((OUT / "plan.json").read_text())
    follow = {}
    for p in (OUT / "scans").rglob("*.json"):
        d = json.loads(p.read_text())
        if isinstance(d, dict) and d.get("http_status") == 200 and d.get("input_sha256") and d.get("condition"):
            follow.setdefault(d["input_sha256"], p)
    pairs = {}
    for it in plan["items"]:
        pr = pairs.setdefault(it["pair_id"], dict(pair_id=it["pair_id"], stratum=it["stratum"], frame=it["frame"],
                                                   corpus=it["corpus"], sid=it["sid"], seg=it["seg"], start=it["start"],
                                                   mid_words=it["mid_words"], trim_words=it["trim_words"],
                                                   ext_words=it["ext_words"], sources={}))
        if it["reuse"]:
            path = ROOT / it["reuse"]
        elif it["sha256"] in follow:
            path = follow[it["sha256"]]
        else:
            continue
        log = json.loads(path.read_text())
        ai, cls = ai_of(log)
        if ai is None:
            continue
        pr[it["condition"]] = (ai, cls)
        pr["sources"][it["condition"]] = ("exact-reuse" if log.get("input_sha256") == it["sha256"] and it["reuse"] else
                                          "norm-reuse" if it["reuse"] else "new") + ":" + str(path.relative_to(ROOT))
    return plan, list(pairs.values())


def event(x, thr=0.75):
    return x is not None and x[0] >= thr and x[1] in ("ai", "human")


def summarize(rows, cond_a="mid", conds=("trim", "ext")):
    out = {}
    for thr in (0.75, 0.5, 0.1):
        res = {}
        for c in (cond_a,) + tuple(conds):
            have = [r for r in rows if r.get(c)]
            k = sum(event(r[c], thr) for r in have)
            res[c] = dict(n=len(have), k=k, rate=k / len(have) if have else None, wilson95=wilson(k, len(have)))
        pairs = {}
        for c in conds:
            both = [r for r in rows if r.get(cond_a) and r.get(c)]
            b = sum(event(r[cond_a], thr) and not event(r[c], thr) for r in both)   # mid event, other none
            cc = sum(not event(r[cond_a], thr) and event(r[c], thr) for r in both)  # other event only
            bb = sum(event(r[cond_a], thr) and event(r[c], thr) for r in both)
            nn = sum(not event(r[cond_a], thr) and not event(r[c], thr) for r in both)
            ev = bb + b
            pairs[c] = dict(n=len(both), both_event=bb, mid_only=b, other_only=cc, neither=nn,
                            mcnemar_exact_p=binom_two_sided(b, cc),
                            survive=dict(k=bb, n=ev, rate=bb / ev if ev else None, wilson95=wilson(bb, ev)))
        out[f"thr{thr}"] = dict(rates=res, pairs=pairs)
    shifts = {}
    for c in conds:
        both = [r for r in rows if r.get(cond_a) and r.get(c)]
        d = [r[cond_a][0] - r[c][0] for r in both]
        if len(d) > 1:
            q = quantiles(d, n=100, method="inclusive")
            pos, neg = sum(x > 0 for x in d), sum(x < 0 for x in d)
            shifts[c] = dict(n=len(d), median=median(d), p05=q[4], p95=q[94], max=max(d), min=min(d),
                             mid_gt=pos, mid_lt=neg, ties=len(d) - pos - neg, sign_test_p=binom_two_sided(pos, neg))
    out["signed_shift_mid_minus_other"] = shifts
    return out


def main():
    plan, pairs = load_scores()
    complete = [p for p in pairs if p.get("mid") and p.get("trim")]
    missing = [p["pair_id"] for p in pairs if not (p.get("mid") and p.get("trim"))]
    primary = [p for p in complete if p["stratum"] in ("S", "N")]
    T = [p for p in complete if p["stratum"] == "T"]
    sec = [p for p in complete if p["stratum"] == "SEC500"]
    res = {
        "counts": dict(pairs_planned=len(pairs), pairs_complete=len(complete), pairs_missing=missing,
                       primary=len(primary), S=sum(p["stratum"] == "S" for p in complete),
                       N=sum(p["stratum"] == "N" for p in complete), T=len(T), SEC500=len(sec),
                       ext_missing_primary=sum(1 for p in primary if not p.get("ext"))),
        "primary_S_plus_N": summarize(primary),
        "primary_S_only": summarize([p for p in primary if p["stratum"] == "S"]),
        "primary_N_only": summarize([p for p in primary if p["stratum"] == "N"]),
        "primary_study_frames": summarize([p for p in primary if p["stratum"] == "S" and p["corpus"] == "study"]),
        "primary_hunt_frames": summarize([p for p in primary if p["corpus"] == "hunt"]),
        "tail_T": summarize(T),
        "tail_T_by_size": {str(s): summarize([p for p in T if p["mid_words"] == s]) for s in (300, 500, 750)},
        "tail_T_excluding_controls": summarize([p for p in T if p["frame"] != "control"]),
        "sec500": summarize(sec, conds=("trim",)),
        "all_pairs_sensitivity": summarize(complete),
        "by_frame_primary": {f: summarize([p for p in primary if p["frame"] == f]) for f in sorted({p["frame"] for p in primary})},
    }
    # full-sentence passages at >= 75%: flag for verifier
    flagged = []
    for p in complete:
        for c in ("trim", "ext"):
            if p.get(c) and event(p[c]):
                flagged.append(dict(pair=p["pair_id"], stratum=p["stratum"], frame=p["frame"], sid=p["sid"], start=p["start"],
                                    condition=c, ai=p[c][0], cls=p[c][1], mid_ai=p["mid"][0], log=p["sources"].get(c)))
    res["full_sentence_events_ge_075"] = flagged
    res["mid_events_ge_075"] = [dict(pair=p["pair_id"], stratum=p["stratum"], frame=p["frame"], sid=p["sid"], start=p["start"],
                                     size=p["mid_words"], mid_ai=p["mid"][0], trim_ai=p["trim"][0],
                                     ext_ai=(p.get("ext") or [None])[0]) for p in complete if event(p["mid"])]
    res["reuse_kinds"] = Counter(v.split(":")[0] for p in pairs for c, v in p["sources"].items() if c != "mid")
    (OUT / "followup_stats.json").write_text(json.dumps(res, indent=1, default=lambda o: dict(o)))
    json.dump([{k: v for k, v in p.items()} for p in pairs], open(OUT / "followup_pairs.json", "w"), indent=0)
    print(json.dumps({k: res[k] for k in ("counts", "full_sentence_events_ge_075", "mid_events_ge_075")}, indent=1, default=dict))
    return res


if __name__ == "__main__":
    main()
