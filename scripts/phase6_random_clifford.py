"""Phase 6 experiment B: Stim against the NumPy statevector simulator on random Clifford circuits.

Everything in this block was fixed BEFORE the first real run.

  Circuits   300 random circuits from qec.clifford.random_clifford_circuit:
             circuit i has n = 2 + (i mod 5) qubits (2 to 6), 8n operations drawn
             from H, S, X, Y, Z, CNOT, each step replaced by a measurement of a
             random qubit with probability 0.12, and all qubits measured at the end.
             Generator seed: default_rng([seed, 6, 0]).
  Ours       the exact probability of every possible measurement record, by
             following the circuit along every outcome on the statevector simulator.
  Stim       20,000 sampled records per circuit, sampler seed = seed * 1000 + i.
  Checks     for every circuit:
     1  (exact)   the state vector just before the first measurement agrees with
                  Stim's, up to a global phase;
     2  (exact)   Stim produces no record that our simulator says is impossible;
     3  (exact)   if at most 64 records are possible, Stim produces every one;
     4  (sampled) one possible record, chosen with default_rng([seed, 6, 1]) before
                  sampling, appears as often as our probability says: exact
                  two-sided binomial test.
  Noise      none. These are noiseless circuits; there is no code and no decoder.
  Agreement  PASS needs zero failures of checks 1 to 3 on all 300 circuits, and no
             circuit whose check-4 p-value is below 0.01 / 300 (Bonferroni).
  Follow-up  replicate once with seed + 1 if the chance of the observed number of
             95% Wilson-interval misses in check 4 is below 1% (rule in qec.experiment).
  Seed       20261112

This is a comparison of two simulators, not a hardware measurement.

Usage:
  python scripts/phase6_random_clifford.py               # about 1 minute
  python scripts/phase6_random_clifford.py --plot-only   # redraw from the saved CSV
"""

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np
import stim

from qec import clifford, experiment, plotting, provenance, stim_tools
from qec import statevector as sv

NAME = "phase6_random_clifford"
SEED = 20261112
CIRCUITS = 300
SHOTS = 20_000
MEASURE_PROBABILITY = 0.12
SMALL_SUPPORT = 64


def run(seed, n_circuits, shots):
    generator = np.random.default_rng([seed, 6, 0])
    chooser = np.random.default_rng([seed, 6, 1])
    rows = []
    for index in range(n_circuits):
        n = 2 + index % 5
        circuit = clifford.random_clifford_circuit(n, 8 * n, generator, MEASURE_PROBABILITY)
        stim_circuit = stim_tools.to_stim_circuit(circuit)

        # Check 1: state before the first measurement.
        first_measurement = next(i for i, (name, _) in enumerate(circuit) if name == "M")
        prefix = circuit[:first_measurement]
        simulator = stim.TableauSimulator()
        simulator.set_num_qubits(n)
        simulator.do(stim_tools.to_stim_circuit(prefix))
        state_agrees = sv.equal_up_to_global_phase(simulator.state_vector(endian="big"),
                                                   clifford.final_state(prefix, n), atol=1e-5)

        # Our exact distribution, and the record to test, chosen before sampling.
        distribution = clifford.record_distribution(circuit, n)
        possible = sorted(distribution)
        chosen = possible[int(chooser.integers(len(possible)))]
        expected = min(1.0, distribution[chosen])

        # Stim's samples.
        samples = stim_circuit.compile_sampler(seed=seed * 1000 + index).sample(shots).astype(np.uint8)
        records, counts = np.unique(samples, axis=0, return_counts=True)
        observed = {tuple(int(b) for b in record): int(c) for record, c in zip(records, counts)}
        impossible = sum(c for record, c in observed.items() if record not in distribution)
        missing = len(set(distribution) - set(observed)) if len(distribution) <= SMALL_SUPPORT else 0
        count = observed.get(chosen, 0)

        rows.append({"circuit": index, "qubits": n, "operations": len(circuit),
                     "measurements": sum(name == "M" for name, _ in circuit),
                     "possible_records": len(distribution), "state_agrees": bool(state_agrees),
                     "impossible_records_from_stim": impossible, "possible_records_never_seen": missing,
                     "shots": shots, "count": count, "expected": expected,
                     **experiment.evaluate_point(count, shots, expected)})
    return rows


