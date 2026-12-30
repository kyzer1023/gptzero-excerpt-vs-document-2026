#!/usr/bin/env python3
"""Write Table 3 and Figure 5 for the same-size mid-sentence control."""
import json, sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, FixedLocator, NullLocator

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT
from analyze import event

BLUE, ORANGE, GREEN, VERM, PURPLE, GREY = "#0072B2", "#E69F00", "#009E73", "#D55E00", "#CC79A7", "#777777"
FLOOR = 1e-4
STAT = json.loads((ROOT / "followup" / "midctrl_stats.json").read_text())
ROWS = json.loads((ROOT / "followup" / "midctrl_pairs.json").read_text())


def pct(v):
    return f"{100*v:.2f}%"


def cell(d):
    w = d["wilson95"]
    return f"{d['k']}/{d['n']} ({100*d['rate']:.2f}%; {100*w[0]:.2f}%–{100*w[1]:.2f}%)"


def wrange(start, n):
    return f"{start+1}–{start+n}"


def fmt_prob(v, _):
    if v >= 0.999:
        return "100%"
    if v >= 0.01:
        return f"{100*v:.0f}%"
    if v >= 0.001:
        return f"{100*v:.1f}%"
    if v <= FLOOR:
        return f"{100*FLOOR:.2f}%"
    return f"{100*v:.2g}%"


