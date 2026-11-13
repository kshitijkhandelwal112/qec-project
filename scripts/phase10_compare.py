"""Phase 10 experiment E10.3: plain against correlated matching on the same shots (the main run).

The plan is docs/experiment_plan.md (sections 6 to 8, amendment 1), committed before any code.
The settings marked "pilot" follow from E10.2 by the two rules written there before it ran.
Everything in this block was fixed BEFORE the first real run.

  Decoders    plain: decoders.stim_matching(circuit), the decoder of Phase 9.
              correlated: the same error list with PyMatching's correlated matching.
              Both decode the same shots (decoders.count_paired_failures).
  Metric      logical error rate per shot (a shot has d rounds; rounds = distance everywhere).
              Main number: R = failures of plain / failures of correlated, on the same shots.
              R above 1: correlated is better. Interval: stats.paired_ratio_interval.
              Difference real? stats.paired_p_value (McNemar's exact test).
  Part A      the control. DEP and TWIN noise, Z basis, distances 3, 5, 7,
              p = 0.012, 0.015, 0.019, 0.023, 0.027, 0.031 (pilot, rule 1: 0.3 to 0.8 of the rough
              baseline crossing 0.0387), 5,000,000 shots per point and model.
  Part B      the main question. CIRCUIT noise (Phase 9's), Z and X basis. Shots:
                p = 0.001:  d = 3: 5e6   5: 3e7   7: 1e8
                p = 0.002:  d = 3: 2e6   5: 5e6   7: 1e7   9: 3e7
                p = 0.003:  d = 3: 1e6   5: 2e6   7: 3e6   9: 5e6   11: 1e7
                p = 0.004:  d = 3: 1e6   5: 1e6   7: 1e6   9: 2e6   11: 3e6
  Part C      the crossings (secondary). The fit points of E9.3 (p = 0.0050 to 0.0136, 1,000,000
              shots, both bases) with E9.3's seeds, so the shots are the same. Distances 3, 5, 7, 9:
              the pilot's budget rule cut distance 11 (estimated 128 minutes with it, limit 120),
              so the pair 9, 11 gets no estimate here.
  Pieces      parts A and B are sampled in pieces of 1,000,000 shots, each with its own seed.

  H0  (DERIVED) plain MWPM has the same failure probability in DEP and TWIN. Fisher's exact test of
      the plain counts at the 18 points of part A; holds if no p-value is below 0.01 / 18.
  H1  (HYPOTHESIS) in TWIN the two decoders predict the same on every shot. Number of TWIN shots
      on which exactly one of them fails; predicted 0.
  H2  (HYPOTHESIS) in DEP correlated fails less often. Per point (18): "supported" if the paired
      p-value is below 0.01 / 18 and correlated has fewer failures, "contradicted" if below and it
      has more, else "undecided" (experiment.paired_verdict).
  H3  (HYPOTHESIS; since amendment 1 expected to fail at distance 3) in CIRCUIT correlated fails
      less often at every point of part B. Same rule, limit 0.01 / 34.
  H4  (HYPOTHESIS) in CIRCUIT, R grows with the distance. Per basis and p: R at distance 3 against
      R at the largest distance run. "supported" if the 95% intervals do not overlap and the larger
      distance has the larger R; "contradicted" if they do not overlap the other way; else "undecided".
  H5  (HYPOTHESIS, secondary) the per-shot crossings of neighbouring distances lie at higher p with
      correlated matching. Per pair and basis: Phase 9's estimator (threshold.bootstrap_estimates,
      quadratic in log-log), Phase 9's windows, 2000 redraws, for each decoder. An estimate is
      reported only if fewer than 5% of its redraws fail to give exactly one crossing in the window;
      otherwise "no estimate in the pre-set window" and only the rough grid crossing is given.
      "supported" if both estimates exist, their 95% intervals do not overlap and the correlated one
      is higher. The same is reported per round. No scaling fit, no threshold estimate.

  Checks      (1) Reproduced: the plain counts of part C must equal E9.3's seeded counts at every
                  point (read from results/phase9_threshold_seeded_raw.jsonl).
              (2) Exact: the part B counts at distance 3, p = 0.001 against the exact bounds of
                  E10.1 (experiment.evaluate_bounds; four counts, limit 0.01 / 4).
              (3) Sinter's own "pymatching-correlated" decoder on fresh samples: CIRCUIT, distances
                  5 and 7, p = 0.004, both bases, 1,000,000 shots, against our correlated counts of
                  part B (Fisher's exact test, limit 0.01 / 4).
  Follow-up   if in H0 or check (3) the number of p-values below 0.05 is itself improbable (chance
              below 1%), one replication with seed + 1 is run and both are reported.
  Seed        20261113. Parts A (1) and B (2): Stim seed = seed * 10^7 + part * 10^6 + 1000 * point
              number + piece. Part C: E9.3's seeds. Bootstrap: default_rng([seed, 10, 3, decoder,
              basis, metric, pair]). Sinter takes no seed.

This is a simulation of a mathematical model, not a hardware measurement.

Usage:
  python scripts/phase10_compare.py               # about 80 minutes on 10 cores
  python scripts/phase10_compare.py --resume      # continue after an interruption
  python scripts/phase10_compare.py --plot-only   # redraw the figure from the saved results
"""

