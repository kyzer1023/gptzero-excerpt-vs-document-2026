#!/usr/bin/env python3
"""Write Table 2 (research/followup_tables.md) and Figure 4 (research/charts/fig4-paired-endings.png)
from followup/followup_stats.json and followup/followup_pairs.json. No network, no credentials."""
import json, math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT

OUT = ROOT / "followup"
stats = json.loads((OUT / "followup_stats.json").read_text())
pairs = json.loads((OUT / "followup_pairs.json").read_text())


def pct(x, d=2):
    if x is None:
        return "—"
    v = 100 * x
    return f"{v:.{d}f}%" if v >= 0.01 or v == 0 else f"{v:.1e}%"


def ci(w):
    return "—" if not w else f"{pct(w[0])}–{pct(w[1])}"


def pfmt(p):
    return "1" if p >= 0.9995 else (f"{p:.3f}" if p >= 0.001 else f"{p:.1e}")


def rate_row(label, block, thr="thr0.75", conds=("mid", "trim", "ext")):
    r = block[thr]["rates"]
    cells = []
    for c in conds:
        if c not in r:
            cells.append("—")
            continue
        v = r[c]
        cells.append(f"{v['k']}/{v['n']} ({pct(v['rate'])}; {ci(v['wilson95'])})")
    return f"| {label} | " + " | ".join(cells) + " |"


def pair_row(label, block, c, thr="thr0.75"):
    p = block[thr]["pairs"].get(c)
    if not p:
        return None
    s = p["survive"]
    surv = f"{s['k']}/{s['n']}" + (f" ({ci(s['wilson95'])})" if s["n"] else "")
    return (f"| {label} | mid vs {c} | {p['n']} | {p['both_event']} | {p['mid_only']} | {p['other_only']} | {p['neither']} | "
            f"{pfmt(p['mcnemar_exact_p'])} | {surv} |")


blocks = [("Score-blind sample S+N", stats["primary_S_plus_N"]),
          ("  of which S (reused mid scores)", stats["primary_S_only"]),
          ("  of which N (new genres, all new scans)", stats["primary_N_only"]),
          ("  study frames only", stats["primary_study_frames"]),
          ("  hunt frames only", stats["primary_hunt_frames"]),
          ("Tail census T (mid already ≥5% AI; score-selected)", stats["tail_T"]),
          ("  T without the Lehman controls", stats["tail_T_excluding_controls"]),
          ("500-word check (SEC500, trim only)", stats["sec500"]),
          ("All pairs pooled (sensitivity; score-selected)", stats["all_pairs_sensitivity"])]

lines = ["## Table 2. Windows at or above 75% AI by condition, and paired comparison\n",
         "Event: AI probability ≥ 0.75 with class other than `mixed`. Cells are events/windows (rate; Wilson 95% interval). "
         "The mid-sentence member of every pair is the logged scan of the fixed-length window; trimmed and extended members are the same "
         "window cut back to its last full sentence or continued to the next sentence end.\n",
         "| Sample | Mid-sentence | Sentence-trimmed | Sentence-extended |", "| --- | --- | --- | --- |"]
for label, b in blocks:
    lines.append(rate_row(label, b))
lines += ["", "### Paired 2×2 (exact McNemar on discordant pairs)\n",
          "| Sample | Comparison | Pairs | Event in both | Mid-sentence only | Other only | Neither | Exact McNemar p | Mid-sentence events still ≥75% (Wilson) |",
          "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |"]
for label, b in blocks:
    for c in ("trim", "ext"):
        row = pair_row(label, b, c)
        if row:
            lines.append(row)
for thr, name in (("thr0.5", "50%"), ("thr0.1", "10%")):
    lines += ["", f"### Same comparison at the {name} AI threshold\n", "| Sample | Mid-sentence | Sentence-trimmed | Sentence-extended |", "| --- | --- | --- | --- |"]
    for label, b in blocks[:1] + blocks[5:6] + blocks[8:9]:
        lines.append(rate_row(label, b, thr))
