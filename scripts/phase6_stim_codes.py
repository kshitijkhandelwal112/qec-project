"""Phase 6 experiment A: logical error rates of the three codes with Stim as the sampler.

Everything in this block was fixed BEFORE the first real run.

  Codes      3-qubit bit-flip code (distance 3 against X only, [[3,1,1]]),
             Shor [[9,1,3]], Steane [[7,1,3]].
  Noise      code capacity, applied by Stim once to every code qubit:
               X_ERROR(p)      X with probability p
               DEPOLARIZE1(p)  X, Y, Z with probability p/3 each
             Encoding and all measurements are noiseless. One round.
  Method     qec.stim_tools.memory_circuit: half of an entangled pair is stored in
             the code, the other half is a noiseless reference qubit. Stim samples
             the noise, measures every stabilizer, then measures X_ref * logical X
             and Z_ref * logical Z. Our minimum-weight lookup table chooses the
             correction; a shot fails if either logical check is wrong after it.
  Metric     logical error rate PER SHOT (any logical error: X, Y or Z).
  Arms       3-qubit / X_ERROR, 3-qubit / DEPOLARIZE1, Shor / DEPOLARIZE1, Steane / DEPOLARIZE1
  p values   0.001 0.002 0.005 0.01 0.02 0.05 0.1 0.2 0.3   (36 points)
  Shots      from the prediction: enough for about 1000 expected failures, at
             least 1e6 and at most 1e8 per point. Points that cannot reach 1000
             within 1e8 shots are flagged "below target".
  Predictions (numbers written here; the same as in Phases 4 and 5)
             3-qubit, bit flip:  3p^2 - 2p^3
             others:             sum over w of N_w (p/3)^w (1-p)^(n-w)
               3-qubit  N = 0, 6, 18, 24
               Shor     N = 0, 0, 117, 1437, 7677, 23949, 46791, 57519, 43335, 15783
               Steane   N = 0, 0, 147, 693, 2226, 3822, 3675, 1725
  What is independent of what
             The error sampling and the stabilizer measurements are Stim's. The
             correction table is ours, and it is also what the counts N_w describe.
             So agreement shows that Stim's noise and measurements, our circuit
             translation and our decoding bookkeeping are consistent with the
             exact enumeration. It is not an independent test of the table itself;
             that was done with the statevector simulator in Phases 4 and 5.
  Agreement  a point DISAGREES if its exact two-sided binomial p-value is below
             0.01 / 36 (Bonferroni). Verdict PASS = no point disagrees.
  Follow-up  replicate once with seed + 1 if the chance of the observed number of
             95% Wilson-interval misses is below 1% (rule in qec.experiment).
  Seed       20261112; point (arm a, p index j) uses Stim seed = seed * 1000 + 100 * a + j

This is a simulation of a mathematical model, not a hardware measurement.

Usage:
  python scripts/phase6_stim_codes.py               # about 1 to 2 minutes
  python scripts/phase6_stim_codes.py --plot-only   # redraw from the saved CSV
"""

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np

from qec import codes, experiment, plotting, provenance, stim_tools

NAME = "phase6_stim_codes"
SEED = 20261112
P_VALUES = (0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3)
TARGET_FAILURES = 1000
MIN_SHOTS, MAX_SHOTS = 1_000_000, 100_000_000


def from_counts(counts):
    n = len(counts) - 1
    return lambda p: math.fsum(c * (p / 3) ** w * (1 - p) ** (n - w) for w, c in enumerate(counts))


# (label, code name, Stim noise, prediction, colour index: the same colours as in Phases 4 and 5)
ARMS = [
    ("3-qubit code, bit-flip noise", "3-qubit", "X_ERROR", lambda p: 3 * p**2 - 2 * p**3, 0),
    ("3-qubit code, depolarizing noise", "3-qubit", "DEPOLARIZE1", from_counts((0, 6, 18, 24)), 1),
    ("Shor code, depolarizing noise", "Shor", "DEPOLARIZE1",
     from_counts((0, 0, 117, 1437, 7677, 23949, 46791, 57519, 43335, 15783)), 2),
    ("Steane code, depolarizing noise", "Steane", "DEPOLARIZE1",
     from_counts((0, 0, 147, 693, 2226, 3822, 3675, 1725)), 3),
]
DISTANCE = {"3-qubit": "3 against X only (1 as a quantum code)", "Shor": "3", "Steane": "3"}


