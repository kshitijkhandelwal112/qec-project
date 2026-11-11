"""Phase 3 experiment: do sampled single-qubit noise channels flip measurements as often as theory says?

Everything in this block was fixed BEFORE the first real run.

  Channels   bit flip, phase flip, depolarizing (X, Y, Z with probability p/3 each)
  p values   0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5
  Two tests per (channel, p), each with its own independent sample:
    "Z"  prepare |0>, apply the sampled Pauli, measure 0/1.  A flip = outcome 1.
    "X"  prepare |+>, apply the sampled Pauli, measure +/-.   A flip = outcome -.
  Theory (DERIVED in docs/study/phase3.md; written out by hand in THEORY below,
  not read from the library's tables):
                    Z test    X test
    bit flip          p         0
    phase flip        0         p
    depolarizing    2p/3      2p/3
  Shots      1,000,000 per count, fixed in advance. 42 counts in total.
  Shortcut   a shot is not run through the statevector simulator. The sampled
             Pauli is turned into "flip / no flip" with the rule that X and Y flip
             the Z test and Z and Y flip the X test. That rule is checked exactly
             against the simulator in tests/test_noise.py.
  Agreement  a count DISAGREES if its exact two-sided binomial p-value is below
             0.01 / 42 (Bonferroni). Verdict PASS = no count disagrees. A count
             whose theory value is 0 must be exactly 0.
  Reported   95% Wilson interval for every count, and how many miss the theory.
  Follow-up  fixed now, so it is not decided after seeing the data: if the number
             of 95% misses among the 28 counts with a random outcome is so high
             that its chance is below 1%, rerun everything once with seed + 1
             (--tag replication) and report both runs. Otherwise no rerun.
  Seed       20261111; count (channel i, p j, test t) uses default_rng([seed, 3, i, j, t])

This is a simulation of a mathematical noise model, not a hardware measurement.

Usage:
  python scripts/phase3_channel_statistics.py               # run, save, draw
  python scripts/phase3_channel_statistics.py --plot-only   # redraw from the saved CSV
"""

import argparse
import json
import time
from pathlib import Path

import numpy as np

from qec import experiment, noise, plotting, provenance

NAME = "phase3_channel_statistics"
SEED = 20261111
SHOTS = 1_000_000
P_VALUES = (0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5)
CHANNELS = {"bit flip": noise.bit_flip, "phase flip": noise.phase_flip, "depolarizing": noise.depolarizing}
TESTS = ("Z", "X")
# Hand-written predictions for the flip probability, independent of the library's tables.
THEORY = {
    "bit flip": {"Z": lambda p: p, "X": lambda p: 0.0},
    "phase flip": {"Z": lambda p: 0.0, "X": lambda p: p},
    "depolarizing": {"Z": lambda p: 2 * p / 3, "X": lambda p: 2 * p / 3},
}
PANEL_TITLES = {"Z": "Prepare |0>, measure 0 or 1", "X": "Prepare |+>, measure + or -"}


def run(seed, shots):
    rows = []
    for channel_index, (name, make_channel) in enumerate(CHANNELS.items()):
        for p_index, p in enumerate(P_VALUES):
            for test_index, test in enumerate(TESTS):
                rng = np.random.default_rng([seed, 3, channel_index, p_index, test_index])
                codes = noise.sample_codes(make_channel(p), shots, rng)
                flips = noise.has_x(codes) if test == "Z" else noise.has_z(codes)
                count = int(flips.sum())
                expected = THEORY[name][test](p)
                rows.append({"channel": name, "p": p, "test": test, "shots": shots, "count": count,
                             "expected": expected, **experiment.evaluate_point(count, shots, expected)})
    return rows


