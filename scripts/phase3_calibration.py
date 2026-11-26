"""Phase 3 calibration check: are this project's Monte Carlo counts really binomial?

Why this exists: across the earlier runs (E1.1 to E1.3 and E3.1) 12 of 106 95%
intervals missed the theory, where about 5.3 are expected. If the samplers are
correct that happens less than 1% of the time. Either that was bad luck, or the
counts scatter more than a binomial distribution allows (for example through
correlated random numbers). A few dozen points cannot tell these apart; a few
thousand can.

Everything in this block was fixed BEFORE the first real run.

  Samplers   A  classical.sample_bit_flips, p = 0.1, 100,000 bits; count the flips
                (expected fraction 0.1)
             B  noise.sample_codes on depolarizing(0.3), 100,000 draws; count the
                codes with an X part (expected fraction 0.2)
             C  classical.count_block_errors, repetition n=3, p = 0.1, 20,000 shots
                (expected fraction 3p^2 - 2p^3 = 0.028)
  Repeats    2000 independent repeats of each, with seeds
             default_rng([seed, 33, sampler_index, repeat]); seed 20261111
  Per repeat z = (count - shots*q) / sqrt(shots*q*(1-q)), and whether the 95%
             Wilson interval contains q
  If the counts are binomial: mean z is about 0, mean z^2 is about 1, and about
             5% of the intervals miss.
  Pass rule  for EACH sampler all three must hold:
               |mean z| < 0.08
               0.9 < mean z^2 < 1.1
               0.035 <= fraction of intervals that miss <= 0.065
             Each limit is a little over 3 standard deviations of that statistic
             for 2000 repeats, so a correct sampler fails by chance about 2% of
             the time over all nine checks. Verdict CALIBRATED = all nine hold.
  Power      the earlier runs had mean z^2 = 1.27 and 11% misses. If that were
             the true behaviour, mean z^2 would be about 8 standard deviations
             above the limit here.
  If it fails Phase 3 is marked INCOMPLETE until the cause is found.

CORRECTION NOTE, added 2026-11-26, AFTER the experiment (the plan above is kept
word for word as it was fixed before the run; no result or verdict changes):
  False alarm  "about 2%" overstates it. Over the three samplers the chance that
             a correct sampler set fails at least one of the nine checks is
             about 1.1%: union bound 1.13% (per sampler 3.5e-4 for mean z,
             1.6e-3 for mean z^2, 1.8e-3 for the misses), and 67 of 6,000
             simulated calibrations with exact binomial counts (1.12%, 95%
             interval 0.88% to 1.42%). The stated figure was on the safe side.
  Power      1.27 is about 8.5 standard deviations (sd = sqrt(2/2000) = 0.032)
             above 1.0, but about 5.4 above the limit 1.1 (about 4.2 with the
             larger spread an over-dispersed sampler would have). Detection
             would still have been essentially certain.
  Source: docs/learning_companion/03_volume_experiments/ch21_monte_carlo_statistics.md
             (section D.7) and docs/learning_companion/verification/verify_ch21.py;
             proposals C13 and C14 in the companion's open questions.

Usage:
  python scripts/phase3_calibration.py               # run, save, draw
  python scripts/phase3_calibration.py --plot-only   # redraw from the saved CSV
"""

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np

from qec import classical, experiment, noise, plotting, provenance, stats

NAME = "phase3_calibration"
SEED = 20261111
REPEATS = 2000
LIMITS = {"mean_z": 0.08, "mean_z2": (0.9, 1.1), "miss_fraction": (0.035, 0.065)}


def make_samplers():
    """Each sampler: (name, shots, expected fraction, function(rng) -> count)."""
    repetition = classical.repetition_code(3)
    depolarizing = noise.depolarizing(0.3)
    return [
        ("A: bit flips", 100_000, 0.1,
         lambda rng: int(classical.sample_bit_flips(100_000, 1, 0.1, rng).sum())),
        ("B: Pauli codes", 100_000, 0.2,
         lambda rng: int(noise.has_x(noise.sample_codes(depolarizing, 100_000, rng)).sum())),
        ("C: repetition n=3 decoding", 20_000, 3 * 0.1**2 - 2 * 0.1**3,
         lambda rng: classical.count_block_errors(repetition, 0.1, 20_000, rng)),
    ]


def z_score(count, shots, expected):
    return (count - shots * expected) / math.sqrt(shots * expected * (1 - expected))


def run(seed, repeats):
    rows = []
    for sampler_index, (name, shots, expected, draw) in enumerate(make_samplers()):
        for repeat in range(repeats):
            count = draw(np.random.default_rng([seed, 33, sampler_index, repeat]))
            rows.append({"sampler": name, "repeat": repeat, "shots": shots, "count": count, "expected": expected})
    return rows


