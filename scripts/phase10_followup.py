"""Phase 10 experiment E10.4 (FOLLOW-UP, post hoc): two things seen in E10.3 that deserve a closer look.

Written AFTER the results of E10.3 were seen. Both parts are therefore EXPLORATORY: they were
not in the plan (docs/experiment_plan.md) and they change no verdict of E10.3. Everything in
this block was fixed before this script ran.

  Part 1   In E10.3 one of the four comparisons with Sinter's own correlated decoder had a
           p-value of 0.0089 (X basis, distance 7, p = 0.004: 2,655 failures in Sinter's
           1,000,000 shots, 2,467 in ours). The pre-set limit (0.01 / 4) does not call that a
           disagreement; a p-value this small among four happens by chance in about 3.5% of runs.
           Recheck with five times the shots: 5,000,000 new shots through our pipeline (Stim seed =
           seed * 10^7 + 4 * 10^6 + piece number, five pieces) and 5,000,000 through Sinter with
           "pymatching-correlated" (Sinter takes no seed). Fisher's exact test of the two counts
           of the correlated decoder.
           Rule: p-value below 0.01 = "disagree" (then the statement that our correlated decoder
           behaves like Sinter's is withdrawn in the log); otherwise "agree".
           Power: a difference as large as the one seen in E10.3 (7%) would be about 5.9 standard
           deviations of the difference here.
  Part 2   In part A of E10.3 the gain R at distance 3 under DEP noise is not smooth in p:
           1.0747 at p = 0.019 and 1.1027 at p = 0.023, far outside the intervals.
           HYPOTHESIS: at distance 3 the decoders' choices on some sets of faults change in steps
           as p changes (E10.1 saw this for single faults under CIRCUIT noise), so the step is a
           property of the decoder and not of the sampling.
           Exact check, no sampling: DEP, distance 3, 3 rounds, Z basis, the six p of part A; every
           set of at most 5 faults is tried on both decoders (decoders.fault_set_terms). Reported:
           failing sets by size; the exact bounds on each failure rate; the exact range of R that
           follows; and L = (lower bound of plain) / (lower bound of correlated), which is an
           indication only, NOT a bound on R.
           Rule: the step is "reproduced by exact counting" if L rises by at least 0.014 from
           p = 0.019 to p = 0.023 (half of the sampled rise of 0.028); otherwise "not explained".
           Check: the 12 sampled counts of E10.3 against these exact bounds
           (experiment.evaluate_bounds; a count disagrees if its p-value is below 0.01 / 12).
  Seed     20261113.

This is a simulation of a mathematical model, not a hardware measurement.

Usage:
  python scripts/phase10_followup.py              # a few minutes on 10 cores
  python scripts/phase10_followup.py --report     # print the report again from the saved results
"""

import argparse
import json
import math
import multiprocessing
import time
from pathlib import Path

from qec import decoders, experiment, provenance, surface, threshold

NAME = "phase10_followup"
SEED = 20261113
BASIS, DISTANCE, P, SHOTS, PIECE = "x", 7, 0.004, 5_000_000, 1_000_000
EXACT_P = (0.012, 0.015, 0.019, 0.023, 0.027, 0.031)
MAX_WEIGHT = 5
STEP_FROM, STEP_TO, STEP_NEEDED = 0.019, 0.023, 0.014
DECODERS = ("plain", "correlated")


def exact_row(job):
    p, decoder, max_weight = job
    circuit = surface.noise_model_circuit("dep", 3, 3, "z", p)
    terms = decoders.fault_set_terms(circuit, max_weight, correlated=decoder == "correlated")
    probabilities, _, _ = decoders.fault_list(circuit)
    lower = math.fsum(term["probability"] for term in terms)               # as decoders.failure_bounds
    more = 1 - math.fsum(decoders.fault_number_distribution(probabilities, max_weight))
    row = {"model": "dep", "basis": "z", "distance": 3, "rounds": 3, "p": p, "decoder": decoder, "faults": len(probabilities)}
    for term in terms[1:]:
        row[f"failing_{term['weight']}"] = term["failing"]
        row[f"sets_{term['weight']}"] = term["sets"]
    row.update(lower=lower, upper=lower + max(0.0, more), more_than_max_weight=max(0.0, more))
    return row


