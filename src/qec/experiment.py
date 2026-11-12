"""Bookkeeping shared by the experiment scripts (added in Phase 3).

An experiment produces rows, one per simulated point. Each row has at least
  count     how many shots showed the event (a failure, a flip, ...)
  shots     how many shots were run
  expected  the probability theory predicts for the event
This module compares count with expected, summarises a whole run against a
rule that is fixed before running, and saves rows plus metadata to results/.
"""

import csv
import json
from pathlib import Path

from qec import stats


def evaluate_point(count, shots, expected, confidence=0.95):
    """Estimate, Wilson interval and exact p-value for one simulated point."""
    low, high = stats.wilson_interval(count, shots, confidence)
    return {
        "rate": count / shots,
        "wilson_low": low,
        "wilson_high": high,
        "p_value": stats.binomial_two_sided_p_value(count, shots, expected),
        "inside_wilson": bool(low <= expected <= high),
    }


def evaluate_bounds(count, shots, lower, upper, confidence=0.95):
    """Like evaluate_point, for a prediction given as a range: lower <= true probability <= upper.

    The p-value is 2 * min(P(X <= count) if the probability were `lower`,
    P(X >= count) if it were `upper`), capped at 1: small only when the count is
    surprisingly low for the lower bound or surprisingly high for the upper one.
    "expected" is the middle of the range; "inside_wilson" says whether the
    Wilson interval touches the range. (Added in Phase 9.)
    """
    low, high = stats.wilson_interval(count, shots, confidence)
    one_sided = min(stats.binomial_cdf(count, shots, lower), stats.binomial_tail(count, shots, upper))
    return {
        "rate": count / shots,
        "wilson_low": low,
        "wilson_high": high,
        "expected": (lower + upper) / 2,
        "p_value": min(1.0, 2 * one_sided),
        "inside_wilson": bool(low <= upper and high >= lower),
    }


def compare_counts(count_a, shots_a, count_b, shots_b):
    """Two samples that should have the same failure probability (Fisher's exact test). (Added in Phase 9.)"""
    p_value = stats.two_sample_p_value(count_a, shots_a, count_b, shots_b)
    return {
        "rate_a": count_a / shots_a,
        "rate_b": count_b / shots_b,
        "p_value": p_value,
        "agree_at_5_percent": bool(p_value >= 0.05),
    }


def paired_verdict(only_first, only_second, limit):
    """Does the second decoder fail less often than the first on the same shots?

    "supported" if McNemar's exact p-value is below `limit` and the second
    decoder has fewer failures, "contradicted" if below and it has more,
    otherwise "undecided".
    """
    if stats.paired_p_value(only_first, only_second) >= limit or only_first == only_second:
        return "undecided"
    return "supported" if only_first > only_second else "contradicted"


def summarise_comparisons(rows, family_alpha=0.01, follow_up_below=0.01):
    """summarise() for rows made by compare_counts. Also adds a "disagrees" entry to every row.

    Pass rule: a pair disagrees if its p-value is below family_alpha / (number of
    pairs). Follow-up rule: about 5% of pairs fall below 0.05 by chance; if the
    number that do would happen with probability below `follow_up_below`, the
    run asks for a replication.
    """
    limit = family_alpha / len(rows)
    for row in rows:
        row["disagrees"] = bool(row["p_value"] < limit)
    below = sum(not row["agree_at_5_percent"] for row in rows)
    chance = stats.binomial_tail(below, len(rows), 0.05)
    disagreements = sum(row["disagrees"] for row in rows)
    return {
        "points": len(rows),
        "bonferroni_p_value_threshold": limit,
        "points_that_disagree": disagreements,
        "smallest_p_value": min(row["p_value"] for row in rows),
        "points_below_5_percent": below,
        "expected_below_5_percent_by_chance": 0.05 * len(rows),
        "chance_of_at_least_this_many": chance,
        "follow_up_required": bool(chance < follow_up_below),
        "verdict": "PASS" if disagreements == 0 else "FAIL",
    }


def summarise(rows, family_alpha=0.01, confidence=0.95, follow_up_below=0.01):
    """Judge a whole run. Also adds a "disagrees" entry to every row.

    Pass rule: a point disagrees if its p-value is below family_alpha / (number
    of points) (Bonferroni). The verdict is PASS when no point disagrees.

    Follow-up rule: some 95% intervals miss by chance. If the number of misses
    is so high that it would happen with probability below `follow_up_below`,
    the run asks for a replication with a new seed. Points whose outcome is
    certain (expected 0 or 1) cannot miss by chance and are not counted there.
    """
    threshold = family_alpha / len(rows)
    for row in rows:
        row["disagrees"] = bool(row["p_value"] < threshold)
    random_rows = [row for row in rows if 0.0 < row["expected"] < 1.0]
    misses = sum(not row["inside_wilson"] for row in random_rows)
    miss_chance = 1 - confidence
    chance = stats.binomial_tail(misses, len(random_rows), miss_chance) if random_rows else 1.0
    disagreements = sum(row["disagrees"] for row in rows)
    return {
        "points": len(rows),
        "total_shots": sum(row["shots"] for row in rows),
        "bonferroni_p_value_threshold": threshold,
        "points_that_disagree": disagreements,
        "smallest_p_value": min(row["p_value"] for row in rows),
        "points_with_random_outcome": len(random_rows),
        "wilson_intervals_missing_expected": misses,
        "wilson_misses_expected_by_chance": miss_chance * len(random_rows),
        "chance_of_at_least_this_many_misses": chance,
        "follow_up_required": bool(chance < follow_up_below),
        "verdict": "PASS" if disagreements == 0 else "FAIL",
    }


def write_results(name, rows, info, results_dir):
    """Save rows to <name>.csv and the metadata dictionary to <name>.json."""
    results_dir = Path(results_dir)
    results_dir.mkdir(parents=True, exist_ok=True)
    with open(results_dir / f"{name}.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    with open(results_dir / f"{name}.json", "w") as handle:
        json.dump(info, handle, indent=2)
        handle.write("\n")


def _parse(text):
    """Turn a CSV cell back into a bool, int, float or string."""
    if text in ("True", "False"):
        return text == "True"
    for convert in (int, float):
        try:
            return convert(text)
        except ValueError:
            pass
    return text


def read_results(name, results_dir):
    """Load what write_results saved: returns (rows, info)."""
    results_dir = Path(results_dir)
    with open(results_dir / f"{name}.csv", newline="") as handle:
        rows = [{key: _parse(value) for key, value in row.items()} for row in csv.DictReader(handle)]
    with open(results_dir / f"{name}.json") as handle:
        info = json.load(handle)
    return rows, info


def markdown_table(rows, columns, formats=None):
    """Rows as a Markdown table. `formats` maps a column to a format string like "{:.3e}"."""
    formats = formats or {}
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    for row in rows:
        cells = [formats.get(column, "{}").format(row[column]) for column in columns]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)
