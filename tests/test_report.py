"""Phase 11: REPORT.md is built from a template and the saved results (qec.report).

Written before the code. The helpers are tested on made-up data. The last block checks
the real files; it is skipped where they are absent (the temporary copies made by
scripts/mutation_check.py hold only src/ and tests/).
"""

import math
import re
from pathlib import Path

import pytest

from qec import report

REPO = Path(__file__).resolve().parents[1]
HAVE_FILES = all((REPO / name).exists() for name in ("REPORT.md", "docs/report_template.md", "results", "logs/learning_log.md"))

LOG = """# 2026-11-08, Topic 0 (setup)
**Milestone status: COMPLETE** is not a phase and must be ignored.

# 2026-11-11, Phase 0 (Foundations: GF(2) algebra)
_Entry written by Claude Code._

**Milestone status: COMPLETE** (exit criteria: pytest green).
## Learned
- something

# 2026-11-11, Phase 1 (Classical codes)
**Milestone status: COMPLETE as to the plan's tasks; the threshold value is
open.** The rest of the paragraph.
## Learned

# 2026-11-12, Phase 2 (Quantum basics)
**Milestone status: INCOMPLETE.** The tableau test fails.

# 2026-11-12, Phase 11 (Write-up)
**Milestone status: COMPLETE.**
"""


# ---------------------------------------------------------------- numbers as text

@pytest.mark.parametrize("n, text", [(0, "0"), (999, "999"), (1284000000, "1,284,000,000"), (405127, "405,127")])
def test_format_count(n, text):
    assert report.format_count(n) == text


@pytest.mark.parametrize("n, text", [(405127, "405,127"), (999999, "999,999"), (1000000, "1.00×10⁶"),
                                     (954000000, "9.54×10⁸"), (26347701, "2.63×10⁷"), (1789000000, "1.79×10⁹")])
def test_format_shots(n, text):
    assert report.format_shots(n) == text


def test_format_interval():
    assert report.format_interval(0.006242488, 0.006191365, 0.006289567, 5) == "0.00624 [0.00619, 0.00629]"
    assert report.format_interval(0.5, 0.25, 0.75, 2) == "0.50 [0.25, 0.75]"


def test_format_interval_without_an_estimate():
    assert report.format_interval(math.nan, math.nan, math.nan, 5) == "no estimate"
    assert report.format_interval(0.5, math.nan, math.nan, 2) == "0.50"


def test_markdown_table_has_a_header_a_rule_and_one_line_per_row():
    text = report.markdown_table(["a", "b"], [[1, "x"], [2, "y"]])
    assert text.splitlines() == ["| a | b |", "|---|---|", "| 1 | x |", "| 2 | y |"]


def test_markdown_table_rejects_a_row_of_the_wrong_length():
    with pytest.raises(ValueError):
        report.markdown_table(["a", "b"], [[1, 2, 3]])


# ---------------------------------------------------------------- the milestone table

def test_milestones_reads_every_phase_and_ignores_other_headings():
    found = report.milestones(LOG, max_phase=10)
    assert [m["phase"] for m in found] == [0, 1, 2]
    assert found[0]["title"] == "Foundations: GF(2) algebra"
    assert found[0]["status"] == "COMPLETE"


def test_a_status_may_run_over_two_lines_and_is_cleaned():
    found = report.milestones(LOG, max_phase=10)
    assert found[1]["status"] == "COMPLETE as to the plan's tasks; the threshold value is open."


def test_milestones_flags_incomplete_and_qualified_phases():
    found = report.milestones(LOG, max_phase=10)
    assert [(m["complete"], m["incomplete"], m["qualified"]) for m in found] == [
        (True, False, False), (False, False, True), (False, True, False)]


def test_milestones_stops_at_max_phase():
    assert [m["phase"] for m in report.milestones(LOG, max_phase=1)] == [0, 1]


def test_milestone_summary_counts_and_names_the_exceptions():
    text = report.milestone_summary(report.milestones(LOG, max_phase=10))
    assert "3 phases" in text
    assert "1 COMPLETE;" in text
    assert "1 INCOMPLETE (Phase 2)" in text
    assert "1 COMPLETE with a stated qualification (Phase 1)" in text
    assert "No milestone is marked INCOMPLETE" not in text


