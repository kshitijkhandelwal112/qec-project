"""Phase 9 experiment C: where the logical-error curves of different distances cross (the threshold sweep).

Everything in this block was fixed BEFORE the first real run. The p values and windows follow
from the pilot (E9.2) by the rule written in scripts/phase9_pilot.py before the pilot ran; the
pilot's counts are not used here. The estimators are library code committed before the pilot.

  Code        rotated surface code, distances 3, 5, 7, 9, 11; rounds = distance.
              (Distance 11 is included because its pilot cost, 134 core-seconds per million
              shots, is below the limit of 150 set in advance.)
  Circuits    surface.memory_circuit(d, d, basis, p=p): Stim's generated memory circuits with all
              four noise settings equal p. Z basis and X basis, analysed separately.
  Noise       circuit level: depolarizing after every Clifford gate, flip before measurement and
              after reset, depolarizing on the data qubits before every round, all with
              probability p.
  Decoder     MWPM: PyMatching built from circuit.detector_error_model(decompose_errors=True).
              Checked against exact bounds at distance 3 in E9.1.
  Samplers    "sinter": threshold.collect. Sinter takes no seed: not repeatable shot for shot.
              "seeded": decoders.count_stim_failures with fixed seeds, an independent second
              sample of every fit point.
  Metric      logical error rate per shot (a shot has d rounds), and the same converted to per
              round with threshold.per_round_rate. Each basis counts one kind of logical error.
  Fit points  p = 0.0050, 0.0052, ..., 0.0136 (44 values), 1,000,000 shots per point and sampler:
              440 points per sampler.
  Other points for the figure only, Sinter only: p = 0.001, 0.002, 0.003, 0.004 with 10,000,000
              shots and p = 0.016, 0.02 with 200,000 shots. At small p and large d these have
              far fewer than 1000 failures; they are marked and used in no estimate.
  Windows     from the pilot (centre of the rough crossing times 0.85 and 1.15, rounded outwards):
                per shot    d = 3, 5: 0.0050-0.0070   5, 7: 0.0058-0.0082   7, 9: 0.0064-0.0088
                            9, 11: 0.0062-0.0086      scaling fit: 0.0050-0.0088
                per round   d = 3, 5: 0.0098-0.0136   5, 7: 0.0094-0.0130   7, 9: 0.0088-0.0122
                            9, 11: 0.0080-0.0112      scaling fit: 0.0080-0.0136
  Estimates   (1) Pair crossing (threshold.pair_crossing): for two neighbouring distances,
                  log(rate) is fitted as a quadratic in log(p) inside the pair's window (weighted
                  least squares); the crossing is where the two fits are equal.
              (2) Scaling fit (threshold.scaling_fit): rate = a + b x + c x^2 with
                  x = (p - p_th) d^(1/nu), weighted least squares over all distances inside the
                  metric's window; also without distance 3.
  Uncertainty 2000 bootstrap redraws per estimate: every count is redrawn as Binomial(shots,
              count / shots) and the estimate repeated; 95% percentile interval. This covers the
              sampling noise only, not the choice of model, window or distances.
  Check       Sinter against seeded at each of the 440 fit points, Fisher's exact test. A point
              DISAGREES if its p-value is below 0.01 / 440. Verdict PASS = none disagrees.
              Follow-up (a second seeded sample, seed + 1) if the chance of the observed number of
              p-values below 0.05 is below 1%.
  Reported    every pair crossing and scaling fit with its interval, for both metrics, both bases
              and both samples, plus chi-square per degree of freedom of the scaling fits.
  Headline    Honesty rule 6 asks for a documented fit with at least three distances: that is
              the scaling fit over all five distances, Z basis, Sinter sample, per shot. It is
              reported as "the crossing of these five curves". It may be called a threshold
              estimate only if its chi-square/dof is below 2 AND the 95% intervals of the two
              largest pairs (7, 9 and 9, 11) overlap. Otherwise the result of this phase is the
              list of crossings and how they move with the distance. The per-round analysis is
              reported with the same weight.
  Comparison  Kshitij's recollection that circuit-level thresholds are "around 1%" is UNVERIFIED;
              the numbers are put next to it, nothing more.
  Seed        20261112. Seeded sampler: Stim seed = seed * 100000 + 92000 + 1000 * basis number
              + 100 * distance number + index of p among the fit points. Bootstrap:
              numpy default_rng([seed, 9, 3, sampler, basis, metric, call number]).

This is a simulation of a mathematical model, not a hardware measurement.

Usage:
  python scripts/phase9_threshold.py               # about 90 minutes on 10 cores
  python scripts/phase9_threshold.py --resume      # continue after an interruption
  python scripts/phase9_threshold.py --plot-only   # redraw from the saved results
"""

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np

