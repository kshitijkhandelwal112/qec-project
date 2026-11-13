"""Phase 11: REPORT.md is built from a template and the saved results, so no number in it is typed by hand.

docs/report_template.md holds the prose with {{placeholders}}; `build_context` reads results/ and
logs/learning_log.md and returns the text for every placeholder; `build` renders them.
scripts/build_report.py writes REPORT.md (or, with --check, says whether it is up to date;
tests/test_report.py does the same check).
"""

import csv
import json
import math
import re
from pathlib import Path

from . import reproduce

PLACEHOLDER = re.compile(r"\{\{([a-z0-9_]+)\}\}")
FOLDERS = ("figures", "results", "docs", "logs", "scripts", "src", "tests", "notebooks")
PATH = re.compile(r"(?<![\w/:.])((?:" + "|".join(FOLDERS) + r")/[\w./*-]+)")
SUPERSCRIPT = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")
LIBRARIES = (("numpy", "NumPy"), ("scipy", "SciPy"), ("matplotlib", "Matplotlib"), ("stim", "Stim"),
             ("pymatching", "PyMatching"), ("sinter", "Sinter"))


# ---------------------------------------------------------------- numbers as text

def format_count(n):
    return f"{n:,}"


def format_shots(n):
    """405,127 or 9.54×10⁸ (three significant digits from a million on)."""
    if n < 1_000_000:
        return format_count(n)
    mantissa, exponent = f"{n:.2e}".split("e")
    return f"{mantissa}×10{str(int(exponent)).translate(SUPERSCRIPT)}"


def format_interval(value, low, high, digits):
    if math.isnan(value):
        return "no estimate"
    if math.isnan(low) or math.isnan(high):
        return f"{value:.{digits}f}"
    return f"{value:.{digits}f} [{low:.{digits}f}, {high:.{digits}f}]"


def markdown_table(header, rows):
    for row in rows:
        if len(row) != len(header):
            raise ValueError(f"a row has {len(row)} cells but the header has {len(header)}")
    lines = ["| " + " | ".join(str(cell) for cell in header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(cell) for cell in row) + " |" for row in rows]
    return "\n".join(lines)


# ---------------------------------------------------------------- the milestone table

HEADING = re.compile(r"^# \d{4}-\d{2}-\d{2}, Phase (\d+) \((.*)\)\s*$", re.M)
STATUS = re.compile(r"\*\*Milestone status:\s*(.*?)\*\*", re.S)


def milestones(log_text, max_phase):
    """One dict per 'Phase N' entry of the learning log: phase, title, status (the bold words), complete, incomplete, qualified."""
    headings = list(HEADING.finditer(log_text))
    found = []
    for i, heading in enumerate(headings):
        phase = int(heading.group(1))
        if phase > max_phase:
            continue
        end = headings[i + 1].start() if i + 1 < len(headings) else len(log_text)
        match = STATUS.search(log_text, heading.end(), end)
        status = " ".join(match.group(1).split()) if match else "NO STATUS WRITTEN"
        incomplete = "INCOMPLETE" in status.upper() or match is None
        complete = status.rstrip(".") == "COMPLETE"
        if complete:
            status = "COMPLETE"
        found.append({"phase": phase, "title": heading.group(2), "status": status, "complete": complete,
                      "incomplete": incomplete, "qualified": not complete and not incomplete})
    return found


def milestone_summary(found):
    plain = [m for m in found if m["complete"]]
    qualified = [m for m in found if m["qualified"]]
    incomplete = [m for m in found if m["incomplete"]]
    parts = [f"{len(plain)} COMPLETE"]
    if qualified:
        parts.append(f"{len(qualified)} COMPLETE with a stated qualification ({', '.join('Phase %d' % m['phase'] for m in qualified)})")
    if incomplete:
        parts.append(f"{len(incomplete)} INCOMPLETE ({', '.join('Phase %d' % m['phase'] for m in incomplete)})")
    text = f"Of the {len(found)} phases in the learning log: " + "; ".join(parts) + "."
    return text + ("" if incomplete else " No milestone is marked INCOMPLETE.")


