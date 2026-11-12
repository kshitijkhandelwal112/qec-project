"""Phase 8 experiment A: three decoders (and the full lookup table) on the same sampled errors.

Everything in this block was fixed BEFORE the first real run.

  Code       rotated surface code, distance 3 (9 data qubits) and distance 5 (25).
  Noise      code capacity: every data qubit gets one error, once; the checks are
             read perfectly; one round.
               bit flip       X with probability p
               depolarizing   X, Y, Z with probability p/3 each
  Sampler    the project's own (qec.noise.sample_codes, NumPy). No Stim here.
  Decoders   lookup       one lightest correction per syndrome, X errors and Z errors
                          decoded separately (decoders.LookupDecoder)
             MWPM         PyMatching from the check matrix, every qubit the same
                          weight, X and Z separately (decoders.MatchingDecoder)
             union-find   our own simple union-find, X and Z separately
                          (decoders.UnionFindDecoder)
             full lookup  lightest Pauli error with Y counted once: the table of
                          Phase 4 (surface.stabilizer_code); distance 3 only
  Arms       A  distance 3, bit flip:       lookup, MWPM, union-find
             B  distance 3, depolarizing:   full lookup, lookup, MWPM, union-find
             C  distance 5, bit flip:       lookup, MWPM, union-find
  Same samples
             Within an arm, at each p, ONE set of sampled errors is given to every
             decoder, and every decoder is called on every shot.
  p values   arms A, B: 0.001 0.002 0.005 0.01 0.02 0.05 0.1 0.2 0.3
             arm C:     0.01 0.02 0.05 0.1 0.2 0.3
  Metric     logical error rate PER SHOT: after the correction a logical operator is
             flipped (bit flip: logical Z's value; depolarizing: logical X or Z or both).
  Predictions
             exact: sum over w of N_w a^w b^(n-w), with a = p, b = 1 - p for bit flips
             and a = p/3, b = 1 - p for depolarizing noise. N_w = number of error
             patterns of weight w on which that decoder fails, from a list of all
             patterns (pinned in tests/test_decoders.py), written below as numbers.
             Derived by hand: N_2 = 18 (one letter) and N_2 = 144 (separate
             decoding of Pauli errors); see docs/study/phase8.md.
  Predicted exactly
             lookup and MWPM give the same verdict on every single shot: both pick a
             lightest correction, and for this code two lightest corrections never
             differ by a logical operator.
  What is independent of what
             The N_w come from the same decoders that are run here. So agreement
             with the predictions checks the sampling and the bookkeeping, not the
             decoders. The decoders themselves are checked in the tests. The
             comparison BETWEEN decoders on the same samples is the result.
  Shots      per arm and p: ceil(1000 / smallest prediction among the arm's
             decoders), at least 1e6, at most 1e8.
  Agreement  ten series (arm and decoder). In each, a point DISAGREES if its exact
             two-sided binomial p-value is below (0.01 / 10) / (number of p values).
             Verdict PASS = no point disagrees AND the MWPM verdict differs from the
             lookup verdict on 0 shots.
  Follow-up  per series: replicate once with seed + 1 if the chance of the observed
             number of 95% Wilson-interval misses is below 1%. With ten series a
             false alarm somewhere has a chance of up to 10%.
  Seed       20261112; arm number a, p index j uses default_rng([seed, 8, a, j])

This is a simulation of a mathematical model, not a hardware measurement.

Usage:
  python scripts/phase8_decoders.py               # about 1 minute
  python scripts/phase8_decoders.py --plot-only   # redraw from the saved CSV
"""

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np

from qec import decoders, experiment, noise, plotting, provenance, surface

NAME = "phase8_decoders"
SEED = 20261112
TARGET_FAILURES = 1000
MIN_SHOTS, MAX_SHOTS = 1_000_000, 100_000_000
BATCH = 500_000
P_LONG = (0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3)
P_SHORT = (0.01, 0.02, 0.05, 0.1, 0.2, 0.3)

# Failing error patterns by weight (X errors for the bit-flip lists, Pauli errors for the others).
LOOKUP_D3 = (0, 0, 18, 56, 57, 69, 28, 18, 9, 1)
UNION_FIND_D3 = (0, 0, 21, 49, 63, 63, 35, 15, 9, 1)
FULL_PAULI_D3 = (0, 0, 132, 1592, 7692, 23424, 46716, 58104, 43380, 15568)
SEPARATE_PAULI_D3 = (0, 0, 144, 1576, 7704, 23424, 46656, 58152, 43416, 15536)
UNION_FIND_PAULI_D3 = (0, 0, 153, 1581, 7713, 23373, 46611, 58239, 43443, 15495)
LOOKUP_D5 = (0, 0, 0, 292, 4333, 25814, 88170, 254740, 539644, 1042924, 1591492, 2240902, 2549751, 2650549,
             2216498, 1677268, 1000051, 541931, 225960, 88930, 27316, 8317, 2008, 300, 25, 1)