lines += ["", "### Signed score shift (mid-sentence minus completed-sentence AI probability)\n",
          "| Sample | Variant | Pairs | Median shift | 95th pct | Mid > variant | Mid < variant | Exact sign-test p |",
          "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
for label, b in blocks:
    for c, v in b["signed_shift_mid_minus_other"].items():
        lines.append(f"| {label} | {c} | {v['n']} | {v['median']:.2e} | {v['p95']:.2e} | {v['mid_gt']} | {v['mid_lt']} | {v['sign_test_p']:.1e} |")
lines += ["", "### Score-blind sample by genre frame (events at ≥75% / windows)\n", "| Frame | Pairs | Mid-sentence | Trimmed | Extended | Mid ≥10% | Trimmed ≥10% | Extended ≥10% |", "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
for f, d in stats["by_frame_primary"].items():
    t, t1 = d["thr0.75"]["rates"], d["thr0.1"]["rates"]
    lines.append(f"| {f} | {t['mid']['n']} | {t['mid']['k']} | {t['trim']['k']} | {t['ext']['k']} | {t1['mid']['k']} | {t1['trim']['k']} | {t1['ext']['k']} |")
lines += ["", "### Mid-sentence windows at or above 75% AI, and their completed-sentence versions\n",
          "| Stratum | Frame | Window | Mid-sentence AI | Trimmed AI | Extended AI |", "| --- | --- | --- | ---: | ---: | ---: |"]
for e in stats["mid_events_ge_075"]:
    ext = "no later sentence end" if e["ext_ai"] is None else f"{e['ext_ai']:.4f}"
    lines.append(f"| {e['stratum']} | {e['frame']} | {e['sid']} words {e['start']+1}–{e['start']+e['size']} | {e['mid_ai']:.4f} | {e['trim_ai']:.4f} | {ext} |")
lines.append(f"\nFull-sentence (trimmed or extended) passages at or above 75% AI: **{len(stats['full_sentence_events_ge_075'])}**.\n")
(ROOT / "research" / "followup_tables.md").write_text("\n".join(lines) + "\n")

# ---------------- Figure 4 ----------------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

plt.rcParams.update({"font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9, "xtick.labelsize": 8, "ytick.labelsize": 8,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": "white",
                     "axes.facecolor": "white", "savefig.facecolor": "white", "axes.axisbelow": True})
BLUE, ORANGE, GREEN, VERM, PURPLE, GREY = "#0072B2", "#E69F00", "#009E73", "#D55E00", "#CC79A7", "#777777"
FLOOR = 1e-9
groups = {"blind": [p for p in pairs if p["stratum"] in ("S", "N")],
          "t": [p for p in pairs if p["stratum"] == "T" and p["frame"] != "control"],
          "ctrl": [p for p in pairs if p["stratum"] == "T" and p["frame"] == "control"],
          "sec": [p for p in pairs if p["stratum"] == "SEC500"]}
style = {"blind": dict(marker="o", s=14, color=BLUE, alpha=0.45, lw=0),
         "sec": dict(marker="s", s=22, color=GREEN, alpha=0.8, lw=0),
         "t": dict(marker="^", s=34, color=VERM, alpha=0.9, lw=0),
         "ctrl": dict(marker="D", s=30, color=PURPLE, alpha=0.9, lw=0)}
names = {"blind": "Score-blind sample (S+N)", "sec": "500-word check", "t": "Tail census T (≥5% mid-sentence AI)",
         "ctrl": "Tail census T, Lehman controls"}


def fmt_prob(v, _=None):
    if v >= 0.99:
        return "1"
    e = int(round(math.log10(v)))
    return rf"$10^{{{e}}}$"


fig = plt.figure(figsize=(11.0, 4.7))
axes = [fig.add_axes([0.065, 0.335, 0.265, 0.54]), fig.add_axes([0.395, 0.335, 0.265, 0.54]), fig.add_axes([0.735, 0.335, 0.245, 0.54])]
for ax, cond, title, ylabel in ((axes[0], "trim", "(a) Mid-sentence vs sentence-trimmed", "AI probability, trimmed to last full sentence"),
                                (axes[1], "ext", "(b) Mid-sentence vs sentence-extended", "AI probability, extended to next sentence end")):
    for key in ("blind", "sec", "t", "ctrl"):
        pts = [(max(p["mid"][0], FLOOR), max(p[cond][0], FLOOR)) for p in groups[key] if p.get(cond)]
        if pts:
            ax.scatter(*zip(*pts), zorder=3 if key in ("t", "ctrl") else 2, **style[key])
    ax.plot([FLOOR, 1.5], [FLOOR, 1.5], color="#333333", lw=0.8, zorder=1)
    ax.axvline(0.75, color=GREY, ls="--", lw=0.8, zorder=1)
    ax.axhline(0.75, color=GREY, ls="--", lw=0.8, zorder=1)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(FLOOR, 1.5); ax.set_ylim(FLOOR, 1.5)
    ticks = [1e-9, 1e-7, 1e-5, 1e-3, 1e-1, 1]
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_locator(FixedLocator(ticks)); axis.set_minor_locator(NullLocator())
        axis.set_major_formatter(FuncFormatter(fmt_prob))
    ax.set_xlabel("AI probability, window cut mid-sentence")
    ax.set_ylabel(ylabel)
    ax.set_title(title, loc="left", pad=8)
    ax.grid(color="#DDDDDD", lw=0.5)

ax = axes[2]
blind = groups["blind"]
n = len(blind)
for cond, color, label in (("mid", VERM, "Mid-sentence"), ("trim", BLUE, "Sentence-trimmed"), ("ext", GREEN, "Sentence-extended")):
    xs = sorted(max(p[cond][0], FLOOR) for p in blind if p.get(cond))
    ys = [(len(xs) - i) / len(xs) for i in range(len(xs))]
    ax.plot(xs, ys, color=color, lw=1.5, drawstyle="steps-post", zorder=3)
ax.axvline(0.75, color=GREY, ls="--", lw=0.8, zorder=1)
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlim(1e-8, 1.5); ax.set_ylim(0.8 / n, 1.2)
ax.xaxis.set_major_locator(FixedLocator([1e-8, 1e-6, 1e-4, 1e-2, 1])); ax.xaxis.set_minor_locator(NullLocator())
ax.xaxis.set_major_formatter(FuncFormatter(fmt_prob))
ax.yaxis.set_major_locator(FixedLocator([1, 0.1, 0.01, 1 / n]))
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: (f"{100*v:.0f}%" if v >= 0.995 else f"{100*v:.2g}%") if v > 1.5 / n else f"1/{n}"))
ax.yaxis.set_minor_locator(NullLocator())
ax.set_xlabel("AI probability"); ax.set_ylabel("Share of windows at or above x")
ax.set_title(f"(c) Score-blind sample, CCDF (n={n})", loc="left", pad=8)
ax.grid(color="#DDDDDD", lw=0.5)

handles = [Line2D([], [], marker=style[k]["marker"], ls="", color=style[k]["color"], markersize=6, label=names[k])
           for k in ("blind", "sec", "t", "ctrl")]
handles += [Line2D([], [], color=VERM, lw=1.6, label="Mid-sentence (panel c)"),
            Line2D([], [], color=BLUE, lw=1.6, label="Sentence-trimmed (panel c)"),
            Line2D([], [], color=GREEN, lw=1.6, label="Sentence-extended (panel c)"),
            Line2D([], [], color="#333333", lw=0.8, label="y = x (no change)"),
            Line2D([], [], color=GREY, ls="--", lw=0.8, label="75% AI threshold")]
fig.legend(handles=handles, loc="lower center", ncol=3, bbox_to_anchor=(0.5, 0.01), frameon=True, facecolor="white",
           edgecolor="#CCCCCC", fontsize=8, handlelength=1.8, columnspacing=1.8)
path = ROOT / "research" / "charts" / "fig4-paired-endings.png"
fig.savefig(path, dpi=300)
plt.close(fig)
print("wrote", path)