import argparse
import json
import math
import time
from collections import Counter
from pathlib import Path

import numpy as np

from qec import experiment, plotting, provenance, stats, surface, threshold

NAME = "phase10_compare"
SEED = 20261113
PIECE = 1_000_000
BASES = ("z", "x")
DECODERS = ("plain", "correlated")
METRICS = ("per_shot", "per_round")
REPEATS = 2000
TARGET_FAILURES = 1000
PART_A_P = (0.012, 0.015, 0.019, 0.023, 0.027, 0.031)             # pilot, rule 1
PART_A_DISTANCES, PART_A_SHOTS = (3, 5, 7), 5_000_000
PART_B_SHOTS = {0.001: {3: 5_000_000, 5: 30_000_000, 7: 100_000_000},
                0.002: {3: 2_000_000, 5: 5_000_000, 7: 10_000_000, 9: 30_000_000},
                0.003: {3: 1_000_000, 5: 2_000_000, 7: 3_000_000, 9: 5_000_000, 11: 10_000_000},
                0.004: {3: 1_000_000, 5: 1_000_000, 7: 1_000_000, 9: 2_000_000, 11: 3_000_000}}
PART_C_DISTANCES = (3, 5, 7, 9)                                    # pilot, rule 2: without distance 11
WINDOWS = {                                                        # Phase 9's, from its pilot
    "per_shot": {(3, 5): (0.0050, 0.0070), (5, 7): (0.0058, 0.0082), (7, 9): (0.0064, 0.0088)},
    "per_round": {(3, 5): (0.0098, 0.0136), (5, 7): (0.0094, 0.0130), (7, 9): (0.0088, 0.0122)},
}
SINTER_CHECK = [(basis, d, 0.004, 1_000_000) for basis in BASES for d in (5, 7)]
COUNTS = ("shots", "plain", "correlated", "both", "only_plain", "only_correlated")
E93_RAW = provenance.REPO_ROOT / "results" / "phase9_threshold_seeded_raw.jsonl"
E93_RESULTS = provenance.REPO_ROOT / "results" / "phase9_threshold.json"
E101_RESULTS = provenance.REPO_ROOT / "results" / "phase10_exact.json"


