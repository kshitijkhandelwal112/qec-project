"""Phase 1 experiment: Monte Carlo block error rate of classical codes vs exact formulas.

Everything in this block was fixed BEFORE the first real run.

  Codes      repetition n = 3, 5, 7 (distance n) and Hamming(7,4) (distance 3)
  Noise      binary symmetric channel: every transmitted bit flips independently
             with probability p. One transmission per shot; there are no
             measurement rounds in this classical setting.
  Decoder    minimum-weight syndrome decoding from a lookup table. For the odd
             repetition codes this is the same as majority vote (tested exhaustively).
  Metric     block error rate PER SHOT: the fraction of transmitted codewords
             that are decoded to a different codeword.
  p values   0.01, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5
  Shots      set in advance from the formula, never from the data: enough for
             about 1000 expected failures, but at least 1e6 and at most 2e7.
             Points that cannot reach 1000 expected failures within 2e7 shots are
             flagged "below target".
  Formula    repetition: P(at least (n+1)/2 of n bits flip); Hamming: P(at least 2 of 7 flip)
  Agreement  a point DISAGREES if its exact two-sided binomial p-value is below
             0.01 / (number of points) (Bonferroni). Verdict PASS = no point disagrees.
  Reported   95% Wilson interval for every point, and how many of those intervals
             miss the formula (about 5% of points are expected to miss by chance).

Usage:
  python scripts/phase1_classical_mc.py               # run, save results, draw the figure
  python scripts/phase1_classical_mc.py --plot-only   # redraw the figure from the saved CSV

Follow-up runs (added after the first real run, see logs/experiment_log.md):
  --tag NAME        write to phase1_classical_mc_NAME.* instead of overwriting the main result
  --recheck CSV     only rerun the points whose 95% interval missed the formula in CSV
"""

import argparse
import csv
import json
import math
import time
from pathlib import Path

import numpy as np

from qec import classical, plotting, provenance, stats

NAME = "phase1_classical_mc"
SEED = 20261111
P_VALUES = (0.01, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5)
TARGET_FAILURES = 1000
MIN_SHOTS = 1_000_000
MAX_SHOTS = 20_000_000
FAMILY_ALPHA = 0.01
CONFIDENCE = 0.95

FORMULAS = {
    "repetition n=3": lambda p: classical.repetition_failure_probability(3, p),
    "repetition n=5": lambda p: classical.repetition_failure_probability(5, p),
    "repetition n=7": lambda p: classical.repetition_failure_probability(7, p),
    "Hamming(7,4)": classical.hamming_7_4_failure_probability,
}
INT_COLUMNS = ("n", "k", "d", "shots", "failures")
FLOAT_COLUMNS = ("p", "rate", "wilson_low", "wilson_high", "formula", "expected_failures", "p_value")
BOOL_COLUMNS = ("inside_wilson", "below_target", "disagrees")
COLUMNS = ("code",) + INT_COLUMNS[:3] + ("p", "shots", "failures", "rate", "wilson_low", "wilson_high",
                                         "formula", "expected_failures", "p_value") + BOOL_COLUMNS


def planned_shots(expected_rate, scale):
    wanted = math.ceil(TARGET_FAILURES / expected_rate)
    return max(1, int(min(MAX_SHOTS, max(MIN_SHOTS, wanted)) * scale))


def run(seed, scale, only=None):
    """Simulate every (code, p) point, or just the points listed in `only`."""
    codes = [classical.repetition_code(3), classical.repetition_code(5),
             classical.repetition_code(7), classical.hamming_7_4()]
    selected = [(code.name, p) for code in codes for p in P_VALUES
                if only is None or (code.name, p) in only]
    threshold = FAMILY_ALPHA / len(selected)
    rows = []
    for code_index, code in enumerate(codes):
        started = time.time()
        for p_index, p in enumerate(P_VALUES):
            if (code.name, p) not in selected:
                continue
            formula = FORMULAS[code.name](p)
            shots = planned_shots(formula, scale)
            rng = np.random.default_rng([seed, code_index, p_index])
            failures = classical.count_block_errors(code, p, shots, rng)
            low, high = stats.wilson_interval(failures, shots, CONFIDENCE)
            p_value = stats.binomial_two_sided_p_value(failures, shots, formula)
            rows.append({
                "code": code.name, "n": code.n, "k": code.k, "d": code.distance(), "p": p,
                "shots": shots, "failures": failures, "rate": failures / shots,
                "wilson_low": low, "wilson_high": high, "formula": formula,
                "expected_failures": shots * formula, "p_value": p_value,
                "inside_wilson": low <= formula <= high,
                "below_target": shots * formula < TARGET_FAILURES,
                "disagrees": p_value < threshold,
            })
        print(f"  {code.name}: done in {time.time() - started:.1f} s", flush=True)
    return rows


