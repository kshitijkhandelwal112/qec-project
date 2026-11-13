"""Reproduce the repository (Phase 11): run the tests and the experiments again and compare with the saved results.

Everything goes into an output folder (default scratch/reproduced, which git ignores). The
committed results/ and figures/ are never written: the script refuses an output folder inside them.

Two tiers (qec.reproduce has the table of steps and the rough times):
  quick  the tests; every experiment that takes a few minutes, run again; the two long sweeps
         (E9.3, E10.3) and the pilots only redrawn or printed from their saved results.
  full   as quick, but the long sweeps and the pilots are sampled again (about three hours).
--mutation adds the planted-bug check (about nine minutes).

Every step is judged: its exit code; for steps with a seed, whether the new CSV equals the saved one
(on the same machine and library versions it should); the verdict of the new run's own pass rule;
and whether its figure was written. Steps that use Sinter cannot be repeated shot for shot, so they
are judged by their own pass rule only. The scripts of E10.3 to E10.5 read earlier results from
results/, not from the output folder.

Usage:
  python scripts/reproduce_all.py --list                       # the steps of the tier with rough times
  python scripts/reproduce_all.py --dry-run                    # the same, with the commands
  python scripts/reproduce_all.py                              # quick tier
  python scripts/reproduce_all.py --tier full --mutation       # everything
  python scripts/reproduce_all.py --only phase10_crosscheck    # named steps (any tier)
"""

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

from qec import provenance, reproduce

REPO = provenance.REPO_ROOT


def figure_written(step, out_dir):
    if not step.figure:
        return None
    path = out_dir / "figures" / step.figure
    return path.exists() and path.stat().st_size > 0


def clear_old_outputs(step, out_dir):
    """A stale file from an earlier reproduction must not make a step look as if it had worked."""
    stale = []
    if step.kind == "run" and step.results:
        stale += [out_dir / "results" / f"{step.results}.csv", out_dir / "results" / f"{step.results}.json"]
    if step.kind in ("run", "redraw") and step.figure:
        stale.append(out_dir / "figures" / step.figure)
    for path in stale:
        path.unlink(missing_ok=True)


def run_step(step, python, out_dir, workers):
    clear_old_outputs(step, out_dir)
    command = reproduce.command(step, python, REPO, out_dir, workers)
    started = time.time()
    with open(out_dir / "logs" / f"{step.name}.txt", "w") as log:
        log.write("$ " + " ".join(command) + "\n\n")
        log.flush()
        done = subprocess.run(command, cwd=REPO, stdout=log, stderr=subprocess.STDOUT)
    seconds = time.time() - started
    comparison = verdict = None
    if step.kind == "run" and step.results:
        comparison = reproduce.compare_csv(REPO / "results" / f"{step.results}.csv", out_dir / "results" / f"{step.results}.csv")
        verdict = reproduce.verdict_of(out_dir / "results" / f"{step.results}.json")
    status = reproduce.judge(step, done.returncode, comparison, verdict, figure_written(step, out_dir))
    return {"name": step.name, "status": status, "seconds": seconds, "exit_code": done.returncode,
            "comparison": comparison, "verdict": verdict, "command": command}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--tier", choices=reproduce.TIERS, default="quick")
    parser.add_argument("--mutation", action="store_true", help="also run the planted-bug check")
    parser.add_argument("--only", nargs="+", metavar="STEP", help="run only these steps (any tier)")
    parser.add_argument("--output-dir", type=Path, default=REPO / "scratch" / "reproduced")
    parser.add_argument("--workers", type=int, default=min(10, os.cpu_count() or 1))
    parser.add_argument("--list", action="store_true", help="print the steps and their rough times, and stop")
    parser.add_argument("--dry-run", action="store_true", help="print the steps with their commands, and stop")
    args = parser.parse_args()

    try:
        steps = reproduce.select(reproduce.STEPS, args.tier, mutation=args.mutation, only=args.only)
        reproduce.check_output_dir(args.output_dir, REPO)
    except ValueError as error:
        raise SystemExit(str(error))
    out_dir = args.output_dir.resolve()

    print(f"{len(steps)} steps, about {reproduce.format_minutes(reproduce.total_minutes(steps))} on 10 cores (rough)")
    for number, step in enumerate(steps, 1):
        print(f"  {number:2d}. {step.name:30s} {step.kind:8s} {reproduce.format_minutes(step.minutes):>9s}  {step.note}")
        if args.dry_run:
            print("      " + " ".join(reproduce.command(step, sys.executable, REPO, out_dir, args.workers)))
    if args.list or args.dry_run:
        return 0

    (out_dir / "logs").mkdir(parents=True, exist_ok=True)
    commit, dirty = provenance.git_commit(), provenance.git_is_dirty()
    if dirty:
        print("WARNING: uncommitted changes: the commit does not fully describe the code that is being run.")
    rows, started = [], time.time()
    try:
        for number, step in enumerate(steps, 1):
            print(f"[{number}/{len(steps)}] {step.name} ...", flush=True)
            row = run_step(step, sys.executable, out_dir, args.workers)
            rows.append(row)
            compared = "" if row["comparison"] is None else f", CSV {row['comparison']['status']}"
            print(f"      {row['status']} in {row['seconds']:.1f} s{compared}   (log: {out_dir / 'logs' / (step.name + '.txt')})", flush=True)
    finally:
        meta = {"git_commit": commit, "git_dirty": dirty, "tier": args.tier}
        text = reproduce.report_markdown(rows, meta)
        (out_dir / "reproduce_report.md").write_text(text)
        info = provenance.run_metadata(experiment="reproduce_all", tier=args.tier, mutation=args.mutation, workers=args.workers,
                                       seconds=round(time.time() - started, 1), steps=rows)
        info.update(git_commit=commit, git_dirty=dirty)
        (out_dir / "reproduce_report.json").write_text(json.dumps(info, indent=2, default=str))
        print("\n" + text)
        print(f"written to {out_dir / 'reproduce_report.md'}")
    return 0 if all(row["status"] == "OK" for row in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
