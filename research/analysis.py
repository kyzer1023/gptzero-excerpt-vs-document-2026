#!/usr/bin/env python3
"""Regenerate December GPTZero tables and figures from local logs."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
import hashlib
import json
import math
import re
from pathlib import Path
from statistics import mean, median, quantiles

ROOT = Path(__file__).resolve().parents[1]
RUNS = [Path("scans/20261201T185138Z-b3ff82b2d2074dd192eb0f62e832ce47")]  # default: run 1; pass --run-dir again for more
THRESHOLD = 0.75
Z = 1.96
DOMAIN_NAMES = {
    "hansard_congressional": "Hansard",
    "lecture_catalogue": "Public lectures",
    "univ_press_criticism": "Literary criticism",
    "control": "Lehman releases",
    "congressional_record": "Congressional Record",
    "academic_book_review": "Book reviews",
    "museum_essay": "Museum essays",
    "ngo_report": "NGO/think-tank reports",
}
WAVES = {"corpus_candidates.csv": "first wave", "corpus_expansion.csv": "expansion 1",
         "corpus_expansion2.csv": "expansion 2"}
COHORT_NAMES = {"study": "Study", "control": "Lehman controls"}
COLORS = ("#285994", "#ab5526", "#227367")


@dataclass(frozen=True)
class Prediction:
    log: str
    source_id: str
    domain: str
    scheme: str
    size: int | None
    stride: int | None
    start_word: int
    word_count: int
    predicted_class: str | None
    ai_probability: float | None
    wave: str = ""
    ends_sentence: bool | None = None

    @property
    def ending(self):
        if self.scheme == "full" or self.ends_sentence is None:
            return "n/a"
        return "sentence boundary" if self.ends_sentence else "mid-sentence"

    @property
    def journal(self):
        return self.source_id.split("-")[0] if self.domain == "univ_press_criticism" else ""

    @property
    def cohort(self):
        return "control" if self.domain == "control" else "study"


def read_inputs(run_dirs, manifests):
    rows = []
    for manifest in manifests:
        wave = WAVES.get(manifest.name, manifest.stem)
        with manifest.open(encoding="utf-8-sig", newline="") as handle:
            rows.extend({**row, "_wave": wave} for row in csv.DictReader(handle))
    corpus = {row["source_id"]: row for row in rows}
    if len(corpus) != len(rows):
        raise ValueError("Duplicate source ID in the corpus manifest")

    predictions = []
    usage = {}
    requested_versions, aliases, returned_versions = set(), set(), set()
    seen = set()
    failed = []
    logs = [(run_dir, path) for run_dir in run_dirs for path in sorted(run_dir.glob("*.json"))]
    for run_dir, path in logs:
        log = json.loads(path.read_text(encoding="utf-8"))
        endpoint = log.get("endpoint", "")
        if not endpoint.endswith(("/v3/usage-stats", "/v2/predict/text")):
            continue
        body = log.get("response_body")
        if isinstance(body, str):
            body = json.loads(body)
        body = body if log["http_status"] == 200 and isinstance(body, dict) else {}
        if endpoint.endswith("/v3/usage-stats"):
            data = body["data"]
            usage.setdefault(run_dir.name, {})[log["usage_point"]] = {
                "log": f"{run_dir.name}/{path.name}", "timestamp": log["timestamp"],
                **{key: data[key] for key in ("plan", "credits_left", "credits_used")},
            }
            continue

        if log["http_status"] != 200:  # failed request (e.g. transport timeout): not a prediction
            failed.append({"log": f"{run_dir.name}/{path.name}", "http_status": log["http_status"],
                           "transport_error": log.get("transport_error"), "source_id": log.get("source_id"),
                           "scheme": log.get("scheme"), "size": log.get("size"),
                           "start_word": log.get("start_word"), "word_count": log.get("word_count")})
            continue
        documents = body.get("documents") or []
        document = documents[0] if documents else {}
        prob = (document.get("class_probabilities") or {}).get("ai")
        label = document.get("predicted_class")
        fields = {key: log[key] for key in (
            "source_id", "domain", "scheme", "size", "stride", "start_word", "word_count"
        )}
        metadata = corpus[fields["source_id"]]
        if fields["domain"] != metadata["domain"]:
            raise ValueError(f"Manifest domain mismatch in {path.name}")
        if fields["scheme"] == "full" and (
            fields["word_count"] != int(metadata["est_word_count"])
            or log["input_sha256"] != metadata["text_sha256"]
        ):
            raise ValueError(f"Manifest text mismatch in {path.name}")
        key = tuple(fields[field] for field in ("source_id", "scheme", "size", "start_word"))
        if key in seen:
            raise ValueError(f"Duplicate prediction for source, scheme, size and offset in {path.name}")
        seen.add(key)
        predictions.append(Prediction(
            log=f"{run_dir.name}/{path.name}", **fields,
            predicted_class=label if label in ("ai", "human", "mixed") else None,
            ai_probability=prob if type(prob) in (int, float) and 0 <= prob <= 1 else None,
            wave=metadata["_wave"],
        ))
        requested_versions.add(log["modelVersion"])
        aliases.add(log["modelAlias"])
        if "version" in document:
            returned_versions.add(document["version"])
    return predictions, corpus, {
        "requested_model_versions": sorted(requested_versions),
        "logged_model_aliases": sorted(aliases),
        "returned_document_versions": sorted(returned_versions),
        "usage_checkpoints": usage,
        "failed_requests": failed,
    }


def distribution(values):
    if not values:
        return dict.fromkeys(("mean", "median", "min", "max", "p05", "p25", "p75", "p95")) | {"n": 0}
    # Inclusive quantiles linearly interpolate at zero-based index p * (n - 1).
    percentiles = quantiles(values, n=100, method="inclusive") if len(values) > 1 else values * 99
    return {
        "n": len(values), "mean": mean(values), "median": median(values),
        "min": min(values), "max": max(values),
        **{f"p{p:02d}": percentiles[p - 1] for p in (5, 25, 75, 95)},
    }


def wilson(successes, n):
    # With p = successes/n, divide p + z²/(2n) ± z*sqrt(p*(1-p)/n + z²/(4n²))
    # by 1 + z²/n. Use exact boundary endpoints for zero or all successes.
    if not n:
        return None
    p = successes / n
    center = p + Z**2 / (2 * n)
    margin = Z * math.sqrt(p * (1 - p) / n + Z**2 / (4 * n**2))
    scale = 1 + Z**2 / n
    return [0.0 if not successes else (center - margin) / scale,
            1.0 if successes == n else (center + margin) / scale]


def rule_of_three(n):
    # Approximate 95% upper bound on a rate after zero events: 3/n.
    return None if n <= 0 else 3 / n


def scan_summary(rows):
    classes = Counter(row.predicted_class for row in rows if row.predicted_class is not None)
    classified = sum(classes.values())
    ai = distribution([row.ai_probability for row in rows if row.ai_probability is not None])
    return {
        "scans": len(rows), "missing_ai_probability": len(rows) - ai["n"],
        "missing_predicted_class": len(rows) - classified, "ai_probability": ai,
        "classes": {label: classes[label] for label in ("ai", "human", "mixed")},
        "mixed": {"count": classes["mixed"], "n": classified,
                  "rate": classes["mixed"] / classified if classified else None},
    }


def is_flip(window, parent):
    return (
        parent is not None and parent.ai_probability is not None and parent.ai_probability < THRESHOLD
        and window.ai_probability is not None and window.ai_probability >= THRESHOLD
        and window.predicted_class in ("ai", "human")
    )


def window_summary(rows, parents):
    summary = scan_summary(rows)
    parent_below, parent_at_or_above, parent_missing, eligible, flips = 0, 0, 0, 0, 0
    unscanned_eligible, scanned_eligible = 0, 0
    deltas = []
    for row in rows:
        parent = parents.get(row.source_id)
        if parent is None:
            # Parent not scanned by design (expansion 2): only allowed when the window is below
            # threshold, so the window cannot be a flip whatever the parent scores.
            if row.ai_probability is None or row.predicted_class is None:
                continue
            if row.ai_probability >= THRESHOLD:
                raise ValueError(f"Window >= threshold without a parent scan: {row.log}")
            eligible += 1
            unscanned_eligible += 1
            continue
        if parent.ai_probability is None:
            parent_missing += 1
            continue
        if row.ai_probability is not None:
            deltas.append(row.ai_probability - parent.ai_probability)
        if parent.ai_probability >= THRESHOLD:
            parent_at_or_above += 1
            continue
        parent_below += 1
        if row.ai_probability is None or row.predicted_class is None:
            continue
        eligible += 1
        scanned_eligible += 1
        flips += is_flip(row, parent)
    summary["flip"] = {
        "count": flips, "n": eligible, "rate": flips / eligible if eligible else None,
        "wilson_95_ci": wilson(flips, eligible),
        "rule_of_three_upper": rule_of_three(eligible) if flips == 0 else None,
        "parent_below_threshold": parent_below, "parent_at_or_above_threshold": parent_at_or_above,
        "parent_ai_missing": parent_missing,
        "ineligible_missing_window_outcome_below_threshold": parent_below - scanned_eligible,
        "eligible_parent_scanned": scanned_eligible,
        "eligible_parent_unscanned_window_below_threshold": unscanned_eligible,
        "parent_scanned_only": {
            "count": flips, "n": scanned_eligible,
            "rate": flips / scanned_eligible if scanned_eligible else None,
            "wilson_95_ci": wilson(flips, scanned_eligible),
        },
    }
    summary["absolute_delta"] = distribution([abs(delta) for delta in deltas])
    summary["signed_delta"] = distribution(deltas)
    return summary


def group_summaries(rows, dimensions, summarize):
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(getattr(row, name) for name in dimensions)].append(row)
    return [
        {"group": dict(zip(dimensions, key)), **summarize(group)}
        for key, group in sorted(groups.items())
    ]


def score_record(row):
    return {
        "log": row.log, "source_id": row.source_id, "domain": row.domain,
        "word_count": row.word_count, "predicted_class": row.predicted_class,
        "ai_probability": row.ai_probability,
    }



def share_above(rows, thresholds=(0.01, 0.10, 0.50, 0.75)):
    values = [row.ai_probability for row in rows if row.ai_probability is not None]
    n = len(values)
    out = {}
    for threshold in thresholds:
        count = sum(value >= threshold for value in values)
        key = f"ge_{str(threshold).replace('.', '_')}"
        out[key] = {
            "threshold": threshold, "count": count, "n": n,
            "rate": count / n if n else None,
        }
    return out


def document_flip_summary(window_rows, parents):
    by_doc = {}
    for row in window_rows:
        rec = by_doc.setdefault(row.source_id, {"domain": row.domain, "sizes": set(), "flip_sizes": set()})
        rec["sizes"].add(row.size)
        if is_flip(row, parents.get(row.source_id)):
            rec["flip_sizes"].add(row.size)
    n = len(by_doc)
    count = sum(1 for rec in by_doc.values() if rec["flip_sizes"])
    by_domain = []
    for domain in sorted({rec["domain"] for rec in by_doc.values()}):
        subset = [rec for rec in by_doc.values() if rec["domain"] == domain]
        by_domain.append({
            "domain": domain,
            "count": sum(1 for rec in subset if rec["flip_sizes"]),
            "n": len(subset),
        })
    by_size = []
    for size in sorted({size for rec in by_doc.values() for size in rec["sizes"]}):
        subset = [rec for rec in by_doc.values() if size in rec["sizes"]]
        by_size.append({
            "size": size,
            "count": sum(1 for rec in subset if size in rec["flip_sizes"]),
            "n": len(subset),
        })
    return {"count": count, "n": n, "by_domain": by_domain, "by_size": by_size}


def analyze(predictions, corpus, metadata, run_dirs, manifests):
    parents = {row.source_id: row for row in predictions if row.scheme == "full"}
    windows = [row for row in predictions if row.scheme != "full"]
    if not parents.keys() <= corpus.keys() or len(predictions) - len(windows) != len(parents):
        raise ValueError("Expected at most one full-document log per manifest source")
    # Expansion-2 sources may lack a parent scan by design (see METHODOLOGY_EXPANSION2.md).
    unscanned = sorted(corpus.keys() - parents.keys())
    if not windows:
        raise ValueError("No window logs found")

    for row in windows:
        expected_stride = {"non-overlap": row.size, "half-stride": row.size // 2}[row.scheme]
        if (row.stride != expected_stride or row.word_count != row.size
                or row.start_word < 0 or row.start_word % row.stride
                or row.start_word + row.size > int(corpus[row.source_id]["est_word_count"])):
            raise ValueError(f"Invalid window metadata in {row.log}")

    stats = {
        "run_dirs": [str(path) for path in run_dirs], "corpus_csvs": [str(path) for path in manifests],
        "prediction_logs": len(predictions), "window_logs": len(windows),
        "full_document_logs": len(parents),
        "sources_without_parent_scan": len(unscanned),
        "study_publication_year_range": [
            fn(int(row["year"]) for row in corpus.values() if row["domain"] != "control")
            for fn in (min, max)
        ],
        "window_design": [
            dict(zip(("scheme", "size", "stride"), key))
            for key in sorted({(row.scheme, row.size, row.stride) for row in windows})
        ],
        "definitions": {
            "ai_threshold": THRESHOLD,
            "flip": "AI probability >= threshold and valid predicted_class != mixed; parent AI < threshold.",
            "flip_denominator": "Windows with usable AI probability and class whose parent's AI is below threshold.",
            "mixed_denominator": "Scans with a usable predicted_class.",
            "delta": "Window AI probability minus full parent AI probability, using every scorable pair.",
            "wilson_z": Z,
            "wilson_formula": "(p + z²/(2n) ± z * sqrt(p(1-p)/n + z²/(4n²))) / (1 + z²/n), p=k/n.",
            "wilson_scope": "Nominal two-sided 95% intervals treating requests as binomial trials; windows share parents and often overlap.",
            "rule_of_three": "Approximate 95% upper bound after zero events in n trials: 3/n. Reported only for zero-flip rows.",
            "document_flip": "A document contributes to the clustered count if at least one of its eligible windows is a flip.",
            "quantiles": "Linear interpolation at zero-based rank p * (n - 1) in the sorted values.",
            "scale": "Probabilities, deltas and rates are fractions. Word spans in flip records are inclusive and one-based.",
        },
        **metadata,
        "logged_word_cost": sum(row.word_count for row in predictions),
    }
    usage = stats["usage_checkpoints"]
    # Per run: usage-stats "start" to "end"; a run stopped by a transport error has no "end",
    # so its last logged usage-stats checkpoint is used and the run is flagged.
    stats["credits_used_by_run"] = {}
    stats["credits_balance_change_by_run"] = {}
    stats["runs_without_end_checkpoint"] = []
    for name, points in usage.items():
        last = points.get("end")
        if last is None:
            stats["runs_without_end_checkpoint"].append(name)
            last = max(points.values(), key=lambda point: point["log"])
        stats["credits_used_by_run"][name] = last["credits_used"] - points["start"]["credits_used"]
        stats["credits_balance_change_by_run"][name] = points["start"]["credits_left"] - last["credits_left"]
    stats["credits_used_total"] = sum(stats["credits_used_by_run"].values())
    stats["logged_word_cost_by_run"] = {}
    for row in predictions:
        run = row.log.split("/")[0]
        stats["logged_word_cost_by_run"][run] = stats["logged_word_cost_by_run"].get(run, 0) + row.word_count
    stats["cohorts"] = {}

    def summarize_windows(rows):
        return window_summary(rows, parents)

    for cohort in COHORT_NAMES:
        full_rows = [row for row in parents.values() if row.cohort == cohort]
        window_rows = [row for row in windows if row.cohort == cohort]
        cohort_stats = {
            "full_documents": {
                "overall": scan_summary(full_rows),
                "by_domain": group_summaries(full_rows, ("domain",), scan_summary),
                "scores": [
                    {**score_record(row), **{key: corpus[row.source_id][key]
                                          for key in ("title", "author", "year", "proof_url")}}
                    for row in full_rows
                ],
            },
            "windows": {"overall": summarize_windows(window_rows)},
            "flips": [
                {
                    **score_record(row), "scheme": row.scheme, "size": row.size, "stride": row.stride,
                    "start_word_0based": row.start_word,
                    "word_span_1based": [row.start_word + 1, row.start_word + row.word_count],
                    "parent": score_record(parents[row.source_id]),
                }
                for row in window_rows if is_flip(row, parents.get(row.source_id))
            ],
        }
        breakdowns = {
            "by_domain": ("domain",), "by_scheme": ("scheme",), "by_size": ("size",),
            "by_stride": ("stride",), "by_scheme_size_stride": ("scheme", "size", "stride"),
            "by_domain_scheme_size_stride": ("domain", "scheme", "size", "stride"),
            "by_ending": ("ending",), "by_ending_size": ("ending", "size"),
            "by_wave": ("wave",), "by_wave_scheme": ("wave", "scheme"), "by_journal": ("journal",),
        }
        if cohort == "control":
            breakdowns["by_source"] = ("source_id",)
            breakdowns["by_source_scheme_size_stride"] = ("source_id", "scheme", "size", "stride")
        for name, dimensions in breakdowns.items():
            cohort_stats["windows"][name] = group_summaries(window_rows, dimensions, summarize_windows)
        cohort_stats["document_flips"] = document_flip_summary(window_rows, parents)
        cohort_stats["document_flips_subsets"] = {
            "non-overlap": document_flip_summary([r for r in window_rows if r.scheme == "non-overlap"], parents),
            "expansion 2": document_flip_summary([r for r in window_rows if r.wave == "expansion 2"], parents),
            "litcrit": document_flip_summary([r for r in window_rows if r.journal == "litcrit"], parents),
            "sentence boundary": document_flip_summary([r for r in window_rows if r.ending == "sentence boundary"], parents),
            "mid-sentence": document_flip_summary([r for r in window_rows if r.ending == "mid-sentence"], parents),
        }
        scored = [row for row in window_rows if row.ai_probability is not None]
        cohort_stats["windows"]["excerpt_ai_shares"] = share_above(scored)
        cohort_stats["windows"]["excerpt_ai_shares_by_ending"] = {
            ending: share_above([row for row in scored if row.ending == ending])
            for ending in ("sentence boundary", "mid-sentence")
        }
        cohort_stats["windows"]["excerpt_ai_shares_by_size"] = {
            str(size): share_above([row for row in scored if row.size == size]) for size in (300, 500, 750)
        }
        cohort_stats["flips_by_ending"] = Counter(
            row.ending for row in window_rows if is_flip(row, parents.get(row.source_id)))
        stats["cohorts"][cohort] = cohort_stats
    return stats


def pct(value, digits=3):
    return "—" if value is None else f"{value:.{digits}%}"



def publication_flip_table(stats):
    """Markdown table of study flip rates for the draft and the tables file."""
    study = stats["cohorts"]["study"]
    windows = study["windows"]
    docs = study["document_flips"]
    docs_by_size = {row["size"]: row for row in docs["by_size"]}
    docs_by_domain = {row["domain"]: row for row in docs["by_domain"]}
    rows = [("Overall", windows["overall"]["flip"], docs)]
    for group in sorted(windows["by_size"], key=lambda item: item["group"]["size"]):
        size = group["group"]["size"]
        rows.append((f"{size}-word windows", group["flip"], docs_by_size[size]))
    domain_order = (
        "hansard_congressional", "univ_press_criticism", "lecture_catalogue",
        "congressional_record", "academic_book_review", "ngo_report",
    )
    domain_groups = {group["group"]["domain"]: group for group in windows["by_domain"]}
    for domain in domain_order:
        if domain in domain_groups:
            rows.append((DOMAIN_NAMES[domain], domain_groups[domain]["flip"], docs_by_domain[domain]))
    for domain, group in domain_groups.items():
        if domain not in domain_order:
            rows.append((DOMAIN_NAMES.get(domain, domain), group["flip"], docs_by_domain[domain]))

    subsets = study.get("document_flips_subsets", {})
    scheme_groups = {group["group"]["scheme"]: group for group in windows.get("by_scheme", [])}
    wave_groups = {group["group"]["wave"]: group for group in windows.get("by_wave", [])}
    journal_groups = {group["group"]["journal"]: group for group in windows.get("by_journal", [])}
    ending_groups = {group["group"]["ending"]: group for group in windows.get("by_ending", [])}
    for ending, label in (("sentence boundary", "Windows ending at a sentence boundary"),
                          ("mid-sentence", "Windows ending mid-sentence")):
        if ending in ending_groups:
            rows.append((label, ending_groups[ending]["flip"], subsets[ending]))
    if "expansion 2" in wave_groups:
        rows.append(("Non-overlapping grid only (all waves)", scheme_groups["non-overlap"]["flip"], subsets["non-overlap"]))
        rows.append(("Expansion 2 only (new, non-overlapping)", wave_groups["expansion 2"]["flip"], subsets["expansion 2"]))
        rows.append(("Literary-criticism articles from one journal (all waves)", journal_groups["litcrit"]["flip"], subsets["litcrit"]))

    def cell(flip):
        upper = flip["wilson_95_ci"][1] if flip["wilson_95_ci"] else None
        rule = flip["rule_of_three_upper"]
        return [
            f"{flip['n']:,}",
            str(flip["count"]),
            pct(flip["rate"]),
            pct(upper),
            pct(rule) if rule is not None else "—",
        ]

    lines = [
        "## Study flip rates",
        "",
        "Rows are the overall study set, each window length, and each domain. "
        "The Wilson 95% upper bound is the upper end of a nominal two-sided interval. "
        "The rule-of-three column is 3/n and is shown only for zero-flip rows. "
        "Windows overlap and share parent documents, so both bounds treat windows as "
        "independent trials and are descriptive, not a population estimate. "
        "The last column clusters by document: a document counts if at least one of "
        "its eligible windows is a flip.",
        "",
        "| | Eligible windows | Flips | Observed rate | Wilson 95% upper bound | Rule-of-three upper bound | Documents with ≥1 flip / documents |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for label, flip, clustered in rows:
        lines.append(
            "| " + " | ".join([label, *cell(flip), f"{clustered['count']} / {clustered['n']:,}"]) + " |"
        )
    lines.append("")
    return lines


def write_tables(stats, out):
    lines = [
        "# December GPTZero scan tables", "",
        "Wilson intervals are nominal and do not account for shared or overlapping inputs. "
        "Mean and median absolute shifts are in AI-probability percentage points. "
        "Full documents have no window size or stride. See analysis_stats.json for "
        "all probability quantiles and unrounded values.", "",
    ]
    lines.extend(publication_flip_table(stats))
    for cohort, data in stats["cohorts"].items():
        lines.extend([f"## {COHORT_NAMES[cohort]}", ""])
        for name, headers in (
            ("windows", "Group | Scans | Flips / eligible | Rate (95% CI) | Mean shift | Median shift | Mixed / classified (rate)"),
            ("full_documents", "Group | Scans | Mean AI probability | Median AI probability | Mixed / classified (rate)"),
        ):
            lines.extend([f"### {name.replace('_', ' ').capitalize()}", "",
                          f"| {headers} |", "|" + " --- |" * (headers.count("|") + 1)])
            for breakdown, groups in data[name].items():
                if breakdown in ("scores", "excerpt_ai_shares") or not (
                    breakdown == "overall" or isinstance(groups, list)
                ):
                    continue
                for group in [groups] if breakdown == "overall" else groups:
                    label = " / ".join(
                        f"{value} words" if key == "size"
                        else f"{value}-word stride" if key == "stride"
                        else DOMAIN_NAMES.get(value, str(value))
                        for key, value in group.get("group", {}).items()
                    ) or "Overall"
                    mixed = group["mixed"]
                    cells = [label, group["scans"]]
                    if name == "windows":
                        flip = group["flip"]
                        interval = flip["wilson_95_ci"]
                        ci_text = f" ({pct(interval[0])}–{pct(interval[1])})" if interval else ""
                        delta = group["absolute_delta"]
                        cells.extend([f"{flip['count']} / {flip['n']}", f"{pct(flip['rate'])}{ci_text}"])
                        cells.extend(f"{100 * delta[k]:.6f}" if delta[k] is not None else "—"
                                     for k in ("mean", "median"))
                    else:
                        cells.extend(pct(group["ai_probability"][k], 6) for k in ("mean", "median"))
                    cells.append(f"{mixed['count']} / {mixed['n']} ({pct(mixed['rate'])})")
                    lines.append("| " + " | ".join(map(str, cells)) + " |")
            lines.append("")
    (out / "analysis_tables.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_charts(stats, predictions, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    from matplotlib.transforms import Bbox
    from PIL import Image

    chart_dir = out / "charts"
    chart_dir.mkdir(parents=True, exist_ok=True)
    size_colors = {300: "#0072B2", 500: "#E69F00", 750: "#009E73"}
    size_order = (300, 500, 750)
    ink = "#111111"
    muted = "#4A4A4A"
    grid = "#D0D0D0"
    plt.rcParams.update({
        "font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9,
        "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.labelcolor": ink, "text.color": ink,
        "xtick.color": ink, "ytick.color": ink,
        "grid.color": grid, "axes.axisbelow": True,
        "figure.facecolor": "white", "axes.facecolor": "white",
        "savefig.facecolor": "white", "pdf.fonttype": 42, "ps.fonttype": 42,
    })

    def pct_prob(value, _pos=None):
        if value is None or value <= 0:
            return "0%"
        pct_value = 100 * value
        if pct_value >= 1:
            rounded = round(pct_value)
            if abs(pct_value - rounded) < 1e-9:
                return f"{rounded}%"
            return f"{pct_value:g}%"
        # Plain decimal labels (0.000001%, 0.0001%) instead of mixed 10^-6% notation.
        return f"{pct_value:.10f}".rstrip("0") + "%"

    def pct_share(value, _pos=None):
        if value is None or value <= 0:
            return "0%"
        pct_value = 100 * value
        if pct_value >= 1:
            rounded = round(pct_value)
            if abs(pct_value - rounded) < 1e-9:
                return f"{rounded}%"
            return f"{pct_value:g}%"
        if pct_value >= 0.1:
            return f"{pct_value:.1f}%"
        return f"{pct_value:.2f}%"

    def ccdf(values):
        xs = sorted(values)
        n = len(xs)
        ys = [(n - i) / n for i in range(n)]
        return xs, ys

    def new_figure():
        # Reserved top margin for reference labels, bottom for the legend,
        # and right margin for the flip callout — all outside the data axes.
        fig = plt.figure(figsize=(6.6, 5.1))
        ax = fig.add_axes([0.14, 0.28, 0.66, 0.60])
        return fig, ax

    def label_reference_lines(ax, items):
        """Dashed vertical guides with labels in the top margin, above the axes."""
        for x, text in items:
            ax.axvline(x, color="#777777", ls="--", lw=0.7, zorder=0, clip_on=True)
            ax.annotate(
                text, xy=(x, 1.0), xycoords=("data", "axes fraction"),
                xytext=(0, 7), textcoords="offset points",
                ha="center", va="bottom", fontsize=8, color=muted,
                clip_on=False, annotation_clip=False, zorder=12,
            )

    def add_outside_legend(fig, ax):
        handles, labels = ax.get_legend_handles_labels()
        # Centered under the x-axis, clearly outside the plot area.
        legend = fig.legend(
            handles, labels, loc="lower center", ncol=3,
            bbox_to_anchor=(0.47, 0.105), bbox_transform=fig.transFigure,
            frameon=True, facecolor="white", edgecolor="#CCCCCC",
            framealpha=1.0, fontsize=8, handlelength=1.8, borderpad=0.55,
            columnspacing=1.2,
        )
        legend.set_zorder(20)
        legend.get_frame().set_linewidth(0.6)
        legend.get_frame().set_alpha(1.0)
        return legend

    def annotate_flip(ax, x, y, text):
        # Right margin, level with the marker, short horizontal leader.
        return ax.annotate(
            text, xy=(x, y), xycoords="data",
            xytext=(1.04, 0.12), textcoords=("axes fraction", "axes fraction"),
            ha="left", va="center", fontsize=8, color=ink,
            bbox=dict(boxstyle="round,pad=0.28", facecolor="white",
                      edgecolor="#CCCCCC", lw=0.6, alpha=1.0),
            arrowprops=dict(
                arrowstyle="->", color=ink, lw=0.8,
                shrinkA=3, shrinkB=5, mutation_scale=8,
                connectionstyle="arc3,rad=0",
            ),
            annotation_clip=False, clip_on=False, zorder=12,
        )

    def collect_text_artists(fig, ax, legend):
        artists = []
        for text in ax.texts:
            artists.append(text)
        for child in ax.get_children():
            if type(child).__name__ == "Annotation":
                artists.append(child)
        if ax.xaxis.label is not None:
            artists.append(ax.xaxis.label)
        if ax.yaxis.label is not None:
            artists.append(ax.yaxis.label)
        if legend is not None:
            artists.extend(legend.get_texts())
        return [a for a in artists if a.get_text() and a.get_visible()]

    def layout_conflicts(fig, ax, legend, pad_px=2.5):
        """Return human-readable overlaps between text boxes, or text vs lines."""
        fig.canvas.draw()
        renderer = fig.canvas.get_renderer()
        texts = []
        for artist in collect_text_artists(fig, ax, legend):
            bbox = artist.get_window_extent(renderer).padded(pad_px)
            if bbox.width <= 0 or bbox.height <= 0:
                continue
            texts.append((artist.get_text().replace("\n", " / "), bbox, artist))
        legend_texts = set(legend.get_texts()) if legend is not None else set()
        problems = []
        for i, (s1, b1, a1) in enumerate(texts):
            for s2, b2, a2 in texts[i + 1:]:
                if a1 is a2:
                    continue
                # Legend labels sit inside the legend frame by design.
                if a1 in legend_texts and a2 in legend_texts:
                    continue
                if b1.overlaps(b2):
                    problems.append(f"text overlap: {s1!r} vs {s2!r}")
        if legend is not None:
            legend_bbox = legend.get_window_extent(renderer)
            xlabel_bbox = ax.xaxis.label.get_window_extent(renderer)
            if legend_bbox.overlaps(xlabel_bbox):
                problems.append("text overlap: x-axis label vs legend frame")
        line_paths = []
        for line in ax.get_lines():
            path = line.get_transform().transform_path(line.get_path())
            line_paths.append((line.get_label() or "line", path))
        # Also the axis frame is fine to ignore; check data lines and vlines only.
        skip = {legend, ax.xaxis.label, ax.yaxis.label}
        for name, path in line_paths:
            for s, bbox, artist in texts:
                if artist in skip or s == "[legend frame]":
                    continue
                # Annotation leaders may legally meet their own marker; skip
                # checking an annotation against the (short) last inch of its arrow
                # by ignoring conflicts between annotation text and tiny vlines
                # only if the box is entirely outside the axes? We still check
                # against the step curves.
                if name in ("1%", "10%", "75%", "1 pp", "10 pp"):
                    continue
                if path.intersects_bbox(bbox, filled=False):
                    # Allow the annotation arrow to approach the marker: if this
                    # text is the flip callout, ignore intersection with the
                    # 300-word step line only at the marker (rightmost tip).
                    problems.append(f"text {s!r} intersects {name!r}")
        return problems

    def save(fig, ax, legend, name, caption):
        conflicts = layout_conflicts(fig, ax, legend)
        path = chart_dir / name
        fig.savefig(path, dpi=300)
        # Keep the figure open? closed after preview.
        image = Image.open(path)
        width = 700
        height = max(1, int(image.height * width / image.width))
        preview_dir = Path("/tmp/chart-previews")
        preview_dir.mkdir(parents=True, exist_ok=True)
        image.resize((width, height), Image.Resampling.LANCZOS).save(
            preview_dir / f"preview-{name}"
        )
        plt.close(fig)
        captions.append(f"**{name}.** {caption}")
        if conflicts:
            raise RuntimeError(f"{name} layout conflicts:\n- " + "\n- ".join(conflicts))

    captions = []
    parents = {row.source_id: row for row in predictions if row.scheme == "full"}
    study_windows = [
        row for row in predictions
        if row.cohort == "study" and row.scheme != "full" and row.ai_probability is not None
    ]
    flips = [row for row in study_windows if is_flip(row, parents.get(row.source_id))]

    # --- Figure 1: CCDF of excerpt AI probability by window length ---
    fig, ax = new_figure()
    for size in size_order:
        vals = [row.ai_probability for row in study_windows if row.size == size]
        xs, ys = ccdf(vals)
        ax.plot(xs, ys, color=size_colors[size], lw=1.6, drawstyle="steps-post",
                label=f"{size}-word windows (n={len(vals):,})", zorder=3)
    def ccdf_y(rows, value):
        return sum(1 for row in rows if row.ai_probability >= value) / len(rows)

    def flip_label():
        sizes = sorted({flip.size for flip in flips})
        size_txt = "/".join(str(size) for size in sizes) + "-word"
        endings = {flip.ending for flip in flips}
        end_txt = "mid-sentence" if endings == {"mid-sentence"} else "/".join(sorted(endings))
        head = "single flip" if len(flips) == 1 else f"{len(flips)} flips"
        return f"{head}\n({size_txt},\n{end_txt})"

    if flips:
        for flip in flips:
            same = [row for row in study_windows if row.size == flip.size]
            ax.scatter([flip.ai_probability], [ccdf_y(same, flip.ai_probability)], s=36,
                       color=size_colors[flip.size], zorder=5, edgecolors=ink, linewidths=0.6)
        top = max(flips, key=lambda f: ccdf_y([r for r in study_windows if r.size == f.size], f.ai_probability))
        annotate_flip(ax, top.ai_probability,
                      ccdf_y([r for r in study_windows if r.size == top.size], top.ai_probability), flip_label())
    label_reference_lines(ax, (
        (0.01, "1%"),
        (0.10, "10%"),
        (0.75, "75%\nthreshold"),
    ))
    ax.set_xscale("log")
    ax.set_yscale("log")
    # Start just below the smallest observed excerpt AI, dropping the empty
    # decade at 10^{-6}%.
    ax.set_xlim(3e-8, 2.0)
    ax.set_ylim(3e-4, 1.15)
    ax.set_xlabel("Excerpt AI probability")
    ax.set_ylabel("Share of excerpts scoring at least this high")
    ax.xaxis.set_major_formatter(FuncFormatter(pct_prob))
    ax.yaxis.set_major_formatter(FuncFormatter(pct_share))
    ax.grid(True, which="major", ls=":", lw=0.5)
    legend = add_outside_legend(fig, ax)
    shares = stats["cohorts"]["study"]["windows"]["excerpt_ai_shares"]
    def share_txt(key):
        item = shares[key]
        return f"{item['count']:,} ({item['rate']:.2%})"
    caption_1 = (
        "Complementary cumulative distribution of excerpt AI probabilities, by window length. "
        "Each curve is the share of excerpts scoring at least as high as the value on the "
        "horizontal axis (log–log scale). Dashed lines mark 1% AI, 10% AI, and the 75% flip "
        f"threshold. Of {shares['ge_0_01']['n']:,} study excerpts, {share_txt('ge_0_01')} scored at least "
        f"1% AI, {share_txt('ge_0_1')} at least 10%, {share_txt('ge_0_5')} at least 50% and "
        f"{share_txt('ge_0_75')} at least 75%. Marked points are flips "
        f"({len(flips)}; every one is a 300-word window that ends mid-sentence)."
        if flips and all(f.size == 300 and f.ending == "mid-sentence" for f in flips) else
        "Complementary cumulative distribution of excerpt AI probabilities, by window length."
    )
    save(fig, ax, legend, "fig1-excerpt-ai-ccdf.png", caption_1)

    # --- Figure 2: CCDF of |excerpt − parent| by window length ---
    fig, ax = new_figure()
    for size in size_order:
        values = [
            100 * (row.ai_probability - parents[row.source_id].ai_probability)
            for row in study_windows if row.size == size
            and row.source_id in parents and parents[row.source_id].ai_probability is not None
        ]
        xs, ys = ccdf([abs(value) for value in values])
        ax.plot(
            [max(x, 1e-8) for x in xs], ys,
            color=size_colors[size], lw=1.6, drawstyle="steps-post",
            label=f"{size}-word windows (n={len(values):,})", zorder=3,
        )
    if flips:
        shift_rows = {
            size: [abs(100 * (row.ai_probability - parents[row.source_id].ai_probability))
                   for row in study_windows if row.size == size
                   and row.source_id in parents and parents[row.source_id].ai_probability is not None]
            for size in size_order
        }
        points = []
        for flip in flips:
            shift = abs(100 * (flip.ai_probability - parents[flip.source_id].ai_probability))
            vals = shift_rows[flip.size]
            points.append((shift, sum(1 for v in vals if v >= shift) / len(vals), flip.size))
        for shift, y, size in points:
            ax.scatter([shift], [y], s=36, color=size_colors[size], zorder=5, edgecolors=ink, linewidths=0.6)
        top = max(points, key=lambda item: item[1])
        annotate_flip(ax, top[0], top[1], flip_label())
    label_reference_lines(ax, ((1, "1 pp"), (10, "10 pp")))
    ax.set_xscale("log")
    ax.set_yscale("log")
    # Start near the 1st percentile of the absolute shift, so the nearly flat
    # decade below 10^{-5} percentage points is not shown.
    ax.set_xlim(2e-6, 250)
    ax.set_ylim(3e-4, 1.15)
    ax.set_xlabel("Absolute score shift |excerpt − parent| (percentage points)")
    ax.set_ylabel("Share of excerpts with a shift at least this large")
    ax.yaxis.set_major_formatter(FuncFormatter(pct_share))
    ax.grid(True, which="major", ls=":", lw=0.5)
    legend = add_outside_legend(fig, ax)
    by_size = {g["group"]["size"]: g["absolute_delta"] for g in stats["cohorts"]["study"]["windows"]["by_size"]}
    def q(key):
        return ", ".join(f"{100 * by_size[s][key]:.3g}" for s in size_order)
    caption_2 = (
        "Complementary cumulative distribution of the absolute AI-score shift between each "
        "excerpt and its parent document, in percentage points, by window length (excerpts "
        "whose parent was scanned). Shorter windows have a heavier right tail. For 300-, 500- "
        f"and 750-word windows the median absolute shifts were {q('median')} percentage points; "
        f"the 95th percentiles were {q('p95')}; and the maxima were {q('max')}."
    )
    save(fig, ax, legend, "fig2-score-shift-ccdf.png", caption_2)

    # --- Figure 3: CCDF of excerpt AI probability by how the window ends ---
    ending_colors = {"sentence boundary": "#0072B2", "mid-sentence": "#D55E00"}
    fig, ax = new_figure()
    for ending in ("sentence boundary", "mid-sentence"):
        vals = [row.ai_probability for row in study_windows if row.ending == ending]
        if not vals:
            continue
        xs, ys = ccdf(vals)
        ax.plot(xs, ys, color=ending_colors[ending], lw=1.6, drawstyle="steps-post",
                label=f"ends at {ending} (n={len(vals):,})" if ending == "sentence boundary"
                else f"ends {ending} (n={len(vals):,})", zorder=3)
    if flips:
        mid = [row for row in study_windows if row.ending == "mid-sentence"]
        for flip in flips:
            ax.scatter([flip.ai_probability], [ccdf_y(mid, flip.ai_probability)], s=36,
                       color=ending_colors[flip.ending], zorder=5, edgecolors=ink, linewidths=0.6)
        top = max(flips, key=lambda f: ccdf_y(mid, f.ai_probability))
        annotate_flip(ax, top.ai_probability, ccdf_y(mid, top.ai_probability), flip_label())
    label_reference_lines(ax, ((0.01, "1%"), (0.10, "10%"), (0.75, "75%\nthreshold")))
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(3e-8, 2.0)
    ax.set_ylim(2e-4, 1.15)
    ax.set_xlabel("Excerpt AI probability")
    ax.set_ylabel("Share of excerpts scoring at least this high")
    ax.xaxis.set_major_formatter(FuncFormatter(pct_prob))
    ax.yaxis.set_major_formatter(FuncFormatter(pct_share))
    ax.grid(True, which="major", ls=":", lw=0.5)
    legend = add_outside_legend(fig, ax)
    by_end = stats["cohorts"]["study"]["windows"]["excerpt_ai_shares_by_ending"]
    def end_txt(ending):
        s = by_end[ending]
        return (f"{s['ge_0_1']['count']:,} of {s['ge_0_1']['n']:,} at least 10% AI and "
                f"{s['ge_0_75']['count']:,} at least 75%")
    caption_3 = (
        "Complementary cumulative distribution of excerpt AI probabilities, split by whether the "
        "window's last word ends a sentence (., ! or ?, optionally followed by a closing quote or "
        "bracket). All window lengths pooled; log–log scale. Windows ending at a sentence "
        f"boundary: {end_txt('sentence boundary')}. Windows ending mid-sentence: "
        f"{end_txt('mid-sentence')}. Marked points are flips."
    )
    save(fig, ax, legend, "fig3-ending-ccdf.png", caption_3)

    (chart_dir / "CAPTIONS.md").write_text(
        "# Chart captions\n\n" + "\n\n".join(captions) + "\n", encoding="utf-8"
    )
    for stale in (
        "study-flip-rates.png", "window-ai-distributions.png", "parent-vs-window-ai.png",
        "flip-rates-by-size-and-domain.png", "excerpt-ai-by-domain.png",
        "parent-vs-max-excerpt-ai.png",
    ):
        path = chart_dir / stale
        if path.exists():
            path.unlink()




def relative_path(path):
    resolved = path.resolve()
    return resolved.relative_to(ROOT) if resolved.is_relative_to(ROOT) else resolved


SENTENCE_END = re.compile(r"[.!?][\"'\u201d\u2019)\]]*$")
TOKEN = re.compile(r"\S+")


def tag_sentence_endings(predictions, corpus, text_dirs):
    """Mark each window by whether its last whitespace token ends a sentence (. ! ? plus closing quotes/brackets)."""
    tokens = {}
    tagged = []
    for row in predictions:
        if row.scheme == "full":
            tagged.append(row)
            continue
        if row.source_id not in tokens:
            path = next((d / f"{row.source_id}.txt" for d in text_dirs if (d / f"{row.source_id}.txt").is_file()), None)
            if path is None:
                raise ValueError(f"Missing text for {row.source_id}")
            payload = path.read_bytes()
            if hashlib.sha256(payload).hexdigest() != corpus[row.source_id]["text_sha256"]:
                raise ValueError(f"Text hash mismatch for {row.source_id}")
            tokens[row.source_id] = TOKEN.findall(payload.decode("utf-8"))
        last = tokens[row.source_id][row.start_word + row.word_count - 1]
        tagged.append(replace(row, ends_sentence=bool(SENTENCE_END.search(last))))
    return tagged


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, action="append",
                        help="Scan run directory; repeat for several runs (default: run 1).")
    parser.add_argument("--csv", type=Path, action="append",
                        help="Corpus manifest; repeat for several (default: corpus_candidates.csv).")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "research")
    parser.add_argument("--texts-dir", type=Path, action="append",
                        help="Directories with <source_id>.txt (default: research/texts and research/texts2).")
    args = parser.parse_args()
    run_dirs = args.run_dir or [ROOT / run for run in RUNS]
    manifests = args.csv or [ROOT / "research" / "corpus_candidates.csv"]
    predictions, corpus, metadata = read_inputs(run_dirs, manifests)
    predictions = tag_sentence_endings(predictions, corpus, args.texts_dir or [
        ROOT / "research" / "texts", ROOT / "research" / "texts2"])
    stats = analyze(predictions, corpus, metadata, [relative_path(p) for p in run_dirs],
                    [relative_path(p) for p in manifests])
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "analysis_stats.json").write_text(
        json.dumps(stats, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8"
    )
    write_tables(stats, args.output_dir)
    write_charts(stats, predictions, args.output_dir)
    print(f"Analyzed {len(predictions):,} prediction logs. Wrote stats, tables and charts to {args.output_dir}.")


if __name__ == "__main__":
    main()
