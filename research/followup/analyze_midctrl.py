#!/usr/bin/env python3
"""Analyse the same-size mid-sentence control. Every score is read from a logged API response."""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *  # noqa
from analyze import wilson, binom_two_sided, event

OUT = ROOT / "followup"
LABEL = {
    "p0238": "iep_renaissa words 601–900",
    "p0448": "litcrit-B words 3301–3600",
    "p0451": "litcrit-A words 1651–1950",
    "p0456": "lehman-2008-q2 words 751–1050",
    "p0461": "iep_renaissa words 551–850",
    "p0464": "ficino words 1–300",
    "p0472": "lisa_7016 words 1–300",
    "p0474": "lisa_7016 words 179–478",
    "p0475": "lisa_7016 words 51–350",
}


def load_follow_logs():
    by = {}
    for p in (OUT / "scans").rglob("*.json"):
        d = json.loads(p.read_text())
        if isinstance(d, dict) and d.get("http_status") == 200 and d.get("input_sha256"):
            by.setdefault(d["input_sha256"], p)
    return by


def sign_counts(pairs):
    pos = sum(1 for a, b in pairs if a > b)
    neg = sum(1 for a, b in pairs if a < b)
    tie = sum(1 for a, b in pairs if a == b)
    return dict(n=len(pairs), greater=pos, less=neg, tie=tie, exact_p=binom_two_sided(pos, neg))


def rate(rows, cond, thr=0.75):
    have = [r for r in rows if r.get(cond)]
    k = sum(event(r[cond], thr) for r in have)
    return dict(n=len(have), k=k, rate=k / len(have) if have else None, wilson95=wilson(k, len(have)))


def mcnemar(rows, a, b, thr=0.75):
    both = [r for r in rows if r.get(a) and r.get(b)]
    mid_only = sum(event(r[a], thr) and not event(r[b], thr) for r in both)
    other_only = sum(not event(r[a], thr) and event(r[b], thr) for r in both)
    bb = sum(event(r[a], thr) and event(r[b], thr) for r in both)
    nn = sum(not event(r[a], thr) and not event(r[b], thr) for r in both)
    return dict(n=len(both), both_event=bb, a_only=mid_only, b_only=other_only, neither=nn,
                mcnemar_exact_p=binom_two_sided(mid_only, other_only))