def milestone_table(found):
    return markdown_table(["Phase", "Title", "Status"], [[m["phase"], m["title"], m["status"]] for m in found])


# ---------------------------------------------------------------- tables of results

def parse_cell(text):
    if text in ("True", "False"):
        return text == "True"
    for convert in (int, float):
        try:
            return convert(text)
        except ValueError:
            pass
    return text


def read_csv(path, **where):
    """Rows of a results CSV with numbers parsed, keeping those whose columns equal the given values."""
    with open(path, newline="") as handle:
        rows = [{key: parse_cell(value) for key, value in row.items()} for row in csv.DictReader(handle)]
    return [row for row in rows if all(row[key] == value for key, value in where.items())]


def crossings_table(estimates, sampler):
    """Where neighbouring distances cross: one row per pair, Z and X basis, per shot and per round."""
    wanted = [("z", "per_shot"), ("z", "per_round"), ("x", "per_shot"), ("x", "per_round")]
    pairs = sorted({e["estimate"] for e in estimates if e["estimate"].startswith("crossing_")},
                   key=lambda name: tuple(int(part) for part in name.split("_")[1:]))
    rows = []
    for pair in pairs:
        cells = []
        for basis, metric in wanted:
            e, = [e for e in estimates if (e["sampler"], e["basis"], e["metric"], e["estimate"]) == (sampler, basis, metric, pair)]
            cells.append(format_interval(e["value"], e["low"], e["high"], 5))
        rows.append([", ".join(pair.split("_")[1:])] + cells)
    return markdown_table(["Pair", "Z, per shot", "Z, per round", "X, per shot", "X, per round"], rows)


def ratio_table(rows, distances=(3, 5, 7, 9, 11)):
    """R = failures of plain / failures of correlated, part B of E10.3: one row per basis and p, one column per distance."""
    mine = [row for row in rows if row["part"] == "B"]
    lines = []
    for basis in ("z", "x"):
        for p in sorted({row["p"] for row in mine if row["basis"] == basis}):
            by_distance = {row["distance"]: row["ratio"] for row in mine if row["basis"] == basis and row["p"] == p}
            lines.append([basis.upper(), f"{p:g}"] + [f"{by_distance[d]:.2f}" if d in by_distance else "not run" for d in distances])
    return markdown_table(["Basis", "p", f"R at d = {distances[0]}"] + [str(d) for d in distances[1:]], lines)


# ---------------------------------------------------------------- the template

def placeholders(template):
    return sorted(set(PLACEHOLDER.findall(template)))


def render(template, context):
    missing = [name for name in placeholders(template) if name not in context]
    if missing:
        raise KeyError(f"the template uses {missing}, which the context does not give")
    for name, value in context.items():
        if PLACEHOLDER.search(str(value)):
            raise ValueError(f"the text for {name!r} contains a placeholder")
    return PLACEHOLDER.sub(lambda match: str(context[match.group(1)]), template)


def missing_paths(text, repo):
    """Paths into the repository's folders that a Markdown text mentions and that do not exist."""
    repo = Path(repo)
    found = []
    for match in PATH.finditer(text):
        path = match.group(1).rstrip(".,;:)_")
        if "*" not in path and path not in found and not (repo / path).exists():
            found.append(path)
    return found


# ---------------------------------------------------------------- reading the results

