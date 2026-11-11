"""Phase 4 experiment: logical error rate of the 3-qubit bit-flip code and the Shor code.

Everything in this block was fixed BEFORE the first real run.

  Codes      3-qubit bit-flip code: [[3,1,1]] as a quantum code (one Z is already a
             logical error); it has distance 3 against bit flips only.
             Shor code: [[9,1,3]].
  Noise      code capacity: every data qubit independently gets one error from a
             single-qubit channel, once. Encoding, syndrome measurement and
             recovery are perfect. One round. See docs/noise_models.md.
               bit flip(p)      X with probability p
               depolarizing(p)  X, Y, Z with probability p/3 each
  Decoder    minimum-weight lookup table over all Pauli errors (codes.StabilizerCode).
  Metric     logical error rate PER SHOT: the fraction of shots in which the state
             after recovery is not the encoded state that went in.
  Two methods
    "simulation"  every shot on the statevector simulator: encode a random qubit
                  state, apply the sampled errors, measure every stabilizer, apply
                  the correction, compare with the original (fidelity below 1 - 1e-9
                  counts as a failure).
    "fast"        sample the error pattern and decide failure with the algebraic
                  rule (what is left after correction anticommutes with a logical
                  operator). The rule is checked against the simulator in
                  tests/test_codes.py for all 64 patterns of the 3-qubit code and
                  for all errors of weight 1 and 2 plus 150 random ones on the Shor code.
  Arms       A  3-qubit, bit flip,     simulation, p = 0.05 0.1 0.2 0.3 0.5,           150,000 shots each
             B  3-qubit, bit flip,     fast,       p = 0.01 0.02 0.05 0.1 0.2 0.3 0.5
             C  Shor,    depolarizing, fast,       p = 0.005 0.01 0.02 0.05 0.1 0.2 0.3
             D  Shor,    depolarizing, simulation, p = 0.05 0.1 0.2,                    40,000 shots each
             E  3-qubit, depolarizing, fast,       p = 0.005 0.01 0.02 0.05 0.1 0.2 0.3
             Fast arms: shots set in advance from the prediction, enough for about
             1000 expected failures, at least 1e6 and at most 2e7.
  Predictions (written out below as numbers, not read from the library at run time)
             3-qubit, bit flip:      3p^2 - 2p^3                       (DERIVED by hand)
             3-qubit, depolarizing:  sum_w N_w (p/3)^w (1-p)^(3-w),  N = 0, 6, 18, 24
             Shor, depolarizing:     sum_w N_w (p/3)^w (1-p)^(9-w),
                                     N = 0, 0, 117, 1437, 7677, 23949, 46791, 57519, 43335, 15783
             N_w is the number of weight-w Pauli errors the decoder fails on. N_1 = 6
             and N_2 = 117 were derived by hand; the other counts come from the
             library's enumeration of all 4^n patterns.
  What the arms can and cannot show
             The fast arms use the same failure rule that produced the counts, so
             for arms C and E agreement checks the sampling, not the decoder.
             Arms A and D do not use that rule and are the independent check.
  Agreement  a point DISAGREES if its exact two-sided binomial p-value is below
             0.01 / 29 (Bonferroni over all points). Verdict PASS = no point disagrees.
  Follow-up  replicate once with seed + 1 if the chance of the observed number of
             95% Wilson-interval misses is below 1% (rule built into qec.experiment).
  Seed       20261111; point (arm a, p index j) uses default_rng([seed, 4, a, j])

This is a simulation of a mathematical model, not a hardware measurement.

Usage:
  python scripts/phase4_logical_error.py               # about 5 minutes
  python scripts/phase4_logical_error.py --plot-only   # redraw from the saved CSV
"""

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np

from qec import codes, experiment, noise, plotting, provenance