from qec import experiment, plotting, provenance, stats, surface, threshold

NAME = "phase9_threshold"
SEED = 20261112
BASES = ("z", "x")
SAMPLERS = ("sinter", "seeded")
METRICS = ("per_shot", "per_round")
STEP = 0.0002
REPEATS = 2000
TARGET_FAILURES = 1000
DISTANCES = (3, 5, 7, 9, 11)
SHOTS = 1_000_000
WINDOWS = {
    "per_shot": {"pairs": {(3, 5): (0.0050, 0.0070), (5, 7): (0.0058, 0.0082), (7, 9): (0.0064, 0.0088),
                           (9, 11): (0.0062, 0.0086)},
                 "scaling": (0.0050, 0.0088)},
    "per_round": {"pairs": {(3, 5): (0.0098, 0.0136), (5, 7): (0.0094, 0.0130), (7, 9): (0.0088, 0.0122),
                            (9, 11): (0.0080, 0.0112)},
                  "scaling": (0.0080, 0.0136)},
}
WIDE = (0.001, 0.002, 0.003, 0.004, 0.016, 0.02)
WIDE_SHOTS = {0.001: 10_000_000, 0.002: 10_000_000, 0.003: 10_000_000, 0.004: 10_000_000, 0.016: 200_000,
              0.02: 200_000}


def grid(low, high):
    """Every multiple of STEP from low to high."""
    return [round(k * STEP, 4) for k in range(round(low / STEP), round(high / STEP) + 1)]


def fit_points():
    points = set()
    for metric in METRICS:
        for low, high in WINDOWS[metric]["pairs"].values():
            points.update(grid(low, high))
    return sorted(points)


def in_some_window(distance, p):
    """Is this point used by an estimate? (Its distance is in a pair whose window contains p.)"""
    for metric in METRICS:
        for (a, b), (low, high) in WINDOWS[metric]["pairs"].items():
            if distance in (a, b) and low - 1e-9 <= p <= high + 1e-9:
                return True
        low, high = WINDOWS[metric]["scaling"]
        if low - 1e-9 <= p <= high + 1e-9:
            return True
    return False


def run(seed, scale, workers, sinter_file, seeded_file):
    fit, wide = fit_points(), [p for p in WIDE if p not in fit_points()]
    tasks, points = [], []
    for basis_index, basis in enumerate(BASES):
        for distance_index, distance in enumerate(DISTANCES):
            for p in sorted(fit + wide):
                shots = max(1, int((SHOTS if p in fit else WIDE_SHOTS[p]) * scale))
                circuit = surface.memory_circuit(distance, distance, basis=basis, p=p)
                tasks.append(threshold.task(circuit, max_shots=shots, basis=basis, distance=distance, rounds=distance,
                                            p=p))
                if p in fit:
                    points.append((basis, distance, distance, p, shots, seed * 100_000 + 92_000 + 1000 * basis_index
                                   + 100 * distance_index + fit.index(p)))
    started = time.time()
    sinter_rows = threshold.collect(tasks, num_workers=workers, resume_path=sinter_file)
    sinter_seconds = time.time() - started
    print(f"  sinter: {sinter_seconds:.0f} s", flush=True)
    started = time.time()
    points.sort(key=lambda point: -point[1])                      # the slow distances first
    seeded_rows = threshold.seeded_sweep(points, num_workers=workers, checkpoint_path=seeded_file)
    seeded_seconds = time.time() - started
    print(f"  seeded: {seeded_seconds:.0f} s", flush=True)

    rows = []
    for sampler, source in (("sinter", sinter_rows), ("seeded", seeded_rows)):
        for row in sorted(source, key=lambda r: (r["basis"], r["distance"], r["p"])):
            low, high = stats.wilson_interval(row["count"], row["shots"])
            rows.append({"sampler": sampler, "basis": row["basis"], "distance": row["distance"],
                         "rounds": row["rounds"], "p": row["p"], "shots": row["shots"], "count": row["count"],
                         "rate": row["count"] / row["shots"], "wilson_low": low, "wilson_high": high,
                         "fit_point": row["p"] in fit, "used_in_an_estimate": in_some_window(row["distance"], row["p"]),
                         "below_target": row["count"] < TARGET_FAILURES, "stim_seed": row.get("stim_seed", -1),
                         "core_seconds": round(row["seconds"], 2)})
    return rows, {"sinter": round(sinter_seconds, 1), "seeded": round(seeded_seconds, 1)}


