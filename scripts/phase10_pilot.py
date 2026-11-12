"""Phase 10 experiment E10.2 (PILOT): what a shot costs with both decoders, and where the baseline works in DEP.

The plan is docs/experiment_plan.md, section 8 (E10.2). Everything in this block was fixed
BEFORE the pilot ran. The pilot records NO failure count of the correlated decoder, and none
of its counts is used in an estimate.

  Cost       CIRCUIT noise, Z basis, distances 3, 5, 7, 9, 11, rounds = distance, p = 0.004 and
             0.008, 100,000 shots each: seconds spent on sampling, on plain decoding and on
             correlated decoding (the correlated predictions are thrown away). All ten points
             run at the same time, as in the main run.
  Baseline   DEP noise, plain MWPM only (Sinter, no seed), Z basis, distances 3, 5, 7,
             p = 0.005, 0.0075, 0.01, 0.015, 0.02, 0.025, 0.03, 0.035, 0.04, 0.05,
             100,000 shots each.
  Rule 1     (p values of part A of the main run) c = the rough per-shot crossing of distances
             3 and 5 (threshold.grid_crossings) if there is exactly one; otherwise that of 5
             and 7; if neither exists, stop: the plan must then be revised in a logged commit.
             Part A uses p = c * 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, rounded to two significant digits.
  Rule 2     (budget) Estimated time of the main run = sum over its points of shots * (cost of
             sampling + plain + correlated decoding per shot), divided by 10 workers, plus 10%.
             Cost used for a point: the pilot's cost at the same distance, at p = 0.004 for part
             B and the Sinter check, at p = 0.008 for part C and (as a stand-in, since DEP was
             not timed) for part A. If the estimate is above 120 minutes, these cuts are applied
             in this order until it is not:
               (1) part C without distance 11;  (2) part C without the X basis;
               (3) part B without p = 0.001;    (4) no part C.
             The main run splits parts A and B into pieces of 1,000,000 shots so that all
             workers stay busy; that is why dividing by the number of workers is fair.
  Seed       20261113 for the cost samples: Stim seed = seed * 100000 + 20000 + point number.

This is a simulation of a mathematical model, not a hardware measurement.

Usage:
  python scripts/phase10_pilot.py              # a few minutes on 10 cores
  python scripts/phase10_pilot.py --report     # print the report again from the saved results
"""

import argparse
import json
import multiprocessing
import time
from decimal import Decimal
from pathlib import Path

import numpy as np

from qec import decoders, experiment, provenance, stats, surface, threshold

NAME = "phase10_pilot"
SEED = 20261113
SHOTS = 100_000
COST_DISTANCES, COST_P = (3, 5, 7, 9, 11), (0.004, 0.008)
DEP_DISTANCES = (3, 5, 7)
DEP_P = (0.005, 0.0075, 0.01, 0.015, 0.02, 0.025, 0.03, 0.035, 0.04, 0.05)
FRACTIONS = (0.3, 0.4, 0.5, 0.6, 0.7, 0.8)
WORKERS_OF_MAIN_RUN, LIMIT_MINUTES = 10, 120.0

# The main run as planned (docs/experiment_plan.md, section 8), needed here for the budget.
PART_A_SHOTS, PART_A_DISTANCES = 5_000_000, (3, 5, 7)
PART_B_SHOTS = {0.001: {3: 5_000_000, 5: 30_000_000, 7: 100_000_000},
                0.002: {3: 2_000_000, 5: 5_000_000, 7: 10_000_000, 9: 30_000_000},
                0.003: {3: 1_000_000, 5: 2_000_000, 7: 3_000_000, 9: 5_000_000, 11: 10_000_000},
                0.004: {3: 1_000_000, 5: 1_000_000, 7: 1_000_000, 9: 2_000_000, 11: 3_000_000}}
