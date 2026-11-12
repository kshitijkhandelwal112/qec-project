"""Phase 7 experiment: how often does a detector fire? Stim's four noise settings, one at a time.

Everything in this block was fixed BEFORE the first real run.

  Circuits   Stim's "surface_code:rotated_memory_z", distance 3 and 5, 3 rounds
             (qec.surface.memory_circuit). No decoder: this run is about detection
             events, not about logical errors.
  Arms       five noise settings, each at p = 0.001 and p = 0.01:
               data     before_round_data_depolarization = p, the other three 0
               measure  before_measure_flip_probability = p, the other three 0
               reset    after_reset_flip_probability = p, the other three 0
               gates    after_clifford_depolarization = p, the other three 0
               all      all four = p (the circuit-level model planned for Phase 9)
  Points     In every circuit, one detector for each existing combination of time
             slice (0, 1, 2, 3), check type (X, Z) and check weight (2, 4): the
             first such detector in Stim's order. That is 12 detectors per circuit
             and 5 x 2 x 2 x 12 = 240 points. Every point gets its own sample with
             its own seed, so the points are independent of each other.
  Metric     detection fraction PER SHOT of that one detector:
             shots in which it fired / shots.
  Predictions
             odd(q, n) = (1 - (1 - 2q)^n) / 2 is the chance that an odd number of
             n independent events of probability q happen. For a check of weight
             w in time slice t (0 = first round, 3 = from the final data read-out):
                          t = 0            t = 1, 2      t = 3
               data       odd(2p/3, w)     odd(2p/3, w)  0
               measure    p                odd(p, 2)     odd(p, w + 1)
               reset      odd(p, w + 1)    odd(p, 2)     p
             Derived by hand from the printed circuit (docs/study/phase7.md).
             gates, all: no hand formula. The prediction is the exact enumeration
             of every single error, qec.surface.detection_probabilities, computed
             at run time (an exception to decision D4.6; see D7.7).
  What is independent of what
             The samples come from Stim's random noise sampling. The first three
             predictions are formulas. The last two use Stim only to follow one
             fixed error at a time through the circuit, and our own rule to
             combine them; they use neither Stim's random sampling nor Stim's own
             error analysis. (The tests show that the enumeration equals the
             formulas, and equals Stim's error analysis.)
  Shots      ceil(1000 / prediction), at least 1e5 and at most 2e6 per point;
             1e5 where the prediction is 0 (there the count must be exactly 0).
  Agreement  a point DISAGREES if its exact two-sided binomial p-value is below
             0.01 / 240 (Bonferroni). Verdict PASS = no point disagrees.
  Follow-up  replicate once with seed + 1 if the chance of the observed number of
             95% Wilson-interval misses is below 1% (rule in qec.experiment).
  Seed       20261112; point number i (0 .. 239) uses Stim seed = seed * 100000 + 70000 + i

This is a simulation of a mathematical model, not a hardware measurement.

Usage:
  python scripts/phase7_detection_rates.py               # about 1 to 2 minutes
  python scripts/phase7_detection_rates.py --plot-only   # redraw from the saved CSV
"""

import argparse
import json
import math
import time
from pathlib import Path

from qec import experiment, plotting, provenance, surface

NAME = "phase7_detection_rates"
SEED = 20261112
DISTANCES = (3, 5)
ROUNDS = 3
P_VALUES = (0.001, 0.01)
TARGET_EVENTS = 1000
MIN_SHOTS, MAX_SHOTS = 100_000, 2_000_000


def odd(q, n):
    return (1 - (1 - 2 * q) ** n) / 2


def data_formula(p, weight, t):
    return 0.0 if t == ROUNDS else odd(2 * p / 3, weight)


def measure_formula(p, weight, t):
    return p if t == 0 else odd(p, weight + 1) if t == ROUNDS else odd(p, 2)


def reset_formula(p, weight, t):
    return odd(p, weight + 1) if t == 0 else p if t == ROUNDS else odd(p, 2)


# (short name, label, Stim noise argument or None for all four, hand formula or None)
ARMS = [
    ("data", "data depolarizing only", "before_round_data_depolarization", data_formula),
    ("measure", "measurement flips only", "before_measure_flip_probability", measure_formula),
    ("reset", "reset flips only", "after_reset_flip_probability", reset_formula),
    ("gates", "gate depolarizing only", "after_clifford_depolarization", None),
    ("all", "all four together", None, None),
]


def build_circuit(argument, distance, p):
    if argument is None:
        return surface.memory_circuit(distance, ROUNDS, p=p)
    return surface.memory_circuit(distance, ROUNDS, **{argument: p})