def planned_points(seed, scale):
    """[(part, model, basis, distance, p, [pieces for threshold.paired_sweep])], and E9.3's counts for part C."""
    piece = max(1, int(PIECE * scale))
    planned = []
    number = 0
    for model in ("dep", "twin"):
        for distance in PART_A_DISTANCES:
            for p in PART_A_P:
                pieces = [(model, "z", distance, distance, p, piece, seed * 10**7 + 10**6 + 1000 * number + k)
                          for k in range(PART_A_SHOTS // PIECE)]
                planned.append(("A", model, "z", distance, p, pieces))
                number += 1
    number = 0
    for basis in BASES:
        for p, by_distance in PART_B_SHOTS.items():
            for distance, shots in by_distance.items():
                pieces = [("circuit", basis, distance, distance, p, piece, seed * 10**7 + 2 * 10**6 + 1000 * number + k)
                          for k in range(shots // PIECE)]
                planned.append(("B", "circuit", basis, distance, p, pieces))
                number += 1
    earlier = {}
    for line in E93_RAW.read_text().splitlines():
        row = json.loads(line)
        if row["distance"] in PART_C_DISTANCES:
            shots = max(1, int(row["shots"] * scale))
            planned.append(("C", "circuit", row["basis"], row["distance"], row["p"],
                            [("circuit", row["basis"], row["distance"], row["rounds"], row["p"], shots, row["stim_seed"])]))
            earlier[row["basis"], row["distance"], row["p"]] = row["count"]
    return planned, earlier


def sample(planned, workers, checkpoint):
    pieces = [piece for *_, mine in planned for piece in mine]
    pieces.sort(key=lambda piece: -piece[2])                       # the expensive distances first
    done = dict(zip((tuple(piece) for piece in pieces), threshold.paired_sweep(pieces, workers, checkpoint)))
    rows = []
    for part, model, basis, distance, p, mine in planned:
        total = {key: sum(done[tuple(piece)][key] for piece in mine) for key in COUNTS}
        row = {"part": part, "model": model, "basis": basis, "distance": distance, "rounds": distance, "p": p, **total}
        for decoder in DECODERS:
            low, high = stats.wilson_interval(total[decoder], total["shots"])
            row.update({f"{decoder}_rate": total[decoder] / total["shots"], f"{decoder}_low": low, f"{decoder}_high": high})
        ratio, low, high = stats.paired_ratio_interval(total["both"], total["only_plain"], total["only_correlated"])
        row.update(ratio=ratio, ratio_low=low, ratio_high=high,
                   paired_p_value=stats.paired_p_value(total["only_plain"], total["only_correlated"]),
                   below_target=total["plain"] < TARGET_FAILURES, pieces=len(mine),
                   core_seconds=sum(done[tuple(piece)]["seconds"] for piece in mine))
        rows.append(row)
    return rows


def find(rows, **wanted):
    found, = [row for row in rows if all(row[key] == value for key, value in wanted.items())]
    return found


def verdicts(rows):
    limit = 0.01 / len(rows)
    table = [{"model": r["model"], "basis": r["basis"], "distance": r["distance"], "p": r["p"],
              "verdict": experiment.paired_verdict(r["only_plain"], r["only_correlated"], limit)} for r in rows]
    return {"points": len(rows), "p_value_limit": limit, **Counter(entry["verdict"] for entry in table), "table": table}


def part_a(rows):
    dep = [r for r in rows if r["part"] == "A" and r["model"] == "dep"]
    twin = [r for r in rows if r["part"] == "A" and r["model"] == "twin"]
    pairs = []
    for r in dep:
        other = find(twin, distance=r["distance"], p=r["p"])
        pairs.append({"distance": r["distance"], "p": r["p"], "plain_dep": r["plain"], "shots_dep": r["shots"],
                      "plain_twin": other["plain"], "shots_twin": other["shots"],
                      **experiment.compare_counts(r["plain"], r["shots"], other["plain"], other["shots"])})
    h0 = experiment.summarise_comparisons(pairs)
    differing = sum(r["only_plain"] + r["only_correlated"] for r in twin)
    h1 = {"twin_shots": sum(r["shots"] for r in twin), "shots_with_different_predictions": differing,
          "holds": differing == 0, "if_not_paired_verdicts": None if differing == 0 else verdicts(twin)}
    return {"H0": {**h0, "comparisons": pairs}, "H1": h1, "H2": verdicts(dep)}


def part_b(rows):
    mine = [r for r in rows if r["part"] == "B"]
    h4 = []
    for basis in BASES:
        for p in PART_B_SHOTS:
            small, large = find(mine, basis=basis, p=p, distance=3), find(mine, basis=basis, p=p, distance=max(PART_B_SHOTS[p]))
            if small["ratio_high"] < large["ratio_low"]:
                verdict = "supported"
            elif large["ratio_high"] < small["ratio_low"]:
                verdict = "contradicted"
            else:
                verdict = "undecided"
            h4.append({"basis": basis, "p": p, "largest_distance": large["distance"],
                       "ratio_at_3": [small["ratio"], small["ratio_low"], small["ratio_high"]],
                       "ratio_at_largest": [large["ratio"], large["ratio_low"], large["ratio_high"]], "verdict": verdict})
    return {"H3": verdicts(mine), "H4": {**Counter(entry["verdict"] for entry in h4), "table": h4}}


def part_c(rows, earlier, repeats, seed, full_scale):
    mine = [r for r in rows if r["part"] == "C"]
    same = sum(r["plain"] == earlier[r["basis"], r["distance"], r["p"]] for r in mine)
    reproduced = {"points": len(mine), "plain_counts_equal_to_e93": same,
                  "applies": full_scale, "holds": bool(same == len(mine)) if full_scale else None}
    e93 = {(e["basis"], e["metric"], e["estimate"]): e for e in json.loads(E93_RESULTS.read_text())["estimates"]
           if e["sampler"] == "seeded"}
    table = []
    for basis_index, basis in enumerate(BASES):
        data = sorted((r for r in mine if r["basis"] == basis), key=lambda r: (r["distance"], r["p"]))
        distance, p, shots = (np.array([r[key] for r in data]) for key in ("distance", "p", "shots"))
        for metric_index, metric in enumerate(METRICS):
            for pair_index, ((a, b), window) in enumerate(WINDOWS[metric].items()):
                keep = np.isin(distance, (a, b))
                entry = {"basis": basis, "metric": metric, "pair": f"{a}_{b}", "window_low": window[0], "window_high": window[1]}
                for decoder_index, decoder in enumerate(DECODERS):
                    count = np.array([r[decoder] for r in data])
                    rng = np.random.default_rng([seed, 10, 3, decoder_index, basis_index, metric_index, pair_index])
                    result = threshold.bootstrap_estimates(distance[keep], distance[keep], p[keep], count[keep], shots[keep],
                                                           window, per_round=metric == "per_round", repeats=repeats,
                                                           rng=rng, parts=("pairs",))[f"crossing_{a}_{b}"]
                    rate = count / shots
                    if metric == "per_round":
                        rate = np.array([threshold.per_round_rate(value, d) for value, d in zip(rate, distance)])
                    rough = threshold.grid_crossings(p[distance == a], rate[distance == a], rate[distance == b])
                    reported = bool(not math.isnan(result["value"]) and result["failed"] < 0.05 * repeats)
                    entry.update({f"{decoder}_value": result["value"], f"{decoder}_low": result["low"],
                                  f"{decoder}_high": result["high"], f"{decoder}_sd": result["sd"],
                                  f"{decoder}_failed_redraws": result["failed"], f"{decoder}_reported": reported,
                                  f"{decoder}_rough_grid_crossings": [float(value) for value in rough]})
                if entry["plain_reported"] and entry["correlated_reported"]:
                    if entry["plain_high"] < entry["correlated_low"]:
                        entry["verdict"] = "supported"
                    elif entry["correlated_high"] < entry["plain_low"]:
                        entry["verdict"] = "contradicted"
                    else:
                        entry["verdict"] = "undecided"
                else:
                    entry["verdict"] = "no estimate in the pre-set window"
                earlier_value = e93[basis, metric, f"crossing_{a}_{b}"]["value"]
                entry["plain_value_in_e93"] = earlier_value
                entry["plain_value_minus_e93"] = entry["plain_value"] - earlier_value
                table.append(entry)
    per_shot = [entry for entry in table if entry["metric"] == "per_shot"]
    return {"reproduced": reproduced, "H5": {**Counter(entry["verdict"] for entry in per_shot), "table": per_shot},
            "per_round": {**Counter(entry["verdict"] for entry in table if entry["metric"] == "per_round")},
            "crossings": table}


def checks(rows, workers, scale):
    exact = json.loads(E101_RESULTS.read_text())["exact"]["bounds"]
    against_bounds = []
    for basis in BASES:
        row = find(rows, part="B", basis=basis, distance=3, p=0.001)
        for decoder in DECODERS:
            bound = find(exact, model="circuit", basis=basis, p=0.001, decoder=decoder)
            against_bounds.append({"basis": basis, "decoder": decoder, "count": row[decoder], "shots": row["shots"],
                                   "lower": bound["lower"], "upper": bound["upper"],
                                   **experiment.evaluate_bounds(row[decoder], row["shots"], bound["lower"], bound["upper"])})
    for entry in against_bounds:
        entry["disagrees"] = bool(entry["p_value"] < 0.01 / len(against_bounds))
    tasks = [threshold.task(surface.noise_model_circuit("circuit", d, d, basis, p), max_shots=max(1, int(shots * scale)),
                            decoder="pymatching-correlated", basis=basis, distance=d, rounds=d, p=p)
             for basis, d, p, shots in SINTER_CHECK]
    pairs = []
    for from_sinter in threshold.collect(tasks, num_workers=workers):
        ours = find(rows, part="B", basis=from_sinter["basis"], distance=from_sinter["distance"], p=from_sinter["p"])
        pairs.append({"basis": from_sinter["basis"], "distance": from_sinter["distance"], "p": from_sinter["p"],
                      "count_sinter": from_sinter["count"], "shots_sinter": from_sinter["shots"],
                      "count_ours": ours["correlated"], "shots_ours": ours["shots"],
                      **experiment.compare_counts(from_sinter["count"], from_sinter["shots"], ours["correlated"], ours["shots"])})
    return {"exact_bounds_at_distance_3": {"verdict": "PASS" if not any(e["disagrees"] for e in against_bounds) else "FAIL",
                                           "table": against_bounds},
            "sinter_correlated": {**experiment.summarise_comparisons(pairs), "comparisons": pairs}}


def plot(rows, info, figure_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter

    summary = info["summary"]
    fig, axes = plt.subplots(2, 2, figsize=(12.5, 10.2), layout="constrained")
    fig.set_facecolor(plotting.SURFACE)
    filled, ring = dict(marker="o", markersize=6), dict(marker="o", markersize=6.5, markerfacecolor="none", markeredgewidth=1.5)
    plain_ticks = FuncFormatter(lambda value, _: f"{value:g}")

    def ratio_axis(ax, title, ticks):
        plotting.style_axes(ax)
        ax.axhline(1, color=plotting.AXIS, linewidth=1.2, zorder=1)
        ax.set_yscale("log")
        ax.yaxis.set_major_locator(FixedLocator(ticks))
        ax.yaxis.set_major_formatter(plain_ticks)
        ax.yaxis.set_minor_formatter(NullFormatter())
        ax.set_ylabel("R = failures of plain / failures of correlated")
        ax.set_title(title, loc="left", fontsize=9.5, color=plotting.TEXT_SECONDARY)

    def bars(ax, x, mine, colour, marker, style):
        ratio, low, high = (np.array([r[key] for r in mine]) for key in ("ratio", "ratio_low", "ratio_high"))
        ax.errorbar(x, ratio, yerr=[ratio - low, high - ratio], color=colour, linestyle=style, linewidth=1.2,
                    elinewidth=1.2, zorder=3, **marker)

    # Part B: R against the distance.
    ax = axes[0][0]
    for p_index, p in enumerate(PART_B_SHOTS):
        for basis, marker, style, shift in (("z", filled, "-", -0.07), ("x", ring, "--", 0.07)):
            mine = sorted((r for r in rows if r["part"] == "B" and r["basis"] == basis and r["p"] == p), key=lambda r: r["distance"])
            bars(ax, np.array([r["distance"] for r in mine]) + shift + 0.05 * (p_index - 1.5), mine, plotting.SERIES[p_index], marker, style)
    for entry in summary["checks"]["exact_bounds_at_distance_3"]["table"]:
        if entry["decoder"] == "plain":
            other = next(e for e in summary["checks"]["exact_bounds_at_distance_3"]["table"]
                         if e["basis"] == entry["basis"] and e["decoder"] == "correlated")
            x = 3 - 0.45 if entry["basis"] == "z" else 3 + 0.45
            ax.plot([x, x], [entry["lower"] / other["upper"], entry["upper"] / other["lower"]], color=plotting.TEXT,
                    linewidth=3, solid_capstyle="butt", zorder=4)
    ratio_axis(ax, "CIRCUIT noise: gain against the distance (above 1: correlated is better)", [0.5, 0.7, 1, 1.5, 2, 3, 5])
    ax.set_xticks(sorted({r["distance"] for r in rows if r["part"] == "B"}))
    ax.set_xlabel("Code distance (rounds = distance)")
    handles = [Line2D([], [], color=plotting.SERIES[i], marker="o", linestyle="-", label=f"p = {p:g}") for i, p in enumerate(PART_B_SHOTS)]
    handles += [Line2D([], [], color=plotting.MUTED, linestyle="-", label="Z basis", **filled),
                Line2D([], [], color=plotting.MUTED, linestyle="--", label="X basis", **ring),
                Line2D([], [], color=plotting.TEXT, linewidth=3, label="exact range, d = 3, p = 0.001 (E10.1)")]
    ax.legend(handles=handles, loc="upper left", frameon=False, fontsize=8, labelcolor=plotting.TEXT_SECONDARY)

    # Part A: the control.
    ax = axes[0][1]
    for d_index, distance in enumerate(PART_A_DISTANCES):
        for model, marker, style, shift in (("dep", filled, "-", 0.99), ("twin", ring, "--", 1.01)):
            mine = sorted((r for r in rows if r["part"] == "A" and r["model"] == model and r["distance"] == distance), key=lambda r: r["p"])
            bars(ax, np.array([r["p"] for r in mine]) * shift, mine, plotting.SERIES[d_index], marker, style)
    ratio_axis(ax, "Data and measurement noise only: DEP (X and Z linked) and TWIN (no link)", [1, 1.2, 1.5, 2, 3])
    ax.set_xlabel("Noise strength p")
    ax.set_xticks(list(PART_A_P))
    ax.xaxis.set_major_formatter(plain_ticks)
    handles = [Line2D([], [], color=plotting.SERIES[i], marker="o", linestyle="-", label=f"d = {d}") for i, d in enumerate(PART_A_DISTANCES)]
    handles += [Line2D([], [], color=plotting.MUTED, linestyle="-", label="DEP", **filled),
                Line2D([], [], color=plotting.MUTED, linestyle="--", label="TWIN (R = 1 exactly if the decoders agree)", **ring)]
    ax.legend(handles=handles, loc="upper right", frameon=False, fontsize=8, labelcolor=plotting.TEXT_SECONDARY)

    # Part C: R against p near the crossings, Z basis.
    ax = axes[1][0]
    for d_index, distance in enumerate(PART_C_DISTANCES):
        mine = sorted((r for r in rows if r["part"] == "C" and r["basis"] == "z" and r["distance"] == distance), key=lambda r: r["p"])
        p = np.array([r["p"] for r in mine])
        ax.fill_between(p, [r["ratio_low"] for r in mine], [r["ratio_high"] for r in mine], color=plotting.SERIES[d_index],
                        alpha=0.2, linewidth=0, zorder=2)
        ax.plot(p, [r["ratio"] for r in mine], color=plotting.SERIES[d_index], linewidth=1.4, zorder=3, label=f"d = {distance}")
    ratio_axis(ax, "CIRCUIT noise near the crossings of Phase 9 (Z basis; bands: 95% intervals)", [0.9, 1, 1.1, 1.2, 1.3, 1.5, 1.7, 2])
    ax.set_xlabel("Noise strength p")
    ax.legend(loc="upper right", frameon=False, fontsize=8, labelcolor=plotting.TEXT_SECONDARY)

    # Part C: the crossings of both decoders.
    ax = axes[1][1]
    plotting.style_axes(ax)
    table = summary["part_c"]["crossings"]
    pairs = list(WINDOWS["per_shot"])
    for metric_index, metric in enumerate(METRICS):
        for basis, shape, shift in (("z", "o", -0.2), ("x", "s", 0.2)):
            for decoder, face, offset in (("plain", None, -0.06), ("correlated", "none", 0.06)):
                for entry in table:
                    if (entry["basis"], entry["metric"]) != (basis, metric) or not entry[f"{decoder}_reported"]:
                        continue
                    x = pairs.index(tuple(int(v) for v in entry["pair"].split("_"))) + shift + offset
                    value, low, high = (entry[f"{decoder}_{key}"] for key in ("value", "low", "high"))
                    options = dict(marker=shape, markersize=6) if face is None else dict(marker=shape, markersize=6.5,
                                                                                         markerfacecolor="none", markeredgewidth=1.5)
                    ax.errorbar([x], [value], yerr=[[value - low], [high - value]], color=plotting.SERIES[metric_index],
                                linestyle="none", elinewidth=1.2, zorder=3, **options)
    ax.set_xticks(range(len(pairs)))
    ax.set_xticklabels([f"d = {a} and {b}" for a, b in pairs])
    ax.set_xlim(-0.6, len(pairs) + 0.5)
    ax.set_ylabel("p at which the two curves cross")
    ax.set_title("Crossings of neighbouring distances, both decoders, 95% bootstrap intervals", loc="left", fontsize=9.5,
                 color=plotting.TEXT_SECONDARY)
    handles = [Line2D([], [], color=plotting.SERIES[0], marker="o", linestyle="none", label="per shot"),
               Line2D([], [], color=plotting.SERIES[1], marker="o", linestyle="none", label="per round"),
               Line2D([], [], color=plotting.MUTED, marker="o", linestyle="none", label="Z basis"),
               Line2D([], [], color=plotting.MUTED, marker="s", linestyle="none", label="X basis"),
               Line2D([], [], color=plotting.MUTED, marker="o", markerfacecolor="none", linestyle="none", label="open: correlated")]
    ax.legend(handles=handles, loc="center right", frameon=False, fontsize=8, labelcolor=plotting.TEXT_SECONDARY)

    a, b, c = summary["part_a"], summary["part_b"], summary["part_c"]
    count = lambda part, key: part.get(key, 0)
    fig.suptitle("Plain MWPM against correlated matching on the same shots (rotated surface code, rounds = distance)",
                 x=0.012, ha="left", fontsize=12.5, color=plotting.TEXT, fontweight="bold")
    fig.supxlabel(
        f"{summary['total_shots']:.2e} shots, seed {info['seed']}; part C uses the shots of E9.3. Bars and bands: 95% intervals, statistical only. "
        f"One kind of logical error per basis.\n"
        f"TWIN shots with different predictions: {a['H1']['shots_with_different_predictions']} of {a['H1']['twin_shots']:.1e}. "
        f"Correlated better in DEP: {count(a['H2'], 'supported')} of {a['H2']['points']} points; in CIRCUIT: "
        f"{count(b['H3'], 'supported')} better, {count(b['H3'], 'contradicted')} worse, {count(b['H3'], 'undecided')} undecided of {b['H3']['points']}. "
        f"Plain counts of E9.3 reproduced: {c['reproduced']['plain_counts_equal_to_e93']} of {c['reproduced']['points']}.",
        x=0.012, ha="left", fontsize=8.5, color=plotting.TEXT_SECONDARY)
    figure_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure_path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def report(rows, info):
    columns = ["part", "model", "basis", "distance", "p", "shots", "plain", "correlated", "only_plain", "only_correlated",
               "ratio", "ratio_low", "ratio_high", "paired_p_value", "below_target"]
    formats = {"ratio": "{:.4f}", "ratio_low": "{:.4f}", "ratio_high": "{:.4f}", "paired_p_value": "{:.2e}"}
    print(experiment.markdown_table([r for r in rows if r["part"] in ("A", "B")], columns, formats=formats))
    summary = info["summary"]
    print(experiment.markdown_table(
        summary["part_c"]["crossings"],
        ["basis", "metric", "pair", "plain_value", "plain_low", "plain_high", "correlated_value", "correlated_low",
         "correlated_high", "correlated_failed_redraws", "verdict", "plain_value_minus_e93"],
        formats={key: "{:.6f}" for key in ("plain_value", "plain_low", "plain_high", "correlated_value", "correlated_low",
                                           "correlated_high")} | {"plain_value_minus_e93": "{:.1e}"}))
    short = json.loads(json.dumps(summary))
    for path in (("part_a", "H0", "comparisons"), ("part_a", "H2", "table"), ("part_b", "H3", "table"), ("part_c", "crossings"),
                 ("part_c", "H5", "table"), ("checks", "sinter_correlated", "comparisons")):
        node = short
        for key in path[:-1]:
            node = node[key]
        node.pop(path[-1], None)
    print(json.dumps(short, indent=2))
    print(f"{info['seconds']} s; git commit {info['git_commit']} (dirty: {info['git_dirty']}), versions {info['versions']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--shots-scale", type=float, default=1.0, help="use a small value only for smoke tests")
    parser.add_argument("--repeats", type=int, default=REPEATS, help="bootstrap redraws; smaller only for smoke tests")
    parser.add_argument("--workers", type=int, default=10)
    parser.add_argument("--tag", default="", help="suffix for the output file names")
    parser.add_argument("--results-dir", type=Path, default=provenance.REPO_ROOT / "results")
    parser.add_argument("--figures-dir", type=Path, default=provenance.REPO_ROOT / "figures")
    parser.add_argument("--resume", action="store_true", help="continue an interrupted run from its file")
    parser.add_argument("--plot-only", action="store_true", help="redraw the figure from the saved results")
    args = parser.parse_args()
    name = f"{NAME}_{args.tag}" if args.tag else NAME

    if not args.plot_only:
        commit, dirty = provenance.git_commit(), provenance.git_is_dirty()     # before the long run starts
        if dirty:
            print("WARNING: the code has uncommitted changes, so the recorded git commit "
                  "does not fully describe this run.")
        raw_file = args.results_dir / f"{name}_raw.jsonl"       # every finished piece; also the raw data of the run
        if raw_file.exists() and not args.resume:
            raise SystemExit(f"{raw_file} exists. Delete it for a fresh run, or pass --resume to continue it.")
        args.results_dir.mkdir(parents=True, exist_ok=True)
        started = time.time()
        planned, earlier = planned_points(args.seed, args.shots_scale)
        rows = sample(planned, args.workers, raw_file)
        sampling_seconds = time.time() - started
        print(f"  sampling: {sampling_seconds:.0f} s", flush=True)
        summary = {"part_a": part_a(rows), "part_b": part_b(rows),
                   "part_c": part_c(rows, earlier, args.repeats, args.seed, args.shots_scale == 1.0),
                   "checks": checks(rows, args.workers, args.shots_scale),
                   "total_shots": sum(r["shots"] for r in rows),
                   "points": len(rows), "points_below_target": sum(r["below_target"] for r in rows)}
        summary["follow_up_required"] = bool(summary["part_a"]["H0"]["follow_up_required"]
                                             or summary["checks"]["sinter_correlated"]["follow_up_required"])
        info = provenance.run_metadata(
            experiment=name,
            plan="docs/experiment_plan.md (sections 6 to 8, amendment 1); settings from the pilot E10.2",
            seed=args.seed,
            seeding="parts A (1) and B (2): Stim seed = seed * 10^7 + part * 10^6 + 1000 * point number + piece; part C: "
                    "the seeds of E9.3 (20261112 * 100000 + 92000 + 1000 * basis number + 100 * distance number + index "
                    "of p); bootstrap: default_rng([seed, 10, 3, decoder, basis, metric, pair]); Sinter: none",
            code="rotated surface code, rounds = distance",
            noise_models="circuit: all four of Stim's noise settings = p; dep: depolarizing on the data qubits before "
                         "every round and flipped measurement results, both p, perfect gates and resets; twin: dep with "
                         "independent X and Z errors of probability 2p/3 each (surface.noise_model_circuit)",
            decoders="plain: pymatching from circuit.detector_error_model(decompose_errors=True); correlated: the same "
                     "error list with enable_correlations=True when building and when decoding; same shots for both",
            metric="logical error rate per shot (d rounds), one kind of logical error per basis; ratio plain / correlated",
            interval="rates: Wilson, 95%; ratio: delta method on the paired counts; crossings: 95% percentile interval of "
                     f"{args.repeats} bootstrap redraws",
            windows={metric: {f"{a}_{b}": window for (a, b), window in pairs.items()} for metric, pairs in WINDOWS.items()},
            pilot_settings={"part_a_p_values": list(PART_A_P), "part_c_distances": list(PART_C_DISTANCES),
                            "cut": "part C without distance 11"},
            piece_shots=PIECE,
            shots_scale=args.shots_scale,
            workers=args.workers,
            seconds=round(time.time() - started, 1),
            sampling_seconds=round(sampling_seconds, 1),
            summary=summary,
        )
        info.update(git_commit=commit, git_dirty=dirty)
        experiment.write_results(name, rows, info, args.results_dir)
    rows, info = experiment.read_results(name, args.results_dir)
    plot(rows, info, args.figures_dir / f"{name}.png")
    report(rows, info)


if __name__ == "__main__":
    main()