def part_1(seed, scale, workers):
    piece = max(1, int(PIECE * scale))
    pieces = [("circuit", BASIS, DISTANCE, DISTANCE, P, piece, seed * 10**7 + 4 * 10**6 + k) for k in range(SHOTS // PIECE)]
    ours = threshold.paired_sweep(pieces, workers)
    total = {key: sum(row[key] for row in ours) for key in ("shots", "plain", "correlated", "both", "only_plain", "only_correlated")}
    circuit = surface.noise_model_circuit("circuit", DISTANCE, DISTANCE, BASIS, P)
    sinter_row, = threshold.collect([threshold.task(circuit, max_shots=piece * len(pieces), decoder="pymatching-correlated",
                                                    basis=BASIS, distance=DISTANCE, rounds=DISTANCE, p=P)], num_workers=workers)
    test = experiment.compare_counts(sinter_row["count"], sinter_row["shots"], total["correlated"], total["shots"])
    return {"basis": BASIS, "distance": DISTANCE, "rounds": DISTANCE, "p": P, "ours": total,
            "count_sinter": sinter_row["count"], "shots_sinter": sinter_row["shots"],
            "count_ours": total["correlated"], "shots_ours": total["shots"], **test,
            "p_value_limit": 0.01, "verdict": "disagree" if test["p_value"] < 0.01 else "agree"}


def part_2(rows, results_dir):
    sampled, _ = experiment.read_results("phase10_compare", results_dir)
    table = []
    for p in EXACT_P:
        plain, correlated = (next(r for r in rows if r["p"] == p and r["decoder"] == decoder) for decoder in DECODERS)
        from_e103 = next(r for r in sampled if r["part"] == "A" and r["model"] == "dep" and r["distance"] == 3 and r["p"] == p)
        entry = {"p": p, "ratio_of_lower_bounds": plain["lower"] / correlated["lower"],
                 "ratio_exact_low": plain["lower"] / correlated["upper"], "ratio_exact_high": plain["upper"] / correlated["lower"],
                 "ratio_sampled": from_e103["ratio"], "ratio_sampled_low": from_e103["ratio_low"],
                 "ratio_sampled_high": from_e103["ratio_high"]}
        for decoder, row in zip(DECODERS, (plain, correlated)):
            row.update(count=from_e103[decoder], shots=from_e103["shots"],
                       **experiment.evaluate_bounds(from_e103[decoder], from_e103["shots"], row["lower"], row["upper"]))
            row["disagrees"] = bool(row["p_value"] < 0.01 / (2 * len(EXACT_P)))
        table.append(entry)
    by_p = {entry["p"]: entry for entry in table}
    rise = by_p[STEP_TO]["ratio_of_lower_bounds"] - by_p[STEP_FROM]["ratio_of_lower_bounds"]
    return {"table": table, "rise_of_ratio_of_lower_bounds": rise,
            "sampled_rise": by_p[STEP_TO]["ratio_sampled"] - by_p[STEP_FROM]["ratio_sampled"], "rise_needed": STEP_NEEDED,
            "verdict": "reproduced by exact counting" if rise >= STEP_NEEDED else "not explained",
            "sampled_counts_against_bounds": "PASS" if not any(row["disagrees"] for row in rows) else "FAIL",
            "smallest_p_value": min(row["p_value"] for row in rows)}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--shots-scale", type=float, default=1.0, help="use a small value only for smoke tests")
    parser.add_argument("--max-weight", type=int, default=MAX_WEIGHT, help="largest set of faults; smaller only for smoke tests")
    parser.add_argument("--workers", type=int, default=10)
    parser.add_argument("--tag", default="", help="suffix for the output file names")
    parser.add_argument("--results-dir", type=Path, default=provenance.REPO_ROOT / "results")
    parser.add_argument("--report", action="store_true", help="print the report from the saved results")
    args = parser.parse_args()
    name = f"{NAME}_{args.tag}" if args.tag else NAME

    if not args.report:
        commit, dirty = provenance.git_commit(), provenance.git_is_dirty()
        if dirty:
            print("WARNING: the code has uncommitted changes, so the recorded git commit "
                  "does not fully describe this run.")
        started = time.time()
        jobs = [(p, decoder, args.max_weight) for p in EXACT_P for decoder in DECODERS]
        with multiprocessing.get_context("spawn").Pool(min(args.workers, len(jobs))) as pool:
            rows = pool.map(exact_row, jobs, chunksize=1)
        exact_seconds = time.time() - started
        second = part_2(rows, provenance.REPO_ROOT / "results")
        first = part_1(args.seed, args.shots_scale, args.workers)
        info = provenance.run_metadata(
            experiment=name,
            plan="none: post hoc follow-up to E10.3, exploratory; rules in the docstring of scripts/phase10_followup.py",
            seed=args.seed,
            seeding="part 1: Stim seed = seed * 10^7 + 4 * 10^6 + piece number; Sinter: none; part 2: no sampling",
            code="rotated surface code, rounds = distance",
            noise_models="part 1: circuit (all four of Stim's noise settings = p); part 2: dep (depolarizing on the data "
                         "qubits before every round and flipped measurement results, both p)",
            decoders="plain: pymatching from circuit.detector_error_model(decompose_errors=True); correlated: the same "
                     "error list with enable_correlations=True; Sinter: its decoder 'pymatching-correlated'",
            metric="logical error rate per shot (d rounds); ratio plain / correlated",
            interval=f"exact bounds from all sets of at most {args.max_weight} faults; Fisher's exact test",
            shots_scale=args.shots_scale,
            workers=args.workers,
            seconds=round(time.time() - started, 1),
            exact_seconds=round(exact_seconds, 1),
            max_weight=args.max_weight,
            part_1=first,
            part_2=second,
            total_shots=first["shots_ours"] + first["shots_sinter"],
        )
        info.update(git_commit=commit, git_dirty=dirty)
        experiment.write_results(name, rows, info, args.results_dir)
    rows, info = experiment.read_results(name, args.results_dir)
    sizes = range(1, info["max_weight"] + 1)
    print(experiment.markdown_table(rows, ["p", "decoder", "faults", *[f"failing_{w}" for w in sizes], "lower", "upper", "count",
                                           "shots", "p_value"],
                                    formats={"lower": "{:.6e}", "upper": "{:.6e}", "p_value": "{:.3f}"}))
    print(" sets by size: " + ", ".join(f"{w}: {rows[0][f'sets_{w}']:,}" for w in sizes))
    print(experiment.markdown_table(info["part_2"]["table"],
                                    ["p", "ratio_of_lower_bounds", "ratio_exact_low", "ratio_exact_high", "ratio_sampled",
                                     "ratio_sampled_low", "ratio_sampled_high"],
                                    formats={key: "{:.4f}" for key in ("ratio_of_lower_bounds", "ratio_exact_low", "ratio_exact_high",
                                                                       "ratio_sampled", "ratio_sampled_low", "ratio_sampled_high")}))
    print(json.dumps({key: value for key, value in info["part_2"].items() if key != "table"}, indent=2))
    print(json.dumps(info["part_1"], indent=2))
    print(f"{info['seconds']} s; git commit {info['git_commit']} (dirty: {info['git_dirty']}), versions {info['versions']}")


if __name__ == "__main__":
    main()
