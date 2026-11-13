"""Phase 10 experiment E10.5 (CROSS-CHECK, post hoc): part B of E10.3 against Phase 9's independent samples.

No new sampling: this script only compares saved counts. It was written AFTER E10.4, whose
5,000,000 new shots at one point (X basis, distance 7, p = 0.004) gave clearly more failures per
shot, for both decoders, than E10.3's 1,000,000 shots at the same point. Either that one sample
of E10.3 was unlucky or something is wrong with part B. The plan had no independent check of
the plain counts of part B; Phase 9 happens to contain one. Everything in this block was
fixed before this script ran. Exploratory: it changes no verdict of E10.3.

  Check A   E9.3 sampled every point of part B with Sinter (its own random seeds), the same
            circuits and the same plain decoder, 10,000,000 shots each. The 34 plain counts of
            part B are compared with those counts (Fisher's exact test).
            Rule (as in earlier phases): a point DISAGREES if its p-value is below 0.01 / 34;
            PASS = none disagrees. Follow-up rule: if the number of p-values below 0.05 would
            happen by chance with probability below 1%, part B must be replicated with
            seed + 1 before any of its numbers is used, and that is said in the log.
            What I knew when writing this: E9.3's counts were used in the plan to choose the
            shots of part B; they had not been compared with E10.3's counts.
  Check B   The point that started this (X basis, distance 7, p = 0.004): E10.3's counts
            against E10.4's, for the plain and for the correlated decoder (Fisher's exact
            test), and both values of R. Reported only; no rule, because the outcome was
            already visible in E10.4's output.

This is a simulation of a mathematical model, not a hardware measurement.

Usage:
  python scripts/phase10_crosscheck.py              # under a second
  python scripts/phase10_crosscheck.py --report     # print the report again from the saved results
"""

import argparse
import json
import time
from pathlib import Path

from qec import experiment, provenance, stats

NAME = "phase10_crosscheck"


def check_a(part_b, phase9):
    rows = []
    for mine in part_b:
        theirs, = [r for r in phase9 if r["sampler"] == "sinter" and r["shots"] == 10_000_000
                   and (r["basis"], r["distance"], r["p"]) == (mine["basis"], mine["distance"], mine["p"])]
        rows.append({"basis": mine["basis"], "distance": mine["distance"], "rounds": mine["rounds"], "p": mine["p"],
                     "count_e93_sinter": theirs["count"], "shots_e93_sinter": theirs["shots"],
                     "count_e103_plain": mine["plain"], "shots_e103": mine["shots"],
                     **experiment.compare_counts(theirs["count"], theirs["shots"], mine["plain"], mine["shots"])})
    return rows, experiment.summarise_comparisons(rows)


def check_b(part_b, followup):
    first, = [r for r in part_b if (r["basis"], r["distance"], r["p"]) == (followup["basis"], followup["distance"], followup["p"])]
    second = followup["ours"]
    result = {"basis": first["basis"], "distance": first["distance"], "p": first["p"]}
    for decoder in ("plain", "correlated"):
        result[decoder] = {"count_e103": first[decoder], "shots_e103": first["shots"], "count_e104": second[decoder],
                           "shots_e104": second["shots"],
                           **experiment.compare_counts(first[decoder], first["shots"], second[decoder], second["shots"])}
    result["ratio_e103"] = [first["ratio"], first["ratio_low"], first["ratio_high"]]
    result["ratio_e104"] = list(stats.paired_ratio_interval(second["both"], second["only_plain"], second["only_correlated"]))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--tag", default="", help="suffix for the output file names")
    parser.add_argument("--results-dir", type=Path, default=provenance.REPO_ROOT / "results")
    parser.add_argument("--report", action="store_true", help="print the report from the saved results")
    args = parser.parse_args()
    name = f"{NAME}_{args.tag}" if args.tag else NAME

    if not args.report:
        commit, dirty = provenance.git_commit(), provenance.git_is_dirty()
        if dirty:
            print("WARNING: the code has uncommitted changes, so the recorded git commit "
                  "does not fully describe this run.")
        started = time.time()
        saved = provenance.REPO_ROOT / "results"
        compare_rows, _ = experiment.read_results("phase10_compare", saved)
        phase9_rows, _ = experiment.read_results("phase9_threshold", saved)
        _, followup = experiment.read_results("phase10_followup", saved)
        part_b = [r for r in compare_rows if r["part"] == "B"]
        rows, summary = check_a(part_b, phase9_rows)
        info = provenance.run_metadata(
            experiment=name,
            plan="none: post hoc cross-check of E10.3, exploratory; rules in the docstring of scripts/phase10_crosscheck.py",
            seed=None,
            seeding="no sampling; compares results/phase10_compare.csv, results/phase9_threshold.csv and "
                    "results/phase10_followup.json",
            code="rotated surface code, rounds = distance",
            noise_models="circuit (all four of Stim's noise settings = p)",
            decoders="plain: pymatching from circuit.detector_error_model(decompose_errors=True); correlated in check B",
            metric="logical error rate per shot (d rounds)",
            interval="Fisher's exact test of two counts",
            seconds=round(time.time() - started, 2),
            check_a=summary,
            check_b=check_b(part_b, followup["part_1"]),
        )
        info.update(git_commit=commit, git_dirty=dirty)
        experiment.write_results(name, rows, info, args.results_dir)
    rows, info = experiment.read_results(name, args.results_dir)
    print(experiment.markdown_table(rows, ["basis", "distance", "p", "count_e93_sinter", "shots_e93_sinter", "count_e103_plain",
                                           "shots_e103", "rate_a", "rate_b", "p_value", "disagrees"],
                                    formats={"rate_a": "{:.4e}", "rate_b": "{:.4e}", "p_value": "{:.4f}"}))
    print(json.dumps(info["check_a"], indent=2))
    print(json.dumps(info["check_b"], indent=2))
    print(f"{info['seconds']} s; git commit {info['git_commit']} (dirty: {info['git_dirty']}), versions {info['versions']}")


if __name__ == "__main__":
    main()