PART_C_P_VALUES, PART_C_SHOTS, PART_C_DISTANCES = 44, 1_000_000, (3, 5, 7, 9, 11)
SINTER_CHECK = {5: 2_000_000, 7: 2_000_000}          # two bases, 1,000,000 shots each
CUTS = ("none", "part C without distance 11", "part C without the X basis", "part B without p = 0.001", "no part C")


def cost_row(job):
    index, distance, p, shots, seed = job
    circuit = surface.noise_model_circuit("circuit", distance, distance, "z", p)
    plain, correlated = decoders.stim_matching(circuit), decoders.stim_matching(circuit, correlated=True)
    sampler = circuit.compile_detector_sampler(seed=seed * 100_000 + 20_000 + index)
    seconds = {"sampling": 0.0, "plain": 0.0, "correlated": 0.0}
    remaining, batch = shots, threshold.batch_size(circuit.num_detectors)
    while remaining > 0:
        number = min(batch, remaining)
        clock = time.perf_counter()
        detectors, _ = sampler.sample(number, separate_observables=True)
        seconds["sampling"] += time.perf_counter() - clock
        clock = time.perf_counter()
        decoders.predict(plain, detectors)
        seconds["plain"] += time.perf_counter() - clock
        clock = time.perf_counter()
        decoders.predict(correlated, detectors, correlated=True)          # predictions are not kept
        seconds["correlated"] += time.perf_counter() - clock
        remaining -= number
    per_million = {f"{key}_core_seconds_per_million_shots": 1e6 * value / shots for key, value in seconds.items()}
    return {"distance": distance, "rounds": distance, "p": p, "shots": shots, **per_million,
            "both_decoders_core_seconds_per_million_shots": 1e6 * sum(seconds.values()) / shots}


def two_digits(value):
    return float(f"{Decimal(repr(value)):.1e}")


def estimate_minutes(cost, cut):
    """Rule 2. cost[(distance, p)] = core-seconds per shot for sampling and both decoders."""
    core_seconds = sum(2 * 6 * PART_A_SHOTS * cost[d, 0.008] for d in PART_A_DISTANCES)
    for p, by_distance in PART_B_SHOTS.items():
        if cut >= 3 and p == 0.001:
            continue
        core_seconds += sum(2 * shots * cost[d, 0.004] for d, shots in by_distance.items())
    core_seconds += sum(shots * cost[d, 0.004] for d, shots in SINTER_CHECK.items())
    if cut < 4:
        bases = 1 if cut >= 2 else 2
        distances = [d for d in PART_C_DISTANCES if not (cut >= 1 and d == 11)]
        core_seconds += sum(bases * PART_C_P_VALUES * PART_C_SHOTS * cost[d, 0.008] for d in distances)
    return 1.1 * core_seconds / WORKERS_OF_MAIN_RUN / 60