def table_md():
    r = STAT["rates_075"]
    ms, ml = STAT["mcnemar_075"]["alt_short_vs_trim"], STAT["mcnemar_075"]["alt_long_vs_ext"]
    ss, sl = STAT["signs"]["alt_short_gt_trim"], STAT["signs"]["alt_long_gt_ext"]
    lines = [
        "",
        "## Table 3. Same-size mid-sentence controls for the 9 windows at or above 75% AI mid-sentence",
        "",
        "Each flagged window is paired with two further cuts of the same lengths as its sentence-trimmed and sentence-extended versions, still ending mid-sentence. In 15 of 18 controls the last word is the same as the original mid-sentence window (only the start moves). Two longer controls (ficino 1–300, lisa_7016 1–300) start at the beginning of their source, so they use the smallest start that keeps the extend length and a mid-sentence end. One window has no later sentence end; its longer control is lengthened by the trim amount, still with the same last word. Event: AI probability ≥ 0.75 with class other than `mixed`.",
        "",
        "| Condition | ≥75% AI (Wilson 95%) |",
        "| --- | --- |",
        f"| Original mid-sentence window | {cell(r['mid'])} |",
        f"| Same-size mid-sentence, shorter (alt_short) | {cell(r['alt_short'])} |",
        f"| Sentence-trimmed (same length as alt_short) | {cell(r['trim'])} |",
        f"| Same-size mid-sentence, longer (alt_long) | {cell(r['alt_long'])} |",
        f"| Sentence-extended (same length as alt_long) | {cell(r['ext'])} |",
        "",
        f"Exact McNemar on the 75% event (discordant pairs only): alt_short vs trimmed {ms['a_only']} vs {ms['b_only']} of {ms['n']}, *p* = {ms['mcnemar_exact_p']:.4g}; alt_long vs extended {ml['a_only']} vs {ml['b_only']} of {ml['n']}, *p* = {ml['mcnemar_exact_p']:.4g}. Exact sign test on the raw scores: alt_short > trimmed in {ss['greater']}/{ss['n']} (*p* = {ss['exact_p']:.2e}); alt_long > extended in {sl['greater']}/{sl['n']} (*p* = {sl['exact_p']:.2e}). Median score ratio alt / completed-sentence: {STAT['median_ratio']['alt_short_over_trim']:.1f} (shorter) and {STAT['median_ratio']['alt_long_over_ext']:.1f} (longer). {STAT['n_either_alt_event']} of 9 windows stayed at or above 75% in at least one mid-sentence control; {STAT['n_both_alt_below']} fell below 75% in both.",
        "",
        "| Window | Mid-sentence AI | Same-size mid-sentence, shorter | Sentence-trimmed | Same-size mid-sentence, longer | Sentence-extended |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for r in ROWS:
        ext = "no later sentence end" if r["ext"] is None else f"{r['ext'][0]:.4f}"
        long_note = r["alt_long"][0]
        long_s = f"{long_note:.4f}"
        if r["alt_long_rule"] == "fallback_min_k_same_length":
            long_s += "†"
        elif r["alt_long_rule"] == "no_ext_lengthen_by_trim_delta":
            long_s += "‡"
        ctrl = " (control)" if r["control"] else ""
        lines.append(
            f"| {r['label']}{ctrl} | {r['mid'][0]:.4f} | {r['alt_short'][0]:.4f} "
            f"(words {wrange(r['alt_short_start'], r['alt_short_words'])}) | {r['trim'][0]:.4f} | "
            f"{long_s} (words {wrange(r['alt_long_start'], r['alt_long_words'])}) | {ext} |"
        )
    lines += [
        "",
        "† Longer control could not keep the same last word (document or segment starts at the original window); fallback is the smallest start giving the extend length and a mid-sentence end.",
        "‡ No later sentence end; longer control is lengthened by the trim amount and keeps the same last word.",
        "",
        "Full-sentence (trimmed or extended) passages at or above 75% AI in this control: **0**. Same-size mid-sentence controls at or above 75% AI: **5 of 9** shorter and **4 of 9** longer.",
        "",
    ]
    return "\n".join(lines)


def update_tables():
    path = ROOT / "research" / "followup_tables.md"
    text = path.read_text()
    mark = "## Table 3. Same-size mid-sentence controls"
    if mark in text:
        text = text[:text.index(mark)].rstrip() + "\n"
    path.write_text(text + table_md())
    print("updated", path)


def fig5():
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 6.4), sharey=True)
    fig.subplots_adjust(left=0.30, right=0.98, top=0.88, bottom=0.18, wspace=0.16)
    labels = [r["label"] + (" (control)" if r["control"] else "") + (" (no ext)" if r["ext"] is None else "") for r in ROWS]
    y = list(range(len(ROWS) - 1, -1, -1))  # first row at top

    def clip(v):
        return max(v, FLOOR)

    for ax, title, alt, completed, alt_color, comp_color, missing in (
        (axes[0], "(a) Shorter cuts, same length", "alt_short", "trim", ORANGE, BLUE, None),
        (axes[1], "(b) Longer cuts, same length", "alt_long", "ext", ORANGE, GREEN, "no ext"),
    ):
        for yi, r in zip(y, ROWS):
            mid = clip(r["mid"][0])
            av = clip(r[alt][0])
            cv = r.get(completed)
            # Mid sits slightly above the row so a 100% mid mark is not hidden by a 100% control.
            ax.plot([mid, mid], [yi, yi + 0.22], color=VERM, lw=0.5, zorder=3, alpha=0.6)
            ax.plot(mid, yi + 0.22, marker="o", ms=6, mfc="white", mec=VERM, mew=1.2, zorder=4)
            if cv is None:
                ax.plot(av, yi, marker="s", ms=7, color=alt_color, zorder=5)
            else:
                cval = clip(cv[0])
                ax.plot([av, cval], [yi, yi], color="#BBBBBB", lw=1.0, zorder=2)
                ax.plot(av, yi, marker="s", ms=7, color=alt_color, zorder=5)
                ax.plot(cval, yi, marker="^", ms=7, color=comp_color, zorder=5)
            if r["control"]:
                ax.axhspan(yi - 0.4, yi + 0.4, color=PURPLE, alpha=0.08, zorder=0)
            if alt == "alt_long" and r["alt_long_rule"] == "fallback_min_k_same_length":
                ax.plot(av, yi, marker="s", ms=7, mfc="white", mec=alt_color, mew=1.3, zorder=6)
        ax.axvline(0.75, color=GREY, ls="--", lw=0.8, zorder=1)
        ax.set_xscale("log")
        ax.set_xlim(FLOOR, 1.6)
        ax.set_ylim(-0.7, len(ROWS) - 0.3)
        ax.xaxis.set_major_locator(FixedLocator([1e-4, 1e-3, 1e-2, 0.1, 1]))
        ax.xaxis.set_minor_locator(NullLocator())
        ax.xaxis.set_major_formatter(FuncFormatter(fmt_prob))
        ax.set_xlabel("AI probability")
        ax.set_title(title, loc="left", pad=8)
        ax.text(0.75, 1.02, "75%", transform=ax.get_xaxis_transform(),
                ha="center", va="bottom", color=GREY, fontsize=7)
        ax.grid(axis="x", color="#DDDDDD", lw=0.5)
        ax.tick_params(axis="y", length=0)
        for spine in ("top", "right", "left"):
            ax.spines[spine].set_visible(False)
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(labels, fontsize=8)
    axes[1].tick_params(labelleft=False)
    handles = [
        Line2D([], [], marker="o", ls="", mfc="white", mec=VERM, mew=1.2, markersize=7, label="Original mid-sentence window"),
        Line2D([], [], marker="s", ls="", color=ORANGE, markersize=7, label="Same-size mid-sentence control"),
        Line2D([], [], marker="s", ls="", mfc="white", mec=ORANGE, mew=1.3, markersize=7, label="Longer control, different last word (fallback)"),
        Line2D([], [], marker="^", ls="", color=BLUE, markersize=7, label="Sentence-trimmed (panel a)"),
        Line2D([], [], marker="^", ls="", color=GREEN, markersize=7, label="Sentence-extended (panel b)"),
        Line2D([], [], color=GREY, ls="--", lw=0.8, label="75% AI threshold"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=2, bbox_to_anchor=(0.62, 0.01),
               frameon=True, facecolor="white", edgecolor="#CCCCCC", fontsize=8,
               handlelength=1.8, columnspacing=1.4)
    path = ROOT / "research" / "charts" / "fig5-midctrl.png"
    fig.savefig(path, dpi=300)
    plt.close(fig)
    print("wrote", path)


if __name__ == "__main__":
    update_tables()
    fig5()