def summarise(rows):
    n_points = len(rows)
    misses = sum(not r["inside_wilson"] for r in rows)
    disagreements = sum(r["disagrees"] for r in rows)
    return {
        "points": n_points,
        "total_shots": sum(r["shots"] for r in rows),
        "bonferroni_p_value_threshold": FAMILY_ALPHA / n_points,
        "points_that_disagree": disagreements,
        "smallest_p_value": min(r["p_value"] for r in rows),
        "wilson_intervals_missing_formula": misses,
        "wilson_misses_expected_by_chance": (1 - CONFIDENCE) * n_points,
        "chance_of_at_least_this_many_misses": stats.binomial_tail(misses, n_points, 1 - CONFIDENCE),
        "points_below_target_failures": sum(r["below_target"] for r in rows),
        "verdict": "PASS" if disagreements == 0 else "FAIL",
    }


def write_results(rows, summary, seed, scale, results_dir, name, recheck_of=None):
    results_dir.mkdir(parents=True, exist_ok=True)
    with open(results_dir / f"{name}.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    info = provenance.run_metadata(
        experiment=name,
        recheck_of=recheck_of,
        seed=seed,
        seeding="numpy.random.default_rng([seed, code_index, p_index]) for each point",
        noise_model="binary symmetric channel: each transmitted bit flips independently with probability p",
        decoder="minimum-weight syndrome lookup table (equals majority vote for odd repetition codes)",
        metric="block error rate per shot (one shot = one transmitted codeword)",
        rounds="not applicable: one transmission per shot, no measurement rounds",
        interval=f"Wilson, {CONFIDENCE:.0%}",
        p_values=list(P_VALUES),
        shots_rule=f"ceil({TARGET_FAILURES} / formula), clamped to [{MIN_SHOTS}, {MAX_SHOTS}], times shots_scale",
        shots_scale=scale,
        agreement_rule=f"a point disagrees if the exact two-sided binomial p-value < {FAMILY_ALPHA} / points",
        summary=summary,
    )
    with open(results_dir / f"{name}.json", "w") as handle:
        json.dump(info, handle, indent=2)
        handle.write("\n")
    return info


def read_results(results_dir, name):
    with open(results_dir / f"{name}.csv", newline="") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        for column in INT_COLUMNS:
            row[column] = int(row[column])
        for column in FLOAT_COLUMNS:
            row[column] = float(row[column])
        for column in BOOL_COLUMNS:
            row[column] = row[column] == "True"
    with open(results_dir / f"{name}.json") as handle:
        info = json.load(handle)
    return rows, info


