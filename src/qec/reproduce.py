"""Phase 11: the plan for reproducing the whole repository (used by scripts/reproduce_all.py).

A *step* is one command: the test suite, one experiment script, a redraw of a figure from
saved counts, or the planted-bug check. This module only plans and judges; the script
runs the commands.

Two tiers:
  quick  tests, every experiment that takes a few minutes (run again, into a separate
         folder), and the two long sweeps (E9.3, E10.3) only redrawn from their saved counts.
  full   as quick, but the long sweeps and the pilots are sampled again (about three hours).
The planted-bug check (about nine minutes) is added with mutation=True.

Nothing here writes into the folders of committed results: commands send their output to
an output folder, and `check_output_dir` refuses the repository's own folders.
"""

import csv
import json
import math
from dataclasses import dataclass
from pathlib import Path

TIERS = ("quick", "full")
ACCEPTED_VERDICTS = ("PASS", "CALIBRATED")
REL_TOL = 1e-6     # floats that agree to this are the same number written with different last digits
PROTECTED_FOLDERS = ("results", "figures", "src", "tests", "scripts", "docs", "logs", "notebooks")


@dataclass(frozen=True)
class Step:
    name: str
    phase: int
    kind: str                    # "tests", "mutation", "run", "redraw", "report" or "check"
    script: str | None           # path from the repository root
    minutes: float               # rough time on 10 cores (README and logs of the phase)
    tiers: tuple                 # subset of "quick", "full", "mutation"
    results: str | None = None   # stem of the results file a "run" writes (CSV and JSON)
    figure: str | None = None    # figure file it writes
    seeded: bool = False         # same seed, same machine and versions: the CSV should be identical
    options: tuple = ()          # subset of "results", "figures", "workers": what the script accepts
    note: str = ""


BOTH, QUICK, FULL = ("quick", "full"), ("quick",), ("full",)
ALL = ("results", "figures")

