"""Checks for Chapter 26 (reproducibility, testing and what evidence means).

Run from the repository root:  python docs/learning_companion/verification/verify_ch26.py
Read-only towards the repository: imports qec and scripts/mutation_check.py (without running it), reads results/*.json, REPORT.md and
docs/report_template.md, runs read-only git commands and `pytest --collect-only`. Writes only into a temporary directory that it deletes.
Exits 1 if a check fails. Deterministic. Written BEFORE the chapter text (decision L11): expected values are hand predictions from
the Phase 11 study note, project-state.md and decisions D11.x. About 15 seconds.
(The real run of the planted-bug check and a short reproduction are recorded separately in run_mutation_and_reproduction.output.txt.)
"""

import collections
import csv
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from qec import experiment, report, reproduce, stats

bad = []
RES = Path("results")


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not ok:
        bad.append(name)


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True)


# ---------------------------------------------------------------- D.1 reproduce, replicate, confirm
steps = reproduce.STEPS
quick = reproduce.select(steps, "quick")
full = reproduce.select(steps, "full")
kinds = collections.Counter(s.kind for s in steps)
# (my prediction "the full tier has more steps" was wrong: it has 22 too, because it REPLACES the 4 redraw/report steps of the long
#  sweeps and pilots by steps that sample them again; 22 + 4 + the planted-bug step = 27)
qn, fn = {s_.name for s_ in quick}, {s_.name for s_ in full}
check("D.1 qec.reproduce lists 27 steps: quick and full tiers have 22 each; full swaps 4 redraw/report steps for 4 that sample again; plus the planted-bug step",
      len(steps) == 27 and len(quick) == 22 and len(full) == 22 and len(fn - qn) == 4 and len(qn - fn) == 4 and len(qn | fn) == 26,
      f"full only: {sorted(fn - qn)}")
seeded = [s.name for s in quick if s.seeded]
print(f"     seeded steps in the quick tier ({len(seeded)}): {seeded}")
check("D.1 phase9_low_p_check (half Sinter, no seed) is judged by its pass rule, not cell by cell: seeded = False",
      not next(s for s in steps if s.name == "phase9_low_p_check").seeded)
C = json.load(open(RES / "phase10_compare.json"))["summary"]["part_c"]["reproduced"]
check("D.1 a reproduction inside the repository: E10.3 part C's plain counts equal E9.3's seeded counts at 352 of 352 points (same seeds)",
      C["points"] == 352 and C["plain_counts_equal_to_e93"] == 352 and C["holds"])
check("D.1 a replication inside the repository: E1.1 was re-run with another seed (results/phase1_classical_mc_seed20261112.json exists)",
      (RES / "phase1_classical_mc_seed20261112.json").exists())
check("D.1 independent-code cross-checks exist only for parts (tests/test_qiskit_crosscheck.py, tests/test_stim_crosscheck.py); no outside confirmation",
      Path("tests/test_qiskit_crosscheck.py").exists() and Path("tests/test_stim_crosscheck.py").exists())

# ---------------------------------------------------------------- D.2 seeds, provenance, clean commits
js = sorted(RES.glob("*.json"))
meta = {f.name: json.load(open(f)) for f in js}
check("D.2 all 23 results JSON files record git_commit, git_dirty and seed; git_dirty is False in every one",
      len(meta) == 23 and all({"git_commit", "git_dirty", "seed"} <= set(d) for d in meta.values())
      and all(d["git_dirty"] is False for d in meta.values()))
ok = all(git("merge-base", "--is-ancestor", d["git_commit"], "HEAD").returncode == 0 for d in meta.values())
check("D.2 every recorded commit exists in this repository's history and is an ancestor of HEAD", ok,
      f"{len({d['git_commit'] for d in meta.values()})} distinct commits")
check("D.2 versions are recorded with each run (e.g. E9.3: stim 1.16.0, pymatching 2.4.0, sinter 1.16.0)",
      meta["phase9_threshold.json"]["versions"].get("stim") == "1.16.0" and meta["phase9_threshold.json"]["versions"].get("pymatching") == "2.4.0"
      and meta["phase9_threshold.json"]["versions"].get("sinter") == "1.16.0", str(meta["phase9_threshold.json"]["versions"]))
from qec import provenance
check("D.2 'dirty' means uncommitted changes under src/, scripts/ or pyproject.toml only (provenance.CODE_PATHS): edits to tests/, docs/ "
      "or results/ do not make a run dirty (computed, not predicted)", provenance.CODE_PATHS == ("src", "scripts", "pyproject.toml"))
# The judge's rule (D11.15): integers and text exactly; floats to relative 1e-6
with tempfile.TemporaryDirectory() as tmp:
    a, b, c_, d_ = (Path(tmp) / n for n in ("a.csv", "b.csv", "c.csv", "d.csv"))
    a.write_text("count,rate,seconds\n120,0.00029799999999990945,1.0\n")
    b.write_text("count,rate,seconds\n120,0.0002980000000000002,2.5\n")            # Phase 1's real case: last digits only
    c_.write_text("count,rate,seconds\n121,0.00029799999999990945,1.0\n")           # a count differs by one
    d_.write_text("count,rate,seconds\n120,0.0002981,1.0\n")                        # a rate differs in the 4th digit
    r_ab, r_ac, r_ad = reproduce.compare_csv(a, b), reproduce.compare_csv(a, c_), reproduce.compare_csv(a, d_)
