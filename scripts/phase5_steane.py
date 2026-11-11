"""Phase 5 experiment: logical error rate of the Steane [[7,1,3]] code under depolarizing noise.

Everything in this block was fixed BEFORE the first real run.

  Code       Steane code, [[7,1,3]] (distance 3).
  Noise      code capacity: every data qubit independently gets X, Y or Z with
             probability p/3 each, once. Encoding, syndrome measurement and
             recovery are perfect. One round. See docs/noise_models.md.
  Decoder    minimum-weight lookup table over all Pauli errors (codes.StabilizerCode).
  Metric     logical error rate PER SHOT.
  Arms       F  "fast": sampled error pattern plus the algebraic failure rule.
                p = 0.005 0.01 0.02 0.05 0.1 0.2 0.3; shots from the prediction,
                enough for about 1000 expected failures, at least 1e6, at most 2e7.
             S  "simulation": every shot on the statevector simulator (random
                stored state, sampled errors, measure all six stabilizers, apply
                the correction, compare with the original).
                p = 0.02 with 170,000 shots; p = 0.05, 0.1, 0.2 with 40,000 shots each.
  Prediction sum over w of N_w (p/3)^w (1-p)^(7-w), with the number of failing
             error patterns of each weight written here as numbers:
                 N = 0, 0, 147, 693, 2226, 3822, 3675, 1725
             N_2 = 147 was derived by hand (docs/study/phase5.md); the others
             come from the library's list of all 4^7 patterns.
  What the arms can and cannot show
             Arm F uses the same failure rule that produced the counts, so its
             agreement checks the sampling. Arm S does not use that rule and is
             the independent check of the decoder.
  Agreement  a point DISAGREES if its exact two-sided binomial p-value is below
             0.01 / 11 (Bonferroni). Verdict PASS = no point disagrees.
  Follow-up  replicate once with seed + 1 if the chance of the observed number of
             95% Wilson-interval misses is below 1% (rule in qec.experiment).
  Seed       20261111; point (arm a, p index j) uses default_rng([seed, 5, a, j])

Shown for comparison, not simulated here: the exact curve of the Shor code from
Phase 4 (experiment E4.1) and the bare qubit, which fails with probability p.

This is a simulation of a mathematical model, not a hardware measurement.

Usage:
  python scripts/phase5_steane.py               # about 2.5 minutes
  python scripts/phase5_steane.py --plot-only   # redraw from the saved CSV
"""

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np

from qec import codes, experiment, noise, plotting, provenance

NAME = "phase5_steane"
SEED = 20261111
TARGET_FAILURES = 1000
MIN_SHOTS, MAX_SHOTS = 1_000_000, 20_000_000
STEANE_COUNTS = (0, 0, 147, 693, 2226, 3822, 3675, 1725)
SHOR_COUNTS = (0, 0, 117, 1437, 7677, 23949, 46791, 57519, 43335, 15783)   # Phase 4, for the comparison line
# (arm, method, list of (p, fixed shots or None for the 1000-failure rule))
ARMS = [
    ("F", "fast", [(p, None) for p in (0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3)]),
    ("S", "simulation", [(0.02, 170_000), (0.05, 40_000), (0.1, 40_000), (0.2, 40_000)]),
]


def from_counts(counts):
    n = len(counts) - 1
    return lambda p: math.fsum(c * (p / 3) ** w * (1 - p) ** (n - w) for w, c in enumerate(counts))


steane_prediction = from_counts(STEANE_COUNTS)
shor_prediction = from_counts(SHOR_COUNTS)


def crossing_with_bare_qubit(prediction):
    """p at which prediction(p) = p, by bisection on the exact formula."""
    low, high = 1e-6, 0.5
    for _ in range(60):
        middle = (low + high) / 2
        low, high = (middle, high) if prediction(middle) < middle else (low, middle)
    return (low + high) / 2