def test_milestone_summary_says_so_when_nothing_is_incomplete():
    text = report.milestone_summary(report.milestones(LOG, max_phase=1))
    assert "2 phases" in text and "No milestone is marked INCOMPLETE" in text
    assert "INCOMPLETE (" not in text


def test_milestone_table_lists_each_phase_with_its_status():
    table = report.milestone_table(report.milestones(LOG, max_phase=10))
    lines = table.splitlines()
    assert lines[0].startswith("| Phase |")
    assert len(lines) == 2 + 3
    assert lines[2:] == ["| 0 | Foundations: GF(2) algebra | COMPLETE |",
                         "| 1 | Classical codes | COMPLETE as to the plan's tasks; the threshold value is open. |",
                         "| 2 | Quantum basics | INCOMPLETE. |"]


# ---------------------------------------------------------------- tables of results

def make_estimate(sampler, basis, metric, pair, value, low, high):
    return {"sampler": sampler, "basis": basis, "metric": metric, "estimate": f"crossing_{pair}", "value": value, "low": low, "high": high}


def test_crossings_table_uses_one_sampler_and_orders_the_pairs():
    estimates = []
    for pair, base in (("5_7", 0.0074), ("3_5", 0.0062)):
        for basis, shift in (("z", 0.0), ("x", -0.0005)):
            for metric, extra in (("per_shot", 0.0), ("per_round", 0.005)):
                value = base + shift + extra
                estimates.append(make_estimate("sinter", basis, metric, pair, value, value - 0.00005, value + 0.00005))
                estimates.append(make_estimate("seeded", basis, metric, pair, 0.5, 0.4, 0.6))
    estimates.append({"sampler": "sinter", "basis": "z", "metric": "per_shot", "estimate": "scaling_all", "value": 0.0072, "low": 0.0071, "high": 0.0073})
    lines = report.crossings_table(estimates, "sinter").splitlines()
    assert lines[0] == "| Pair | Z, per shot | Z, per round | X, per shot | X, per round |"
    assert len(lines) == 4
    assert lines[2].startswith("| 3, 5 |") and lines[3].startswith("| 5, 7 |")
    assert lines[2] == "| 3, 5 | 0.00620 [0.00615, 0.00625] | 0.01120 [0.01115, 0.01125] | 0.00570 [0.00565, 0.00575] | 0.01070 [0.01065, 0.01075] |"
    assert "0.5" not in report.crossings_table(estimates, "sinter")


def make_row(basis, p, distance, ratio):
    return {"part": "B", "basis": basis, "p": p, "distance": distance, "ratio": ratio}


def test_ratio_table_has_one_line_per_basis_and_p_and_marks_missing_distances():
    rows = [make_row("z", 0.002, 3, 0.884), make_row("z", 0.002, 5, 1.385), make_row("x", 0.001, 3, 0.8665),
            make_row("z", 0.001, 3, 0.6749), make_row("z", 0.001, 5, 1.2451), make_row("z", 0.001, 7, 2.179),
            {"part": "A", "basis": "z", "p": 0.012, "distance": 3, "ratio": 1.08}]
    lines = report.ratio_table(rows).splitlines()
    assert lines[0] == "| Basis | p | R at d = 3 | 5 | 7 | 9 | 11 |"
    assert lines[2:] == ["| Z | 0.001 | 0.67 | 1.25 | 2.18 | not run | not run |",
                         "| Z | 0.002 | 0.88 | 1.39 | not run | not run | not run |",
                         "| X | 0.001 | 0.87 | not run | not run | not run | not run |"]


def test_read_csv_parses_numbers_and_filters_rows(tmp_path):
    path = tmp_path / "a.csv"
    path.write_text("part,p,count,ok,name\nA,0.5,3,True,x\nB,0.25,4,False,y\n")
    both = report.read_csv(path)
    assert both == [{"part": "A", "p": 0.5, "count": 3, "ok": True, "name": "x"},
                    {"part": "B", "p": 0.25, "count": 4, "ok": False, "name": "y"}]
    assert report.read_csv(path, part="B") == [both[1]]
    assert report.read_csv(path, part="C") == []


def make_decoder_row(arm, decoder, expected):
    return {"arm": arm, "decoder": decoder, "p": 0.01, "expected": expected}