STEPS = [
    Step("tests", 11, "tests", None, 1.0, BOTH, note="the whole pytest suite"),
    Step("phase1_classical_mc", 1, "run", "scripts/phase1_classical_mc.py", 0.5, BOTH, "phase1_classical_mc",
         "phase1_classical_mc.png", True, ALL, "E1.1: repetition and Hamming codes against exact formulas"),
    Step("phase3_channel_statistics", 3, "run", "scripts/phase3_channel_statistics.py", 0.1, BOTH, "phase3_channel_statistics",
         "phase3_channel_statistics.png", True, ALL, "E3.1: sampled channel flip rates"),
    Step("phase3_calibration", 3, "run", "scripts/phase3_calibration.py", 0.2, BOTH, "phase3_calibration",
         "phase3_calibration.png", True, ALL, "E3.2: calibration of the samplers"),
    Step("phase4_logical_error", 4, "run", "scripts/phase4_logical_error.py", 3.0, BOTH, "phase4_logical_error",
         "phase4_logical_error.png", True, ALL, "E4.1: 3-qubit and Shor codes"),
    Step("phase5_steane", 5, "run", "scripts/phase5_steane.py", 2.5, BOTH, "phase5_steane",
         "phase5_steane.png", True, ALL, "E5.1: the Steane code"),
    Step("phase6_stim_codes", 6, "run", "scripts/phase6_stim_codes.py", 0.4, BOTH, "phase6_stim_codes",
         "phase6_stim_codes.png", True, ALL, "E6.1: the three codes sampled with Stim"),
    Step("phase6_random_clifford", 6, "run", "scripts/phase6_random_clifford.py", 0.3, BOTH, "phase6_random_clifford",
         "phase6_random_clifford.png", True, ALL, "E6.2: Stim against the NumPy simulator"),
    Step("phase7_detection_rates", 7, "run", "scripts/phase7_detection_rates.py", 0.5, BOTH, "phase7_detection_rates",
         "phase7_detection_rates.png", True, ALL, "E7.1: how often detectors fire"),
    Step("phase7_layout_figure", 7, "run", "scripts/phase7_layout_figure.py", 0.1, BOTH, None,
         "phase7_layout.png", False, ("figures",), "the layout figure (no simulation)"),
    Step("phase8_decoders", 8, "run", "scripts/phase8_decoders.py", 2.5, BOTH, "phase8_decoders",
         "phase8_decoders.png", True, ALL, "E8.1: lookup, MWPM and union-find on the same errors"),
    Step("phase8_stim_matching", 8, "run", "scripts/phase8_stim_matching.py", 0.3, BOTH, "phase8_stim_matching",
         "phase8_stim_matching.png", True, ALL, "E8.2: MWPM from Stim's error list"),
    Step("phase9_low_p_check", 9, "run", "scripts/phase9_low_p_check.py", 1.5, BOTH, "phase9_low_p_check",
         "phase9_low_p_check.png", False, ALL + ("workers",), "E9.1: exact bounds against samples (half of them from Sinter, which has no seed)"),
    Step("phase9_bootstrap_calibration", 9, "run", "scripts/phase9_bootstrap_calibration.py", 0.4, BOTH,
         "phase9_bootstrap_calibration", None, True, ("results", "workers"), "E9.4: bootstrap intervals on synthetic data"),
    Step("phase9_pilot_report", 9, "report", "scripts/phase9_pilot.py", 0.1, QUICK, note="E9.2: prints the saved pilot"),
    Step("phase9_pilot", 9, "run", "scripts/phase9_pilot.py", 2.0, FULL, "phase9_pilot", None, False,
         ("results", "workers"), "E9.2: the pilot sweep again (Sinter, no seed)"),
    Step("phase9_threshold_redraw", 9, "redraw", "scripts/phase9_threshold.py", 0.3, QUICK, figure="phase9_threshold.png",
         options=ALL, note="E9.3: the figure from the saved counts"),
    Step("phase9_threshold", 9, "run", "scripts/phase9_threshold.py", 95.0, FULL, "phase9_threshold",
         "phase9_threshold.png", False, ALL + ("workers",), "E9.3: the threshold sweep, 1.28e9 shots (the Sinter part is not repeatable shot for shot)"),
    Step("phase10_exact", 10, "run", "scripts/phase10_exact.py", 1.5, BOTH, "phase10_exact",
         "phase10_exact.png", True, ALL + ("workers",), "E10.1: plain and correlated matching at distance 3, exactly"),
    Step("phase10_pilot_report", 10, "report", "scripts/phase10_pilot.py", 0.1, QUICK, note="E10.2: prints the saved pilot"),
    Step("phase10_pilot", 10, "run", "scripts/phase10_pilot.py", 0.6, FULL, "phase10_pilot", None, False,
         ("results", "workers"), "E10.2: the pilot again (timings and Sinter, no seed)"),
    Step("phase10_compare_redraw", 10, "redraw", "scripts/phase10_compare.py", 0.3, QUICK, figure="phase10_compare.png",
         options=ALL, note="E10.3: the figure from the saved counts"),
    Step("phase10_compare", 10, "run", "scripts/phase10_compare.py", 80.0, FULL, "phase10_compare",
         "phase10_compare.png", True, ALL + ("workers",), "E10.3: plain against correlated matching, 9.5e8 shots"),
    Step("phase10_followup", 10, "run", "scripts/phase10_followup.py", 3.0, BOTH, "phase10_followup", None, True,
         ("results", "workers"), "E10.4: follow-up (reads E10.3's saved results)"),
    Step("phase10_crosscheck", 10, "run", "scripts/phase10_crosscheck.py", 0.1, BOTH, "phase10_crosscheck", None, True,
         ("results",), "E10.5: cross-check (reads saved results, no sampling)"),
    Step("report_is_up_to_date", 11, "check", "scripts/build_report.py", 0.1, BOTH, note="REPORT.md against its template and the saved results"),
    Step("mutation", 11, "mutation", "scripts/mutation_check.py", 9.0, ("mutation",), note="the planted-bug check"),
]


