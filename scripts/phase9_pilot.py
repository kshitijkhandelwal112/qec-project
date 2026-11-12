"""Phase 9 experiment B (PILOT): a coarse first sweep, to find where the curves of different distances cross.

Everything in this block was fixed BEFORE the pilot ran.

  Purpose    choose the p values and the fit windows of the main run (E9.3) and measure what a
             shot costs. The pilot's counts are NOT used in any estimate.
  Code       rotated surface code, distances 3, 5, 7, 9, 11, rounds = distance.
  Circuits   surface.memory_circuit(d, d, basis, p=p): circuit-level depolarizing noise, all four
             of Stim's noise settings equal p. Z basis and X basis.
  Decoder    MWPM (PyMatching from Stim's error list), run by Sinter. No seed (Sinter takes none).
  Metric     logical error rate per shot (d rounds), and the same converted to per round with
             threshold.per_round_rate. One kind of logical error per basis.
  p values   0.003 0.004 0.005 0.006 0.007 0.008 0.009 0.010 0.011 0.012 0.014 0.016 0.018 0.020
  Shots      100,000 per point (140 points).

  Rule that turns the pilot into the settings of the main run (so that the choice is mechanical):
    1. For each metric (per shot, per round), each basis and each pair of neighbouring distances,
       a rough crossing: threshold.grid_crossings (straight line in log-log between grid points).
    2. A pair gets a fit window if it has exactly one rough crossing in each basis:
       centre = mean of the two, window = centre * [0.85, 1.15], ends rounded outwards to
       multiples of 0.0002. Otherwise the main run makes no estimate for that pair and metric
       and says so.
    3. The window of the scaling fit (all distances at once) for a metric runs from the lowest
       pair-window start to the highest pair-window end.
    4. The main run samples every multiple of 0.0002 inside any window, with 1,000,000 shots per
       point and sampler, plus a few points outside for the figure.
    5. Distance 11 is part of the main run if its pilot points with p <= 0.012 cost less than
       150 core-seconds per million shots on average. Otherwise the main run stops at 9.

This is a simulation of a mathematical model, not a hardware measurement.

Usage:
  python scripts/phase9_pilot.py              # a few minutes on 10 cores
  python scripts/phase9_pilot.py --report     # print the report again from the saved CSV
"""

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np

from qec import experiment, provenance, stats, threshold

NAME = "phase9_pilot"
DISTANCES = (3, 5, 7, 9, 11)
P_VALUES = (0.003, 0.004, 0.005, 0.006, 0.007, 0.008, 0.009, 0.010, 0.011, 0.012, 0.014, 0.016, 0.018, 0.020)
SHOTS = 100_000
BASES = ("z", "x")
STEP = 0.0002
HALF_WIDTH = 0.15
COST_LIMIT = 150.0          # core-seconds per million shots for distance 11


def run(scale, workers, distances):
    tasks = threshold.sweep_tasks(distances, P_VALUES, BASES, max_shots=max(1, int(SHOTS * scale)))
    rows = threshold.collect(tasks, num_workers=workers)
    for row in rows:
        low, high = stats.wilson_interval(row["count"], row["shots"])
        row.update(rate=row["count"] / row["shots"], wilson_low=low, wilson_high=high,
                   core_seconds_per_million_shots=1e6 * row["seconds"] / row["shots"])
    return rows


def rates(rows, basis, distance, per_round):
    mine = sorted((row for row in rows if (row["basis"], row["distance"]) == (basis, distance)), key=lambda r: r["p"])
    rate = np.array([row["rate"] for row in mine])
    if per_round:
        usable = rate < 0.5
        rate = np.where(usable, threshold.per_round_rate(np.where(usable, rate, 0.0), distance), 0.0)
    return np.array([row["p"] for row in mine]), rate