NAME = "phase4_logical_error"
SEED = 20261111
TARGET_FAILURES = 1000
MIN_SHOTS, MAX_SHOTS = 1_000_000, 20_000_000
SHOR_COUNTS = (0, 0, 117, 1437, 7677, 23949, 46791, 57519, 43335, 15783)
THREE_COUNTS = (0, 6, 18, 24)


def from_counts(counts):
    n = len(counts) - 1
    return lambda p: math.fsum(c * (p / 3) ** w * (1 - p) ** (n - w) for w, c in enumerate(counts))


PREDICTIONS = {
    ("3-qubit", "bit flip"): lambda p: 3 * p**2 - 2 * p**3,
    ("3-qubit", "depolarizing"): from_counts(THREE_COUNTS),
    ("Shor", "depolarizing"): from_counts(SHOR_COUNTS),
}
CHANNELS = {"bit flip": noise.bit_flip, "depolarizing": noise.depolarizing}
DISTANCE = {"3-qubit": "3 against X only (1 as a quantum code)", "Shor": "3"}
# (arm, code, noise, method, p values, fixed shots or None for the 1000-failure rule)
ARMS = [
    ("A", "3-qubit", "bit flip", "simulation", (0.05, 0.1, 0.2, 0.3, 0.5), 150_000),
    ("B", "3-qubit", "bit flip", "fast", (0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5), None),
    ("C", "Shor", "depolarizing", "fast", (0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3), None),
    ("D", "Shor", "depolarizing", "simulation", (0.05, 0.1, 0.2), 40_000),
    ("E", "3-qubit", "depolarizing", "fast", (0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3), None),
]


def run(seed, scale):
    library = {"3-qubit": codes.three_qubit_code(), "Shor": codes.shor_code()}
    rows = []
    for arm_index, (arm, code_name, noise_name, method, p_values, fixed_shots) in enumerate(ARMS):
        started = time.time()
        code = library[code_name]
        for p_index, p in enumerate(p_values):
            expected = PREDICTIONS[(code_name, noise_name)](p)
            wanted = fixed_shots or min(MAX_SHOTS, max(MIN_SHOTS, math.ceil(TARGET_FAILURES / expected)))
            shots = max(1, int(wanted * scale))
            rng = np.random.default_rng([seed, 4, arm_index, p_index])
            channel = CHANNELS[noise_name](p)
            if method == "simulation":
                count = codes.count_failures_by_simulation(code, channel, shots, rng)
            else:
                count = code.sample_failures(channel, shots, rng)
            rows.append({"arm": arm, "code": code_name, "noise": noise_name, "method": method,
                         "distance": DISTANCE[code_name], "p": p, "shots": shots, "count": count,
                         "expected": expected, "below_target": shots * expected < TARGET_FAILURES,
                         **experiment.evaluate_point(count, shots, expected)})
        print(f"  arm {arm} ({code_name}, {noise_name}, {method}): {time.time() - started:.0f} s", flush=True)
    return rows