UNION_FIND_D5 = (0, 0, 0, 473, 5103, 25562, 90331, 246886, 545002, 1029650, 1610374, 2233522, 2567729, 2632571,
                 2223878, 1658386, 1013325, 536573, 233814, 86769, 27568, 7547, 1827, 300, 25, 1)

# (arm, distance, noise, p values, [(decoder, failing counts)])
ARMS = [
    ("A", 3, "bit flip", P_LONG, [("lookup", LOOKUP_D3), ("MWPM", LOOKUP_D3), ("union-find", UNION_FIND_D3)]),
    ("B", 3, "depolarizing", P_LONG, [("full lookup", FULL_PAULI_D3), ("lookup", SEPARATE_PAULI_D3),
                                      ("MWPM", SEPARATE_PAULI_D3), ("union-find", UNION_FIND_PAULI_D3)]),
    ("C", 5, "bit flip", P_SHORT, [("lookup", LOOKUP_D5), ("MWPM", LOOKUP_D5), ("union-find", UNION_FIND_D5)]),
]
N_SERIES = sum(len(series) for _, _, _, _, series in ARMS)
MAKERS = {"lookup": decoders.LookupDecoder, "MWPM": decoders.MatchingDecoder, "union-find": decoders.UnionFindDecoder}


def predict(counts, noise_name, p):
    n = len(counts) - 1
    hit = p if noise_name == "bit flip" else p / 3
    return math.fsum(count * hit**w * (1 - p) ** (n - w) for w, count in enumerate(counts))


def run(seed, scale):
    rows = []
    for arm_index, (arm, distance, noise_name, p_values, series) in enumerate(ARMS):
        started = time.time()
        x_problem, z_problem = decoders.surface_problems(distance)
        x_decoders = {name: MAKERS[name](x_problem) for name, _ in series if name in MAKERS}
        z_decoders = {name: MAKERS[name](z_problem) for name in x_decoders} if noise_name == "depolarizing" else {}
        full = surface.stabilizer_code(3) if any(name == "full lookup" for name, _ in series) else None
        for p_index, p in enumerate(p_values):
            expected = {name: predict(counts, noise_name, p) for name, counts in series}
            wanted = math.ceil(TARGET_FAILURES / min(expected.values()))
            shots = max(1, int(min(MAX_SHOTS, max(MIN_SHOTS, wanted)) * scale))
            rng = np.random.default_rng([seed, 8, arm_index, p_index])
            channel = noise.bit_flip(p) if noise_name == "bit flip" else noise.depolarizing(p)
            failed = {name: 0 for name, _ in series}
            differs = {name: 0 for name, _ in series}        # shots judged differently from the lookup
            remaining = shots
            while remaining > 0:
                batch = min(BATCH, remaining)
                sampled = noise.sample_codes(channel, (batch, x_problem.n), rng)
                verdict = {}
                for name, _ in series:
                    if name == "full lookup":
                        verdict[name] = full.failures(sampled).astype(bool)
                    elif noise_name == "bit flip":      # the sampled codes are 0 or 1: the X pattern itself
                        verdict[name] = decoders.failures(x_problem, x_decoders[name], sampled)
                    else:
                        verdict[name] = decoders.pauli_failures(x_problem, z_problem, x_decoders[name],
                                                                z_decoders[name], sampled)
                for name in verdict:
                    failed[name] += int(verdict[name].sum())
                    differs[name] += int((verdict[name] != verdict["lookup"]).sum())
                remaining -= batch
            for name, _ in series:
                rows.append({"arm": arm, "distance": distance, "noise": noise_name, "decoder": name, "p": p,
                             "shots": shots, "count": failed[name], "expected": expected[name],
                             "below_target": shots * expected[name] < TARGET_FAILURES,
                             "shots_judged_differently_from_lookup": differs[name],
                             **experiment.evaluate_point(failed[name], shots, expected[name])})
        print(f"  arm {arm} (distance {distance}, {noise_name}): {time.time() - started:.0f} s", flush=True)
    return rows