def test_decoder_table_gives_exact_ratios_and_a_dash_where_a_comparison_was_not_run():
    rows = [make_decoder_row("A", "union-find", 0.0012), make_decoder_row("A", "MWPM", 0.0010),
            make_decoder_row("B", "union-find", 0.0105), make_decoder_row("B", "MWPM", 0.0100),
            make_decoder_row("B", "lookup", 0.0109), make_decoder_row("B", "full lookup", 0.0100)]
    lines = report.decoder_table(rows).splitlines()
    assert len(lines) == 3
    assert lines[2] == "| 0.01 | 1.200 | - | 1.050 | 1.090 |"


def test_the_crossings_of_experiment_10_3_say_when_there_is_no_estimate():
    entries = [
        {"basis": "z", "metric": "per_shot", "pair": "3_5", "plain_value": 0.0062, "plain_low": 0.0061, "plain_high": 0.0063,
         "correlated_reported": False, "correlated_rough_grid_crossings": [0.0076]},
        {"basis": "x", "metric": "per_round", "pair": "5_7", "plain_value": 0.0107, "plain_low": 0.0106, "plain_high": 0.0108,
         "correlated_reported": True, "correlated_value": 0.0122, "correlated_low": 0.0121, "correlated_high": 0.0123,
         "correlated_rough_grid_crossings": [0.0123]},
        {"basis": "z", "metric": "per_round", "pair": "3_5", "plain_value": 0.0123, "plain_low": 0.0122, "plain_high": 0.0124,
         "correlated_reported": False, "correlated_rough_grid_crossings": []}]
    lines = report.p10_crossings_table(entries).splitlines()
    assert lines[2] == "| Z | per shot | 3, 5 | 0.00620 [0.00610, 0.00630] | no estimate in the window (rough value 0.0076) |"
    assert lines[3] == "| X | per round | 5, 7 | 0.01070 [0.01060, 0.01080] | 0.01220 [0.01210, 0.01230] |"
    assert lines[4].endswith("no estimate in the window (rough value none up to 0.0136) |")


def test_the_overview_gives_shots_and_the_verdict_of_each_experiment():
    summary = {"verdict": "PASS", "points": 36, "points_that_disagree": 0, "smallest_p_value": 0.0191, "total_shots": 111404989}
    assert report.overview_cells("phase1_classical_mc", {"summary": summary}) == (
        "1.11×10⁸", "PASS: 0 of 36 points disagree (smallest p-value 0.019)")
    assert report.overview_cells("phase3_calibration", {"summary": {"verdict": "CALIBRATED"}}) == ("-", "CALIBRATED")
    assert report.overview_cells("phase10_crosscheck", {"check_a": {"verdict": "PASS", "points": 34, "points_that_disagree": 0}}) == (
        "-", "PASS: 0 of 34 points disagree")
    shots, result = report.overview_cells("phase6_random_clifford", {"summary": {
        **summary, "total_shots": 6000000, "points": 300, "circuits": 300, "state_vector_mismatches": 0, "impossible_records_from_stim": 0}})
    assert shots == "6.00×10⁶" and "0 state mismatches on 300 circuits" in result and "0 of 300 points disagree" in result


# ---------------------------------------------------------------- the template

def test_render_fills_every_placeholder():
    assert report.render("a {{x}} b {{y_2}}", {"x": "1", "y_2": "two"}) == "a 1 b two"


def test_render_fills_a_placeholder_every_time_it_occurs():
    assert report.render("{{x}}{{x}}", {"x": "ab"}) == "abab"


def test_render_refuses_an_unknown_placeholder():
    with pytest.raises(KeyError):
        report.render("a {{nope}}", {"x": "1"})


def test_render_refuses_values_that_contain_a_placeholder():
    with pytest.raises(ValueError):
        report.render("a {{x}}", {"x": "{{y}}", "y": "1"})


def test_placeholders_lists_the_names_once():
    assert report.placeholders("{{b}} {{a}} {{b}}") == ["a", "b"]


# ---------------------------------------------------------------- references to files

def test_missing_paths_finds_only_the_files_that_do_not_exist(tmp_path):
    (tmp_path / "figures").mkdir()
    (tmp_path / "figures" / "a.png").write_bytes(b"x")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "note.md").write_text("x")
    text = ("![a](figures/a.png) and `docs/note.md` and [x](docs/gone.md) and `scripts/run.py --flag` "
            "and results/phase9_*.csv and figures/a.png.")
    assert report.missing_paths(text, tmp_path) == ["docs/gone.md", "scripts/run.py"]