def settings_from(cost_rows, dep_rows):
    settings = {}
    rough = {}
    for a, b in ((3, 5), (5, 7)):
        curves = []
        for d in (a, b):
            mine = sorted((row for row in dep_rows if row["distance"] == d), key=lambda row: row["p"])
            curves.append(np.array([row["count"] / row["shots"] for row in mine]))
        rough[f"{a}_{b}"] = threshold.grid_crossings(np.array(DEP_P), curves[0], curves[1])
    settings["rough_per_shot_crossings_of_the_baseline_in_dep"] = rough
    chosen = next((rough[key][0] for key in ("3_5", "5_7") if len(rough[key]) == 1), None)
    settings["c"] = chosen
    settings["part_a_p_values"] = None if chosen is None else [two_digits(chosen * f) for f in FRACTIONS]
    cost = {(row["distance"], row["p"]): row["both_decoders_core_seconds_per_million_shots"] / 1e6 for row in cost_rows}
    estimates = [estimate_minutes(cost, cut) for cut in range(len(CUTS))]
    settings["estimated_minutes_by_cut"] = dict(zip(CUTS, estimates))
    applied = next((cut for cut, minutes in enumerate(estimates) if minutes <= LIMIT_MINUTES), None)
    settings["cuts_applied"] = None if applied is None else list(CUTS[1:applied + 1])
    settings["estimated_minutes"] = None if applied is None else estimates[applied]
    settings["correlated_over_plain_decoding_time"] = {
        f"d={row['distance']}, p={row['p']}": row["correlated_core_seconds_per_million_shots"]
        / row["plain_core_seconds_per_million_shots"] for row in cost_rows}
    return settings


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--shots-scale", type=float, default=1.0, help="use a small value only for smoke tests")
    parser.add_argument("--workers", type=int, default=10)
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
        shots = max(1, int(SHOTS * args.shots_scale))
        jobs = [(index, d, p, shots, args.seed) for index, (d, p) in enumerate((d, p) for d in COST_DISTANCES for p in COST_P)]
        with multiprocessing.get_context("spawn").Pool(min(args.workers, len(jobs))) as pool:
            cost_rows = pool.map(cost_row, jobs, chunksize=1)
        tasks = [threshold.task(surface.noise_model_circuit("dep", d, d, "z", p), max_shots=shots, basis="z",
                                distance=d, rounds=d, p=p) for d in DEP_DISTANCES for p in DEP_P]
        dep_rows = threshold.collect(tasks, num_workers=args.workers)
        for row in dep_rows:
            low, high = stats.wilson_interval(row["count"], row["shots"])
            row.update(model="dep", decoder="plain", rate=row["count"] / row["shots"], wilson_low=low, wilson_high=high)
        info = provenance.run_metadata(
            experiment=name,
            plan="docs/experiment_plan.md, section 8 (E10.2)",
            purpose="pilot: cost of both decoders and the baseline's failure rates in DEP; no failure count of the "
                    "correlated decoder is recorded; not used in any estimate",
            seed=args.seed,
            seeding="cost samples: Stim seed = seed * 100000 + 20000 + point number; Sinter (DEP baseline): none",
            code="rotated surface code, rounds = distance, Z basis",
            noise_models="cost: circuit (all four of Stim's noise settings = p); baseline: dep (depolarizing on the "
                         "data qubits before every round and flipped measurement results, both p)",
            decoder="plain: pymatching from circuit.detector_error_model(decompose_errors=True); "
                    "correlated (timed only): the same with enable_correlations=True",
            metric="logical error rate per shot (d rounds) of the plain decoder; core-seconds per million shots",
            interval="Wilson, 95%",
            shots_scale=args.shots_scale,
            workers=args.workers,
            seconds=round(time.time() - started, 1),
            cost=cost_rows,
            settings_for_main_run=settings_from(cost_rows, dep_rows),
        )
        info.update(git_commit=commit, git_dirty=dirty)
        experiment.write_results(name, dep_rows, info, args.results_dir)
    rows, info = experiment.read_results(name, args.results_dir)
    print(experiment.markdown_table(
        info["cost"], ["distance", "p", "shots", "sampling_core_seconds_per_million_shots",
                       "plain_core_seconds_per_million_shots", "correlated_core_seconds_per_million_shots",
                       "both_decoders_core_seconds_per_million_shots"],
        formats={key: "{:.1f}" for key in ("sampling_core_seconds_per_million_shots", "plain_core_seconds_per_million_shots",
                                           "correlated_core_seconds_per_million_shots",
                                           "both_decoders_core_seconds_per_million_shots")}))
    print(experiment.markdown_table(rows, ["model", "decoder", "distance", "p", "shots", "count", "rate", "wilson_low",
                                           "wilson_high"],
                                    formats={"rate": "{:.4e}", "wilson_low": "{:.4e}", "wilson_high": "{:.4e}"}))
    print(json.dumps(info["settings_for_main_run"], indent=2))
    print(f"{info['seconds']} s; git commit {info['git_commit']} (dirty: {info['git_dirty']}), versions {info['versions']}")


if __name__ == "__main__":
    main()