def summarise(rows):
    series = {}
    for arm, _, _, _, members in ARMS:
        for name, _ in members:
            chosen = [r for r in rows if r["arm"] == arm and r["decoder"] == name]
            series[f"{arm}: {name}"] = experiment.summarise(chosen, family_alpha=0.01 / N_SERIES)
    mwpm_differs = sum(r["shots_judged_differently_from_lookup"] for r in rows if r["decoder"] == "MWPM")
    samples = {(r["arm"], r["p"]): r["shots"] for r in rows}
    random_points = sum(s["points_with_random_outcome"] for s in series.values())
    misses = sum(s["wilson_intervals_missing_expected"] for s in series.values())
    return {
        "points": len(rows),
        "series": len(series),
        "sampled_errors": sum(samples.values()),
        "decoder_verdicts": sum(r["shots"] for r in rows),
        "points_that_disagree": sum(s["points_that_disagree"] for s in series.values()),
        "smallest_p_value": min(s["smallest_p_value"] for s in series.values()),
        "points_with_random_outcome": random_points,
        "wilson_intervals_missing_expected": misses,
        "wilson_misses_expected_by_chance": 0.05 * random_points,
        "mwpm_shots_judged_differently_from_lookup": mwpm_differs,
        "points_below_target": sum(r["below_target"] for r in rows),
        "follow_up_required": any(s["follow_up_required"] for s in series.values()),
        "verdict": "PASS" if mwpm_differs == 0 and all(s["verdict"] == "PASS" for s in series.values()) else "FAIL",
        "per_series": series,
    }


# decoder -> (colour index, marker settings); MWPM is drawn as a ring around the lookup's dot
STYLE = {
    "lookup": (0, dict(plotting.MARKER)),
    "MWPM": (1, dict(marker="o", markersize=11, markerfacecolor="none", markeredgewidth=1.8)),
    "union-find": (2, dict(plotting.MARKER, marker="s")),
    "full lookup": (3, dict(plotting.MARKER, marker="D", markersize=6.5)),
}
LEGEND = {
    "lookup": "lookup, one letter at a time",
    "MWPM": "MWPM (PyMatching): ring; same prediction as the lookup",
    "union-find": "union-find (ours)",
    "full lookup": "full lookup, Y counted once (distance 3 only)",
}