def run(seed, scale):
    library = {"3-qubit": codes.three_qubit_code(), "Shor": codes.shor_code(), "Steane": codes.steane_code()}
    rows = []
    for arm_index, (label, code_name, stim_noise, prediction, _) in enumerate(ARMS):
        started = time.time()
        for p_index, p in enumerate(P_VALUES):
            expected = prediction(p)
            wanted = min(MAX_SHOTS, max(MIN_SHOTS, math.ceil(TARGET_FAILURES / expected)))
            shots = max(1, int(wanted * scale))
            count = stim_tools.sample_logical_failures(library[code_name], stim_noise, p, shots,
                                                       seed=seed * 1000 + 100 * arm_index + p_index)
            rows.append({"arm": label, "code": code_name, "stim_noise": stim_noise, "distance": DISTANCE[code_name],
                         "p": p, "shots": shots, "count": count, "expected": expected,
                         "below_target": shots * expected < TARGET_FAILURES,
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
    top.plot(dense, dense, color=plotting.MUTED, linewidth=1.5, zorder=1)
    top.text(dense[100], dense[100] * 1.18, "no code: fails with probability p", rotation=45, rotation_mode="anchor",
             transform_rotates_text=True, ha="left", va="bottom", fontsize=8.5, color=plotting.MUTED)

    def z_of(r):
        return (r["rate"] - r["expected"]) * math.sqrt(r["shots"] / (r["expected"] * (1 - r["expected"])))

    handles = []
    for i, (label, _, _, prediction, colour_index) in enumerate(ARMS):
        colour = plotting.SERIES[colour_index]
        points = [r for r in rows if r["arm"] == label]
        p = np.array([r["p"] for r in points])
        rate = np.array([r["rate"] for r in points])
        low = np.array([r["wilson_low"] for r in points])
        high = np.array([r["wilson_high"] for r in points])
        top.plot(dense, [prediction(x) for x in dense], color=colour, linewidth=plotting.LINE_WIDTH,
                 solid_capstyle="round", zorder=2)
        top.errorbar(p, rate, yerr=[rate - low, high - rate], linestyle="none", color=colour, elinewidth=1.2,
                     zorder=3, **plotting.MARKER)
        dodge = 1 + 0.035 * (i - (len(ARMS) - 1) / 2)
        bottom.plot(p * dodge, [z_of(r) for r in points], linestyle="none", color=colour, zorder=3, **plotting.MARKER)
        handles.append(Line2D([], [], color=colour, linewidth=plotting.LINE_WIDTH, label=label, **plotting.MARKER))
    for ax in (top, bottom):
        plotting.style_axes(ax)
        ax.set_xscale("log")
    top.set_yscale("log")
    top.set_ylabel("Logical error rate per shot")
    top.legend(handles=handles, loc="lower right", frameon=False, fontsize=8.5, labelcolor=plotting.TEXT_SECONDARY,
               title="line: exact prediction\ndot: Stim samples, our decoder", title_fontsize=8.5, alignment="left")
    top.get_legend().get_title().set_color(plotting.MUTED)
    bottom.axhspan(-1.96, 1.96, color=plotting.MUTED, alpha=0.12, linewidth=0, zorder=1)
    bottom.axhline(0, color=plotting.AXIS, linewidth=1, zorder=1)
    z_limit = max(4.0, max(abs(z_of(r)) for r in rows) + 0.6)
    bottom.set_ylim(-z_limit, z_limit)
    bottom.set_ylabel("Simulation minus prediction\n(standard errors)")
    bottom.set_xlabel("Physical error probability p per qubit (code capacity)")
    bottom.set_xlim(min(P_VALUES) / 1.4, max(P_VALUES) * 1.4)
    bottom.xaxis.set_major_locator(FixedLocator([0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2]))
    bottom.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}"))
    bottom.xaxis.set_minor_formatter(NullFormatter())
    bottom.annotate("about 95% of points should fall in the shaded band", xy=(0, 1), xycoords="axes fraction",
                    xytext=(6, -6), textcoords="offset points", ha="left", va="top", fontsize=8.5,
                    color=plotting.MUTED)
    summary = info["summary"]
    fig.suptitle("Three codes sampled with Stim, decoded with the lookup table", x=0.015, ha="left",
                 fontsize=12.5, color=plotting.TEXT, fontweight="bold")
    fig.supxlabel(
        f"{summary['points']} points, {summary['total_shots']:.2e} shots in total, seed {info['seed']}. "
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
            seeding="Stim sampler seed = seed * 1000 + 100 * arm_index + p_index",
            sampler="stim (compile_sampler); noise X_ERROR or DEPOLARIZE1 applied once to every code qubit",
            noise_model="code capacity; noiseless encoding and measurements; one round",
            decoder="minimum-weight lookup table over all Pauli errors (qec.codes.StabilizerCode)",
            metric="logical error rate per shot (any logical error)",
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
        rows, ["arm", "p", "shots", "count", "rate", "wilson_low", "wilson_high", "expected", "p_value",
               "inside_wilson", "below_target"],
        formats={"rate": "{:.4e}", "wilson_low": "{:.4e}", "wilson_high": "{:.4e}", "expected": "{:.4e}",
                 "p_value": "{:.3f}"}))
    print(json.dumps(info["summary"], indent=2))
    print(f"git commit {info['git_commit']} (dirty: {info['git_dirty']}), versions {info['versions']}")


if __name__ == "__main__":
    main()