def columns(rows, sampler, basis):
    mine = [r for r in rows if r["sampler"] == sampler and r["basis"] == basis and r["fit_point"]]
    return {key: np.array([r[key] for r in mine]) for key in ("distance", "rounds", "p", "count", "shots")}


def compare(rows):
    """Sinter against the seeded sampler at every fit point."""
    seeded = {(r["basis"], r["distance"], r["p"]): r for r in rows if r["sampler"] == "seeded"}
    pairs = []
    for r in rows:
        key = (r["basis"], r["distance"], r["p"])
        if r["sampler"] == "sinter" and key in seeded:
            other = seeded[key]
            pairs.append({"basis": r["basis"], "distance": r["distance"], "p": r["p"], "count_sinter": r["count"],
                          "shots_sinter": r["shots"], "count_seeded": other["count"], "shots_seeded": other["shots"],
                          **experiment.compare_counts(r["count"], r["shots"], other["count"], other["shots"])})
    return pairs


def estimate(rows, repeats, seed):
    """Every crossing estimate: sampler x basis x metric x (pairs, scaling fits)."""
    table = []
    for sampler_index, sampler in enumerate(SAMPLERS):
        for basis_index, basis in enumerate(BASES):
            data = columns(rows, sampler, basis)
            for metric_index, metric in enumerate(METRICS):
                common = {"sampler": sampler, "basis": basis, "metric": metric}
                number = 0

                def call(keep, window, parts):
                    nonlocal number
                    number += 1
                    rng = np.random.default_rng([seed, 9, 3, sampler_index, basis_index, metric_index, number])
                    return threshold.bootstrap_estimates(
                        data["distance"][keep], data["rounds"][keep], data["p"][keep], data["count"][keep],
                        data["shots"][keep], window, per_round=metric == "per_round", repeats=repeats, rng=rng,
                        parts=parts)

                for (a, b), window in WINDOWS[metric]["pairs"].items():
                    result = call(np.isin(data["distance"], (a, b)), window, ("pairs",))[f"crossing_{a}_{b}"]
                    table.append({**common, "estimate": f"crossing_{a}_{b}", "distances": f"{a} {b}",
                                  "window_low": window[0], "window_high": window[1], **result,
                                  "nu": math.nan, "nu_low": math.nan, "nu_high": math.nan, "chi2_per_dof": math.nan,
                                  "points": int((np.isin(data["distance"], (a, b))
                                                 & (data["p"] >= window[0] - 1e-9) & (data["p"] <= window[1] + 1e-9)).sum())})
                window = WINDOWS[metric]["scaling"]
                for label, sizes in (("scaling_all", DISTANCES), ("scaling_without_3", DISTANCES[1:])):
                    keep = np.isin(data["distance"], sizes)
                    result = call(keep, window, ("scaling",))
                    table.append({**common, "estimate": label, "distances": " ".join(str(d) for d in sizes),
                                  "window_low": window[0], "window_high": window[1], **result["scaling_p_th"],
                                  "nu": result["scaling_nu"]["value"], "nu_low": result["scaling_nu"]["low"],
                                  "nu_high": result["scaling_nu"]["high"],
                                  "chi2_per_dof": result["scaling_chi2_per_dof"]["value"],
                                  "points": int((keep & (data["p"] >= window[0] - 1e-9)
                                                 & (data["p"] <= window[1] + 1e-9)).sum())})
    return table


