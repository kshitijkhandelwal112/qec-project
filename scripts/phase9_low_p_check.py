"""Phase 9 experiment A: the decoding pipeline with noisy checks, against exact bounds (distance 3).

Everything in this block was fixed BEFORE the first real run.

  Why        From here on every operation in the circuit is noisy and the checks are measured
             several times. No formula gives the logical error rate then. For small p an exact
             statement is still possible, and this run tests the whole pipeline (Stim sampling ->
             error list -> PyMatching -> counting) against it: once through Sinter, once through
             our own seeded code.
  Code       rotated surface code, distance 3, 3 rounds.
  Circuits   surface.memory_circuit(3, 3, basis, p=p): all four of Stim's noise settings equal p
             (circuit-level depolarizing noise). Z basis and X basis.
  Decoder    MWPM: PyMatching built from circuit.detector_error_model(decompose_errors=True),
             edges weighted by log((1 - P) / P).
  Metric     logical error rate PER SHOT (a shot has 3 rounds). One kind of logical error per basis.
  Prediction Stim lists the circuit's independent faults: 219 (Z basis), 221 (X basis). Every set
             of at most three faults was given to the decoder (decoders.fault_set_terms):
                 Z basis: 0 of 219 single faults fail, 3483 of 23,871 pairs
                 X basis: 0 of 221 single faults fail, 3870 of 24,310 pairs
             lower bound = probability of the failing sets of at most three faults
             upper bound = lower + probability that more than three faults happen
             Computed before any sampling and written here as numbers (BOUNDS below). The script
             recomputes them and stops if the library no longer gives these numbers.
  p values   0.0002  0.0005  0.001
  Shots      4e8, 1e8, 4e7 per sample (about 12,600 / 19,500 / 31,000 failures expected)
  Samplers   "sinter": threshold.collect (Sinter takes no seed; its samples cannot be repeated)
             "seeded": decoders.count_stim_failures in 8 chunks with fixed seeds
  Agreement  (a) each of the 12 samples against its bounds: p-value = 2 * min(P(X <= count) at
                 the lower bound, P(X >= count) at the upper bound); it DISAGREES below 0.01 / 12.
             (b) Sinter against seeded at each of the 6 points, Fisher's exact test; a pair
                 DISAGREES below 0.01 / 6.
             Verdict PASS = nothing disagrees.
  Follow-up  replicate once (seed + 1) if the chance of the observed number of 95% Wilson
             intervals that miss the range between the bounds is below 1%, or if the chance of
             the observed number of pairs below 0.05 is below 1% (rules in qec.experiment).
  Seed       20261112; Stim seed = seed * 100000 + 91000 + 100 * basis number + 10 * p index + chunk

This is a simulation of a mathematical model, not a hardware measurement.

Usage:
  python scripts/phase9_low_p_check.py               # about 2 minutes on 10 cores
  python scripts/phase9_low_p_check.py --plot-only   # redraw from the saved CSV
"""

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np

from qec import decoders, experiment, plotting, provenance, surface, threshold

NAME = "phase9_low_p_check"
SEED = 20261112
DISTANCE, ROUNDS = 3, 3
P_VALUES = (0.0002, 0.0005, 0.001)
SHOTS = {0.0002: 400_000_000, 0.0005: 100_000_000, 0.001: 40_000_000}
CHUNKS = 8
MAX_WEIGHT = 3
BASES = ("z", "x")
BOUNDS = {
    ("z", 0.0002): (3.1469884585131266e-05, 3.1520892338152625e-05),
    ("z", 0.0005): (0.00019470243280965034, 0.00019661536755914317),
    ("z", 0.001): (0.0007631411818011192, 0.0007917437033813314),
    ("x", 0.0002): (3.562375199168475e-05, 3.567503375163437e-05),
    ("x", 0.0005): (0.00022022712666128598, 0.00022215039754850232),
    ("x", 0.001): (0.0008621499677621263, 0.0008909084411429229),
}
FAULTS = {"z": 219, "x": 221}
FAILING_PAIRS = {"z": 3483, "x": 3870}