def chosen_detectors(distance, circuit):
    """{(time slice, check type, weight): (detector index, x, y)}: the first detector of each kind."""
    layout = surface.rotated_layout(distance)
    kind = {coordinate: ("X", len(support)) for coordinate, support in layout.x_checks.items()}
    kind.update({coordinate: ("Z", len(support)) for coordinate, support in layout.z_checks.items()})
    first = {}
    for index, (x, y, t) in enumerate(surface.detector_table(circuit)):
        first.setdefault((t, *kind[(x, y)]), (index, x, y))
    return first


def run(seed, scale):
    rows, exact_all = [], []
    for arm, label, argument, formula in ARMS:
        started = time.time()
        for distance in DISTANCES:
            for p in P_VALUES:
                circuit = build_circuit(argument, distance, p)
                enumerated = None if formula else surface.detection_probabilities(circuit)
                if arm == "all":
                    exact_all.append({"distance": distance, "rounds": ROUNDS, "p": p,
                                      "detectors": len(enumerated), "mean": float(enumerated.mean()),
                                      "smallest": float(enumerated.min()), "largest": float(enumerated.max())})
                for (t, check_type, weight), (detector, x, y) in chosen_detectors(distance, circuit).items():
                    expected = formula(p, weight, t) if formula else float(enumerated[detector])
                    wanted = MIN_SHOTS if expected == 0 else math.ceil(TARGET_EVENTS / expected)
                    shots = max(1, int(min(MAX_SHOTS, max(MIN_SHOTS, wanted)) * scale))
                    point_seed = seed * 100_000 + 70_000 + len(rows)
                    count = int(surface.count_detection_events(circuit, shots, point_seed)[detector])
                    rows.append({"arm": arm, "distance": distance, "rounds": ROUNDS, "p": p,
                                 "detector": detector, "x": x, "y": y, "t": t, "check_type": check_type,
                                 "weight": weight, "prediction_from": "formula" if formula else "enumeration",
                                 "stim_seed": point_seed, "shots": shots, "count": count, "expected": expected,
                                 **experiment.evaluate_point(count, shots, expected)})
        print(f"  {label}: {time.time() - started:.0f} s", flush=True)
    return rows, exact_all


