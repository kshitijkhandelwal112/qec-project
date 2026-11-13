"""Phase 11: the plan for reproducing the repository (qec.reproduce, used by scripts/reproduce_all.py).

Written before the code. Pure functions are tested on made-up steps and tiny CSV files.
The last tests run two real, short steps; they are skipped where scripts/ or results/ are
absent (for example in the temporary copies made by scripts/mutation_check.py).
"""

import csv
import subprocess
import sys
from pathlib import Path

import pytest

from qec import reproduce
from qec.reproduce import Step

REPO = Path(__file__).resolve().parents[1]
OUT = Path("/somewhere/out")
FAKE_REPO = Path("/somewhere/repo")


def make_step(**changes):
    values = dict(name="demo", phase=4, kind="run", script="scripts/demo.py", minutes=2.0, tiers=("quick", "full"),
                  results="demo_results", figure="demo.png", seeded=True, options=("results", "figures", "workers"))
    values.update(changes)
    return Step(**values)


def write_csv(path, header, rows):
    with open(path, "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def after(command, option):
    return command[command.index(option) + 1]


# ---------------------------------------------------------------- the table of steps

def test_step_names_are_unique():
    names = [step.name for step in reproduce.STEPS]
    assert len(names) == len(set(names))


def test_every_step_has_a_known_kind_and_tier():
    for step in reproduce.STEPS:
        assert step.kind in ("tests", "mutation", "run", "redraw", "report", "check")
        assert step.tiers and set(step.tiers) <= {"quick", "full", "mutation"}
        assert step.minutes > 0


def test_every_script_of_the_repository_is_a_step():
    if not (REPO / "scripts").exists():
        pytest.skip("scripts/ is not present")
    used = {step.script for step in reproduce.STEPS if step.script}
    for path in sorted((REPO / "scripts").glob("*.py")):
        if path.name == "reproduce_all.py":
            continue
        assert f"scripts/{path.name}" in used, f"{path.name} is not part of the reproduction"


def test_step_scripts_results_and_figures_exist():
    if not (REPO / "scripts").exists() or not (REPO / "results").exists():
        pytest.skip("scripts/ or results/ is not present")
    for step in reproduce.STEPS:
        if step.script:
            assert (REPO / step.script).exists(), step.name
        if step.results:
            assert (REPO / "results" / f"{step.results}.csv").exists(), step.name
            assert (REPO / "results" / f"{step.results}.json").exists(), step.name
        if step.figure:
            assert (REPO / "figures" / step.figure).exists(), step.name


def test_the_long_experiments_are_redrawn_in_the_quick_tier_and_rerun_in_the_full_tier():
    quick = {step.name for step in reproduce.select(reproduce.STEPS, "quick")}
    full = {step.name for step in reproduce.select(reproduce.STEPS, "full")}
    for name in ("phase9_threshold", "phase10_compare"):
        assert name not in quick and name in full
        assert f"{name}_redraw" in quick and f"{name}_redraw" not in full
    # a quick reproduction must stay short; a full one is allowed to take hours
    assert reproduce.total_minutes(reproduce.select(reproduce.STEPS, "quick")) < 40
    assert reproduce.total_minutes(reproduce.select(reproduce.STEPS, "full")) > 150


# ---------------------------------------------------------------- choosing steps

def test_select_keeps_the_order_and_only_the_steps_of_the_tier():
    steps = [make_step(name="a", tiers=("quick",)), make_step(name="b", tiers=("full",)),
             make_step(name="c", tiers=("quick", "full"))]
    assert [s.name for s in reproduce.select(steps, "quick")] == ["a", "c"]
    assert [s.name for s in reproduce.select(steps, "full")] == ["b", "c"]


def test_select_adds_the_mutation_check_only_when_asked():
    steps = [make_step(name="a"), make_step(name="m", kind="mutation", tiers=("mutation",))]
    assert [s.name for s in reproduce.select(steps, "quick")] == ["a"]
    assert [s.name for s in reproduce.select(steps, "quick", mutation=True)] == ["a", "m"]


def test_select_rejects_an_unknown_tier():
    with pytest.raises(ValueError):
        reproduce.select([make_step()], "everything")


def test_select_only_picks_named_steps_and_rejects_unknown_names():
    steps = [make_step(name="a"), make_step(name="b"), make_step(name="c")]
    assert [s.name for s in reproduce.select(steps, "quick", only=["c", "a"])] == ["a", "c"]
    with pytest.raises(ValueError):
        reproduce.select(steps, "quick", only=["nope"])


def test_only_may_name_a_step_outside_the_chosen_tier():
    steps = [make_step(name="a", tiers=("quick",)), make_step(name="b", tiers=("full",))]
    assert [s.name for s in reproduce.select(steps, "quick", only=["b"])] == ["b"]


# ---------------------------------------------------------------- commands

def test_a_run_step_writes_into_the_output_folder_only():
    command = reproduce.command(make_step(), "py", FAKE_REPO, OUT, workers=4)
    assert command[:2] == ["py", str(FAKE_REPO / "scripts/demo.py")]
    assert after(command, "--results-dir") == str(OUT / "results")
    assert after(command, "--figures-dir") == str(OUT / "figures")
    assert after(command, "--workers") == "4"
    assert "--plot-only" not in command and "--report" not in command


def test_only_options_that_the_script_accepts_are_passed():
    command = reproduce.command(make_step(options=("results",)), "py", FAKE_REPO, OUT, workers=4)
    assert "--results-dir" in command
    assert "--figures-dir" not in command and "--workers" not in command
    command = reproduce.command(make_step(options=("figures",)), "py", FAKE_REPO, OUT, workers=4)
    assert "--figures-dir" in command and "--results-dir" not in command


def test_a_redraw_step_reads_the_saved_results_and_writes_its_figure_to_the_output_folder():
    command = reproduce.command(make_step(kind="redraw"), "py", FAKE_REPO, OUT, workers=4)
    assert "--plot-only" in command
    assert after(command, "--results-dir") == str(FAKE_REPO / "results")
    assert after(command, "--figures-dir") == str(OUT / "figures")
    assert "--workers" not in command


def test_a_report_step_only_prints_the_saved_results():
    command = reproduce.command(make_step(kind="report"), "py", FAKE_REPO, OUT, workers=4)
    assert "--report" in command
    assert after(command, "--results-dir") == str(FAKE_REPO / "results")
    assert "--figures-dir" not in command


def test_stale_files_include_the_raw_count_files_of_the_same_experiment(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "figures").mkdir()
    names = ["phase9_threshold.csv", "phase9_threshold.json", "phase9_threshold_seeded_raw.jsonl", "phase9_threshold_sinter_raw.csv",
             "phase9_thresholds.csv", "phase9_pilot.csv"]
    for name in names:
        (tmp_path / "results" / name).write_text("x")
    (tmp_path / "figures" / "phase9_threshold.png").write_bytes(b"x")
    step = make_step(name="phase9_threshold", results="phase9_threshold", figure="phase9_threshold.png")
    found = sorted(path.name for path in reproduce.stale_files(step, tmp_path))
    assert found == ["phase9_threshold.csv", "phase9_threshold.json", "phase9_threshold.png",
                     "phase9_threshold_seeded_raw.jsonl", "phase9_threshold_sinter_raw.csv"]


def test_a_report_or_check_step_has_no_stale_files(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "results" / "demo_results.csv").write_text("x")
    assert reproduce.stale_files(make_step(kind="report"), tmp_path) == []
    assert reproduce.stale_files(make_step(kind="check"), tmp_path) == []


def test_a_check_step_only_checks():
    command = reproduce.command(make_step(kind="check", script="scripts/build_report.py"), "py", FAKE_REPO, OUT, workers=4)
    assert command == ["py", str(FAKE_REPO / "scripts/build_report.py"), "--check"]


def test_the_test_and_mutation_steps_have_fixed_commands():
    assert reproduce.command(make_step(kind="tests", script=None), "py", FAKE_REPO, OUT, workers=4) == ["py", "-m", "pytest", "-q"]
    command = reproduce.command(make_step(kind="mutation", script="scripts/mutation_check.py"), "py", FAKE_REPO, OUT, workers=4)
    assert command == ["py", str(FAKE_REPO / "scripts/mutation_check.py")]


def test_an_unknown_kind_is_rejected():
    with pytest.raises(ValueError):
        reproduce.command(make_step(kind="sing"), "py", FAKE_REPO, OUT, workers=4)


def test_the_output_folder_may_not_be_a_folder_of_committed_results(tmp_path):
    repo = tmp_path / "repo"
    for bad in (repo, repo / "results", repo / "figures", repo / "results" / "sub"):
        with pytest.raises(ValueError):
            reproduce.check_output_dir(bad, repo)
    reproduce.check_output_dir(repo / "scratch" / "reproduced", repo)
    reproduce.check_output_dir(tmp_path / "elsewhere", repo)


# ---------------------------------------------------------------- comparing with the saved results

def test_identical_csv_files_are_identical(tmp_path):
    rows = [["a", 1, 0.5], ["b", 2, 0.25]]
    write_csv(tmp_path / "saved.csv", ["name", "count", "rate"], rows)
    write_csv(tmp_path / "new.csv", ["name", "count", "rate"], rows)
    assert reproduce.compare_csv(tmp_path / "saved.csv", tmp_path / "new.csv") == {
        "status": "identical", "cells_differing": 0, "rounding_cells": 0, "columns": [], "rounding_columns": []}


def test_a_changed_count_is_reported_with_the_number_of_cells(tmp_path):
    write_csv(tmp_path / "saved.csv", ["name", "count", "rate"], [["a", 1, 0.5], ["b", 2, 0.25]])
    write_csv(tmp_path / "new.csv", ["name", "count", "rate"], [["a", 1, 0.5], ["b", 3, 0.75]])
    assert reproduce.compare_csv(tmp_path / "saved.csv", tmp_path / "new.csv") == {
        "status": "differs", "cells_differing": 2, "rounding_cells": 0, "columns": ["count", "rate"], "rounding_columns": []}


def test_floats_that_differ_only_in_the_last_digits_agree_to_rounding(tmp_path):
    """The case that the first real reproduction found: Phase 1's saved formula column predates more accurate binomial tails."""
    write_csv(tmp_path / "saved.csv", ["count", "formula", "p_value"], [[1018, "0.00029799999999990945", "0.26091988376023795"],
                                                                      [2040, "0.0011839999999999629", "0.03610723079905214"]])
    write_csv(tmp_path / "new.csv", ["count", "formula", "p_value"], [[1018, "0.0002980000000000002", "0.26091988375639386"],
                                                                    [2040, "0.0011840000000000006", "0.0361072307989616"]])
    result = reproduce.compare_csv(tmp_path / "saved.csv", tmp_path / "new.csv")
    assert result == {"status": "agrees to rounding", "cells_differing": 0, "rounding_cells": 4,
                      "columns": [], "rounding_columns": ["formula", "p_value"]}


def test_a_float_that_changed_by_more_than_rounding_differs(tmp_path):
    write_csv(tmp_path / "saved.csv", ["count", "rate"], [[1, "0.5000"]])
    write_csv(tmp_path / "new.csv", ["count", "rate"], [[1, "0.5001"]])       # relative change 2e-4
    result = reproduce.compare_csv(tmp_path / "saved.csv", tmp_path / "new.csv")
    assert result["status"] == "differs" and result["columns"] == ["rate"]


def test_integers_and_text_are_compared_exactly(tmp_path):
    write_csv(tmp_path / "saved.csv", ["count", "name", "ok"], [[1000000000, "abc", "True"]])
    write_csv(tmp_path / "new.csv", ["count", "name", "ok"], [[1000000001, "abd", "False"]])   # the count differs by 1e-9 relative
    result = reproduce.compare_csv(tmp_path / "saved.csv", tmp_path / "new.csv")
    assert result["status"] == "differs" and result["columns"] == ["count", "name", "ok"]


def test_only_the_columns_that_changed_are_named(tmp_path):
    write_csv(tmp_path / "saved.csv", ["name", "count", "p_value", "rate"], [["a", 1, 0.5, 0.1], ["b", 2, 0.25, 0.2]])
    write_csv(tmp_path / "new.csv", ["name", "count", "p_value", "rate"], [["a", 1, 0.6, 0.1], ["b", 2, 0.35, 0.2]])
    result = reproduce.compare_csv(tmp_path / "saved.csv", tmp_path / "new.csv")
    assert result["columns"] == ["p_value"] and result["cells_differing"] == 2


def test_timing_columns_are_ignored(tmp_path):
    write_csv(tmp_path / "saved.csv", ["count", "core_seconds"], [[1, 3.2], [2, 4.4]])
    write_csv(tmp_path / "new.csv", ["count", "core_seconds"], [[1, 9.9], [2, 0.1]])
    assert reproduce.compare_csv(tmp_path / "saved.csv", tmp_path / "new.csv")["status"] == "identical"


def test_other_columns_that_differ_are_not_ignored(tmp_path):
    write_csv(tmp_path / "saved.csv", ["count", "seconds_of_sampling_noise"], [[1, 3.2]])
    write_csv(tmp_path / "new.csv", ["count", "seconds_of_sampling_noise"], [[2, 3.2]])
    assert reproduce.compare_csv(tmp_path / "saved.csv", tmp_path / "new.csv", ignore=("core_seconds",))["status"] == "differs"


def test_different_columns_or_row_counts_differ(tmp_path):
    write_csv(tmp_path / "saved.csv", ["a", "b"], [[1, 2], [3, 4]])
    write_csv(tmp_path / "other_columns.csv", ["a", "c"], [[1, 2], [3, 4]])
    write_csv(tmp_path / "fewer_rows.csv", ["a", "b"], [[1, 2]])
    assert reproduce.compare_csv(tmp_path / "saved.csv", tmp_path / "other_columns.csv")["status"] == "differs"
    assert reproduce.compare_csv(tmp_path / "saved.csv", tmp_path / "fewer_rows.csv")["status"] == "differs"


def test_missing_files_are_named(tmp_path):
    write_csv(tmp_path / "there.csv", ["a"], [[1]])
    assert reproduce.compare_csv(tmp_path / "nope.csv", tmp_path / "there.csv")["status"] == "no saved file"
    assert reproduce.compare_csv(tmp_path / "there.csv", tmp_path / "nope.csv")["status"] == "not written"


def test_the_verdict_is_read_from_the_summary(tmp_path):
    (tmp_path / "a.json").write_text('{"summary": {"verdict": "PASS", "points": 3}}')
    (tmp_path / "b.json").write_text('{"summary": {"points": 3}}')
    (tmp_path / "c.json").write_text('{"seconds": 2}')
    assert reproduce.verdict_of(tmp_path / "a.json") == "PASS"
    assert reproduce.verdict_of(tmp_path / "b.json") is None
    assert reproduce.verdict_of(tmp_path / "c.json") is None
    assert reproduce.verdict_of(tmp_path / "missing.json") is None


# ---------------------------------------------------------------- judging a step

IDENTICAL = {"status": "identical", "cells_differing": 0, "rounding_cells": 0, "columns": [], "rounding_columns": []}
DIFFERS = {"status": "differs", "cells_differing": 7, "rounding_cells": 0, "columns": ["count", "p_value"], "rounding_columns": []}
ROUNDING = {"status": "agrees to rounding", "cells_differing": 0, "rounding_cells": 12, "columns": [], "rounding_columns": ["formula"]}


def test_a_failing_command_fails_the_step():
    assert reproduce.judge(make_step(), 1, IDENTICAL, "PASS", True) == "FAILED"
    assert reproduce.judge(make_step(kind="tests", script=None, results=None, figure=None), 1, None, None, None) == "FAILED"


def test_a_clean_run_is_ok():
    assert reproduce.judge(make_step(), 0, IDENTICAL, "PASS", True) == "OK"
    assert reproduce.judge(make_step(kind="tests", script=None, results=None, figure=None), 0, None, None, None) == "OK"


def test_a_seeded_step_must_give_the_saved_counts():
    assert reproduce.judge(make_step(seeded=True), 0, DIFFERS, "PASS", True) == "UNEXPECTED DIFFERENCE"
    assert reproduce.judge(make_step(seeded=False), 0, DIFFERS, "PASS", True) == "OK"


def test_a_difference_in_the_last_digits_is_accepted_for_a_seeded_step():
    assert reproduce.judge(make_step(seeded=True), 0, ROUNDING, "PASS", True) == "OK"


def test_the_verdict_of_the_new_run_must_be_a_pass():
    assert reproduce.judge(make_step(seeded=False), 0, DIFFERS, "FAIL", True) == "VERDICT FAIL"
    assert reproduce.judge(make_step(seeded=False), 0, DIFFERS, "CALIBRATED", True) == "OK"
    assert reproduce.judge(make_step(seeded=False), 0, DIFFERS, None, True) == "OK"


def test_a_missing_figure_fails_the_step():
    assert reproduce.judge(make_step(), 0, IDENTICAL, "PASS", False) == "NO FIGURE"
    assert reproduce.judge(make_step(figure=None), 0, IDENTICAL, "PASS", None) == "OK"


def test_report_and_redraw_steps_are_judged_by_exit_code_and_figure():
    assert reproduce.judge(make_step(kind="report"), 0, None, None, None) == "OK"
    assert reproduce.judge(make_step(kind="redraw"), 0, None, None, True) == "OK"
    assert reproduce.judge(make_step(kind="redraw"), 0, None, None, False) == "NO FIGURE"


# ---------------------------------------------------------------- times and the written report

def test_total_minutes_adds_up():
    assert reproduce.total_minutes([make_step(minutes=1.5), make_step(minutes=2.0), make_step(minutes=10.0)]) == 13.5
    assert reproduce.total_minutes([]) == 0


@pytest.mark.parametrize("minutes, text", [(0.3, "18 s"), (1.0, "1 min"), (95.0, "1 h 35 min"), (180.0, "3 h"), (12.4, "12 min")])
def test_format_minutes(minutes, text):
    assert reproduce.format_minutes(minutes) == text


def test_the_written_report_names_every_step_and_its_status():
    rows = [{"name": "phase4_logical_error", "status": "OK", "seconds": 12.3, "comparison": IDENTICAL, "verdict": "PASS"},
            {"name": "phase9_low_p_check", "status": "UNEXPECTED DIFFERENCE", "seconds": 80.0, "comparison": DIFFERS, "verdict": "PASS"}]
    text = reproduce.report_markdown(rows, {"git_commit": "abc1234", "git_dirty": False, "tier": "quick"})
    assert "abc1234" in text and "quick" in text
    assert "phase4_logical_error" in text and "phase9_low_p_check" in text
    assert "UNEXPECTED DIFFERENCE" in text
    assert "1 of 2" in text            # one step is not OK
    assert "differs (7 cells: count, p_value)" in text
    rounding = reproduce.report_markdown([{"name": "phase1_classical_mc", "status": "OK", "seconds": 16.0, "comparison": ROUNDING, "verdict": "PASS"}],
                                         {"git_commit": "abc1234", "git_dirty": False, "tier": "quick"})
    assert "agrees to rounding (12 cells: formula)" in rounding


def test_the_written_report_says_when_everything_is_ok():
    rows = [{"name": "a", "status": "OK", "seconds": 1.0, "comparison": None, "verdict": None}]
    text = reproduce.report_markdown(rows, {"git_commit": "abc1234", "git_dirty": True, "tier": "full"})
    assert "all 1 steps" in text.lower() or "all 1 step" in text.lower()
    assert "uncommitted" in text.lower()


# ---------------------------------------------------------------- two real steps (short)

def run_step(name, tmp_path):
    step = next(s for s in reproduce.STEPS if s.name == name)
    command = reproduce.command(step, sys.executable, REPO, tmp_path, workers=2)
    done = subprocess.run(command, cwd=REPO, capture_output=True, text=True, timeout=300)
    assert done.returncode == 0, done.stderr[-2000:]
    return step


def test_a_real_figure_step_writes_only_into_the_output_folder(tmp_path):
    if not (REPO / "scripts").exists():
        pytest.skip("scripts/ is not present")
    before = (REPO / "figures" / "phase7_layout.png").stat().st_mtime
    step = run_step("phase7_layout_figure", tmp_path)
    assert (tmp_path / "figures" / step.figure).stat().st_size > 1000
    assert (REPO / "figures" / "phase7_layout.png").stat().st_mtime == before


def test_a_real_seeded_step_reproduces_its_saved_counts(tmp_path):
    if not (REPO / "scripts").exists() or not (REPO / "results" / "phase10_followup.json").exists():
        pytest.skip("scripts/ or results/ is not present")
    step = run_step("phase10_crosscheck", tmp_path)
    comparison = reproduce.compare_csv(REPO / "results" / f"{step.results}.csv", tmp_path / "results" / f"{step.results}.csv")
    assert comparison["status"] == "identical" and comparison["rounding_cells"] == 0
    assert reproduce.verdict_of(tmp_path / "results" / f"{step.results}.json") is None   # this script has no summary verdict


def test_every_option_that_a_step_passes_is_one_that_its_script_has():
    """Catches a wrong `options` entry in the table, also for steps that only the full tier runs."""
    if not (REPO / "scripts").exists():
        pytest.skip("scripts/ is not present")
    for step in reproduce.STEPS:
        if not step.script or step.kind == "mutation":
            continue
        source = (REPO / step.script).read_text()
        flags = [word for word in reproduce.command(step, "py", REPO, OUT, workers=2) if word.startswith("--")]
        for flag in flags:
            assert f'"{flag}"' in source, f"{step.name}: {step.script} has no option {flag}"
