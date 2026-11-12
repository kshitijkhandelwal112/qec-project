"""Phase 8 experiment B: Stim's route to MWPM (circuit -> error mechanisms -> PyMatching) at code capacity.

Everything in this block was fixed BEFORE the first real run.

  Code       rotated surface code, distance 3.
  Circuits   Stim's memory circuits with ONE round and noise only on the data qubits
             before that round: surface.memory_circuit(3, 1, basis=...,
             before_round_data_depolarization=p). The checks and the final read-out
             are perfect, so this is code-capacity noise.
               Z basis  sees X and Y errors (flip probability q = 2p/3 per qubit);
                        the observable is logical Z, so it counts logical X errors.
               X basis  sees Z and Y errors (the same q); counts logical Z errors.
  Sampler    Stim (compile_detector_sampler).
  Decoder    PyMatching built from Stim's list of error mechanisms,
             circuit.detector_error_model(decompose_errors=True)
             (decoders.stim_matching). Its edges are weighted by log((1 - P) / P).
             This is the pipeline Phase 9 will use.
  Metric     logical error rate PER SHOT: the predicted flip of the observable is wrong.
             One basis at a time, so one kind of logical error at a time.
  p values   0.001 0.002 0.005 0.01 0.02 0.05 0.1 0.2 0.3   (18 points)
  Prediction sum over w of N_w q^w (1 - q)^(9 - w) with q = 2p/3 and the counts of
             minimum-weight decoding of one letter, written here as numbers:
                 N = 0, 0, 18, 56, 57, 69, 28, 18, 9, 1
             It applies because this weighted matcher has the same logical effect as
             the lookup table on all 16 syndromes for every p in the list (tested
             per syndrome). Derived by hand: that holds up to p = 0.34, not beyond.
  Shots      ceil(1000 / prediction), at least 1e6, at most 2e8.
  Agreement  a point DISAGREES if its exact two-sided binomial p-value is below
             0.01 / 18 (Bonferroni). Verdict PASS = no point disagrees.
  Follow-up  replicate once with seed + 1 if the chance of the observed number of
             95% Wilson-interval misses is below 1% (rule in qec.experiment).
  Seed       20261112; Stim seed = seed * 100000 + 80000 + 100 * basis number + p index

This is a simulation of a mathematical model, not a hardware measurement.

Usage:
  python scripts/phase8_stim_matching.py               # about 1 minute
  python scripts/phase8_stim_matching.py --plot-only   # redraw from the saved CSV
"""

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np

from qec import decoders, experiment, plotting, provenance, surface

NAME = "phase8_stim_matching"
SEED = 20261112
DISTANCE, ROUNDS = 3, 1
P_VALUES = (0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3)
TARGET_FAILURES = 1000
MIN_SHOTS, MAX_SHOTS = 1_000_000, 200_000_000
COUNTS = (0, 0, 18, 56, 57, 69, 28, 18, 9, 1)
BASES = [("z", "Z basis: logical X errors"), ("x", "X basis: logical Z errors")]


def predict(p):
    q = 2 * p / 3
    return math.fsum(count * q**w * (1 - q) ** (9 - w) for w, count in enumerate(COUNTS))


def run(seed, scale):
    rows = []
    for basis_index, (basis, label) in enumerate(BASES):
        started = time.time()
        for p_index, p in enumerate(P_VALUES):
            expected = predict(p)
            wanted = min(MAX_SHOTS, max(MIN_SHOTS, math.ceil(TARGET_FAILURES / expected)))
            shots = max(1, int(wanted * scale))
            circuit = surface.memory_circuit(DISTANCE, ROUNDS, basis=basis, before_round_data_depolarization=p)
            stim_seed = seed * 100_000 + 80_000 + 100 * basis_index + p_index
            count = decoders.count_stim_failures(circuit, shots, stim_seed)
            rows.append({"basis": basis, "label": label, "distance": DISTANCE, "rounds": ROUNDS, "p": p,
                         "flip_probability": 2 * p / 3, "stim_seed": stim_seed, "shots": shots, "count": count,
                         "expected": expected, "below_target": shots * expected < TARGET_FAILURES,
                         **experiment.evaluate_point(count, shots, expected)})
        print(f"  {label}: {time.time() - started:.0f} s", flush=True)
    return rows