def main():
    plan = json.loads((OUT / "midctrl_plan.json").read_text())
    fu_pairs = {r["pair_id"]: r for r in json.loads((OUT / "followup_pairs.json").read_text())}
    logs = load_follow_logs()
    rows = []
    by_item = {}
    for it in plan["items"]:
        path = ROOT / it["reuse"] if it.get("reuse") else logs.get(it["sha256"])
        if path is None:
            raise SystemExit(f"missing log for {it['item_id']}")
        log = json.loads(Path(path).read_text() if not isinstance(path, Path) else path.read_text())
        if log.get("input_sha256") != it["sha256"]:
            # reuse path may be a string
            log = json.loads((ROOT / it["reuse"]).read_text()) if it.get("reuse") else log
        ai, cls = ai_of(log)
        if ai is None:
            raise SystemExit(f"no AI score in log for {it['item_id']}")
        rec = by_item.setdefault(it["pair_id"], {
            "pair_id": it["pair_id"], "stratum": it["stratum"], "frame": it["frame"],
            "corpus": it["corpus"], "sid": it["sid"], "seg": it["seg"],
            "mid_start": it["mid_start"], "mid_words": it["mid_words"],
            "trim_words": it["trim_words"], "ext_words": it["ext_words"],
            "label": LABEL[it["pair_id"]], "control": it["sid"].startswith("lehman-"),
            "mid": tuple(fu_pairs[it["pair_id"]]["mid"]),
            "trim": tuple(fu_pairs[it["pair_id"]]["trim"]),
            "ext": tuple(fu_pairs[it["pair_id"]]["ext"]) if fu_pairs[it["pair_id"]].get("ext") else None,
        })
        rec[it["condition"]] = (ai, cls)
        rec[it["condition"] + "_start"] = it["start"]
        rec[it["condition"] + "_words"] = it["words"]
        rec[it["condition"] + "_rule"] = it["rule"]
        rec[it["condition"] + "_log"] = str(Path(path).resolve().relative_to(ROOT)) if not it.get("reuse") else it["reuse"]
    rows = [by_item[it["pair_id"]] for it in plan["items"] if it["condition"] == "alt_short"]
    if len(rows) != 9:
        raise SystemExit(f"expected 9 control rows, got {len(rows)}")

    st = [(r["alt_short"][0], r["trim"][0]) for r in rows]
    lt = [(r["alt_long"][0], r["ext"][0]) for r in rows if r.get("ext")]
    pref = [r for r in rows if r["alt_long_rule"] == "same_end_start_earlier"]
    pref_lt = [(r["alt_long"][0], r["ext"][0]) for r in pref if r.get("ext")]
    same_end_long = [r for r in rows if r["alt_long_rule"] in ("same_end_start_earlier", "no_ext_lengthen_by_trim_delta")]

    stats = dict(
        n=len(rows),
        rates_075={
            "mid": rate(rows, "mid"),
            "alt_short": rate(rows, "alt_short"),
            "trim": rate(rows, "trim"),
            "alt_long": rate(rows, "alt_long"),
            "ext": rate(rows, "ext"),
        },
        mcnemar_075={
            "alt_short_vs_trim": mcnemar(rows, "alt_short", "trim"),
            "alt_long_vs_ext": mcnemar(rows, "alt_long", "ext"),
            "mid_vs_alt_short": mcnemar(rows, "mid", "alt_short"),
            "mid_vs_alt_long": mcnemar(rows, "mid", "alt_long"),
        },
        signs={
            "alt_short_gt_trim": sign_counts(st),
            "alt_long_gt_ext": sign_counts(lt),
            "mid_gt_alt_short": sign_counts([(r["mid"][0], r["alt_short"][0]) for r in rows]),
            "mid_gt_alt_long": sign_counts([(r["mid"][0], r["alt_long"][0]) for r in rows]),
            "preferred_alt_long_gt_ext": sign_counts(pref_lt),
        },
        median_ratio={
            "alt_short_over_trim": sorted(a / b for a, b in st)[len(st) // 2] if len(st) % 2 else None,
            "alt_long_over_ext": (lambda xs: xs[len(xs) // 2])(sorted(a / b for a, b in lt)),
        },
        n_either_alt_event=sum(event(r["alt_short"]) or event(r["alt_long"]) for r in rows),
        n_both_alt_below=sum(not event(r["alt_short"]) and not event(r["alt_long"]) for r in rows),
        preferred_same_end_alt_long_rate=rate(same_end_long, "alt_long"),
        fallback_different_end=[{
            "pair_id": r["pair_id"], "sid": r["sid"], "rule": r["alt_long_rule"],
            "alt_long": r["alt_long"], "ext": r["ext"],
        } for r in rows if r["alt_long_rule"] == "fallback_min_k_same_length"],
    )
    # exact median for even/odd: use statistics
    from statistics import median
    stats["median_ratio"] = dict(
        alt_short_over_trim=median(a / b for a, b in st),
        alt_long_over_ext=median(a / b for a, b in lt),
    )
    (OUT / "midctrl_pairs.json").write_text(json.dumps(rows, indent=1))
    (OUT / "midctrl_stats.json").write_text(json.dumps(stats, indent=1))
    r = stats["rates_075"]
    print("rates ≥75%:")
    for k, v in r.items():
        w = v["wilson95"]
        print(f"  {k:10s} {v['k']}/{v['n']} ({100*v['rate']:.2f}%; {100*w[0]:.2f}–{100*w[1]:.2f})")
    print("mcnemar alt_short vs trim p=", stats["mcnemar_075"]["alt_short_vs_trim"]["mcnemar_exact_p"])
    print("mcnemar alt_long vs ext p=", stats["mcnemar_075"]["alt_long_vs_ext"]["mcnemar_exact_p"])
    print("sign alt_short>trim", stats["signs"]["alt_short_gt_trim"])
    print("sign alt_long>ext", stats["signs"]["alt_long_gt_ext"])
    print("median ratios", stats["median_ratio"])
    print("either alt ≥75%:", stats["n_either_alt_event"], "both below:", stats["n_both_alt_below"])


if __name__ == "__main__":
    main()