def run(seed, scale):
    steane = codes.steane_code()
    rows = []
    for arm_index, (arm, method, points) in enumerate(ARMS):
        started = time.time()
        for p_index, (p, fixed_shots) in enumerate(points):
            expected = steane_prediction(p)
            wanted = fixed_shots or min(MAX_SHOTS, max(MIN_SHOTS, math.ceil(TARGET_FAILURES / expected)))
            shots = max(1, int(wanted * scale))
            rng = np.random.default_rng([seed, 5, arm_index, p_index])
            channel = noise.depolarizing(p)
            if method == "simulation":
                count = codes.count_failures_by_simulation(steane, channel, shots, rng)
            else:
                count = steane.sample_failures(channel, shots, rng)
            rows.append({"arm": arm, "code": "Steane", "noise": "depolarizing", "method": method, "distance": 3,
                         "p": p, "shots": shots, "count": count, "expected": expected,
                         "below_target": shots * expected < TARGET_FAILURES,
                         **experiment.evaluate_point(count, shots, expected)})
        print(f"  arm {arm} ({method}): {time.time() - started:.0f} s", flush=True)
    return rows


def plot(rows, info, figure_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter

    shor_colour, steane_colour = plotting.SERIES[2], plotting.SERIES[3]   # Shor keeps its Phase 4 colour
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(7.6, 8.0), sharex=True, height_ratios=[3, 1.3],
                                      layout="constrained")
    fig.set_facecolor(plotting.SURFACE)
    p_all = [r["p"] for r in rows]
    dense = np.geomspace(min(p_all), max(p_all), 200)
    ring = dict(marker="o", markersize=12, markerfacecolor="none", markeredgewidth=1.7, linestyle="none")

    top.plot(dense, dense, color=plotting.MUTED, linewidth=1.5, zorder=1)
    top.text(dense[10], dense[10] * 1.18, "no code: fails with probability p", rotation=45, rotation_mode="anchor",
             transform_rotates_text=True, ha="left", va="bottom", fontsize=8.5, color=plotting.MUTED)
    top.plot(dense, [shor_prediction(x) for x in dense], color=shor_colour, linewidth=plotting.LINE_WIDTH, zorder=2)
    top.plot(dense, [steane_prediction(x) for x in dense], color=steane_colour, linewidth=plotting.LINE_WIDTH, zorder=2)

    def z_of(r):
        return (r["rate"] - r["expected"]) * math.sqrt(r["shots"] / (r["expected"] * (1 - r["expected"])))

    for method in ("fast", "simulation"):
        points = [r for r in rows if r["method"] == method]
        p = np.array([r["p"] for r in points])
        rate = np.array([r["rate"] for r in points])
        low = np.array([r["wilson_low"] for r in points])
        high = np.array([r["wilson_high"] for r in points])
        z = np.array([z_of(r) for r in points])
        if method == "fast":
            top.errorbar(p, rate, yerr=[rate - low, high - rate], linestyle="none", color=steane_colour,
                         elinewidth=1.2, zorder=4, **plotting.MARKER)
            bottom.plot(p * 0.97, z, linestyle="none", color=steane_colour, zorder=3, **plotting.MARKER)
        else:
            top.plot(p, rate, color=steane_colour, zorder=3, markeredgecolor=steane_colour, **ring)
            bottom.plot(p * 1.03, z, color=steane_colour, zorder=3, markeredgecolor=steane_colour,
                        **{**ring, "markersize": 9})

    handles = [
        Line2D([], [], color=steane_colour, linewidth=plotting.LINE_WIDTH, label="Steane code, 7 qubits (exact)"),
        Line2D([], [], color=shor_colour, linewidth=plotting.LINE_WIDTH, label="Shor code, 9 qubits (exact, Phase 4)"),
        Line2D([], [], color=plotting.TEXT_SECONDARY, linestyle="none", label="dot: Steane, sampled errors + failure rule",
               **plotting.MARKER),
        Line2D([], [], color=plotting.TEXT_SECONDARY, markeredgecolor=plotting.TEXT_SECONDARY,
               label="ring: Steane, every shot on the simulator", **{**ring, "markersize": 10}),
    ]
    for ax in (top, bottom):
        plotting.style_axes(ax)
        ax.set_xscale("log")
    top.set_yscale("log")
    top.set_ylabel("Logical error rate per shot")
    top.legend(handles=handles, loc="lower right", frameon=False, fontsize=8.5, labelcolor=plotting.TEXT_SECONDARY)
    for name, crossing, height in (("Steane", info["steane_pseudo_threshold_exact"], 0.93),
                                   ("Shor", info["shor_pseudo_threshold_exact"], 0.86)):
        top.annotate(f"{name} = no code at p = {crossing:.3f}", xy=(0.02, height), xycoords="axes fraction",
                     ha="left", va="top", fontsize=8.5, color=plotting.TEXT_SECONDARY)
    bottom.axhspan(-1.96, 1.96, color=plotting.MUTED, alpha=0.12, linewidth=0, zorder=1)
    bottom.axhline(0, color=plotting.AXIS, linewidth=1, zorder=1)
    z_limit = max(4.0, max(abs(z_of(r)) for r in rows) + 0.6)
    bottom.set_ylim(-z_limit, z_limit)
    bottom.set_ylabel("Simulation minus prediction\n(standard errors)")
    bottom.set_xlabel("Physical error probability p per qubit (depolarizing, code capacity)")
    bottom.set_xlim(min(p_all) / 1.4, max(p_all) * 1.4)
    bottom.xaxis.set_major_locator(FixedLocator([0.005, 0.01, 0.02, 0.05, 0.1, 0.2]))
    bottom.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}"))
    bottom.xaxis.set_minor_formatter(NullFormatter())
    bottom.annotate("about 95% of points should fall in the shaded band", xy=(0, 1), xycoords="axes fraction",
                    xytext=(6, -6), textcoords="offset points", ha="left", va="top", fontsize=8.5,
                    color=plotting.MUTED)
    summary = info["summary"]
    fig.suptitle("Steane code under code-capacity depolarizing noise", x=0.015, ha="left", fontsize=12.5,
                 color=plotting.TEXT, fontweight="bold")
    fig.supxlabel(
        f"{summary['points']} points, {summary['total_shots']:.2e} shots in total, seed {info['seed']}. "
        f"Agreement test: {summary['verdict']} ({summary['points_that_disagree']} points disagree).\n"
        f"{summary['wilson_intervals_missing_expected']} of {summary['points_with_random_outcome']} 95% intervals miss "
        f"the prediction (about {summary['wilson_misses_expected_by_chance']:.1f} expected by chance).",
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
        info = provenance.run_metadata(
            experiment=name,
            seed=args.seed,
            seeding="numpy.random.default_rng([seed, 5, arm_index, p_index]) for each point",
            noise_model="code capacity: one independent depolarizing error (p/3 each for X, Y, Z) per data qubit; "
                        "perfect encoding, syndrome measurement and recovery; one round",
            decoder="minimum-weight lookup table over all Pauli errors",
            metric="logical error rate per shot",
            interval="Wilson, 95%",
            shots_scale=args.shots_scale,
            predicted_failing_patterns_by_weight=list(STEANE_COUNTS),
            library_failing_patterns_by_weight=codes.steane_code().count_failing_patterns_by_weight(),
            steane_pseudo_threshold_exact=crossing_with_bare_qubit(steane_prediction),
            shor_pseudo_threshold_exact=crossing_with_bare_qubit(shor_prediction),
            agreement_rule="a point disagrees if its exact two-sided binomial p-value < 0.01 / number of points",
            follow_up_rule="replicate with seed + 1 if the chance of the observed number of 95% misses is below 1%",
            seconds=round(time.time() - started, 1),
            summary=experiment.summarise(rows),
        )
        experiment.write_results(name, rows, info, args.results_dir)
    rows, info = experiment.read_results(name, args.results_dir)
    plot(rows, info, args.figures_dir / f"{name}.png")
    print(experiment.markdown_table(
        rows, ["arm", "method", "p", "shots", "count", "rate", "wilson_low", "wilson_high", "expected", "p_value",
               "inside_wilson", "below_target"],
        formats={"rate": "{:.4e}", "wilson_low": "{:.4e}", "wilson_high": "{:.4e}", "expected": "{:.4e}",
                 "p_value": "{:.3f}"}))
    print(json.dumps(info["summary"], indent=2))
    print(f"pseudo-thresholds from the exact formulas: Steane {info['steane_pseudo_threshold_exact']:.4f}, "
          f"Shor {info['shor_pseudo_threshold_exact']:.4f}")
    print(f"git commit {info['git_commit']} (dirty: {info['git_dirty']}), versions {info['versions']}")


if __name__ == "__main__":
    main()