def plot(rows, info, figure_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter

    fig, (top, bottom) = plt.subplots(2, 1, figsize=(8.2, 8.4), sharex=True, height_ratios=[3, 1.3],
                                      layout="constrained")
    fig.set_facecolor(plotting.SURFACE)
    dense = np.geomspace(min(P_VALUES), max(P_VALUES), 200)
    top.plot(dense, [predict(x) for x in dense], color=plotting.TEXT_SECONDARY, linewidth=plotting.LINE_WIDTH,
             solid_capstyle="round", zorder=2)

    def z_of(r):
        return (r["rate"] - r["expected"]) * math.sqrt(r["shots"] / (r["expected"] * (1 - r["expected"])))

    styles = [dict(plotting.MARKER), dict(marker="o", markersize=11, markerfacecolor="none", markeredgewidth=1.8)]
    handles = [Line2D([], [], color=plotting.TEXT_SECONDARY, linewidth=plotting.LINE_WIDTH,
                      label="exact rate of minimum-weight decoding, flip probability 2p/3")]
    for i, (basis, label) in enumerate(BASES):
        colour = plotting.SERIES[i]
        points = [r for r in rows if r["basis"] == basis]
        p = np.array([r["p"] for r in points])
        rate = np.array([r["rate"] for r in points])
        low = np.array([r["wilson_low"] for r in points])
        high = np.array([r["wilson_high"] for r in points])
        top.errorbar(p, rate, yerr=[rate - low, high - rate], linestyle="none", color=colour, elinewidth=1.2,
                     zorder=3 + i, **styles[i])
        bottom.plot(p, [z_of(r) for r in points], linestyle="none", color=colour, zorder=3 + i, **styles[i])
        handles.append(Line2D([], [], linestyle="none", color=colour, label=f"Stim samples, {label}", **styles[i]))
    for ax in (top, bottom):
        plotting.style_axes(ax)
        ax.set_xscale("log")
    top.set_yscale("log")
    top.set_ylabel("Logical error rate per shot (one kind of logical error)")
    top.legend(handles=handles, loc="lower right", frameon=False, fontsize=8.5, labelcolor=plotting.TEXT_SECONDARY)
    bottom.axhspan(-1.96, 1.96, color=plotting.MUTED, alpha=0.12, linewidth=0, zorder=1)
    bottom.axhline(0, color=plotting.AXIS, linewidth=1, zorder=1)
    z_limit = max(4.5, max(abs(z_of(r)) for r in rows) + 1.3)
    bottom.set_ylim(-z_limit, z_limit)
    bottom.set_ylabel("Simulation minus prediction\n(standard errors)")
    bottom.set_xlabel("Depolarizing probability p per data qubit (code capacity, one round)")
    bottom.set_xlim(min(P_VALUES) / 1.4, max(P_VALUES) * 1.4)
    bottom.xaxis.set_major_locator(FixedLocator([0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2]))
    bottom.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}"))
    bottom.xaxis.set_minor_formatter(NullFormatter())
    bottom.annotate("about 95% of points should fall in the shaded band", xy=(0, 1), xycoords="axes fraction",
                    xytext=(6, -6), textcoords="offset points", ha="left", va="top", fontsize=8.5,
                    color=plotting.MUTED)
    summary = info["summary"]
    fig.suptitle("Distance-3 surface code: MWPM built from Stim's error list", x=0.015, ha="left",
                 fontsize=12.5, color=plotting.TEXT, fontweight="bold")
    fig.supxlabel(
        f"{summary['points']} points, {summary['total_shots']:.2e} Stim shots in total, seed {info['seed']}. "
        f"Agreement test: {summary['verdict']} ({summary['points_that_disagree']} points disagree).\n"
        f"{summary['wilson_intervals_missing_expected']} of {summary['points_with_random_outcome']} 95% intervals miss "
        f"the prediction (about {summary['wilson_misses_expected_by_chance']:.1f} expected by chance). "
        f"{summary['points_below_target']} points have fewer than 1000 expected failures.",
        x=0.015, ha="left", fontsize=8.5, color=plotting.TEXT_SECONDARY)
    figure_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure_path, dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--shots-scale", type=float, default=1.0, help="use a small value only for smoke tests")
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
        rows = run(args.seed, args.shots_scale)
        summary = experiment.summarise(rows)
        summary["points_below_target"] = sum(r["below_target"] for r in rows)
        info = provenance.run_metadata(
            experiment=name,
            seed=args.seed,
            seeding="Stim sampler seed = seed * 100000 + 80000 + 100 * basis_number + p_index",
            code="rotated surface code",
            distance=DISTANCE,
            rounds=ROUNDS,
            circuits="stim surface_code:rotated_memory_z and _x with only before_round_data_depolarization = p",
            sampler="stim (compile_detector_sampler)",
            noise_model="code capacity: depolarizing(p) on every data qubit before the single round; perfect checks "
                        "and read-out; each basis sees flips with probability 2p/3",
            decoder="MWPM: pymatching.Matching.from_detector_error_model(circuit.detector_error_model("
                    "decompose_errors=True)), weighted edges",
            metric="logical error rate per shot, one kind of logical error per basis",
            interval="Wilson, 95%",
            shots_scale=args.shots_scale,
            shots_rule=f"ceil({TARGET_FAILURES} / prediction) clamped to [{MIN_SHOTS}, {MAX_SHOTS}]",
            agreement_rule="a point disagrees if its exact two-sided binomial p-value < 0.01 / number of points",
            follow_up_rule="replicate with seed + 1 if the chance of the observed number of 95% misses is below 1%",
            seconds=round(time.time() - started, 1),
            summary=summary,
        )
        experiment.write_results(name, rows, info, args.results_dir)
    rows, info = experiment.read_results(name, args.results_dir)
    plot(rows, info, args.figures_dir / f"{name}.png")
    print(experiment.markdown_table(
        rows, ["basis", "p", "shots", "count", "rate", "wilson_low", "wilson_high", "expected", "p_value",
               "inside_wilson", "below_target"],
        formats={"rate": "{:.4e}", "wilson_low": "{:.4e}", "wilson_high": "{:.4e}", "expected": "{:.4e}",
                 "p_value": "{:.3f}"}))
    print(json.dumps(info["summary"], indent=2))
    print(f"git commit {info['git_commit']} (dirty: {info['git_dirty']}), versions {info['versions']}")


if __name__ == "__main__":
    main()