def summarise(rows):
    summary = experiment.summarise(rows)
    summary["circuits"] = len(rows)
    summary["state_vector_mismatches"] = sum(not r["state_agrees"] for r in rows)
    summary["impossible_records_from_stim"] = sum(r["impossible_records_from_stim"] for r in rows)
    summary["possible_records_never_seen"] = sum(r["possible_records_never_seen"] for r in rows)
    summary["circuits_with_small_support"] = sum(r["possible_records"] <= SMALL_SUPPORT for r in rows)
    summary["largest_number_of_possible_records"] = max(r["possible_records"] for r in rows)
    exact_ok = (summary["state_vector_mismatches"] == 0 and summary["impossible_records_from_stim"] == 0
                and summary["possible_records_never_seen"] == 0)
    summary["verdict"] = "PASS" if exact_ok and summary["points_that_disagree"] == 0 else "FAIL"
    return summary


def plot(rows, info, figure_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    summary = info["summary"]
    z = np.array([(r["rate"] - r["expected"]) * math.sqrt(r["shots"] / (r["expected"] * (1 - r["expected"])))
                  for r in rows if 0 < r["expected"] < 1])
    fig, ax = plt.subplots(figsize=(7.4, 4.6), layout="constrained")
    fig.set_facecolor(plotting.SURFACE)
    edges = np.linspace(-4, 4, 25)
    centres = (edges[:-1] + edges[1:]) / 2
    density, _ = np.histogram(np.clip(z, -3.999, 3.999), bins=edges, density=True)
    ax.bar(centres, density, width=(edges[1] - edges[0]) * 0.82, color=plotting.SERIES[0], zorder=2)
    grid = np.linspace(-4, 4, 200)
    ax.plot(grid, np.exp(-grid**2 / 2) / np.sqrt(2 * np.pi), color=plotting.TEXT_SECONDARY,
            linewidth=plotting.LINE_WIDTH, zorder=3)
    ax.annotate("standard normal", xy=(1.3, 0.17), xytext=(2.1, 0.3), fontsize=9, color=plotting.TEXT_SECONDARY,
                arrowprops=dict(arrowstyle="-", color=plotting.MUTED, linewidth=0.8))
    plotting.style_axes(ax)
    ax.set_xlim(-4, 4)
    ax.set_xlabel("Stim count of the chosen record minus our prediction, in standard errors")
    ax.set_ylabel("Density")
    ax.set_title(
        f"{len(z)} circuits with a random outcome; the other {len(rows) - len(z)} are certain and matched exactly.\n"
        f"Exact checks on all {summary['circuits']} circuits: {summary['state_vector_mismatches']} state mismatches, "
        f"{summary['impossible_records_from_stim']} impossible records, "
        f"{summary['possible_records_never_seen']} possible records never seen.",
        loc="left", fontsize=9, color=plotting.TEXT_SECONDARY)
    fig.suptitle(f"Stim against the NumPy simulator on random Clifford circuits: {summary['verdict']}",
                 x=0.015, ha="left", fontsize=12.5, color=plotting.TEXT, fontweight="bold")
    figure_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure_path, dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--circuits", type=int, default=CIRCUITS, help="lower only for smoke tests")
    parser.add_argument("--shots", type=int, default=SHOTS)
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
        rows = run(args.seed, args.circuits, args.shots)
        info = provenance.run_metadata(
            experiment=name, seed=args.seed, circuits=args.circuits, shots_per_circuit=args.shots,
            seeding="circuits: default_rng([seed, 6, 0]); chosen records: default_rng([seed, 6, 1]); "
                    "Stim sampler seed = seed * 1000 + circuit index",
            noise_model="none (noiseless Clifford circuits with measurements)",
            agreement_rule="zero failures of the three exact checks, and no chosen-record p-value below "
                           "0.01 / number of circuits",
            seconds=round(time.time() - started, 1), summary=summarise(rows))
        experiment.write_results(name, rows, info, args.results_dir)
    rows, info = experiment.read_results(name, args.results_dir)
    plot(rows, info, args.figures_dir / f"{name}.png")
    print(json.dumps(info["summary"], indent=2))
    print(f"git commit {info['git_commit']} (dirty: {info['git_dirty']}), versions {info['versions']}")


if __name__ == "__main__":
    main()