def print_table(rows):
    print("| code | d | p | shots | failures | rate | 95% Wilson interval | formula | p-value | notes |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        notes = []
        if r["below_target"]:
            notes.append(f"below target ({r['expected_failures']:.0f} expected failures)")
        if not r["inside_wilson"]:
            notes.append("formula outside 95% interval")
        if r["disagrees"]:
            notes.append("DISAGREES")
        print(f"| {r['code']} | {r['d']} | {r['p']} | {r['shots']} | {r['failures']} | {r['rate']:.4e} | "
              f"[{r['wilson_low']:.4e}, {r['wilson_high']:.4e}] | {r['formula']:.4e} | "
              f"{r['p_value']:.3f} | {'; '.join(notes)} |")


def plot(rows, info, figure_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter

    fig, (top, bottom) = plt.subplots(
        2, 1, figsize=(8, 8.6), sharex=True, height_ratios=[3, 1.4], layout="constrained")
    fig.set_facecolor(plotting.SURFACE)
    all_codes = list(FORMULAS)  # fixed order, so a code keeps its colour in every figure
    code_names = [name for name in all_codes if any(r["code"] == name for r in rows)]
    dense_p = np.geomspace(min(P_VALUES), max(P_VALUES), 200)
    largest_z = 0.0
    handles = []
    for name in code_names:
        i = all_codes.index(name)
        color = plotting.SERIES[i]
        series = [r for r in rows if r["code"] == name]
        p = np.array([r["p"] for r in series])
        rate = np.array([r["rate"] for r in series])
        low = np.array([r["wilson_low"] for r in series])
        high = np.array([r["wilson_high"] for r in series])
        formula = np.array([r["formula"] for r in series])
        shots = np.array([r["shots"] for r in series])
        seen = rate > 0

        # Top panel: exact formula as a line, simulation as dots with 95% intervals.
        top.plot(dense_p, [FORMULAS[name](x) for x in dense_p], color=color,
                 linewidth=plotting.LINE_WIDTH, solid_capstyle="round", zorder=2)
        top.errorbar(p[seen], rate[seen], yerr=[rate[seen] - low[seen], high[seen] - rate[seen]],
                     linestyle="none", color=color, elinewidth=1.2, zorder=3, **plotting.MARKER)
        if (~seen).any():  # zero failures cannot be drawn on a log axis: show the upper limit
            top.plot(p[~seen], high[~seen], linestyle="none", color=color, zorder=3,
                     **{**plotting.MARKER, "marker": "v"})
        top.annotate(name, xy=(p[0], formula[0]), xytext=(-9, 0), textcoords="offset points",
                     ha="right", va="center", fontsize=9, color=plotting.TEXT_SECONDARY)
        handles.append(Line2D([], [], color=color, linewidth=plotting.LINE_WIDTH, label=name, **plotting.MARKER))

        # Bottom panel: (simulation - formula) in units of the standard error.
        z = (rate - formula) * np.sqrt(shots / (formula * (1 - formula)))
        largest_z = max(largest_z, float(np.abs(z).max()))
        dodge = 1 + 0.045 * (i - (len(all_codes) - 1) / 2)  # side-by-side instead of on top of each other
        bottom.plot(p * dodge, z, linestyle="none", color=color, zorder=3, **plotting.MARKER)

    for ax in (top, bottom):
        plotting.style_axes(ax)
        ax.set_xscale("log")
    top.set_yscale("log")
    top.set_ylabel("Block error rate per shot")
    top.legend(handles=handles, loc="lower right", frameon=False, fontsize=9,
               labelcolor=plotting.TEXT_SECONDARY, title="line: exact formula\ndot: simulation, bar: 95% interval",
               title_fontsize=8.5, alignment="left")
    top.get_legend().get_title().set_color(plotting.MUTED)

    z_limit = max(4.0, largest_z + 0.6)
    bottom.axhspan(-1.96, 1.96, color=plotting.MUTED, alpha=0.12, linewidth=0, zorder=1)
    bottom.axhline(0, color=plotting.AXIS, linewidth=1, zorder=1)
    bottom.set_ylim(-z_limit, z_limit)
    bottom.set_ylabel("Simulation minus formula\n(standard errors)")
    bottom.set_xlabel("Bit-flip probability p")
    bottom.annotate("about 95% of points should fall in the shaded band", xy=(0, 1), xycoords="axes fraction",
                    xytext=(6, -6), textcoords="offset points", ha="left", va="top",
                    fontsize=8.5, color=plotting.MUTED)
    bottom.set_xlim(min(P_VALUES) / 2.6, max(P_VALUES) * 1.25)
    bottom.xaxis.set_major_locator(FixedLocator([0.01, 0.02, 0.05, 0.1, 0.2, 0.5]))
    bottom.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}"))
    bottom.xaxis.set_minor_formatter(NullFormatter())

    summary = info["summary"]
    fig.suptitle("Classical codes on a bit-flip channel: simulation vs exact formulas",
                 x=0.012, ha="left", fontsize=12.5, color=plotting.TEXT, fontweight="bold")
    top.set_title(
        f"{summary['points']} points, {summary['total_shots']:.2e} simulated shots in total, seed {info['seed']}. "
        f"Agreement test: {summary['verdict']} ({summary['points_that_disagree']} points disagree).\n"
        f"{summary['wilson_intervals_missing_formula']} of {summary['points']} 95% intervals miss the formula "
        f"(about {summary['wilson_misses_expected_by_chance']:.1f} expected by chance).",
        loc="left", fontsize=9, color=plotting.TEXT_SECONDARY)
    figure_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure_path, dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--shots-scale", type=float, default=1.0,
                        help="multiply every shot count (use a small value only for smoke tests)")
    parser.add_argument("--results-dir", type=Path, default=provenance.REPO_ROOT / "results")
    parser.add_argument("--figures-dir", type=Path, default=provenance.REPO_ROOT / "figures")
    parser.add_argument("--plot-only", action="store_true", help="redraw the figure from the saved results")
    parser.add_argument("--tag", default="", help="suffix for the output file names")
    parser.add_argument("--recheck", type=Path, default=None,
                        help="results CSV of an earlier run: rerun only its points whose 95%% interval missed")
    args = parser.parse_args()
    name = f"{NAME}_{args.tag}" if args.tag else NAME

    if not args.plot_only:
        if provenance.git_is_dirty():
            print("WARNING: the code has uncommitted changes, so the recorded git commit "
                  "does not fully describe this run.")
        only = None
        if args.recheck is not None:
            with open(args.recheck, newline="") as handle:
                only = {(row["code"], float(row["p"])) for row in csv.DictReader(handle)
                        if row["inside_wilson"] == "False"}
        rows = run(args.seed, args.shots_scale, only)
        recheck_of = args.recheck.name if args.recheck is not None else None
        write_results(rows, summarise(rows), args.seed, args.shots_scale, args.results_dir, name, recheck_of)
    rows, info = read_results(args.results_dir, name)
    plot(rows, info, args.figures_dir / f"{name}.png")
    print_table(rows)
    print(json.dumps(info["summary"], indent=2))
    print(f"git commit {info['git_commit']} (dirty: {info['git_dirty']}), versions {info['versions']}")


if __name__ == "__main__":
    main()