def summarise(rows):
    per_sampler = {}
    for name in dict.fromkeys(row["sampler"] for row in rows):
        group = [row for row in rows if row["sampler"] == name]
        z = np.array([z_score(r["count"], r["shots"], r["expected"]) for r in group])
        misses = 0
        for r in group:
            low, high = stats.wilson_interval(r["count"], r["shots"])
            misses += not (low <= r["expected"] <= high)
        mean_z, mean_z2, miss_fraction = float(z.mean()), float((z**2).mean()), misses / len(group)
        checks = {
            "mean_z_ok": abs(mean_z) < LIMITS["mean_z"],
            "mean_z2_ok": LIMITS["mean_z2"][0] < mean_z2 < LIMITS["mean_z2"][1],
            "miss_fraction_ok": LIMITS["miss_fraction"][0] <= miss_fraction <= LIMITS["miss_fraction"][1],
        }
        per_sampler[name] = {"repeats": len(group), "shots": group[0]["shots"], "expected": group[0]["expected"],
                             "mean_z": mean_z, "mean_z2": mean_z2, "miss_fraction": miss_fraction, **checks}
    all_ok = all(v for s in per_sampler.values() for k, v in s.items() if k.endswith("_ok"))
    verdict = "CALIBRATED" if all_ok else "NOT CALIBRATED"
    if any(s["repeats"] != REPEATS for s in per_sampler.values()):
        verdict = f"NO VERDICT (the limits assume {REPEATS} repeats)"
    return {"samplers": per_sampler, "limits": LIMITS, "verdict": verdict}


def plot(rows, info, figure_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = list(info["summary"]["samplers"])
    fig, axes = plt.subplots(1, len(names), figsize=(11, 3.9), sharey=True, layout="constrained")
    fig.set_facecolor(plotting.SURFACE)
    edges = np.linspace(-4, 4, 33)
    centres = (edges[:-1] + edges[1:]) / 2
    grid = np.linspace(-4, 4, 200)
    normal = np.exp(-grid**2 / 2) / np.sqrt(2 * np.pi)
    for ax, name in zip(axes, names):
        stats_ = info["summary"]["samplers"][name]
        z = np.array([z_score(r["count"], r["shots"], r["expected"]) for r in rows if r["sampler"] == name])
        density, _ = np.histogram(np.clip(z, -3.999, 3.999), bins=edges, density=True)
        ax.bar(centres, density, width=(edges[1] - edges[0]) * 0.82, color=plotting.SERIES[0], zorder=2)
        ax.plot(grid, normal, color=plotting.TEXT_SECONDARY, linewidth=plotting.LINE_WIDTH, zorder=3)
        plotting.style_axes(ax)
        ax.set_title(f"{name}\nmean z² = {stats_['mean_z2']:.3f}, {stats_['miss_fraction']:.1%} of intervals miss",
                     loc="left", fontsize=9.5, color=plotting.TEXT_SECONDARY)
        ax.set_xlabel("z = (count - expected) / standard error")
        ax.set_xlim(-4, 4)
    axes[0].set_ylabel("Density")
    axes[0].annotate("standard normal", xy=(1.05, 0.23), xytext=(1.9, 0.33), fontsize=9,
                     color=plotting.TEXT_SECONDARY,
                     arrowprops=dict(arrowstyle="-", color=plotting.MUTED, linewidth=0.8))
    fig.suptitle(f"Calibration of the samplers: {info['summary']['verdict']} "
                 f"({info['repeats']} independent repeats each, seed {info['seed']})",
                 x=0.012, ha="left", fontsize=12.5, color=plotting.TEXT, fontweight="bold")
    figure_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure_path, dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--repeats", type=int, default=REPEATS, help="lower only for smoke tests")
    parser.add_argument("--results-dir", type=Path, default=provenance.REPO_ROOT / "results")
    parser.add_argument("--figures-dir", type=Path, default=provenance.REPO_ROOT / "figures")
    parser.add_argument("--plot-only", action="store_true")
    args = parser.parse_args()

    if not args.plot_only:
        if provenance.git_is_dirty():
            print("WARNING: the code has uncommitted changes, so the recorded git commit "
                  "does not fully describe this run.")
        started = time.time()
        rows = run(args.seed, args.repeats)
        info = provenance.run_metadata(
            experiment=NAME, seed=args.seed, repeats=args.repeats,
            seeding="numpy.random.default_rng([seed, 33, sampler_index, repeat]) for each repeat",
            seconds=round(time.time() - started, 1), summary=summarise(rows))
        experiment.write_results(NAME, rows, info, args.results_dir)
    rows, info = experiment.read_results(NAME, args.results_dir)
    plot(rows, info, args.figures_dir / f"{NAME}.png")
    print(json.dumps(info["summary"], indent=2))
    print(f"git commit {info['git_commit']} (dirty: {info['git_dirty']}), versions {info['versions']}")


if __name__ == "__main__":
    main()