def plot(rows, info, figure_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import FuncFormatter, NullFormatter

    fig, (top, bottom) = plt.subplots(2, 1, figsize=(8.2, 8.4), sharex=True, height_ratios=[3, 1.3],
                                      layout="constrained")
    fig.set_facecolor(plotting.SURFACE)
    random_rows = [r for r in rows if 0 < r["expected"] < 1]
    certain_rows = [r for r in rows if r["expected"] == 0]
    low = min(r["expected"] for r in random_rows) / 1.6
    high = max(r["expected"] for r in random_rows) * 1.6
    top.plot([low, high], [low, high], color=plotting.MUTED, linewidth=1.5, zorder=1)
    top.text(low * 2.2, low * 2.2 * 1.5, "sample = prediction", rotation=45, rotation_mode="anchor",
             transform_rotates_text=True, ha="left", va="bottom", fontsize=8.5, color=plotting.MUTED)

    def z_of(r):
        return (r["rate"] - r["expected"]) * math.sqrt(r["shots"] / (r["expected"] * (1 - r["expected"])))

    shapes = {3: "o", 5: "s"}
    handles = []
    for i, (arm, label, _, _) in enumerate(ARMS):
        colour = plotting.SERIES[i]
        for distance, shape in shapes.items():
            marker = dict(plotting.MARKER, marker=shape)
            points = [r for r in random_rows if r["arm"] == arm and r["distance"] == distance]
            expected = [r["expected"] for r in points]
            rate = [r["rate"] for r in points]
            errors = [[r["rate"] - r["wilson_low"] for r in points], [r["wilson_high"] - r["rate"] for r in points]]
            top.errorbar(expected, rate, yerr=errors, linestyle="none", color=colour, elinewidth=1.2, zorder=3,
                         **marker)
            bottom.plot(expected, [z_of(r) for r in points], linestyle="none", color=colour, zorder=3, **marker)
        handles.append(Line2D([], [], linestyle="none", color=colour, label=label, **plotting.MARKER))
    for distance, shape in shapes.items():
        handles.append(Line2D([], [], linestyle="none", color=plotting.MUTED, label=f"distance {distance}",
                              **dict(plotting.MARKER, marker=shape)))
    for ax in (top, bottom):
        plotting.style_axes(ax)
        ax.set_xscale("log")
    top.set_yscale("log")
    top.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}"))
    top.set_ylabel("Sampled detection fraction per shot")
    top.legend(handles=handles, loc="lower right", frameon=False, fontsize=8.5, labelcolor=plotting.TEXT_SECONDARY,
               title="colour: which noise is switched on\nshape: code distance", title_fontsize=8.5,
               alignment="left")
    top.get_legend().get_title().set_color(plotting.MUTED)
    bottom.axhspan(-1.96, 1.96, color=plotting.MUTED, alpha=0.12, linewidth=0, zorder=1)
    bottom.axhline(0, color=plotting.AXIS, linewidth=1, zorder=1)
    z_limit = max(4.5, max(abs(z_of(r)) for r in random_rows) + 1.3)   # room for the note above the points
    bottom.set_ylim(-z_limit, z_limit)
    bottom.set_ylabel("Simulation minus prediction\n(standard errors)")
    bottom.set_xlabel("Predicted probability that the detector fires")
    bottom.set_xlim(low, high)
    bottom.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}"))
    bottom.xaxis.set_minor_formatter(NullFormatter())
    bottom.annotate("about 95% of points should fall in the shaded band", xy=(0, 1), xycoords="axes fraction",
                    xytext=(6, -6), textcoords="offset points", ha="left", va="top", fontsize=8.5,
                    color=plotting.MUTED)
    summary = info["summary"]
    fig.suptitle("How often detectors fire: Stim's samples against the predictions",
                 x=0.015, ha="left", fontsize=12.5, color=plotting.TEXT, fontweight="bold")
    fig.supxlabel(
        f"{summary['points']} detectors (one sample each), distance 3 and 5, 3 rounds, p = 0.001 and 0.01, "
        f"{summary['total_shots']:.2e} shots in total, seed {info['seed']}.\n"
        f"Agreement test: {summary['verdict']} ({summary['points_that_disagree']} points disagree). "
        f"{summary['wilson_intervals_missing_expected']} of {summary['points_with_random_outcome']} 95% intervals "
        f"miss the prediction (about {summary['wilson_misses_expected_by_chance']:.1f} expected by chance).\n"
        f"Not drawn: {len(certain_rows)} detectors predicted never to fire; they fired "
        f"{sum(r['count'] for r in certain_rows)} times in {sum(r['shots'] for r in certain_rows):.1e} shots.",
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
        rows, exact_all = run(args.seed, args.shots_scale)
        summary = experiment.summarise(rows)
        summary["points_below_target"] = sum(0 < r["shots"] * r["expected"] < TARGET_EVENTS for r in rows)
        info = provenance.run_metadata(
            experiment=name,
            seed=args.seed,
            seeding="Stim sampler seed = seed * 100000 + 70000 + point number",
            circuits="stim surface_code:rotated_memory_z",
            distances=list(DISTANCES),
            rounds=ROUNDS,
            p_values=list(P_VALUES),
            sampler="stim (compile_detector_sampler)",
            noise_model="Stim's four noise arguments, one at a time and all together (see the arm column)",
            decoder="none (detection events only, no logical error rate)",
            metric="detection fraction per shot of one chosen detector",
            interval="Wilson, 95%",
            shots_scale=args.shots_scale,
            shots_rule=f"ceil({TARGET_EVENTS} / prediction) clamped to [{MIN_SHOTS}, {MAX_SHOTS}]; "
                       f"{MIN_SHOTS} where the prediction is 0",
            agreement_rule="a point disagrees if its exact two-sided binomial p-value < 0.01 / number of points",
            follow_up_rule="replicate with seed + 1 if the chance of the observed number of 95% misses is below 1%",
            exact_detection_probability_all_four=exact_all,
            seconds=round(time.time() - started, 1),
            summary=summary,
        )
        experiment.write_results(name, rows, info, args.results_dir)
    rows, info = experiment.read_results(name, args.results_dir)
    plot(rows, info, args.figures_dir / f"{name}.png")
    print(experiment.markdown_table(
        rows, ["arm", "distance", "p", "t", "check_type", "weight", "shots", "count", "rate", "expected", "p_value",
               "inside_wilson"],
        formats={"rate": "{:.4e}", "expected": "{:.4e}", "p_value": "{:.3f}"}))
    print(json.dumps(info["exact_detection_probability_all_four"], indent=2))
    print(json.dumps(info["summary"], indent=2))
    print(f"git commit {info['git_commit']} (dirty: {info['git_dirty']}), versions {info['versions']}")


if __name__ == "__main__":
    main()