def test_missing_paths_ignores_the_marks_around_a_path(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "note.md").write_text("x")
    assert report.missing_paths("_the note is docs/note.md._ and *docs/note.md*, (docs/note.md); docs/gone.md_", tmp_path) == ["docs/gone.md"]


def test_missing_paths_ignores_web_addresses(tmp_path):
    assert report.missing_paths("see https://arxiv.org/abs/2103.02202 and https://x.org/docs/page.html", tmp_path) == []


# ---------------------------------------------------------------- the real files

needs_files = pytest.mark.skipif(not HAVE_FILES, reason="REPORT.md, its template or the results are not present")


@needs_files
def test_report_md_is_what_the_template_and_the_results_give():
    assert (REPO / "REPORT.md").read_text() == report.build(REPO), "REPORT.md is out of date: run python scripts/build_report.py"


@needs_files
def test_every_value_that_is_built_is_used_by_the_template():
    context = report.build_context(REPO)
    template = (REPO / "docs/report_template.md").read_text()
    assert sorted(context) == report.placeholders(template)


@needs_files
def test_the_report_and_the_readme_disclose_what_they_are():
    report_text = (REPO / "REPORT.md").read_text().replace("\n", " ")
    for phrase in ("AI-built prototype", "not claimed as research", "classical simulation", "not a hardware result"):
        assert phrase in report_text, phrase
    readme = (REPO / "README.md").read_text().replace("\n", " ")       # PLAN.md: the README must say so
    for phrase in ("AI-built prototype", "not my claimed research", "classical simulation", "hardware result"):
        assert phrase in readme, phrase


@needs_files
def test_the_limitations_cover_every_phase_of_the_learning_log_and_every_incomplete_milestone():
    text = (REPO / "REPORT.md").read_text()
    found = report.milestones((REPO / "logs/learning_log.md").read_text(), max_phase=10)
    assert [m["phase"] for m in found] == list(range(11))
    limitations = text[text.index("## 6. Limitations"):]
    for m in found:
        assert f"| {m['phase']} |" in limitations
    summary = report.milestone_summary(found)
    assert summary in limitations
    assert any(m["incomplete"] for m in found) or "No milestone is marked INCOMPLETE" in summary


@needs_files
def test_no_file_that_the_report_or_the_readme_points_to_is_missing():
    for name in ("REPORT.md", "README.md"):
        assert report.missing_paths((REPO / name).read_text(), REPO) == [], name


@needs_files
def test_no_document_of_the_repository_points_to_a_missing_file():
    documents = sorted((REPO / "docs").rglob("*.md")) + sorted((REPO / "logs").glob("*.md")) + [REPO / "project-state.md"]
    for path in documents:
        missing = [name for name in report.missing_paths(path.read_text(), REPO) if name != "docs/study/phaseN.md"]   # a template name
        assert missing == [], f"{path.relative_to(REPO)}: {missing}"


@needs_files
def test_the_ratio_table_agrees_with_the_one_in_the_experiment_log():
    """Two programs made these tables from the same CSV (the log's in Phase 10, the report's now)."""
    table = report.ratio_table(report.read_csv(REPO / "results/phase10_compare.csv", part="B"))
    log = (REPO / "logs/experiment_log.md").read_text()
    for line in table.splitlines()[2:]:
        assert line in log, line


@needs_files
def test_the_crossings_table_agrees_with_the_phase_9_study_note():
    """The study note's table was typed in Phase 9; the report's comes from the saved estimates."""
    import json
    estimates = json.loads((REPO / "results/phase9_threshold.json").read_text())["estimates"]
    note = (REPO / "docs/study/phase9.md").read_text()
    for line in report.crossings_table(estimates, "sinter").splitlines()[2:]:
        pair = re.match(r"\| (\d), (\d+) \|", line).groups()
        cells = [cell.strip() for cell in line.strip("|").split("|")[1:]]
        row = next(l for l in note.splitlines() if l.startswith(f"| {pair[0]}, {pair[1]} |"))
        # the note rounds the same numbers to the same digits
        assert [cell.strip() for cell in row.strip("|").split("|")[1:]] == cells, row