def select(steps, tier, mutation=False, only=None):
    """The steps of a tier in their order. `mutation` adds the planted-bug check. `only` names steps (any tier)."""
    if tier not in TIERS:
        raise ValueError(f"tier must be one of {TIERS}, not {tier!r}")
    if only:
        known = {step.name for step in steps}
        unknown = [name for name in only if name not in known]
        if unknown:
            raise ValueError(f"no such step: {unknown}")
        return [step for step in steps if step.name in only]
    wanted = {tier} | ({"mutation"} if mutation else set())
    return [step for step in steps if wanted & set(step.tiers)]


def command(step, python, repo, out_dir, workers):
    """The command line of a step. Output goes to `out_dir`; saved results are only ever read."""
    repo, out_dir = Path(repo), Path(out_dir)
    script = str(repo / step.script) if step.script else None
    if step.kind == "tests":
        return [python, "-m", "pytest", "-q"]
    if step.kind == "mutation":
        return [python, script]
    if step.kind == "run":
        words = [python, script]
        if "results" in step.options:
            words += ["--results-dir", str(out_dir / "results")]
        if "figures" in step.options:
            words += ["--figures-dir", str(out_dir / "figures")]
        if "workers" in step.options:
            words += ["--workers", str(workers)]
        return words
    if step.kind == "redraw":
        return [python, script, "--plot-only", "--results-dir", str(repo / "results"), "--figures-dir", str(out_dir / "figures")]
    if step.kind == "report":
        return [python, script, "--report", "--results-dir", str(repo / "results")]
    if step.kind == "check":
        return [python, script, "--check"]
    raise ValueError(f"unknown kind of step: {step.kind!r}")


def check_output_dir(out_dir, repo):
    """Refuse an output folder that would overwrite committed files."""
    out_dir, repo = Path(out_dir).resolve(), Path(repo).resolve()
    if out_dir == repo:
        raise ValueError("the output folder may not be the repository itself")
    for folder in PROTECTED_FOLDERS:
        protected = repo / folder
        if out_dir == protected or protected in out_dir.parents:
            raise ValueError(f"the output folder may not be inside {protected}: it holds committed files")


def stale_files(step, out_dir):
    """Files of an earlier reproduction that a "run" step would find in the output folder, raw-count files included
    (the long sweeps refuse to overwrite their raw counts)."""
    out_dir = Path(out_dir)
    found = []
    if step.kind == "run" and step.results:
        results = out_dir / "results"
        found += sorted(results.glob(f"{step.results}.*")) + sorted(results.glob(f"{step.results}_*"))
    if step.kind in ("run", "redraw") and step.figure and (out_dir / "figures" / step.figure).exists():
        found.append(out_dir / "figures" / step.figure)
    return found


def _same_number(a, b):
    """Two cell texts that are floats (they have a point or an exponent) and agree to REL_TOL. Integers and text never do."""
    if not all("." in text or "e" in text.lower() for text in (a, b)):
        return False
    try:
        return math.isclose(float(a), float(b), rel_tol=REL_TOL, abs_tol=0.0)
    except ValueError:
        return False