def plot(rows, info, figure_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import FuncFormatter, NullFormatter

    fig, axes = plt.subplots(2, 3, figsize=(13.6, 7.9), sharex="col", height_ratios=[3, 1.3], layout="constrained")
    fig.get_layout_engine().set(rect=(0, 0.15, 1, 0.745))    # (left, bottom, width, height)
    fig.set_facecolor(plotting.SURFACE)

    def z_of(r):
        return (r["rate"] - r["expected"]) * math.sqrt(r["shots"] / (r["expected"] * (1 - r["expected"])))

    z_limit = max(4.5, max(abs(z_of(r)) for r in rows) + 1.3)
    for column, (arm, distance, noise_name, p_values, series) in enumerate(ARMS):
        top, bottom = axes[0, column], axes[1, column]
        dense = np.geomspace(min(p_values), max(p_values), 200)
        top.plot(dense, dense, color=plotting.MUTED, linewidth=1.5, zorder=1)
        if column == 0:
            top.text(dense[70], dense[70] * 1.25, "no code: fails with probability p", rotation=31,
                     rotation_mode="anchor", ha="left", va="bottom", fontsize=8.5, color=plotting.MUTED)
        for name, counts in series:
            colour_index, marker = STYLE[name]
            colour = plotting.SERIES[colour_index]
            points = [r for r in rows if r["arm"] == arm and r["decoder"] == name]
            p = np.array([r["p"] for r in points])
            rate = np.array([r["rate"] for r in points])
            low = np.array([r["wilson_low"] for r in points])
            high = np.array([r["wilson_high"] for r in points])
            if name != "MWPM":
                top.plot(dense, [predict(counts, noise_name, x) for x in dense], color=colour,
                         linewidth=plotting.LINE_WIDTH, solid_capstyle="round", zorder=2)
            order = 5 if name == "MWPM" else 3
            top.errorbar(p, rate, yerr=[rate - low, high - rate], linestyle="none", color=colour, elinewidth=1.2,
                         zorder=order, **marker)
            bottom.plot(p, [z_of(r) for r in points], linestyle="none", color=colour, zorder=order, **marker)
        for ax in (top, bottom):
            plotting.style_axes(ax)
            ax.set_xscale("log")
        top.set_yscale("log")
        top.set_title(f"distance {distance}, {noise_name} noise", loc="left", fontsize=10.5,
                      color=plotting.TEXT_SECONDARY)
        bottom.axhspan(-1.96, 1.96, color=plotting.MUTED, alpha=0.12, linewidth=0, zorder=1)
        bottom.axhline(0, color=plotting.AXIS, linewidth=1, zorder=1)
        bottom.set_ylim(-z_limit, z_limit)
        bottom.set_xlim(min(p_values) / 1.4, max(p_values) * 1.4)
        bottom.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}"))
        bottom.xaxis.set_minor_formatter(NullFormatter())
        bottom.set_xlabel("Physical error probability p per qubit (code capacity)")
    axes[0, 0].set_ylabel("Logical error rate per shot")
    axes[1, 0].set_ylabel("Simulation minus prediction\n(standard errors)")
    axes[1, 0].annotate("about 95% of points should fall in the shaded band", xy=(0, 1), xycoords="axes fraction",
                        xytext=(6, -6), textcoords="offset points", ha="left", va="top", fontsize=8.5,
                        color=plotting.MUTED)
    handles = [Line2D([], [], color=plotting.SERIES[STYLE[name][0]],
                      linestyle="none" if name == "MWPM" else "-", linewidth=plotting.LINE_WIDTH,
                      label=LEGEND[name], **STYLE[name][1]) for name in ("lookup", "MWPM", "union-find", "full lookup")]
    fig.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.005, 0.092), ncols=4, frameon=False,
               fontsize=9, labelcolor=plotting.TEXT_SECONDARY)
    summary = info["summary"]
    fig.text(0.012, 0.975, "Surface code at code capacity: three decoders on the same sampled errors", ha="left",
             va="top", fontsize=12.5, color=plotting.TEXT, fontweight="bold")
    fig.text(0.012, 0.94, "Lines: exact predictions. Markers: samples (95% intervals are smaller than the markers "
             "at most points).", ha="left", va="top", fontsize=9, color=plotting.TEXT_SECONDARY)
    fig.text(
        0.012, 0.012,
        f"{summary['points']} points in {summary['series']} series, {summary['sampled_errors']:.2e} sampled errors, "
        f"seed {info['seed']}. Agreement test: {summary['verdict']} ({summary['points_that_disagree']} points "
        f"disagree).\n"
        f"{summary['wilson_intervals_missing_expected']} of {summary['points_with_random_outcome']} 95% intervals "
        f"miss the prediction (about {summary['wilson_misses_expected_by_chance']:.1f} expected by chance; series "
        f"that share samples are not independent).\n"
        f"MWPM and the lookup judged {summary['mwpm_shots_judged_differently_from_lookup']} shots differently. "
        f"{summary['points_below_target']} points have fewer than 1000 expected failures.",
        ha="left", va="bottom", fontsize=8.5, color=plotting.TEXT_SECONDARY)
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
            seeding="numpy default_rng([seed, 8, arm_number, p_index]); one sample per arm and p, shared by its decoders",
            code="rotated surface code, distance 3 and 5; one round",
            sampler="qec.noise.sample_codes (NumPy)",
            noise_model="code capacity: bit flip (X with probability p) or depolarizing (X, Y, Z with p/3 each); "
                        "perfect checks",
            decoders="lookup per letter (ours), MWPM (PyMatching, uniform weights), union-find (ours), "
                     "full Pauli lookup (ours, distance 3)",
            metric="logical error rate per shot",
            interval="Wilson, 95%",
            shots_scale=args.shots_scale,
            shots_rule=f"ceil({TARGET_FAILURES} / smallest prediction in the arm) clamped to [{MIN_SHOTS}, {MAX_SHOTS}]",
            agreement_rule=f"per series: exact two-sided binomial p-value < (0.01 / {N_SERIES}) / points in the series; "
                           "and MWPM must judge every shot like the lookup",
            follow_up_rule="per series: replicate with seed + 1 if the chance of the observed number of 95% misses "
                           "is below 1%",
            seconds=round(time.time() - started, 1),
            summary=summarise(rows),
        )
        experiment.write_results(name, rows, info, args.results_dir)
    rows, info = experiment.read_results(name, args.results_dir)
    plot(rows, info, args.figures_dir / f"{name}.png")
    print(experiment.markdown_table(
        rows, ["arm", "distance", "noise", "decoder", "p", "shots", "count", "rate", "wilson_low", "wilson_high",
               "expected", "p_value", "inside_wilson", "shots_judged_differently_from_lookup"],
        formats={"rate": "{:.4e}", "wilson_low": "{:.4e}", "wilson_high": "{:.4e}", "expected": "{:.4e}",
                 "p_value": "{:.3f}"}))
    summary = dict(info["summary"])
    per_series = summary.pop("per_series")
    print(json.dumps(summary, indent=2))
    for label, entry in per_series.items():
        print(f"  {label}: {entry['verdict']}, smallest p-value {entry['smallest_p_value']:.3g}, "
              f"{entry['wilson_intervals_missing_expected']} of {entry['points_with_random_outcome']} intervals miss, "
              f"follow-up {entry['follow_up_required']}")
    print(f"git commit {info['git_commit']} (dirty: {info['git_dirty']}), versions {info['versions']}")


if __name__ == "__main__":
    main()