def report(rows):
    """Apply the rule in the docstring. Returns the settings for the main run."""
    distances = sorted({row["distance"] for row in rows})
    settings = {"step": STEP, "half_width": HALF_WIDTH, "windows": {}}
    for per_round in (False, True):
        metric = "per_round" if per_round else "per_shot"
        windows = {}
        for a, b in zip(distances, distances[1:]):
            found = {}
            for basis in BASES:
                p, first = rates(rows, basis, a, per_round)
                _, second = rates(rows, basis, b, per_round)
                found[basis] = threshold.grid_crossings(p, first, second)
            entry = {"rough_crossings": found}
            if all(len(crossings) == 1 for crossings in found.values()):
                centre = sum(crossings[0] for crossings in found.values()) / len(found)
                entry.update(centre=centre,
                             window=[round(math.floor(centre * (1 - HALF_WIDTH) / STEP + 1e-9) * STEP, 4),
                                     round(math.ceil(centre * (1 + HALF_WIDTH) / STEP - 1e-9) * STEP, 4)])
            windows[f"{a}_{b}"] = entry
        with_window = [entry["window"] for entry in windows.values() if "window" in entry]
        settings["windows"][metric] = {
            "pairs": windows,
            "scaling": [min(w[0] for w in with_window), max(w[1] for w in with_window)] if with_window else None}
    eleven = [row["core_seconds_per_million_shots"] for row in rows if row["distance"] == 11 and row["p"] <= 0.012]
    settings["distance_11_core_seconds_per_million_shots"] = sum(eleven) / len(eleven) if eleven else None
    settings["include_distance_11"] = bool(eleven) and sum(eleven) / len(eleven) < COST_LIMIT
    settings["cost_by_distance"] = {
        str(d): sum(r["core_seconds_per_million_shots"] for r in rows if r["distance"] == d and r["p"] <= 0.012)
        / max(1, sum(1 for r in rows if r["distance"] == d and r["p"] <= 0.012)) for d in distances}
    return settings


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--shots-scale", type=float, default=1.0, help="use a small value only for smoke tests")
    parser.add_argument("--workers", type=int, default=10)
    parser.add_argument("--distances", type=int, nargs="+", default=list(DISTANCES), help="only for smoke tests")
    parser.add_argument("--tag", default="", help="suffix for the output file names")
    parser.add_argument("--results-dir", type=Path, default=provenance.REPO_ROOT / "results")
    parser.add_argument("--report", action="store_true", help="print the report from the saved results")
    args = parser.parse_args()
    name = f"{NAME}_{args.tag}" if args.tag else NAME

    if not args.report:
        if provenance.git_is_dirty():
            print("WARNING: the code has uncommitted changes, so the recorded git commit "
                  "does not fully describe this run.")
        started = time.time()
        rows = run(args.shots_scale, args.workers, args.distances)
        info = provenance.run_metadata(
            experiment=name,
            purpose="pilot: chooses the p values and fit windows of the main run; not used in any estimate",
            seed=None,
            seeding="none: Sinter draws its seeds from the operating system",
            code="rotated surface code",
            distances=list(args.distances),
            rounds="equal to the distance",
            circuits="stim surface_code:rotated_memory_z and _x with all four noise settings = p",
            noise_model="circuit level: depolarizing after every Clifford gate, flip before measurement and after "
                        "reset, depolarizing on the data qubits before every round, all with probability p",
            decoder="MWPM: pymatching from circuit.detector_error_model(decompose_errors=True), run by sinter",
            metric="logical error rate per shot (d rounds), one kind of logical error per basis",
            interval="Wilson, 95%",
            shots_scale=args.shots_scale,
            workers=args.workers,
            seconds=round(time.time() - started, 1),
            settings_for_main_run=report(rows),
        )
        experiment.write_results(name, rows, info, args.results_dir)
    rows, info = experiment.read_results(name, args.results_dir)
    print(experiment.markdown_table(
        rows, ["basis", "distance", "p", "shots", "count", "rate", "wilson_low", "wilson_high",
               "core_seconds_per_million_shots"],
        formats={"rate": "{:.4e}", "wilson_low": "{:.4e}", "wilson_high": "{:.4e}",
                 "core_seconds_per_million_shots": "{:.1f}"}))
    print(json.dumps(info["settings_for_main_run"], indent=2))
    print(f"{info['seconds']} s; git commit {info['git_commit']} (dirty: {info['git_dirty']}), versions {info['versions']}")


if __name__ == "__main__":
    main()
