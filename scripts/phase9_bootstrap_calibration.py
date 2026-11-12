"""Phase 9 experiment D: are the bootstrap intervals of the crossing estimates honest? (synthetic data)

Everything in this block was fixed BEFORE the first real run.

  Why        E9.3 reports 95% bootstrap intervals for where curves cross. A unit test of such
             intervals covered the truth in 51 of 60 synthetic experiments, the lowest count it
             accepts. This run repeats the question with enough experiments to answer it.
  Data       synthetic counts drawn from curves whose crossing is known. No circuit is simulated.
  Part A     pair crossing (threshold.pair_crossing). Truth: rates 0.05 (p/0.007)^2 and
             0.05 (p/0.007)^3, which cross at p = 0.007. 9 values of p from 0.006 to 0.008,
             20,000 shots per point, window 0.006 to 0.008. 400 experiments, 300 redraws each.
  Part B     scaling fit (threshold.scaling_fit). Truth: rate = a + b x + c x^2 with
             x = (p - p_th) d^(1/nu), p_th = 0.0067, nu = 1.4, a = 0.05, b = 1.5, c = 20;
             distances 3, 5, 7, 9; 11 values of p from 0.0055 to 0.0075; 1,000,000 shots per
             point. 200 experiments, 200 redraws each.
  Measured   for each part: how many 95% percentile intervals contain the true crossing; the
             average bootstrap standard deviation divided by the actual spread of the estimates;
             the average estimate minus the truth.
  Rule       CALIBRATED if, in both parts, (a) the exact two-sided binomial p-value of the
             coverage count against 95% is at least 0.01 / 2, and (b) the ratio of standard
             deviations lies between 0.85 and 1.15. Otherwise NOT CALIBRATED, and the intervals
             of E9.3 must be reported with that warning.
  Seed       20261112; part number k and experiment i use default_rng([seed, 9, 4, k, i]).
  Seen before a first look with other random numbers (300 experiments, 200 redraws, part A only,
             not saved) gave 282 of 300.

Even a pass says only that the intervals are right when the fitted model is right. It says
nothing about whether real curves follow the model.

Usage:
  python scripts/phase9_bootstrap_calibration.py              # about 3 minutes on 10 cores
"""

import argparse
import json
import math
import multiprocessing
import time
from pathlib import Path

import numpy as np

from qec import experiment, provenance, stats, threshold

NAME = "phase9_bootstrap_calibration"
SEED = 20261112
TRUE_CROSSING = {"A": 0.007, "B": 0.0067}
EXPERIMENTS = {"A": 400, "B": 200}
REDRAWS = {"A": 300, "B": 200}
SCALING_TRUTH = (0.0067, 1.4, 0.05, 1.5, 20.0)


def one_experiment(job):
    part, index, seed, redraws = job
    rng = np.random.default_rng([seed, 9, 4, "AB".index(part), index])
    if part == "A":
        p = np.linspace(0.006, 0.008, 9)
        shots = np.full(18, 20_000)
        count = rng.binomial(shots, np.concatenate([0.05 * (p / 0.007) ** 2, 0.05 * (p / 0.007) ** 3]))
        distance = np.repeat([3, 5], 9)
        result = threshold.bootstrap_estimates(distance, distance, np.tile(p, 2), count, shots, (0.006, 0.008),
                                               repeats=redraws, rng=rng, parts=("pairs",))["crossing_3_5"]
    else:
        p = np.linspace(0.0055, 0.0075, 11)
        distance, p = np.repeat([3, 5, 7, 9], p.size), np.tile(p, 4)
        shots = np.full(distance.size, 1_000_000)
        count = rng.binomial(shots, threshold.scaling_curve(SCALING_TRUTH, distance, p))
        result = threshold.bootstrap_estimates(distance, distance, p, count, shots, (0.0055, 0.0075),
                                               repeats=redraws, rng=rng, parts=("scaling",))["scaling_p_th"]
    truth = TRUE_CROSSING[part]
    return {"part": part, "experiment": index, "truth": truth, "estimate": result["value"], "low": result["low"],
            "high": result["high"], "bootstrap_sd": result["sd"], "redraws": redraws,
            "redraws_without_answer": result["failed"],
            "covered": bool(result["low"] <= truth <= result["high"])}


def summarise(rows):
    summary = {}
    for part in "AB":
        mine = [r for r in rows if r["part"] == part and not math.isnan(r["estimate"])]
        estimates = np.array([r["estimate"] for r in mine])
        covered = sum(r["covered"] for r in mine)
        spread = float(estimates.std(ddof=1))
        ratio = float(np.mean([r["bootstrap_sd"] for r in mine])) / spread
        p_value = stats.binomial_two_sided_p_value(covered, len(mine), 0.95)
        summary[part] = {
            "experiments": sum(r["part"] == part for r in rows), "with_an_estimate": len(mine), "covered": covered,
            "coverage": covered / len(mine), "coverage_p_value": p_value, "spread_of_estimates": spread,
            "bootstrap_sd_over_spread": ratio,
            "mean_estimate_minus_truth": float(estimates.mean() - TRUE_CROSSING[part]),
            "standard_error_of_that_mean": spread / math.sqrt(len(mine)),
            "redraws_without_answer": sum(r["redraws_without_answer"] for r in mine),
            "ok": bool(p_value >= 0.01 / 2 and 0.85 <= ratio <= 1.15)}
    summary["verdict"] = "CALIBRATED" if all(summary[part]["ok"] for part in "AB") else "NOT CALIBRATED"
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--scale", type=float, default=1.0, help="fewer experiments; only for smoke tests")
    parser.add_argument("--workers", type=int, default=10)
    parser.add_argument("--tag", default="", help="suffix for the output file names")
    parser.add_argument("--results-dir", type=Path, default=provenance.REPO_ROOT / "results")
    args = parser.parse_args()
    name = f"{NAME}_{args.tag}" if args.tag else NAME
    commit, dirty = provenance.git_commit(), provenance.git_is_dirty()
    if dirty:
        print("WARNING: the code has uncommitted changes, so the recorded git commit "
              "does not fully describe this run.")
    started = time.time()
    jobs = [(part, index, args.seed, REDRAWS[part]) for part in "AB"
            for index in range(max(3, int(EXPERIMENTS[part] * args.scale)))]
    with multiprocessing.get_context("spawn").Pool(args.workers) as pool:
        rows = pool.map(one_experiment, jobs, chunksize=4)
    summary = summarise(rows)
    info = provenance.run_metadata(
        experiment=name,
        seed=args.seed,
        seeding="part k (A = 0, B = 1), experiment i: default_rng([seed, 9, 4, k, i]) for the data and the redraws",
        data="synthetic binomial counts from curves with a known crossing; no circuit is simulated",
        estimators="A: threshold.pair_crossing (quadratic in log-log); B: threshold.scaling_fit",
        interval="95% percentile interval of the bootstrap redraws",
        rule="CALIBRATED if in both parts the coverage count is consistent with 95% (exact binomial p-value >= "
             "0.005) and the mean bootstrap sd is within 15% of the spread of the estimates",
        scale=args.scale,
        workers=args.workers,
        seconds=round(time.time() - started, 1),
        summary=summary,
    )
    info.update(git_commit=commit, git_dirty=dirty)
    experiment.write_results(name, rows, info, args.results_dir)
    print(json.dumps(summary, indent=2))
    print(f"{info['seconds']} s; git commit {info['git_commit']} (dirty: {info['git_dirty']}), versions {info['versions']}")


if __name__ == "__main__":
    main()