def plot(rows, info, figure_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    fig, axes = plt.subplots(2, 2, figsize=(10, 7.4), sharex=True, sharey="row",
                             height_ratios=[3, 1.4], layout="constrained")
    fig.set_facecolor(plotting.SURFACE)
    dense_p = np.linspace(0, max(P_VALUES), 50)
    names = list(CHANNELS)
    largest_z = max([abs(r["rate"] - r["expected"]) * np.sqrt(r["shots"] / (r["expected"] * (1 - r["expected"])))
                     for r in rows if 0 < r["expected"] < 1] + [0.0])
    z_limit = max(4.0, largest_z + 0.6)
    handles = []
    for column, test in enumerate(TESTS):
        top, bottom = axes[0, column], axes[1, column]
        for i, name in enumerate(names):
            color = plotting.SERIES[i]
            series = [r for r in rows if r["channel"] == name and r["test"] == test]
            p = np.array([r["p"] for r in series])
            rate = np.array([r["rate"] for r in series])
            low = np.array([r["wilson_low"] for r in series])
            high = np.array([r["wilson_high"] for r in series])
            expected = np.array([r["expected"] for r in series])
            shots = np.array([r["shots"] for r in series])

            top.plot(dense_p, [THEORY[name][test](x) for x in dense_p], color=color,
                     linewidth=plotting.LINE_WIDTH, solid_capstyle="round", zorder=2)
            top.errorbar(p, rate, yerr=[rate - low, high - rate], linestyle="none", color=color,
                         elinewidth=1.2, zorder=3, **plotting.MARKER)
            top.annotate(name, xy=(dense_p[-1], THEORY[name][test](dense_p[-1])), xytext=(9, 0),
                         textcoords="offset points", ha="left", va="center", fontsize=9,
                         color=plotting.TEXT_SECONDARY, annotation_clip=False)
            if column == 0:
                handles.append(Line2D([], [], color=color, linewidth=plotting.LINE_WIDTH, label=name,
                                      **plotting.MARKER))
            random_outcome = (expected > 0) & (expected < 1)
            if random_outcome.any():
                e, s = expected[random_outcome], shots[random_outcome]
                z = (rate[random_outcome] - e) * np.sqrt(s / (e * (1 - e)))
                dodge = 0.006 * (i - (len(names) - 1) / 2)  # side by side, not on top of each other
                bottom.plot(p[random_outcome] + dodge, z, linestyle="none", color=color, zorder=3,
                            **plotting.MARKER)
        for ax in (top, bottom):
            plotting.style_axes(ax)
        top.set_title(PANEL_TITLES[test], loc="left", fontsize=10, color=plotting.TEXT_SECONDARY)
        top.set_xlim(-0.02, max(P_VALUES) * 1.3)
        top.set_ylim(-0.02, 0.54)
        bottom.axhspan(-1.96, 1.96, color=plotting.MUTED, alpha=0.12, linewidth=0, zorder=1)
        bottom.axhline(0, color=plotting.AXIS, linewidth=1, zorder=1)
        bottom.set_ylim(-z_limit, z_limit)
        bottom.set_xticks([0, 0.1, 0.2, 0.3, 0.4, 0.5])
        bottom.set_xlabel("Error probability p of the channel")
    axes[0, 0].set_ylabel("Fraction of shots that flipped")
    axes[1, 0].set_ylabel("Simulation minus theory\n(standard errors)")
    axes[1, 0].annotate("about 95% of points should fall in the shaded band", xy=(0, 1),
                        xycoords="axes fraction", xytext=(6, -6), textcoords="offset points",
                        ha="left", va="top", fontsize=8.5, color=plotting.MUTED)
    axes[0, 0].legend(handles=handles, loc="upper left", frameon=False, fontsize=9,
                      labelcolor=plotting.TEXT_SECONDARY, title="line: theory\ndot: simulation",
                      title_fontsize=8.5, alignment="left")
    axes[0, 0].get_legend().get_title().set_color(plotting.MUTED)

    summary = info["summary"]
    certain = summary["points"] - summary["points_with_random_outcome"]
    fig.suptitle("Single-qubit noise channels: how often a measurement flips",
                 x=0.012, ha="left", fontsize=12.5, color=plotting.TEXT, fontweight="bold")
    fig.supxlabel(
        f"{summary['points']} counts of {rows[0]['shots']:,} shots each, seed {info['seed']}. "
        f"Agreement test: {summary['verdict']} ({summary['points_that_disagree']} counts disagree).\n"
        f"{summary['wilson_intervals_missing_expected']} of {summary['points_with_random_outcome']} "
        f"95% intervals miss the theory (about {summary['wilson_misses_expected_by_chance']:.1f} expected by chance). "
        f"The 95% intervals are smaller than the dots.\n"
        f"The {certain} counts with theory 0 are not in the lower panels.",
        x=0.012, ha="left", fontsize=8.5, color=plotting.TEXT_SECONDARY)
    figure_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure_path, dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--shots", type=int, default=SHOTS, help="shots per count (lower only for smoke tests)")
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
        rows = run(args.seed, args.shots)
        summary = experiment.summarise(rows)
        info = provenance.run_metadata(
            experiment=name,
            seed=args.seed,
            seeding="numpy.random.default_rng([seed, 3, channel_index, p_index, test_index]) for each count",
            noise_model="single-qubit Pauli channels: bit flip, phase flip, depolarizing (p/3 each for X, Y, Z)",
            metric="fraction of shots whose measurement outcome flipped (per shot)",
            interval="Wilson, 95%",
            shots_per_count=args.shots,
            p_values=list(P_VALUES),
            agreement_rule="a count disagrees if its exact two-sided binomial p-value < 0.01 / number of counts",
            follow_up_rule="replicate with seed + 1 if the chance of the observed number of 95% misses is below 1%",
            seconds=round(time.time() - started, 1),
            summary=summary,
        )
        experiment.write_results(name, rows, info, args.results_dir)
    rows, info = experiment.read_results(name, args.results_dir)
    plot(rows, info, args.figures_dir / f"{name}.png")
    print(experiment.markdown_table(
        rows, ["channel", "p", "test", "shots", "count", "rate", "wilson_low", "wilson_high", "expected",
               "p_value", "inside_wilson"],
        formats={"rate": "{:.5f}", "wilson_low": "{:.5f}", "wilson_high": "{:.5f}", "expected": "{:.5f}",
                 "p_value": "{:.3f}"}))
    print(json.dumps(info["summary"], indent=2))
    print(f"git commit {info['git_commit']} (dirty: {info['git_dirty']}), versions {info['versions']}")


if __name__ == "__main__":
    main()