EXPERIMENTS = [
    ("E1.1", "phase1_classical_mc", "Repetition codes and Hamming(7,4) on a bit-flip channel, against exact formulas"),
    ("E3.1", "phase3_channel_statistics", "Sampled flip rates of the bit-flip, phase-flip and depolarizing channels, against theory"),
    ("E3.2", "phase3_calibration", "Calibration of the three random samplers (6,000 repeats)"),
    ("E4.1", "phase4_logical_error", "3-qubit and Shor codes, logical error rate against exact predictions"),
    ("E5.1", "phase5_steane", "Steane code, logical error rate against exact predictions"),
    ("E6.1", "phase6_stim_codes", "The three codes sampled with Stim, against exact predictions"),
    ("E6.2", "phase6_random_clifford", "Stim against the NumPy simulator on random Clifford circuits"),
    ("E7.1", "phase7_detection_rates", "Surface code: how often detectors fire, four noise settings, against exact predictions"),
    ("E8.1", "phase8_decoders", "Lookup, MWPM, union-find and full lookup on the same sampled errors (code capacity)"),
    ("E8.2", "phase8_stim_matching", "MWPM built from Stim's error list, against exact predictions"),
    ("E9.1", "phase9_low_p_check", "Distance 3 with noisy checks: Sinter and seeded samples against exact bounds from sets of faults"),
    ("E9.3", "phase9_threshold", "Threshold sweep, distances 3 to 11: Sinter against our seeded pipeline"),
    ("E9.4", "phase9_bootstrap_calibration", "Bootstrap intervals on synthetic data with a known crossing"),
    ("E10.1", "phase10_exact", "Plain and correlated matching at distance 3, against exact bounds"),
    ("E10.3", "phase10_compare", "Plain against correlated matching on the same shots: checks of the pipeline"),
    ("E10.4", "phase10_followup", "Post hoc: Sinter's correlated decoder against ours; exact counting at distance 3 in DEP"),
    ("E10.5", "phase10_crosscheck", "Post hoc: plain counts of E10.3 against Phase 9's independent samples"),
]


def _generic(summary):
    return (f"{summary['verdict']}: {summary['points_that_disagree']} of {summary['points']} points disagree "
            f"(smallest p-value {summary['smallest_p_value']:.2g})")


def overview_cells(stem, data):
    """(shots, result) for one experiment's results JSON."""
    summary = data.get("summary", {})
    if stem == "phase3_calibration":
        return "-", summary["verdict"]
    if stem == "phase6_random_clifford":
        return format_shots(summary["total_shots"]), (
            f"{_generic(summary)}; {summary['state_vector_mismatches']} state mismatches on {summary['circuits']} circuits, "
            f"{summary['impossible_records_from_stim']} impossible records")
    if stem == "phase8_decoders":
        return format_shots(summary["sampled_errors"]), (
            f"{_generic(summary)}; MWPM judged differently from the lookup on {summary['mwpm_shots_judged_differently_from_lookup']} "
            f"of {format_count(summary['decoder_verdicts'])} verdicts")
    if stem == "phase9_low_p_check":
        bounds, pairs = summary["bounds"], summary["pairs"]
        return format_shots(bounds["total_shots"]), (
            f"{summary['verdict']}: {bounds['points_that_disagree']} of {bounds['points']} samples outside the exact bounds "
            f"(smallest p-value {bounds['smallest_p_value']:.2g}); {pairs['points_that_disagree']} of {pairs['points']} sampler pairs disagree")
    if stem == "phase9_threshold":
        comparison = summary["comparison"]
        return format_shots(summary["total_shots"]), (
            f"{comparison['verdict']}: Sinter against seeded, {comparison['points_that_disagree']} of {comparison['points']} points disagree; "
            "no number is called a threshold estimate")
    if stem == "phase9_bootstrap_calibration":
        a, b = summary["A"], summary["B"]
        return "-", (f"{summary['verdict']}: {a['covered']} of {a['with_an_estimate']} and {b['covered']} of {b['with_an_estimate']} "
                     "intervals contain the truth")
    if stem == "phase10_exact":
        return format_shots(summary["total_shots"]), f"{summary['verdict']}: E9.1's bounds reproduced: {summary['e91_bounds_reproduced']}"
    if stem == "phase10_compare":
        checks, reproduced = summary["checks"], summary["part_c"]["reproduced"]
        good = (checks["exact_bounds_at_distance_3"]["verdict"] == "PASS" and checks["sinter_correlated"]["verdict"] == "PASS"
                and reproduced["holds"])
        return format_shots(summary["total_shots"]), (
            f"{'PASS' if good else 'FAIL'}: plain counts equal E9.3's at {reproduced['plain_counts_equal_to_e93']} of {reproduced['points']} points; "
            f"distance 3 inside the exact bounds; Sinter's correlated decoder agrees at "
            f"{checks['sinter_correlated']['points'] - checks['sinter_correlated']['points_that_disagree']} of {checks['sinter_correlated']['points']} points")
    if stem == "phase10_followup":
        first, second = data["part_1"], data["part_2"]
        return format_shots(data["total_shots"]), (
            f"Sinter's correlated decoder {format_count(first['count_sinter'])} failures, ours {format_count(first['count_ours'])} "
            f"(verdict: {first['verdict']}); sampled counts against the exact bounds: {second['sampled_counts_against_bounds']}")
    if stem == "phase10_crosscheck":
        return "-", f"{data['check_a']['verdict']}: {data['check_a']['points_that_disagree']} of {data['check_a']['points']} points disagree"
    return format_shots(summary["total_shots"]), _generic(summary)