check("D.2 compare_csv: last-digit float differences 'agree to rounding'; a count differing by one and a rate differing in the 4th digit 'differ'; "
      "the seconds column is ignored", r_ab["status"] == "agrees to rounding" and r_ac["status"] == "differs" and r_ad["status"] == "differs"
      and reproduce.REL_TOL == 1e-6, f"{r_ab['status']}, {r_ac['status']}, {r_ad['status']}")
refused = []
for out in ("results", "figures/x", "src", "docs/learning_companion"):
    try:
        reproduce.check_output_dir(out, ".")
    except ValueError:
        refused.append(out)
check("D.2 a reproduction refuses to write into results/, figures/, src/ or docs/ (even the companion folder)", len(refused) == 4, str(refused))

# ---------------------------------------------------------------- D.3 tests first; planted bugs
spec = importlib.util.spec_from_file_location("mutation_check", "scripts/mutation_check.py")
mc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mc)
by_file = collections.Counter(m[1] for m in mc.MUTATIONS)
check("D.3 scripts/mutation_check.py plants 140 bugs, one at a time, in 17 library files (most in decoders.py: 24)",
      len(mc.MUTATIONS) == 140 and len(by_file) == 17 and by_file["decoders.py"] == 24, str(dict(by_file.most_common(5))))
check("D.3 Phase 11 added 31 of them (report.py 15 + reproduce.py 16): 109 at the end of Phase 10 (D10.19) + 31 = 140",
      by_file["report.py"] + by_file["reproduce.py"] == 31 and 140 - 31 == 109)
src = Path("src/qec")
missing = [m for m in mc.MUTATIONS if m[2] not in (src / m[1]).read_text()]
check("D.3 every planted bug's 'exact text to replace' still occurs in the current library file (the check is not stale)",
      not missing, f"{len(missing)} stale")
col = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q"], capture_output=True, text=True).stdout
n_tests = int(re.search(r"(\d+) tests? collected", col).group(1))
per_file = collections.Counter(line.split("::")[0] for line in col.splitlines() if "::" in line)
check("D.3 pytest collects 716 tests in 23 test files", n_tests == 716 and len(per_file) == 23, str(per_file.most_common(4)))

# ---------------------------------------------------------------- D.4 generated reports
tmpl = Path("docs/report_template.md").read_text()
holes = report.placeholders(tmpl)
# (my "48" came from counting lines with grep -c: 48 lines contain holes; there are 88 distinct holes)
check("D.4 docs/report_template.md: 48 lines contain holes, 88 distinct named holes, all filled by build_context",
      sum("{{" in line for line in tmpl.splitlines()) == 48 and len(holes) == 88, f"{len(holes)} distinct holes, {tmpl.count('{{')} openings")
built = report.build(Path("."))
check("D.4 rebuilding the report from results/ and the logs gives REPORT.md character for character",
      built == Path("REPORT.md").read_text())
try:
    report.render("{{no_such_hole}}", {})
    refuses = False
except (KeyError, ValueError):
    refuses = True
check("D.4 render refuses a hole it has no text for", refuses)
check("D.4 the report's E10.3 sentence: R = 4.09 at p = 0.003, Z, d = 11 comes from the CSV row (2,009 / 491)",
      "4.09" in built and f"{2009 / 491:.2f}" == "4.09")

# ---------------------------------------------------------------- D.5 what 716 passing tests do and do not show
row = lambda expected, inside: {"expected": expected, "p_value": 0.5, "inside_wilson": inside, "shots": 1000}
rows = [row(0.5, True) for _ in range(20)] + [row(1 - 1e-16, True)]
s = experiment.summarise(rows)
pts = s.get("points_with_random_outcome")
check("D.5 a defect the suite does not catch (C7): summarise counts a point with expected 1 - 1e-16 as 'random' (21 random points, not 20)",
      pts == 21, f"points_with_random_outcome = {pts}")
cs = list(csv.DictReader(open(RES / "phase6_random_clifford.csv")))
near = [r for r in cs if 0.0 < float(r["expected"]) < 1.0 and (float(r["expected"]) > 1 - 1e-9 or float(r["expected"]) < 1e-9)] \
    if "expected" in cs[0] else None
print(f"     E6.2 rows with 'expected' within 1e-9 of 0 or 1 but counted as random: {len(near) if near is not None else 'n/a'}")
check("D.5 the C7 effect in real data: E6.2 has 6 such rows (293 'random' points where 287 have a random outcome)",
      near is not None and len(near) == 6)
check("D.5 the suite also passes with decoders.break_even's default bound that always fails for bit-flip rates (C12): the test passes high=0.4",
      "high=0.4" in Path("tests/test_decoders.py").read_text())

check("Ex 26.5 0.97^140 = 0.014", f"{0.97 ** 140:.3f}" == "0.014")
check("Ex 26.6 1 - (1 - 1e-6)^716 = 7.2e-4", f"{1 - (1 - 1e-6) ** 716:.1e}" == "7.2e-04")
rec = Path("docs/learning_companion/verification/run_mutation_and_reproduction.output.txt")
txt = rec.read_text() if rec.exists() else ""
check("D.3 record of the real run: '140 of 140 planted bugs were caught', 140 CAUGHT lines, no MISSED; reproduction 'All 4 steps OK'",
      "140 of 140 planted bugs were caught" in txt and sum(l.startswith("CAUGHT") for l in txt.splitlines()) == 140
      and "MISSED" not in txt and "All 4 steps OK." in txt)

print()
if bad:
    print(f"{len(bad)} check(s) FAILED:", bad)
    sys.exit(1)
print("All checks passed.")
