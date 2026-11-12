"""Phase 3 tests: shared experiment bookkeeping (library: src/qec/experiment.py).

Verification plan (written before the implementation existed)
-------------------------------------------------------------
The Phase 1 experiment script had its comparison and summary logic inline and
untested. That logic now lives in the library and is tested with hand-made
inputs where the right answer is obvious:
  - a count exactly on its expectation agrees; an absurd count disagrees;
  - an expected probability of 0 or 1 is handled without dividing by zero and
    cannot count as a "chance miss";
  - the follow-up flag is raised when far too many 95% intervals miss.
"""

import json

import pytest

from qec import experiment, stats


def test_evaluate_point_hand_case():
    point = experiment.evaluate_point(count=50, shots=100, expected=0.5)
    assert point["rate"] == pytest.approx(0.5)
    assert (point["wilson_low"], point["wilson_high"]) == stats.wilson_interval(50, 100)
    assert point["p_value"] == pytest.approx(1.0)
    assert point["inside_wilson"] is True


def test_evaluate_point_when_the_expected_probability_is_zero():
    clean = experiment.evaluate_point(count=0, shots=1000, expected=0.0)
    assert clean["p_value"] == 1.0 and clean["inside_wilson"] is True
    impossible = experiment.evaluate_point(count=1, shots=1000, expected=0.0)
    assert impossible["p_value"] == 0.0 and impossible["inside_wilson"] is False


def make_rows(counts, shots=10_000, expected=0.5):
    return [{"count": c, "shots": shots, "expected": expected,
             **experiment.evaluate_point(c, shots, expected)} for c in counts]


def test_summarise_passes_when_every_point_is_on_target():
    rows = make_rows([5000] * 10)
    summary = experiment.summarise(rows)
    assert summary["verdict"] == "PASS"
    assert summary["points"] == 10
    assert summary["total_shots"] == 100_000
    assert summary["bonferroni_p_value_threshold"] == pytest.approx(0.001)
    assert summary["points_that_disagree"] == 0
    assert summary["wilson_intervals_missing_expected"] == 0
    assert summary["follow_up_required"] is False
    assert all(row["disagrees"] is False for row in rows)


def test_summarise_fails_on_one_absurd_point():
    rows = make_rows([5000] * 9 + [7000])
    summary = experiment.summarise(rows)
    assert summary["verdict"] == "FAIL"
    assert summary["points_that_disagree"] == 1
    assert rows[-1]["disagrees"] is True


def test_follow_up_flag_when_too_many_intervals_miss():
    # 5100 of 10000 is 2 standard errors high: outside the 95% interval, but with a
    # p-value of about 0.05 it is far above the Bonferroni threshold 0.01 / 20.
    rows = make_rows([5100] * 20)
    summary = experiment.summarise(rows)
    assert summary["verdict"] == "PASS"
    assert summary["wilson_intervals_missing_expected"] == 20
    assert summary["chance_of_at_least_this_many_misses"] < 1e-20
    assert summary["follow_up_required"] is True
    # One miss in 20 is ordinary.
    summary = experiment.summarise(make_rows([5000] * 19 + [5100]))
    assert summary["wilson_intervals_missing_expected"] == 1
    assert summary["follow_up_required"] is False


def test_points_with_a_certain_outcome_do_not_count_as_possible_chance_misses():
    rows = make_rows([5000] * 4) + make_rows([0] * 6, expected=0.0)
    summary = experiment.summarise(rows)
    assert summary["points"] == 10
    assert summary["points_with_random_outcome"] == 4
    assert summary["wilson_misses_expected_by_chance"] == pytest.approx(0.2)  # 5% of 4, not of 10
    assert summary["verdict"] == "PASS"


def test_write_then_read_results_round_trip(tmp_path):
    rows = [{"name": "bit flip", "shots": 1000, "rate": 0.125, "inside_wilson": True},
            {"name": "depolarizing", "shots": 2000, "rate": 1e-05, "inside_wilson": False}]
    info = {"seed": 7, "summary": {"verdict": "PASS"}}
    experiment.write_results("demo", rows, info, tmp_path)
    assert (tmp_path / "demo.csv").exists() and (tmp_path / "demo.json").exists()
    assert json.loads((tmp_path / "demo.json").read_text())["seed"] == 7
    read_rows, read_info = experiment.read_results("demo", tmp_path)
    assert read_rows == rows          # values come back with their types
    assert read_info == info


