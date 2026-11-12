"""Phase 10 experiment E10.1: plain against correlated matching at small sizes, exactly (sets of faults).

The plan is docs/experiment_plan.md (section 8, and amendment 1 in section 12), committed
before this script was written. Everything in this block was fixed BEFORE the first run.

  Part 1     Distance 3, 3 rounds. For both decoders, every set of at most three faults is
             tried (decoders.fault_set_terms). This gives, per decoder, the number of failing
             single faults, pairs and triples, and exact lower and upper bounds on its failure
             probability per shot. Points:
               CIRCUIT noise, Z and X basis, p = 0.0002, 0.0005, 0.001   (the points of E9.1)
               DEP and TWIN noise, Z basis,  p = 0.0005, 0.001, 0.002
             Reproduced check: the plain bounds for CIRCUIT must be the numbers of E9.1 (below).
             From the bounds: the ratio R = plain / correlated lies between
             plain lower / correlated upper and plain upper / correlated lower.
             H0 (exact form): the plain bounds of DEP and TWIN must overlap at every p.
  Sampled    One seeded paired sample per point (both decoders on the same shots), in 10 chunks.
  check      Shots = 10,000 / (plain lower bound), rounded up to a million, at most 400,000,000.
             Each decoder's count is compared with its bounds (experiment.evaluate_bounds).
             The two decoders share the shots, so each is judged as its own series with half of
             the 1% (decision D8.7): a count DISAGREES if its p-value is below 0.005 / 12.
             PASS = no count disagrees. This is the check of the correlated pipeline.
             Follow-up (seed + 1) if a series' number of 95% misses is improbable (below 1%).
  Part 2a    "Fewer faults than the distance should need", single faults: CIRCUIT noise,
             distances 3, 5, 7, rounds = distance, both bases, p = 0.0002, 0.0005, 0.001, 0.002,
             0.003, 0.004, 0.006, 0.008, 0.01: how many single faults fool each decoder.
  Part 2b    Pairs: CIRCUIT noise, distance 5, 5 rounds, both bases, p = 0.001 and 0.004: how
             many pairs of faults fool each decoder.
             Expectation for plain MWPM (HYPOTHESIS): none in 2a and none in 2b. For correlated
             matching no expectation is stated (the unit tests had already shown single faults
             fooling it at distance 3; amendment 1).
  Seed       20261113. Stim seed = seed * 100000 + 10000 + 100 * point number + chunk.

No number is predicted for correlated matching: its exact counts are the result.
This is a calculation on a mathematical model, not a hardware measurement.

Usage:
  python scripts/phase10_exact.py               # a few minutes on 10 cores
  python scripts/phase10_exact.py --plot-only   # redraw the figure from the saved results
"""

import argparse
import json
import math
import multiprocessing
import time
from pathlib import Path

import numpy as np

from qec import decoders, experiment, plotting, provenance, stats, surface, threshold

NAME = "phase10_exact"
SEED = 20261113
DISTANCE, ROUNDS, MAX_WEIGHT, CHUNKS = 3, 3, 3, 10
POINTS = ([("circuit", basis, p) for basis in ("z", "x") for p in (0.0002, 0.0005, 0.001)]
          + [(model, "z", p) for model in ("dep", "twin") for p in (0.0005, 0.001, 0.002)])
DECODERS = ("plain", "correlated")
TARGET_FAILURES, MAX_SHOTS = 10_000, 400_000_000
E91_BOUNDS = {                       # plain MWPM, CIRCUIT noise: the numbers of E9.1
    ("z", 0.0002): (3.1469884585131266e-05, 3.1520892338152625e-05),
    ("z", 0.0005): (0.00019470243280965034, 0.00019661536755914317),
    ("z", 0.001): (0.0007631411818011192, 0.0007917437033813314),
    ("x", 0.0002): (3.562375199168475e-05, 3.567503375163437e-05),
    ("x", 0.0005): (0.00022022712666128598, 0.00022215039754850232),
    ("x", 0.001): (0.0008621499677621263, 0.0008909084411429229),
}
SINGLES_DISTANCES = (3, 5, 7)
SINGLES_P = (0.0002, 0.0005, 0.001, 0.002, 0.003, 0.004, 0.006, 0.008, 0.01)
PAIRS_DISTANCE, PAIRS_P = 5, (0.001, 0.004)