def compare_csv(saved, new, ignore=("seconds",)):
    """Cell-by-cell comparison of a saved CSV with a new one. Columns whose name contains a word of `ignore` are skipped.

    Integer and text cells must be equal. Float cells may differ in their last digits (relative REL_TOL): that is
    "agrees to rounding" (a formula implemented more accurately since the file was saved), reported with its columns.
    Anything else is "differs".
    """
    saved, new = Path(saved), Path(new)
    if not saved.exists():
        return {"status": "no saved file"}
    if not new.exists():
        return {"status": "not written"}
    with open(saved, newline="") as a, open(new, newline="") as b:
        rows_a, rows_b = list(csv.reader(a)), list(csv.reader(b))
    if not rows_a or not rows_b or rows_a[0] != rows_b[0] or len(rows_a) != len(rows_b):
        return {"status": "differs", "cells_differing": None, "rounding_cells": 0, "columns": [], "rounding_columns": []}
    skip = {i for i, name in enumerate(rows_a[0]) if any(word in name for word in ignore)}
    real, rounding, real_columns, rounding_columns = 0, 0, [], []
    for i, name in enumerate(rows_a[0]):
        if i in skip:
            continue
        pairs = [(row_a[i], row_b[i]) for row_a, row_b in zip(rows_a[1:], rows_b[1:]) if row_a[i] != row_b[i]]
        close = sum(_same_number(a, b) for a, b in pairs)
        if len(pairs) > close:
            real += len(pairs) - close
            real_columns.append(name)
        if close:
            rounding += close
            rounding_columns.append(name)
    status = "differs" if real else "agrees to rounding" if rounding else "identical"
    return {"status": status, "cells_differing": real, "rounding_cells": rounding, "columns": real_columns,
            "rounding_columns": [name for name in rounding_columns if name not in real_columns]}


def verdict_of(path):
    """summary["verdict"] of a results JSON, or None."""
    path = Path(path)
    if not path.exists():
        return None
    summary = json.loads(path.read_text()).get("summary")
    return summary.get("verdict") if isinstance(summary, dict) else None


def judge(step, exit_code, comparison, verdict, figure_ok):
    """One word for a finished step: OK, FAILED, UNEXPECTED DIFFERENCE, VERDICT <x> or NO FIGURE."""
    if exit_code != 0:
        return "FAILED"
    if step.kind == "run" and step.seeded and comparison is not None and comparison["status"] not in ("identical", "agrees to rounding"):
        return "UNEXPECTED DIFFERENCE"
    if verdict is not None and verdict not in ACCEPTED_VERDICTS:
        return f"VERDICT {verdict}"
    if step.figure and figure_ok is False:
        return "NO FIGURE"
    return "OK"


def total_minutes(steps):
    return sum(step.minutes for step in steps)


def format_minutes(minutes):
    if minutes < 1:
        return f"{round(minutes * 60)} s"
    whole = round(minutes)
    if whole < 60:
        return f"{whole} min"
    hours, rest = divmod(whole, 60)
    return f"{hours} h" if rest == 0 else f"{hours} h {rest} min"


def _detail(comparison):
    """" (7 cells: count, p_value)" for a comparison that is not identical."""
    if comparison["status"] == "differs" and comparison.get("cells_differing"):
        return f" ({comparison['cells_differing']} cells: {', '.join(comparison['columns'])})"
    if comparison["status"] == "agrees to rounding":
        return f" ({comparison['rounding_cells']} cells: {', '.join(comparison['rounding_columns'])})"
    return ""


def report_markdown(rows, meta):
    """The written report of a reproduction. rows: dicts with name, status, seconds, comparison, verdict."""
    bad = [row for row in rows if row["status"] != "OK"]
    lines = [f"# Reproduction report ({meta['tier']} tier)", "",
             f"Git commit {meta['git_commit']}"
             + (", **with uncommitted changes**, so the commit does not fully describe the code that ran." if meta["git_dirty"] else ", clean tree."),
             ""]
    lines.append(f"{len(bad)} of {len(rows)} steps are not OK." if bad else f"All {len(rows)} steps OK.")
    lines += ["", "| Step | Status | Seconds | Against the saved CSV | Verdict of the new run |", "|---|---|---|---|---|"]
    for row in rows:
        comparison = row["comparison"]
        compared = "-" if comparison is None else comparison["status"] + _detail(comparison)
        lines.append(f"| {row['name']} | {row['status']} | {row['seconds']:.1f} | {compared} | {row['verdict'] or '-'} |")
    return "\n".join(lines) + "\n"