def circuit_for(basis, p):
    return surface.memory_circuit(DISTANCE, ROUNDS, basis=basis, p=p)


def check_predictions():
    """The numbers above must be what the library computes now. Returns the counts of failing sets."""
    found = {}
    for basis in BASES:
        for p in P_VALUES:
            lower, upper = decoders.failure_bounds(circuit_for(basis, p), MAX_WEIGHT)
            if not (math.isclose(lower, BOUNDS[basis, p][0], rel_tol=1e-9)
                    and math.isclose(upper, BOUNDS[basis, p][1], rel_tol=1e-9)):
                raise SystemExit(f"bounds for {basis}, p = {p} are now {lower!r}, {upper!r}: not the numbers in this script")
        terms = decoders.fault_set_terms(circuit_for(basis, P_VALUES[0]), 2)
        if [term["sets"] for term in terms][1] != FAULTS[basis] or [term["failing"] for term in terms] != [
                0, 0, FAILING_PAIRS[basis]]:
            raise SystemExit(f"fault sets for basis {basis} are not the ones in this script: {terms}")
        found[basis] = {"faults": terms[1]["sets"], "pairs": terms[2]["sets"], "failing_singles": terms[1]["failing"],
                        "failing_pairs": terms[2]["failing"]}
    return found


def shots_for(p, scale):
    return max(CHUNKS, int(SHOTS[p] * scale) // CHUNKS * CHUNKS)


def run(seed, scale, workers):
    tasks, points = [], []
    for basis_index, basis in enumerate(BASES):
        for p_index, p in enumerate(P_VALUES):
            shots = shots_for(p, scale)
            tasks.append(threshold.task(circuit_for(basis, p), max_shots=shots, basis=basis, distance=DISTANCE,
                                        rounds=ROUNDS, p=p))
            for chunk in range(CHUNKS):
                points.append((basis, DISTANCE, ROUNDS, p, shots // CHUNKS,
                               seed * 100_000 + 91_000 + 100 * basis_index + 10 * p_index + chunk))
    started = time.time()
    sinter_rows = threshold.collect(tasks, num_workers=workers)
    print(f"  sinter: {time.time() - started:.0f} s", flush=True)
    started = time.time()
    chunks = threshold.seeded_sweep(points, num_workers=workers)
    print(f"  seeded: {time.time() - started:.0f} s", flush=True)

    rows, pairs = [], []
    for basis in BASES:
        for p in P_VALUES:
            lower, upper = BOUNDS[basis, p]
            from_sinter, = [row for row in sinter_rows if (row["basis"], row["p"]) == (basis, p)]
            mine = [row for row in chunks if (row["basis"], row["p"]) == (basis, p)]
            samples = {"sinter": (from_sinter["shots"], from_sinter["count"]),
                       "seeded": (sum(row["shots"] for row in mine), sum(row["count"] for row in mine))}
            for sampler, (shots, count) in samples.items():
                rows.append({"sampler": sampler, "basis": basis, "distance": DISTANCE, "rounds": ROUNDS, "p": p,
                             "shots": shots, "count": count, "lower": lower, "upper": upper,
                             **experiment.evaluate_bounds(count, shots, lower, upper)})
            pairs.append({"basis": basis, "p": p, "shots_sinter": samples["sinter"][0],
                          "count_sinter": samples["sinter"][1], "shots_seeded": samples["seeded"][0],
                          "count_seeded": samples["seeded"][1],
                          **experiment.compare_counts(samples["sinter"][1], samples["sinter"][0],
                                                      samples["seeded"][1], samples["seeded"][0])})
    return rows, pairs


def plot(rows, info, figure_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter

    fig, (top, bottom) = plt.subplots(2, 1, figsize=(8.2, 8.4), sharex=True, height_ratios=[2.2, 2],
                                      layout="constrained")
    fig.set_facecolor(plotting.SURFACE)
    ring = dict(marker="o", markersize=10, markerfacecolor="none", markeredgewidth=1.8)
    series = [("z", "sinter", plotting.SERIES[0], dict(plotting.MARKER), 0.93),
              ("z", "seeded", plotting.SERIES[0], ring, 0.975),
              ("x", "sinter", plotting.SERIES[1], dict(plotting.MARKER), 1.025),
              ("x", "seeded", plotting.SERIES[1], ring, 1.07)]
    handles = []
    for basis, colour in (("z", plotting.SERIES[0]), ("x", plotting.SERIES[1])):
        mine = [r for r in rows if r["basis"] == basis and r["sampler"] == "sinter"]
        top.plot([r["p"] for r in mine], [r["lower"] for r in mine], color=colour, linewidth=1.2, alpha=0.6, zorder=2)
    for basis, sampler, colour, marker, shift in series:
        mine = [r for r in rows if r["basis"] == basis and r["sampler"] == sampler]
        p = np.array([r["p"] for r in mine])
        rate, low, high, lower = (np.array([r[key] for r in mine]) for key in ("rate", "wilson_low", "wilson_high",
                                                                                "lower"))
        top.plot(p, rate, linestyle="none", color=colour, zorder=3, **marker)
        bottom.errorbar(p * shift, 100 * (rate / lower - 1), yerr=[100 * (rate - low) / lower, 100 * (high - rate) / lower],
                        linestyle="none", color=colour, elinewidth=1.2, zorder=3, **marker)
        handles.append(Line2D([], [], linestyle="none", color=colour, label=f"{basis.upper()} basis, {sampler}", **marker))
    for p in P_VALUES:
        gap = max(100 * (r["upper"] / r["lower"] - 1) for r in rows if r["p"] == p)
        bottom.fill_between([p * 0.88, p * 1.12], 0, gap, color=plotting.MUTED, alpha=0.25, linewidth=0, zorder=1)
    handles.append(Line2D([], [], color=plotting.TEXT_SECONDARY, linewidth=1.2, alpha=0.6, label="exact lower bound"))
    for ax in (top, bottom):
        plotting.style_axes(ax)
        ax.set_xscale("log")
    top.set_yscale("log")
    top.set_ylabel("Logical error rate per shot (3 rounds)")
    top.legend(handles=handles, loc="lower right", frameon=False, fontsize=8.5, labelcolor=plotting.TEXT_SECONDARY)
    bottom.axhline(0, color=plotting.AXIS, linewidth=1, zorder=1)
    bottom.set_ylabel("Simulation minus lower bound\n(percent of the lower bound)")
    bottom.set_xlabel("Noise strength p (every operation; circuit-level depolarizing noise)")
    bottom.set_xlim(min(P_VALUES) / 1.4, max(P_VALUES) * 1.4)
    bottom.xaxis.set_major_locator(FixedLocator(list(P_VALUES)))
    bottom.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}"))
    bottom.xaxis.set_minor_formatter(NullFormatter())
    bottom.annotate("shaded: the range allowed by the exact bounds; bars: 95% Wilson intervals", xy=(0, 1),
                    xycoords="axes fraction", xytext=(6, -6), textcoords="offset points", ha="left", va="top",
                    fontsize=8.5, color=plotting.MUTED)
    bounds, pairs = info["summary"]["bounds"], info["summary"]["pairs"]
    fig.suptitle("Distance-3 surface code, noisy checks: samples against exact bounds", x=0.015,
                 ha="left", fontsize=12.5, color=plotting.TEXT, fontweight="bold")
    fig.supxlabel(
        f"{bounds['points']} samples, {bounds['total_shots']:.2e} shots in total, seed {info['seed']} (Sinter has no seed). "
        f"Against the bounds: {bounds['verdict']} ({bounds['points_that_disagree']} disagree).\n"
        f"Sinter against seeded: {pairs['verdict']} ({pairs['points_that_disagree']} of {pairs['points']} pairs disagree, "
        f"{pairs['points_below_5_percent']} below 0.05). The bounds come from all sets of at most three faults.",
        x=0.015, ha="left", fontsize=8.5, color=plotting.TEXT_SECONDARY)
    figure_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure_path, dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--shots-scale", type=float, default=1.0, help="use a small value only for smoke tests")
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--tag", default="", help="suffix for the output file names")
    parser.add_argument("--results-dir", type=Path, default=provenance.REPO_ROOT / "results")
    parser.add_argument("--figures-dir", type=Path, default=provenance.REPO_ROOT / "figures")
    parser.add_argument("--plot-only", action="store_true", help="redraw the figure from the saved results")
    args = parser.parse_args()
    name = f"{NAME}_{args.tag}" if args.tag else NAME

    if not args.plot_only:
        if provenance.git_is_dirty():
            print("WARNING: the code has uncommitted changes, so the recorded git commit "
                  "does not fully describe this run.")
        started = time.time()
        fault_sets = check_predictions()
        print(f"  predictions recomputed: {time.time() - started:.0f} s", flush=True)
        rows, pairs = run(args.seed, args.shots_scale, args.workers)
        bounds_summary = experiment.summarise(rows)
        pairs_summary = experiment.summarise_comparisons(pairs)
        verdict = "PASS" if bounds_summary["verdict"] == pairs_summary["verdict"] == "PASS" else "FAIL"
        info = provenance.run_metadata(
            experiment=name,
            seed=args.seed,
            seeding="seeded sampler: Stim seed = seed * 100000 + 91000 + 100 * basis_number + 10 * p_index + chunk "
                    f"({CHUNKS} chunks per point); Sinter takes no seed",
            code="rotated surface code",
            distance=DISTANCE,
            rounds=ROUNDS,
            circuits="stim surface_code:rotated_memory_z and _x with all four noise settings = p",
            noise_model="circuit level: depolarizing after every Clifford gate, flip before measurement and after "
                        "reset, depolarizing on the data qubits before every round, all with probability p",
            decoder="MWPM: pymatching from circuit.detector_error_model(decompose_errors=True), weighted edges",
            metric="logical error rate per shot (3 rounds), one kind of logical error per basis",
            prediction=f"exact bounds from all sets of at most {MAX_WEIGHT} faults (decoders.failure_bounds), "
                       "written into the script as numbers and recomputed at run time",
            fault_sets=fault_sets,
            interval="Wilson, 95%",
            shots_scale=args.shots_scale,
            workers=args.workers,
            agreement_rule="sample against bounds: 2 * min(lower tail at the lower bound, upper tail at the upper "
                           "bound) < 0.01 / 12 disagrees; Sinter against seeded: Fisher's exact test < 0.01 / 6 disagrees",
            follow_up_rule="replicate with seed + 1 if the chance of the observed number of 95% misses, or of pairs "
                           "below 0.05, is below 1%",
            seconds=round(time.time() - started, 1),
            comparisons=pairs,
            summary={"verdict": verdict, "bounds": bounds_summary, "pairs": pairs_summary},
        )
        experiment.write_results(name, rows, info, args.results_dir)
    rows, info = experiment.read_results(name, args.results_dir)
    plot(rows, info, args.figures_dir / f"{name}.png")
    print(experiment.markdown_table(
        rows, ["sampler", "basis", "p", "shots", "count", "rate", "wilson_low", "wilson_high", "lower", "upper",
               "p_value", "inside_wilson"],
        formats={"rate": "{:.4e}", "wilson_low": "{:.4e}", "wilson_high": "{:.4e}", "lower": "{:.4e}",
                 "upper": "{:.4e}", "p_value": "{:.3f}"}))
    print(experiment.markdown_table(
        info["comparisons"], ["basis", "p", "count_sinter", "count_seeded", "rate_a", "rate_b", "p_value"],
        formats={"rate_a": "{:.4e}", "rate_b": "{:.4e}", "p_value": "{:.3f}"}))
    print(json.dumps(info["summary"], indent=2))
    print(f"git commit {info['git_commit']} (dirty: {info['git_dirty']}), versions {info['versions']}")


if __name__ == "__main__":
    main()