def fault_sets(job):
    """One exact enumeration. job = (model, basis, distance, rounds, p, decoder, largest set size)."""
    model, basis, distance, rounds, p, decoder, max_weight = job
    circuit = surface.noise_model_circuit(model, distance, rounds, basis, p)
    terms = decoders.fault_set_terms(circuit, max_weight, correlated=decoder == "correlated")
    probabilities, _, _ = decoders.fault_list(circuit)
    more = max(0.0, 1 - math.fsum(decoders.fault_number_distribution(probabilities, max_weight)))
    lower = math.fsum(term["probability"] for term in terms)
    row = {"model": model, "basis": basis, "distance": distance, "rounds": rounds, "p": p, "decoder": decoder,
           "largest_set": max_weight, "faults": terms[1]["sets"], "lower": lower, "upper": lower + more}
    for term in terms[1:]:
        row[f"sets_{term['weight']}"] = term["sets"]
        row[f"failing_{term['weight']}"] = term["failing"]
        row[f"probability_{term['weight']}"] = term["probability"]
    return row


def shots_for(plain_lower, scale):
    shots = min(MAX_SHOTS, math.ceil(TARGET_FAILURES / plain_lower / 1_000_000) * 1_000_000)
    return max(CHUNKS, int(shots * scale) // CHUNKS * CHUNKS)


def find(table, **wanted):
    found, = [row for row in table if all(row[key] == value for key, value in wanted.items())]
    return found


def run(seed, scale, workers):
    jobs_1 = [(model, basis, DISTANCE, ROUNDS, p, decoder, MAX_WEIGHT) for model, basis, p in POINTS
              for decoder in DECODERS]
    jobs_2a = [("circuit", basis, d, d, p, decoder, 1) for d in SINGLES_DISTANCES for basis in ("z", "x")
               for p in SINGLES_P for decoder in DECODERS]
    jobs_2b = [("circuit", basis, PAIRS_DISTANCE, PAIRS_DISTANCE, p, decoder, 2) for basis in ("z", "x")
               for p in PAIRS_P for decoder in DECODERS]
    started = time.time()
    with multiprocessing.get_context("spawn").Pool(workers) as pool:
        exact = pool.map(fault_sets, jobs_1 + jobs_2b + jobs_2a, chunksize=1)
    bounds, pairs_table, singles = exact[:len(jobs_1)], exact[len(jobs_1):len(jobs_1) + len(jobs_2b)], exact[
        len(jobs_1) + len(jobs_2b):]
    print(f"  exact enumeration: {time.time() - started:.0f} s", flush=True)

    reproduced = 0
    for (basis, p), (lower, upper) in E91_BOUNDS.items():
        mine = find(bounds, model="circuit", basis=basis, p=p, decoder="plain")
        reproduced += math.isclose(mine["lower"], lower, rel_tol=1e-9) and math.isclose(mine["upper"], upper, rel_tol=1e-9)
    if reproduced != len(E91_BOUNDS):
        raise SystemExit(f"only {reproduced} of {len(E91_BOUNDS)} bounds of E9.1 were reproduced; nothing was sampled")

    points = []
    for index, (model, basis, p) in enumerate(POINTS):
        shots = shots_for(find(bounds, model=model, basis=basis, p=p, decoder="plain")["lower"], scale)
        points += [(model, basis, DISTANCE, ROUNDS, p, shots // CHUNKS, seed * 100_000 + 10_000 + 100 * index + chunk)
                   for chunk in range(CHUNKS)]
    started = time.time()
    chunks = threshold.paired_sweep(points, num_workers=workers)
    print(f"  sampling: {time.time() - started:.0f} s", flush=True)

    rows, paired = [], []
    for model, basis, p in POINTS:
        mine = [row for row in chunks if (row["model"], row["basis"], row["p"]) == (model, basis, p)]
        total = {key: sum(row[key] for row in mine) for key in ("shots", "plain", "correlated", "both", "only_plain",
                                                                "only_correlated")}
        exact_of = {decoder: find(bounds, model=model, basis=basis, p=p, decoder=decoder) for decoder in DECODERS}
        for decoder in DECODERS:
            lower, upper = exact_of[decoder]["lower"], exact_of[decoder]["upper"]
            rows.append({"model": model, "basis": basis, "distance": DISTANCE, "rounds": ROUNDS, "p": p,
                         "decoder": decoder, "shots": total["shots"], "count": total[decoder], "lower": lower,
                         "upper": upper, **experiment.evaluate_bounds(total[decoder], total["shots"], lower, upper)})
        ratio, low, high = stats.paired_ratio_interval(total["both"], total["only_plain"], total["only_correlated"])
        paired.append({"model": model, "basis": basis, "p": p, **total,
                       "ratio_exact_low": exact_of["plain"]["lower"] / exact_of["correlated"]["upper"],
                       "ratio_exact_high": exact_of["plain"]["upper"] / exact_of["correlated"]["lower"],
                       "ratio_sampled": ratio, "ratio_sampled_low": low, "ratio_sampled_high": high,
                       "paired_p_value": stats.paired_p_value(total["only_plain"], total["only_correlated"])})
    series = {decoder: experiment.summarise([row for row in rows if row["decoder"] == decoder], family_alpha=0.01 / 2)
              for decoder in DECODERS}
    h0 = [{"p": p, "dep": [find(bounds, model="dep", p=p, decoder="plain")[key] for key in ("lower", "upper")],
           "twin": [find(bounds, model="twin", p=p, decoder="plain")[key] for key in ("lower", "upper")]}
          for p in sorted({p for model, _, p in POINTS if model == "dep"})]
    for entry in h0:
        entry["overlap"] = bool(entry["dep"][0] <= entry["twin"][1] and entry["twin"][0] <= entry["dep"][1])
    summary = {
        "verdict": "PASS" if all(part["verdict"] == "PASS" for part in series.values()) else "FAIL",
        "series": series,
        "follow_up_required": any(part["follow_up_required"] for part in series.values()),
        "e91_bounds_reproduced": f"{reproduced} of {len(E91_BOUNDS)}",
        "h0_plain_bounds_of_dep_and_twin_overlap": h0,
        "total_shots": sum(row["shots"] for row in paired),
        "single_faults_fooling_plain": sum(row["failing_1"] for row in singles if row["decoder"] == "plain"),
        "pairs_fooling_plain_at_distance_5": sum(row["failing_2"] for row in pairs_table if row["decoder"] == "plain"),
    }
    return rows, {"bounds": bounds, "paired": paired, "single_faults": singles, "pairs_of_faults": pairs_table}, summary


def plot(rows, info, figure_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter

    fig, axes = plt.subplots(2, 2, figsize=(11.5, 8.6), layout="constrained", height_ratios=[2.2, 1.6])
    fig.set_facecolor(plotting.SURFACE)
    ring = dict(marker="o", markersize=9, markerfacecolor="none", markeredgewidth=1.8)
    panels = [("CIRCUIT noise (every operation noisy)", [("circuit", "z"), ("circuit", "x")]),
              ("Noise on data qubits and measurements only", [("dep", "z"), ("twin", "z")])]
    label = {("circuit", "z"): "Z basis", ("circuit", "x"): "X basis", ("dep", "z"): "DEP (X and Z linked by Y)",
             ("twin", "z"): "TWIN (same rates, no link)"}
    for column, (title, groups) in enumerate(panels):
        top, bottom = axes[0][column], axes[1][column]
        handles = []
        for group_index, (model, basis) in enumerate(groups):
            colour = plotting.SERIES[group_index]
            for decoder, marker, style, shift in (("plain", dict(plotting.MARKER), "-", 0.97), ("correlated", ring, "--", 1.03)):
                mine = sorted((r for r in rows if (r["model"], r["basis"], r["decoder"]) == (model, basis, decoder)),
                              key=lambda r: r["p"])
                p = np.array([r["p"] for r in mine])
                rate, low, high, lower, upper = (np.array([r[key] for r in mine]) for key in (
                    "rate", "wilson_low", "wilson_high", "lower", "upper"))
                top.plot(p, lower, color=colour, linewidth=1.2, linestyle=style, alpha=0.7, zorder=2)
                top.plot(p, rate, linestyle="none", color=colour, zorder=3, **marker)
                position = p * shift * (0.94 if group_index == 0 else 1.06)
                bottom.errorbar(position, 100 * (rate / lower - 1), yerr=[100 * (rate - low) / lower, 100 * (high - rate) / lower],
                                linestyle="none", color=colour, elinewidth=1.2, zorder=3, **marker)
                bottom.plot(position, 100 * (upper / lower - 1), linestyle="none", marker="_", markersize=9,
                            color=plotting.MUTED, zorder=2)
                handles.append(Line2D([], [], color=colour, linestyle=style, linewidth=1.2,
                                      label=f"{label[model, basis]}, {decoder}", **marker))
        values = sorted({r["p"] for r in rows if (r["model"], r["basis"]) in groups})
        for ax in (top, bottom):
            plotting.style_axes(ax)
            ax.set_xscale("log")
            ax.set_xlim(values[0] / 1.35, values[-1] * 1.35)
            ax.xaxis.set_major_locator(FixedLocator(values))
            ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}"))
            ax.xaxis.set_minor_formatter(NullFormatter())
        top.set_yscale("log")
        top.set_title(title, loc="left", fontsize=10, color=plotting.TEXT_SECONDARY)
        top.legend(handles=handles, loc="lower right", frameon=False, fontsize=8.5, handlelength=4.2,
                   labelcolor=plotting.TEXT_SECONDARY)
        bottom.axhline(0, color=plotting.AXIS, linewidth=1, zorder=1)
        bottom.set_xlabel("Noise strength p")
        if column == 0:
            top.set_ylabel("Logical error rate per shot (3 rounds)")
            bottom.set_ylabel("Sample minus exact lower bound\n(percent of the lower bound)")
        bottom.annotate("grey dash: the exact upper bound; bars: 95% Wilson intervals", xy=(0, 1), xycoords="axes fraction",
                        xytext=(6, -6), textcoords="offset points", ha="left", va="top", fontsize=8.5,
                        color=plotting.MUTED)
    summary = info["summary"]
    fig.suptitle("Distance 3, 3 rounds: plain and correlated matching against exact bounds", x=0.012, ha="left",
                 fontsize=12.5, color=plotting.TEXT, fontweight="bold")
    fig.supxlabel(
        f"Lines: exact lower bounds from all sets of at most three faults (solid: plain MWPM, dashed: correlated). "
        f"Points: samples, both decoders on the same shots\n({summary['total_shots']:.2e} shots, seed {info['seed']}). "
        f"Samples against bounds: {summary['verdict']}. Bounds of E9.1 reproduced: {summary['e91_bounds_reproduced']}.",
        x=0.012, ha="left", fontsize=8.5, color=plotting.TEXT_SECONDARY)
    figure_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure_path, dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)


def report(rows, info):
    exact = info["exact"]
    print(experiment.markdown_table(
        exact["bounds"], ["model", "basis", "p", "decoder", "faults", "failing_1", "failing_2", "failing_3", "lower", "upper"],
        formats={"lower": "{:.6e}", "upper": "{:.6e}"}))
    print(experiment.markdown_table(
        rows, ["model", "basis", "p", "decoder", "shots", "count", "rate", "lower", "upper", "p_value", "disagrees"],
        formats={"rate": "{:.6e}", "lower": "{:.6e}", "upper": "{:.6e}", "p_value": "{:.3f}"}))
    print(experiment.markdown_table(
        exact["paired"], ["model", "basis", "p", "shots", "plain", "correlated", "both", "only_plain", "only_correlated",
                          "ratio_exact_low", "ratio_exact_high", "ratio_sampled", "ratio_sampled_low", "ratio_sampled_high"],
        formats={key: "{:.4f}" for key in ("ratio_exact_low", "ratio_exact_high", "ratio_sampled", "ratio_sampled_low",
                                           "ratio_sampled_high")}))
    print("single faults that fool a decoder (CIRCUIT noise): distance, basis, decoder -> count at each p of", list(SINGLES_P))
    for d in SINGLES_DISTANCES:
        for basis in ("z", "x"):
            for decoder in DECODERS:
                mine = sorted((r for r in exact["single_faults"] if (r["distance"], r["basis"], r["decoder"]) == (d, basis, decoder)),
                              key=lambda r: r["p"])
                print(f"  d = {d}, {basis}, {decoder:10s} ({mine[0]['faults']} faults): {[r['failing_1'] for r in mine]}")
    print(experiment.markdown_table(
        exact["pairs_of_faults"], ["basis", "distance", "p", "decoder", "faults", "failing_1", "sets_2", "failing_2",
                                   "probability_1", "probability_2"],
        formats={"probability_1": "{:.4e}", "probability_2": "{:.4e}"}))
    print(json.dumps(info["summary"], indent=2))
    print(f"{info['seconds']} s; git commit {info['git_commit']} (dirty: {info['git_dirty']}), versions {info['versions']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--shots-scale", type=float, default=1.0, help="use a small value only for smoke tests")
    parser.add_argument("--workers", type=int, default=10)
    parser.add_argument("--tag", default="", help="suffix for the output file names")
    parser.add_argument("--results-dir", type=Path, default=provenance.REPO_ROOT / "results")
    parser.add_argument("--figures-dir", type=Path, default=provenance.REPO_ROOT / "figures")
    parser.add_argument("--plot-only", action="store_true", help="redraw the figure from the saved results")
    args = parser.parse_args()
    name = f"{NAME}_{args.tag}" if args.tag else NAME

    if not args.plot_only:
        commit, dirty = provenance.git_commit(), provenance.git_is_dirty()     # before the run starts
        if dirty:
            print("WARNING: the code has uncommitted changes, so the recorded git commit "
                  "does not fully describe this run.")
        started = time.time()
        rows, exact, summary = run(args.seed, args.shots_scale, args.workers)
        info = provenance.run_metadata(
            experiment=name,
            plan="docs/experiment_plan.md, section 8 (E10.1) and amendment 1",
            seed=args.seed,
            seeding=f"Stim seed = seed * 100000 + 10000 + 100 * point number + chunk ({CHUNKS} chunks per point)",
            code="rotated surface code",
            distance=DISTANCE,
            rounds=ROUNDS,
            noise_models="circuit: all four of Stim's noise settings = p; dep: depolarizing on the data qubits before "
                         "every round and flipped measurement results, both p, perfect gates and resets; twin: dep with "
                         "independent X and Z errors of probability 2p/3 each (surface.noise_model_circuit)",
            decoders="plain: pymatching from circuit.detector_error_model(decompose_errors=True); correlated: the same "
                     "error list with enable_correlations=True when building and when decoding",
            metric="logical error rate per shot (3 rounds), one kind of logical error per basis",
            prediction=f"exact bounds from all sets of at most {MAX_WEIGHT} faults, computed in this run for both "
                       "decoders; the plain bounds for circuit noise are the numbers of E9.1",
            shots_rule=f"{TARGET_FAILURES} / plain lower bound, rounded up to a million, at most {MAX_SHOTS}",
            interval="Wilson, 95%; ratio: delta method on the paired counts (stats.paired_ratio_interval)",
            shots_scale=args.shots_scale,
            workers=args.workers,
            agreement_rule="per decoder: a count disagrees if 2 * min(lower tail at the lower bound, upper tail at "
                           "the upper bound) < 0.005 / 12",
            follow_up_rule="replicate with seed + 1 if a series' number of 95% misses has a chance below 1%",
            seconds=round(time.time() - started, 1),
            exact=exact,
            summary=summary,
        )
        info.update(git_commit=commit, git_dirty=dirty)
        experiment.write_results(name, rows, info, args.results_dir)
    rows, info = experiment.read_results(name, args.results_dir)
    plot(rows, info, args.figures_dir / f"{name}.png")
    report(rows, info)


if __name__ == "__main__":
    main()