def test_markdown_table():
    rows = [{"code": "a", "p": 0.1, "count": 3}, {"code": "b", "p": 0.25, "count": 12}]
    table = experiment.markdown_table(rows, ["code", "p", "count"])
    assert table.splitlines() == ["| code | p | count |", "|---|---|---|", "| a | 0.1 | 3 |", "| b | 0.25 | 12 |"]
    formatted = experiment.markdown_table(rows, ["code", "p"], formats={"p": "{:.3f}"})
    assert formatted.splitlines()[2] == "| a | 0.100 |"


# ---------------------------------------------------------------- added in Phase 9
# Two kinds of point that have no single predicted probability:
#   - a prediction given as two bounds (lower <= true rate <= upper): the point
#     disagrees if the count is surprisingly low for `lower` or surprisingly high
#     for `upper`; the two one-sided p-values are combined as 2 * min, capped at 1;
#   - two samples that should have the same rate (Fisher's exact test).

def test_evaluate_bounds():
    inside = experiment.evaluate_bounds(count=1000, shots=100_000, lower=0.0099, upper=0.0101)
    assert inside["p_value"] == 1.0 and inside["inside_wilson"] is True
    assert inside["expected"] == pytest.approx(0.01) and inside["rate"] == pytest.approx(0.01)
    low = experiment.evaluate_bounds(count=800, shots=100_000, lower=0.0099, upper=0.0101)
    assert low["p_value"] == pytest.approx(2 * stats.binomial_cdf(800, 100_000, 0.0099), rel=1e-9)
    assert low["p_value"] < 1e-8 and low["inside_wilson"] is False
    high = experiment.evaluate_bounds(count=1300, shots=100_000, lower=0.0099, upper=0.0101)
    assert high["p_value"] == pytest.approx(2 * stats.binomial_tail(1300, 100_000, 0.0101), rel=1e-9)
    assert high["inside_wilson"] is False
    # The Wilson interval only has to touch the range between the bounds.
    touching = experiment.evaluate_bounds(count=1050, shots=100_000, lower=0.0099, upper=0.0101)
    assert touching["wilson_low"] < 0.0101 < touching["rate"] and touching["inside_wilson"] is True
    # Rows of this kind can go through summarise().
    assert experiment.summarise([dict(inside, shots=100_000), dict(touching, shots=100_000)])["verdict"] == "PASS"
    assert experiment.summarise([dict(inside, shots=100_000), dict(low, shots=100_000)])["verdict"] == "FAIL"


def test_compare_counts_hand_case():
    point = experiment.compare_counts(3, 4, 1, 4)
    assert (point["rate_a"], point["rate_b"]) == (0.75, 0.25)
    assert point["p_value"] == pytest.approx(34 / 70)
    assert point["agree_at_5_percent"] is True
    assert experiment.compare_counts(400, 1000, 300, 1000)["agree_at_5_percent"] is False


def test_summarise_comparisons():
    same = experiment.compare_counts(5000, 10_000, 5000, 10_000)
    two_sigma = experiment.compare_counts(5000, 10_000, 5150, 10_000)      # p about 0.03
    assert 0.01 < two_sigma["p_value"] < 0.05
    summary = experiment.summarise_comparisons([dict(same) for _ in range(19)] + [dict(two_sigma)])
    assert summary["points"] == 20 and summary["verdict"] == "PASS"
    assert summary["bonferroni_p_value_threshold"] == pytest.approx(0.01 / 20)
    assert summary["points_that_disagree"] == 0 and summary["points_below_5_percent"] == 1
    assert summary["expected_below_5_percent_by_chance"] == pytest.approx(1.0)
    assert summary["follow_up_required"] is False
    assert summary["smallest_p_value"] == pytest.approx(two_sigma["p_value"])
    rows = [dict(same) for _ in range(19)] + [experiment.compare_counts(5000, 10_000, 6000, 10_000)]
    summary = experiment.summarise_comparisons(rows)
    assert summary["verdict"] == "FAIL" and summary["points_that_disagree"] == 1
    assert [row["disagrees"] for row in rows] == [False] * 19 + [True]
    summary = experiment.summarise_comparisons([dict(two_sigma) for _ in range(20)])
    assert summary["verdict"] == "PASS" and summary["follow_up_required"] is True