def headline(table):
    """The reporting rule of the docstring, applied to the Z basis, Sinter sample."""
    def find(metric, name, sampler="sinter", basis="z"):
        return next(e for e in table if (e["sampler"], e["basis"], e["metric"], e["estimate"]) ==
                    (sampler, basis, metric, name))

    out = {}
    for metric in METRICS:
        pairs = [find(metric, f"crossing_{a}_{b}") for a, b in WINDOWS[metric]["pairs"]]
        fit = find(metric, "scaling_all")
        last_two = pairs[-2:]
        overlap = (len(last_two) == 2 and not any(math.isnan(e["low"]) for e in last_two)
                   and last_two[0]["low"] <= last_two[1]["high"] and last_two[1]["low"] <= last_two[0]["high"])
        out[metric] = {
            "scaling_fit_p_th": fit["value"], "scaling_fit_interval": [fit["low"], fit["high"]],
            "scaling_fit_chi2_per_dof": fit["chi2_per_dof"],
            "pair_crossings": {e["estimate"]: [e["value"], e["low"], e["high"]] for e in pairs},
            "two_largest_pairs_overlap": bool(overlap),
            "may_be_called_a_threshold_estimate": bool(overlap and fit["chi2_per_dof"] < 2),
        }
    return out


# ---------------------------------------------------------------- figure

def converted(rows, per_round):
    """p, rate, low, high per row (per shot or per round); rows at or above 1/2 are dropped for per round."""
    out = []
    for r in rows:
        values = (r["rate"], r["wilson_low"], r["wilson_high"])
        if per_round:
            if r["wilson_high"] >= 0.5:
                continue
            values = tuple(threshold.per_round_rate(value, r["rounds"]) for value in values)
        out.append((r["p"], *values))
    return np.array(out).T if out else np.zeros((4, 0))