def plot(rows, info, figure_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter

    series_colour = {("3-qubit", "bit flip"): plotting.SERIES[0], ("3-qubit", "depolarizing"): plotting.SERIES[1],
                     ("Shor", "depolarizing"): plotting.SERIES[2]}
    series_label = {("3-qubit", "bit flip"): "3-qubit code, bit-flip noise",
                    ("3-qubit", "depolarizing"): "3-qubit code, depolarizing noise",
                    ("Shor", "depolarizing"): "Shor code, depolarizing noise"}
    panels = [("3-qubit bit-flip code", [("3-qubit", "bit flip"), ("3-qubit", "depolarizing")]),
              ("Shor 9-qubit code", [("Shor", "depolarizing")])]
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 7.8), sharex="col", sharey="row",
                             height_ratios=[3, 1.4], layout="constrained")
    fig.set_facecolor(plotting.SURFACE)

    def z_of(r):
        return (r["rate"] - r["expected"]) * math.sqrt(r["shots"] / (r["expected"] * (1 - r["expected"])))

    z_limit = max(4.0, max(abs(z_of(r)) for r in rows) + 0.6)
    ring = dict(marker="o", markersize=12, markerfacecolor="none", markeredgewidth=1.7, linestyle="none")
    for column, (title, series_list) in enumerate(panels):
        top, bottom = axes[0, column], axes[1, column]
        p_all = [r["p"] for r in rows if (r["code"], r["noise"]) in series_list]
        dense = np.geomspace(min(p_all), max(p_all), 200)
        top.plot(dense, dense, color=plotting.MUTED, linewidth=1.5, zorder=1)
        below = column == 0  # keep the label clear of the curves: below the line on the left, above on the right
        top.annotate("no code: fails with probability p", xy=(dense[4], dense[4]),
                     xytext=(8, -13) if below else (-2, 16), textcoords="offset points", ha="left",
                     va="top" if below else "bottom", fontsize=8.5, color=plotting.MUTED)
        handles = []
        for key in series_list:
            colour = series_colour[key]
            top.plot(dense, [PREDICTIONS[key](x) for x in dense], color=colour, linewidth=plotting.LINE_WIDTH,
                     solid_capstyle="round", zorder=2)
            handles.append(Line2D([], [], color=colour, linewidth=plotting.LINE_WIDTH, label=series_label[key]))
            for method in ("fast", "simulation"):
                points = [r for r in rows if (r["code"], r["noise"]) == key and r["method"] == method]
                if not points:
                    continue
                p = np.array([r["p"] for r in points])
                rate = np.array([r["rate"] for r in points])
                low = np.array([r["wilson_low"] for r in points])
                high = np.array([r["wilson_high"] for r in points])
                z = np.array([z_of(r) for r in points])
                if method == "fast":
                    top.errorbar(p, rate, yerr=[rate - low, high - rate], linestyle="none", color=colour,
                                 elinewidth=1.2, zorder=4, **plotting.MARKER)
                    bottom.plot(p * 0.97, z, linestyle="none", color=colour, zorder=3, **plotting.MARKER)
                else:
                    top.plot(p, rate, color=colour, zorder=3, markeredgecolor=colour, **ring)
                    bottom.plot(p * 1.03, z, color=colour, zorder=3, markeredgecolor=colour,
                                **{**ring, "markersize": 9})
        handles += [
            Line2D([], [], color=plotting.TEXT_SECONDARY, linestyle="none", label="dot: sampled errors + failure rule",
                   **plotting.MARKER),
            Line2D([], [], color=plotting.TEXT_SECONDARY, markeredgecolor=plotting.TEXT_SECONDARY,
                   label="ring: every shot on the simulator", **{**ring, "markersize": 10}),
        ]
        for ax in (top, bottom):
            plotting.style_axes(ax)
            ax.set_xscale("log")
        top.set_yscale("log")
        top.set_title(title + "  (lines: exact prediction)", loc="left", fontsize=10, color=plotting.TEXT_SECONDARY)
        top.legend(handles=handles, loc="lower right" if column == 0 else "upper left", frameon=False,
                   fontsize=8.5, labelcolor=plotting.TEXT_SECONDARY)
        bottom.axhspan(-1.96, 1.96, color=plotting.MUTED, alpha=0.12, linewidth=0, zorder=1)
        bottom.axhline(0, color=plotting.AXIS, linewidth=1, zorder=1)
        bottom.set_ylim(-z_limit, z_limit)
        bottom.set_xlabel("Physical error probability p per qubit")
        bottom.set_xlim(min(p_all) / 1.4, max(p_all) * 1.4)
        bottom.xaxis.set_major_locator(FixedLocator([0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5]))
        bottom.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}"))
        bottom.xaxis.set_minor_formatter(NullFormatter())
    crossing = info["shor_pseudo_threshold_exact"]
    axes[0, 1].axvline(crossing, color=plotting.AXIS, linewidth=1, zorder=1)
    axes[0, 1].annotate(f"equal at p = {crossing:.3f}", xy=(crossing, 0.02), xycoords=("data", "axes fraction"),
                        xytext=(-5, 0), textcoords="offset points", ha="right", va="bottom", fontsize=8.5,
                        color=plotting.MUTED)
    axes[0, 0].set_ylabel("Logical error rate per shot")
    axes[1, 0].set_ylabel("Simulation minus prediction\n(standard errors)")
    axes[1, 0].annotate("about 95% of points should fall in the shaded band", xy=(0, 1), xycoords="axes fraction",
                        xytext=(6, -6), textcoords="offset points", ha="left", va="top", fontsize=8.5,
                        color=plotting.MUTED)
    summary = info["summary"]
    fig.suptitle("First quantum codes under code-capacity noise: simulation vs exact prediction",
                 x=0.012, ha="left", fontsize=12.5, color=plotting.TEXT, fontweight="bold")
    fig.supxlabel(
        f"{summary['points']} points, {summary['total_shots']:.2e} shots in total, seed {info['seed']}. "
        f"Agreement test: {summary['verdict']} ({summary['points_that_disagree']} points disagree).\n"
        f"{summary['wilson_intervals_missing_expected']} of {summary['points_with_random_outcome']} 95% intervals miss "
        f"the prediction (about {summary['wilson_misses_expected_by_chance']:.1f} expected by chance). "
        f"Most intervals are smaller than the dots.",
        x=0.012, ha="left", fontsize=8.5, color=plotting.TEXT_SECONDARY)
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
        shor = codes.shor_code()
        info = provenance.run_metadata(
            experiment=name,
            seed=args.seed,
            seeding="numpy.random.default_rng([seed, 4, arm_index, p_index]) for each point",
            noise_model="code capacity: one independent single-qubit Pauli error per data qubit; "
                        "perfect encoding, syndrome measurement and recovery; one round",
            decoder="minimum-weight lookup table over all Pauli errors",
            metric="logical error rate per shot",
            interval="Wilson, 95%",
            shots_scale=args.shots_scale,
            shots_rule=f"fast arms: ceil({TARGET_FAILURES} / prediction) clamped to [{MIN_SHOTS}, {MAX_SHOTS}]; "
                       "simulation arms: 150000 (3-qubit) and 40000 (Shor)",
            predicted_failing_patterns_by_weight={"3-qubit": list(THREE_COUNTS), "Shor": list(SHOR_COUNTS)},
            library_failing_patterns_by_weight={"3-qubit": codes.three_qubit_code().count_failing_patterns_by_weight(),
                                                "Shor": shor.count_failing_patterns_by_weight()},
            shor_pseudo_threshold_exact=codes.pseudo_threshold(shor, noise.depolarizing),
            agreement_rule="a point disagrees if its exact two-sided binomial p-value < 0.01 / number of points",
            follow_up_rule="replicate with seed + 1 if the chance of the observed number of 95% misses is below 1%",
            seconds=round(time.time() - started, 1),
            summary=experiment.summarise(rows),
        )
        experiment.write_results(name, rows, info, args.results_dir)
    rows, info = experiment.read_results(name, args.results_dir)
    plot(rows, info, args.figures_dir / f"{name}.png")
    print(experiment.markdown_table(
        rows, ["arm", "code", "noise", "method", "p", "shots", "count", "rate", "wilson_low", "wilson_high",
               "expected", "p_value", "inside_wilson", "below_target"],
        formats={"rate": "{:.4e}", "wilson_low": "{:.4e}", "wilson_high": "{:.4e}", "expected": "{:.4e}",
                 "p_value": "{:.3f}"}))
    print(json.dumps(info["summary"], indent=2))
    print(f"Shor pseudo-threshold from the exact prediction: {info['shor_pseudo_threshold_exact']:.4f}")
    print(f"git commit {info['git_commit']} (dirty: {info['git_dirty']}), versions {info['versions']}")


if __name__ == "__main__":
    main()