def overview_table(results):
    rows = []
    for number, stem, text in EXPERIMENTS:
        shots, result = overview_cells(stem, results[stem])
        rows.append([number, text, shots, result])
    return markdown_table(["Experiment", "What was compared", "Shots", "Result"], rows)


def decoder_table(rows):
    """Exact ratios of failure probabilities in Phase 8 (the 'expected' column), by p. DERIVED."""
    exact = {(r["arm"], r["decoder"], r["p"]): r["expected"] for r in rows}
    columns = [("A", "union-find", "MWPM"), ("C", "union-find", "MWPM"), ("B", "union-find", "MWPM"), ("B", "lookup", "full lookup")]
    lines = []
    for p in sorted({r["p"] for r in rows}):
        cells = []
        for arm, top, bottom in columns:
            if (arm, top, p) in exact:
                cells.append(f"{exact[arm, top, p] / exact[arm, bottom, p]:.3f}")
            else:
                cells.append("-")
        lines.append([f"{p:g}"] + cells)
    return markdown_table(["p", "union-find / MWPM, bit flip, d = 3", "union-find / MWPM, bit flip, d = 5",
                           "union-find / MWPM, depolarizing, d = 3", "X and Z decoded apart / full lookup, depolarizing, d = 3"], lines)


def build_context(repo):
    repo = Path(repo)
    results = {stem: json.loads((repo / "results" / f"{stem}.json").read_text()) for _, stem, _ in EXPERIMENTS}
    context = {}
    main = results["phase10_compare"]
    context["versions"] = f"Python {main['python']}, " + ", ".join(f"{name} {main['versions'][key]}" for key, name in LIBRARIES)
    context["overview_table"] = overview_table(results)

    context["shor_break_even"] = f"{results['phase4_logical_error']['shor_pseudo_threshold_exact']:.3f}"
    context["steane_break_even"] = f"{results['phase5_steane']['steane_pseudo_threshold_exact']:.3f}"
    clifford = results["phase6_random_clifford"]["summary"]
    context["clifford_circuits"] = str(clifford["circuits"])
    context["clifford_mismatches"] = str(clifford["state_vector_mismatches"])
    detection = results["phase7_detection_rates"]["summary"]
    context["detection_points"] = str(detection["points"])
    context["detection_shots"] = format_shots(detection["total_shots"])

    decoders = results["phase8_decoders"]["summary"]
    context["decoder_table"] = decoder_table(read_csv(repo / "results" / "phase8_decoders.csv"))
    context["decoder_verdicts"] = format_count(decoders["decoder_verdicts"])
    context["decoder_differences"] = str(decoders["mwpm_shots_judged_differently_from_lookup"])
    context["decoder_errors"] = format_shots(decoders["sampled_errors"])

    low = results["phase9_low_p_check"]["summary"]["bounds"]
    context["e91_samples"] = str(low["points"])
    context["e91_shots"] = format_shots(low["total_shots"])
    context["e91_p"] = f"{low['smallest_p_value']:.2f}"
    threshold = results["phase9_threshold"]
    head = threshold["summary"]["headline"]["per_shot"]
    context["crossings_table"] = crossings_table(threshold["estimates"], "sinter")
    context["e93_shots"] = format_shots(threshold["summary"]["total_shots"])
    context["e93_points"] = str(threshold["summary"]["comparison"]["points"])
    context["e93_disagree"] = str(threshold["summary"]["comparison"]["points_that_disagree"])
    z = {(e["metric"], e["estimate"]): e["value"] for e in threshold["estimates"] if (e["sampler"], e["basis"]) == ("sinter", "z")}
    context["cross_shot_first"] = f"{z['per_shot', 'crossing_3_5']:.4f}"
    context["cross_shot_last"] = f"{z['per_shot', 'crossing_9_11']:.4f}"
    context["cross_round_first"] = f"{z['per_round', 'crossing_3_5']:.4f}"
    context["cross_round_last"] = f"{z['per_round', 'crossing_9_11']:.4f}"
    every = [e["value"] for e in threshold["estimates"] if e["sampler"] == "sinter" and e["estimate"].startswith("crossing_")]
    context["cross_range_pct"] = f"{min(every) * 100:.1f}% to {max(every) * 100:.1f}%"
    context["e93_fit"] = f"{head['scaling_fit_p_th']:.6f}"
    context["e93_chi2"] = f"{head['scaling_fit_chi2_per_dof']:.0f}"
    context["e93_minutes"] = f"{threshold['seconds'] / 60:.0f}"
    boot = results["phase9_bootstrap_calibration"]["summary"]
    context["e94_a"] = f"{boot['A']['covered']} of {boot['A']['with_an_estimate']}"
    context["e94_b"] = f"{boot['B']['covered']} of {boot['B']['with_an_estimate']}"

    rows = read_csv(repo / "results" / "phase10_compare.csv")
    summary = main["summary"]
    a, b, c = summary["part_a"], summary["part_b"], summary["part_c"]
    context["p10_ratio_table"] = ratio_table(rows)
    context["p10_shots"] = format_shots(summary["total_shots"])
    context["p10_minutes"] = f"{main['seconds'] / 60:.0f}"
    context["h0_points"] = str(a["H0"]["points"])
    context["h0_disagree"] = str(a["H0"]["points_that_disagree"])
    context["h1_shots"] = format_count(a["H1"]["twin_shots"])
    context["h1_differ"] = str(a["H1"]["shots_with_different_predictions"])
    context["h2_points"] = str(a["H2"]["points"])
    context["h2_supported"] = str(a["H2"]["supported"])
    context["h3_points"] = str(b["H3"]["points"])
    context["h3_supported"] = str(b["H3"]["supported"])
    context["h3_contradicted"] = str(b["H3"]["contradicted"])
    context["h3_undecided"] = str(b["H3"]["undecided"])
    context["h4_supported"] = str(b["H4"]["supported"])
    context["h4_combinations"] = str(len(b["H4"]["table"]))
    context["h5_supported"] = str(c["H5"].get("supported", 0))
    context["h5_pairs"] = str(len(c["H5"]["table"]))
    context["perround_supported"] = str(c["per_round"].get("supported", 0))
    big = [row for row in rows if row["part"] == "B" and row["distance"] >= 5]
    context["big_points"] = str(len(big))
    context["big_low"] = f"{min(row['ratio'] for row in big):.2f}"
    context["big_high"] = f"{max(row['ratio'] for row in big):.2f}"
    dep = [row for row in rows if row["part"] == "A" and row["model"] == "dep"]
    context["dep_low"] = f"{min(row['ratio'] for row in dep):.2f}"
    context["dep_high"] = f"{max(row['ratio'] for row in dep):.2f}"
    context["p10_crossings_table"] = p10_crossings_table(c["crossings"])
    at = {(row["basis"], row["p"], row["distance"]): row["ratio"] for row in rows if row["part"] == "B"}
    context["r_z003_d5"] = f"{at['z', 0.003, 5]:.2f}"
    context["r_z003_d11"] = f"{at['z', 0.003, 11]:.2f}"
    context["r_x003_d11"] = f"{at['x', 0.003, 11]:.2f}"
    context["r_z001_d3"] = f"{at['z', 0.001, 3]:.2f}"
    context["r_z004_d3"] = f"{at['z', 0.004, 3]:.2f}"
    shifts = [e["correlated_value"] - e["plain_value"] for e in c["crossings"] if e["metric"] == "per_round" and e["correlated_reported"]]
    context["shift_low"] = f"{min(shifts):.4f}"
    context["shift_high"] = f"{max(shifts):.4f}"
    rough = [e["correlated_rough_grid_crossings"][0] for e in c["crossings"] if e["metric"] == "per_shot" and not e["correlated_reported"]]
    context["rough_low"] = f"{min(rough):.4f}"
    context["rough_high"] = f"{max(rough):.4f}"
    context["rough_pairs"] = str(len(rough))

    exact = json.loads((repo / "results" / "phase10_exact.json").read_text())["exact"]
    single = {(r["basis"], r["decoder"]): r for r in exact["single_faults"] if r["distance"] == 3 and r["p"] == 0.001}
    context["singles_z"] = str(single["z", "correlated"]["failing_1"])
    context["singles_x"] = str(single["x", "correlated"]["failing_1"])
    context["faults_z"] = str(single["z", "correlated"]["faults"])
    context["faults_x"] = str(single["x", "correlated"]["faults"])
    context["singles_plain"] = str(single["z", "plain"]["failing_1"] + single["x", "plain"]["failing_1"])
    paired = {(r["model"], r["basis"], r["p"]): r for r in exact["paired"]}
    small, p001 = paired["circuit", "z", 0.0002], paired["circuit", "z", 0.001]
    context["exact_r_small"] = f"{(small['ratio_exact_low'] + small['ratio_exact_high']) / 2:.3f}"
    context["exact_r_001_low"] = f"{p001['ratio_exact_low']:.2f}"
    context["exact_r_001_high"] = f"{p001['ratio_exact_high']:.2f}"
    context["exact_shots"] = format_shots(results["phase10_exact"]["summary"]["total_shots"])

    follow = results["phase10_followup"]
    context["e104_sinter"] = format_count(follow["part_1"]["count_sinter"])
    context["e104_ours"] = format_count(follow["part_1"]["count_ours"])
    context["e104_shots"] = format_count(follow["part_1"]["shots_ours"])
    step = {(r["decoder"], r["p"]): r["failing_2"] for r in read_csv(repo / "results" / "phase10_followup.csv")}
    context["step_early"] = str(step["correlated", 0.019])
    context["step_late"] = str(step["correlated", 0.023])
    context["step_plain"] = str(step["plain", 0.019])
    context["e105_points"] = str(results["phase10_crosscheck"]["check_a"]["points"])
    context["e105_disagree"] = str(results["phase10_crosscheck"]["check_a"]["points_that_disagree"])
    sinter = summary["checks"]["sinter_correlated"]
    context["sinter_points"] = str(sinter["points"])
    context["sinter_disagree"] = str(sinter["points_that_disagree"])
    context["e93_plain_equal"] = f"{c['reproduced']['plain_counts_equal_to_e93']} of {c['reproduced']['points']}"

    context["script_count"] = str(len(list((repo / "scripts").glob("phase*.py"))))
    context["quick_time"] = reproduce.format_minutes(reproduce.total_minutes(reproduce.select(reproduce.STEPS, "quick")))
    context["full_time"] = reproduce.format_minutes(reproduce.total_minutes(reproduce.select(reproduce.STEPS, "full", mutation=True)))

    found = milestones((repo / "logs" / "learning_log.md").read_text(), max_phase=10)
    context["milestone_summary"] = milestone_summary(found)
    context["milestone_table"] = milestone_table(found)
    return context


def p10_crossings_table(entries):
    """E10.3, part C: the crossings of plain and correlated matching on the shots of E9.3."""
    lines = []
    for e in entries:
        a, b = e["pair"].split("_")
        plain = format_interval(e["plain_value"], e["plain_low"], e["plain_high"], 5)
        if e["correlated_reported"]:
            correlated = format_interval(e["correlated_value"], e["correlated_low"], e["correlated_high"], 5)
        else:
            rough = ", ".join(f"{v:.4f}" for v in e["correlated_rough_grid_crossings"]) or "none up to 0.0136"
            correlated = f"no estimate in the window (rough value {rough})"
        lines.append([e["basis"].upper(), e["metric"].replace("_", " "), f"{a}, {b}", plain, correlated])
    return markdown_table(["Basis", "Rate", "Pair", "Plain MWPM", "Correlated matching"], lines)


def build(repo):
    repo = Path(repo)
    return render((repo / "docs" / "report_template.md").read_text(), build_context(repo))