def plot(rows, info, figure_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import FuncFormatter, NullFormatter

    table = info["estimates"]
    fig, axes = plt.subplots(3, 2, figsize=(12.5, 14.5), layout="constrained")
    fig.set_facecolor(plotting.SURFACE)
    colour = {d: plotting.SERIES[i] for i, d in enumerate(DISTANCES)}
    names = {"per_shot": "per shot (d rounds)", "per_round": "per round"}
    main = [r for r in rows if r["sampler"] == "sinter" and r["basis"] == "z"]

    for column, metric in enumerate(METRICS):
        per_round = metric == "per_round"
        low_window, high_window = WINDOWS[metric]["scaling"]
        # Row 1: all p values, log-log.
        ax = axes[0][column]
        for d in DISTANCES:
            p, rate, low, high = converted(sorted((r for r in main if r["distance"] == d), key=lambda r: r["p"]),
                                           per_round)
            keep = rate > 0
            ax.errorbar(p[keep], rate[keep], yerr=[(rate - low)[keep], (high - rate)[keep]], color=colour[d],
                        linewidth=1.4, elinewidth=1, marker="o", markersize=3.5, zorder=3)
            if keep.any():
                ax.annotate(f"d = {d}", xy=(p[keep][0], rate[keep][0]), xytext=(-6, 0), textcoords="offset points",
                            ha="right", va="center", fontsize=8, color=plotting.TEXT_SECONDARY)
        ax.axvspan(low_window, high_window, color=plotting.MUTED, alpha=0.13, linewidth=0, zorder=1)
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlim(min(r["p"] for r in main) / 1.6, max(r["p"] for r in main) * 1.15)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}"))
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.set_xlabel("Noise strength p")
        ax.set_ylabel(f"Logical error rate {names[metric]}")
        ax.set_title(f"All points, {names[metric]} (Z basis, Sinter sample; shaded: fit window)", loc="left",
                     fontsize=9.5, color=plotting.TEXT_SECONDARY)
        # Row 2: the window, linear axes, with the scaling fit.
        ax = axes[1][column]
        data = columns(rows, "sinter", "z")
        inside = (data["p"] >= low_window - 1e-9) & (data["p"] <= high_window + 1e-9)
        rate = data["count"] / data["shots"]
        sigma = threshold.binomial_sigma(data["count"], data["shots"])
        if per_round:
            rate, sigma = (threshold.per_round_rate(rate, data["rounds"]),
                           threshold.per_round_sigma(rate, sigma, data["rounds"]))
        fit = threshold.scaling_fit(data["distance"][inside], data["p"][inside], rate[inside], sigma[inside])
        dense = np.linspace(low_window, high_window, 200)
        for d in DISTANCES:
            mine = inside & (data["distance"] == d)
            ax.errorbar(data["p"][mine], rate[mine], yerr=1.96 * sigma[mine], linestyle="none", color=colour[d],
                        elinewidth=1, marker="o", markersize=3.5, zorder=3)
            if fit["converged"]:
                ax.plot(dense, threshold.scaling_curve(fit["parameters"], d, dense), color=colour[d], linewidth=1.2,
                        alpha=0.8, zorder=2)
            if mine.any():
                ax.annotate(f"d = {d}", xy=(data["p"][mine][-1], rate[mine][-1]), xytext=(5, 0),
                            textcoords="offset points", ha="left", va="center", fontsize=8,
                            color=plotting.TEXT_SECONDARY)
        entry = next(e for e in table if (e["sampler"], e["basis"], e["metric"], e["estimate"]) ==
                     ("sinter", "z", metric, "scaling_all"))
        if not math.isnan(entry["value"]):
            ax.axvline(entry["value"], color=plotting.TEXT_SECONDARY, linewidth=1, linestyle="--", zorder=1)
        ax.set_xlim(low_window - 0.02 * (high_window - low_window), high_window + 0.09 * (high_window - low_window))
        ax.set_xlabel("Noise strength p")
        ax.set_ylabel(f"Logical error rate {names[metric]}")
        ax.set_title(f"Fit window, {metric.replace('_', ' ')}: scaling fit (chi-square/dof = "
                     f"{entry['chi2_per_dof']:.1f}; dashed: fitted crossing)", loc="left", fontsize=9.5,
                     color=plotting.TEXT_SECONDARY)

    # Row 3 left: every pair crossing.
    ax = axes[2][0]
    labels = sorted({e["estimate"] for e in table if e["estimate"].startswith("crossing")},
                    key=lambda name: int(name.split("_")[1]))
    style = {("sinter", "z"): (dict(marker="o", markersize=6), -0.27), ("seeded", "z"): (dict(marker="o", markersize=6,
             markerfacecolor="none"), -0.09), ("sinter", "x"): (dict(marker="s", markersize=5.5), 0.09),
             ("seeded", "x"): (dict(marker="s", markersize=5.5, markerfacecolor="none"), 0.27)}
    for metric_index, metric in enumerate(METRICS):
        for (sampler, basis), (marker, shift) in style.items():
            for e in table:
                if (e["sampler"], e["basis"], e["metric"]) != (sampler, basis, metric) or e["estimate"] not in labels:
                    continue
                if math.isnan(e["value"]):
                    continue
                x = labels.index(e["estimate"]) + shift
                ax.errorbar([x], [e["value"]], yerr=[[e["value"] - e["low"]], [e["high"] - e["value"]]],
                            color=plotting.SERIES[metric_index], linestyle="none", elinewidth=1.2, zorder=3, **marker)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(["d = " + name.split("_")[1] + " and " + name.split("_")[2] for name in labels])
    ax.set_xlim(-0.6, len(labels) + 0.75)             # room on the right for the legend
    ax.set_ylabel("p at which the two curves cross")
    handles = [Line2D([], [], color=plotting.SERIES[0], marker="o", linestyle="none", label="per shot"),
               Line2D([], [], color=plotting.SERIES[1], marker="o", linestyle="none", label="per round"),
               Line2D([], [], color=plotting.MUTED, marker="o", linestyle="none", label="Z basis"),
               Line2D([], [], color=plotting.MUTED, marker="s", linestyle="none", label="X basis"),
               Line2D([], [], color=plotting.MUTED, marker="o", markerfacecolor="none", linestyle="none",
                      label="open: seeded sample")]
    ax.legend(handles=handles, loc="center right", frameon=False, fontsize=8, labelcolor=plotting.TEXT_SECONDARY)
    ax.set_title("Crossing of neighbouring distances, with 95% bootstrap intervals", loc="left", fontsize=9.5,
                 color=plotting.TEXT_SECONDARY)

    # Row 3 right: Sinter minus seeded.
    ax = axes[2][1]
    for pair in info["comparisons"]:
        pooled = (pair["count_sinter"] + pair["count_seeded"]) / (pair["shots_sinter"] + pair["shots_seeded"])
        error = math.sqrt(pooled * (1 - pooled) * (1 / pair["shots_sinter"] + 1 / pair["shots_seeded"]))
        ax.plot([pair["p"]], [(pair["rate_a"] - pair["rate_b"]) / error], linestyle="none", marker="o" if
                pair["basis"] == "z" else "s", markersize=4, color=colour[pair["distance"]], zorder=3)
    ax.axhspan(-1.96, 1.96, color=plotting.MUTED, alpha=0.12, linewidth=0, zorder=1)
    ax.axhline(0, color=plotting.AXIS, linewidth=1, zorder=1)
    ax.set_ylim(-4.5, 4.5)
    ax.set_xlabel("Noise strength p")
    ax.set_ylabel("Sinter minus seeded sample (standard errors)")
    ax.legend(handles=[Line2D([], [], color=colour[d], marker="o", linestyle="none", label=f"d = {d}")
                       for d in DISTANCES], loc="upper right", ncols=len(DISTANCES), frameon=False, fontsize=8,
              labelcolor=plotting.TEXT_SECONDARY, handletextpad=0.2, columnspacing=0.9)
    ax.set_title("Two independent samples of every fit point (about 95% should be in the band)", loc="left",
                 fontsize=9.5, color=plotting.TEXT_SECONDARY)

    for ax in axes.flat:
        plotting.style_axes(ax)
    summary = info["summary"]
    shot, per_round = summary["headline"]["per_shot"], summary["headline"]["per_round"]
    fig.suptitle("Rotated surface code, circuit-level depolarizing noise, MWPM: where do the curves cross?",
                 x=0.012, ha="left", fontsize=13, color=plotting.TEXT, fontweight="bold")
    fig.supxlabel(
        f"Distances {', '.join(str(d) for d in DISTANCES)}, rounds = distance. {summary['total_shots']:.2e} shots in "
        f"total; seed {info['seed']} for the seeded sample (Sinter has no seed). Sinter against seeded: "
        f"{summary['comparison']['verdict']} ({summary['comparison']['points_that_disagree']} of "
        f"{summary['comparison']['points']} points disagree).\n"
        f"Scaling fit, Z basis, Sinter sample: per shot p = {shot['scaling_fit_p_th']:.5f} "
        f"[{shot['scaling_fit_interval'][0]:.5f}, {shot['scaling_fit_interval'][1]:.5f}]; per round p = "
        f"{per_round['scaling_fit_p_th']:.5f} [{per_round['scaling_fit_interval'][0]:.5f}, "
        f"{per_round['scaling_fit_interval'][1]:.5f}]. Intervals are statistical only. One kind of logical error per basis.",
        x=0.012, ha="left", fontsize=8.5, color=plotting.TEXT_SECONDARY)
    figure_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure_path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--shots-scale", type=float, default=1.0, help="use a small value only for smoke tests")
    parser.add_argument("--repeats", type=int, default=REPEATS, help="bootstrap redraws; smaller only for smoke tests")
    parser.add_argument("--workers", type=int, default=10)
    parser.add_argument("--tag", default="", help="suffix for the output file names")
    parser.add_argument("--results-dir", type=Path, default=provenance.REPO_ROOT / "results")
    parser.add_argument("--figures-dir", type=Path, default=provenance.REPO_ROOT / "figures")
    parser.add_argument("--resume", action="store_true", help="continue an interrupted Sinter sweep from its file")
    parser.add_argument("--plot-only", action="store_true", help="redraw the figure from the saved results")
    args = parser.parse_args()
    name = f"{NAME}_{args.tag}" if args.tag else NAME

    if not args.plot_only:
        commit, dirty = provenance.git_commit(), provenance.git_is_dirty()     # before the long run starts
        if dirty:
            print("WARNING: the code has uncommitted changes, so the recorded git commit "
                  "does not fully describe this run.")
        # Both samplers save their counts as they go; these files are also the raw data of the run.
        sinter_file = args.results_dir / f"{name}_sinter_raw.csv"
        seeded_file = args.results_dir / f"{name}_seeded_raw.jsonl"
        for path in (sinter_file, seeded_file):
            if path.exists() and not args.resume:
                raise SystemExit(f"{path} exists. Delete it for a fresh run, or pass --resume to continue it.")
        args.results_dir.mkdir(parents=True, exist_ok=True)
        started = time.time()
        rows, seconds = run(args.seed, args.shots_scale, args.workers, sinter_file, seeded_file)
        pairs = compare(rows)
        comparison = experiment.summarise_comparisons(pairs)
        analysis_started = time.time()
        table = estimate(rows, args.repeats, args.seed)
        print(f"  estimates: {time.time() - analysis_started:.0f} s", flush=True)
        used = [r for r in rows if r["used_in_an_estimate"]]
        info = provenance.run_metadata(
            experiment=name,
            seed=args.seed,
            seeding="seeded sampler: Stim seed = seed * 100000 + 92000 + 1000 * basis_number + 100 * distance_number "
                    "+ index of p among the fit points; Sinter takes no seed; bootstrap: "
                    "default_rng([seed, 9, 3, sampler, basis, metric, call number])",
            code="rotated surface code",
            distances=list(DISTANCES),
            rounds="equal to the distance",
            circuits="stim surface_code:rotated_memory_z and _x with all four noise settings = p",
            noise_model="circuit level: depolarizing after every Clifford gate, flip before measurement and after "
                        "reset, depolarizing on the data qubits before every round, all with probability p",
            decoder="MWPM: pymatching from circuit.detector_error_model(decompose_errors=True), weighted edges",
            metric="logical error rate per shot (d rounds) and converted to per round; one kind of logical error per basis",
            interval="Wilson 95% for rates; 95% percentile interval of the bootstrap for crossings",
            windows={metric: {"pairs": {f"{a}_{b}": list(w) for (a, b), w in WINDOWS[metric]["pairs"].items()},
                              "scaling": list(WINDOWS[metric]["scaling"])} for metric in METRICS},
            fit_points=fit_points(),
            shots_per_fit_point=SHOTS,
            bootstrap_repeats=args.repeats,
            shots_scale=args.shots_scale,
            workers=args.workers,
            agreement_rule="Sinter against seeded at every fit point: Fisher's exact test < 0.01 / number of points disagrees",
            follow_up_rule="replicate with seed + 1 if the chance of the observed number of pairs below 0.05 is below 1%",
            seconds=round(time.time() - started, 1),
            sampling_seconds=seconds,
            comparisons=pairs,
            estimates=table,
            summary={"comparison": comparison, "headline": headline(table),
                     "total_shots": sum(r["shots"] for r in rows), "points": len(rows),
                     "points_used_in_an_estimate": len(used),
                     "fewest_failures_in_a_used_point": min(r["count"] for r in used),
                     "points_below_target": sum(r["below_target"] for r in rows)},
        )
        info.update(git_commit=commit, git_dirty=dirty)
        experiment.write_results(name, rows, info, args.results_dir)
    rows, info = experiment.read_results(name, args.results_dir)
    plot(rows, info, args.figures_dir / f"{name}.png")
    print(experiment.markdown_table(
        info["estimates"], ["sampler", "basis", "metric", "estimate", "window_low", "window_high", "points", "value",
                            "low", "high", "sd", "failed", "nu", "chi2_per_dof"],
        formats={"value": "{:.6f}", "low": "{:.6f}", "high": "{:.6f}", "sd": "{:.2e}", "nu": "{:.3f}",
                 "chi2_per_dof": "{:.2f}"}))
    print(json.dumps(info["summary"], indent=2))
    print(f"{info['seconds']} s; git commit {info['git_commit']} (dirty: {info['git_dirty']}), versions {info['versions']}")


if __name__ == "__main__":
    main()
