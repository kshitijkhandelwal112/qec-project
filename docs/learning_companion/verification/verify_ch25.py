"""Checks for Chapter 25 (the Phase 10 investigation, read critically).

Run from the repository root:  python docs/learning_companion/verification/verify_ch25.py
Read-only: imports the repository, NumPy, SciPy; reads results/phase10_*.csv/.json and results/phase9_threshold.csv; runs read-only
`git log` / `git show` / `git merge-base` commands. Writes nothing. Exits 1 if a check fails. Deterministic. Written BEFORE the
chapter text (decision L11): expected values are hand predictions taken from the plan, the log and the study note, re-derived here
from the raw files (L24). A few seconds.
"""

import csv
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

from qec import stats

bad = []
RES = Path("results")


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not ok:
        bad.append(name)


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout.strip()


# ---------------------------------------------------------------- D.1 the plan and its amendments (git history)
hist = git("log", "--format=%h", "--", "docs/experiment_plan.md").split()[::-1]          # oldest first
check("D.1 the plan has three commits: the plan (ee28ed2), amendment 1 (7055e87), amendment 2 (d8d931a)",
      hist == ["ee28ed2", "7055e87", "d8d931a"], str(hist))
first_files = git("show", "--name-only", "--format=", "ee28ed2").split()
check("D.1 the plan's commit touches only the plan and the decisions log (no code)",
      sorted(first_files) == ["docs/experiment_plan.md", "logs/decisions.md"], str(first_files))
anc = lambda a, b: subprocess.run(["git", "merge-base", "--is-ancestor", a, b]).returncode == 0
check("D.1 commit order: plan -> amendment 1 -> Phase 10 code (e10bfd1) -> E10.1 results (cbee8ee) -> E10.3 code (9033d74) -> amendment 2",
      anc("ee28ed2", "7055e87") and anc("7055e87", "e10bfd1") and anc("e10bfd1", "cbee8ee") and anc("cbee8ee", "9033d74")
      and anc("9033d74", "d8d931a"))
added = git("log", "--diff-filter=A", "--format=%h", "--", "tests/test_correlated.py")
check("D.1 tests/test_correlated.py was first committed in e10bfd1, AFTER amendment 1 (which reports what those tests showed)",
      added == "e10bfd1")
t = {c: int(git("show", "-s", "--format=%ct", c)) for c in ("ee28ed2", "7055e87", "e10bfd1", "cbee8ee")}
check("D.1 time stamps: plan -> amendment 1 is 7.7 minutes; amendment 1 -> code 9.4 minutes; code -> E10.1 results 1.8 minutes",
      f"{(t['7055e87'] - t['ee28ed2']) / 60:.1f}" == "7.7" and f"{(t['e10bfd1'] - t['7055e87']) / 60:.1f}" == "9.4"
      and f"{(t['cbee8ee'] - t['e10bfd1']) / 60:.1f}" == "1.8")
diff1 = git("show", "--numstat", "--format=", "7055e87").split()
diff2 = git("show", "--numstat", "--format=", "d8d931a").split()
check("D.1 both amendments only ADD lines to the plan (50 and 28 insertions, 0 deletions): the original text was not edited",
      diff1[:3] == ["50", "0", "docs/experiment_plan.md"] and diff2[:3] == ["28", "0", "docs/experiment_plan.md"], f"{diff1[:3]}, {diff2[:3]}")

# ---------------------------------------------------------------- D.2 hypotheses H0-H5, verdicts recomputed by the written rules
rows = list(csv.DictReader(open(RES / "phase10_compare.csv")))
A = [r for r in rows if r["part"] == "A"]
B = [r for r in rows if r["part"] == "B"]
C = [r for r in rows if r["part"] == "C"]
check("D.2 E10.3 has 36 part-A rows (18 points x 2 models), 34 part-B rows, 352 part-C rows; 954,000,000 shots",
      (len(A), len(B), len(C)) == (36, 34, 352) and sum(int(r["shots"]) for r in rows) == 954_000_000)
dep = {(r["distance"], r["p"]): r for r in A if r["model"] == "dep"}
twin = {(r["distance"], r["p"]): r for r in A if r["model"] == "twin"}
p0 = [stats.two_sample_p_value(int(dep[k]["plain"]), int(dep[k]["shots"]), int(twin[k]["plain"]), int(twin[k]["shots"])) for k in dep]
check("D.2 H0 holds: 0 of 18 plain DEP/TWIN Fisher p-values below 0.01/18; smallest 0.021",
      len(p0) == 18 and min(p0) > 0.01 / 18 and f"{min(p0):.3f}" == "0.021")
check("D.2 H1 holds: 0 TWIN shots (of 90,000,000) where the two decoders predict differently",
      all(int(r["only_plain"]) == 0 == int(r["only_correlated"]) for r in twin.values())
      and sum(int(r["shots"]) for r in twin.values()) == 90_000_000)


def verdict(r, m):
    pv = float(r["paired_p_value"])
    if pv < 0.01 / m:
        return "supported" if int(r["correlated"]) < int(r["plain"]) else "contradicted"
    return "undecided"


v2 = [verdict(r, 18) for r in dep.values()]
check("D.2 H2: supported at 18 of 18 DEP points (R 1.075 to 2.024)", v2.count("supported") == 18
      and f"{min(float(r['ratio']) for r in dep.values()):.3f}" == "1.075" and f"{max(float(r['ratio']) for r in dep.values()):.3f}" == "2.024")
v3 = [(verdict(r, 34), r["basis"], int(r["distance"]), r["p"]) for r in B]
cnt = {k: sum(v[0] == k for v in v3) for k in ("supported", "contradicted", "undecided")}
check("D.2 H3: supported 29, contradicted 4, undecided 1 of 34; every exception at d = 3 (so H3 as written is false)",
      cnt == {"supported": 29, "contradicted": 4, "undecided": 1} and all(d == 3 for v, _, d, _ in v3 if v != "supported"), str(cnt))
check("D.2 H3: all 26 points at d = 5 to 11 supported, R 1.25 to 4.89",
      all(v == "supported" for v, _, d, _ in v3 if d >= 5) and sum(d >= 5 for _, _, d, _ in v3) == 26
      and f"{min(float(r['ratio']) for r in B if int(r['distance']) >= 5):.2f}" == "1.25"
      and f"{max(float(r['ratio']) for r in B if int(r['distance']) >= 5):.2f}" == "4.89")
h4 = []
for basis in "zx":
    for p in ("0.001", "0.002", "0.003", "0.004"):
        pts = sorted((r for r in B if r["basis"] == basis and r["p"] == p), key=lambda r: int(r["distance"]))
        a, b = pts[0], pts[-1]
        h4.append(float(b["ratio_low"]) > float(a["ratio_high"]))
check("D.2 H4: supported at 8 of 8 (basis, p): the interval of R at the largest d lies above that at d = 3", sum(h4) == 8)
# Critical re-reading (not a pre-registered rule): H4's baseline d = 3 is exactly where single faults fool correlated matching.
# Hand prediction: with d = 5 as the baseline the intervals are still apart at all 8 combinations.
h4b = []
for basis in "zx":
    for p in ("0.001", "0.002", "0.003", "0.004"):
        pts = sorted((r for r in B if r["basis"] == basis and r["p"] == p), key=lambda r: int(r["distance"]))
        h4b.append(float(pts[-1]["ratio_low"]) > float(pts[1]["ratio_high"]))
check("D.2 (re-reading) H4 also holds with d = 5 instead of d = 3 as the baseline: 8 of 8", sum(h4b) == 8, f"{sum(h4b)} of 8")
H5 = json.load(open(RES / "phase10_compare.json"))["summary"]["part_c"]["H5"]
check("D.2 H5: supported at 1 of 6 per-shot pairs (X, 7-9: 0.00705 -> 0.00840), no estimate in the pre-set window at 5",
      H5["supported"] == 1 and H5["no estimate in the pre-set window"] == 5
      and [(t_["basis"], t_["pair"]) for t_ in H5["table"] if t_["verdict"] == "supported"] == [("x", "7_9")])

# ---------------------------------------------------------------- D.3 the distance-3 exception, exactly
EX = json.load(open(RES / "phase10_exact.json"))["exact"]
bd = {(x["model"], x["basis"], x["p"], x["decoder"]): x for x in EX["bounds"]}
rng_ = {}
for basis in "zx":
    for p in (0.0002, 0.0005, 0.001):
        pl, co = bd[("circuit", basis, p, "plain")], bd[("circuit", basis, p, "correlated")]
        rng_[(basis, p)] = (pl["lower"] / co["upper"], pl["upper"] / co["lower"])
want = {("z", 0.0002): ("0.2849", "0.2855"), ("z", 0.0005): ("0.5062", "0.5137"), ("z", 0.001): ("0.6708", "0.7139"),
        ("x", 0.0002): ("0.4263", "0.4271"), ("x", 0.0005): ("0.6827", "0.6927"), ("x", 0.001): ("0.8404", "0.8934")}
check("D.3 exact R ranges at d = 3 (CIRCUIT) from the bounds: Z 0.2849-0.2855, 0.5062-0.5137, 0.6708-0.7139; X 0.4263-0.4271, 0.6827-0.6927, 0.8404-0.8934",
      all((f"{lo:.4f}", f"{hi:.4f}") == want[k] for k, (lo, hi) in rng_.items()))
s1z = bd[("circuit", "z", 0.0002, "correlated")]["probability_1"]
s1x = bd[("circuit", "x", 0.0002, "correlated")]["probability_1"]
check("D.3 at p = 0.0002 the failing single faults alone (7.731e-5 Z, 5.154e-5 X) exceed plain matching's whole upper bound (3.152e-5, 3.568e-5)",
      f"{s1z:.3e}" == "7.731e-05" and f"{s1x:.3e}" == "5.154e-05" and s1z > bd[("circuit", "z", 0.0002, "plain")]["upper"]
      and s1x > bd[("circuit", "x", 0.0002, "plain")]["upper"])
# Two-term model 1/R = alpha/p + beta (study note, question 2), fitted to the exact mid-values at 0.0002 and 0.0005 (Z)
mid = {p: sum(rng_[("z", p)]) / 2 for p in (0.0002, 0.0005, 0.001)}
al = (1 / mid[0.0002] - 1 / mid[0.0005]) / (1 / 0.0002 - 1 / 0.0005)
be = 1 / mid[0.0002] - al / 0.0002
pred1 = 1 / (al / 0.001 + be)
pred01 = 1 / (al / 0.0001 + be)
check("D.3 two-term model 1/R = alpha/p + beta through the exact values at 0.0002 and 0.0005: predicts 0.69 at p = 0.001 (exact 0.67-0.71) "
      "and 0.16 at p = 0.0001 (an extrapolation)", f"{pred1:.2f}" == "0.69" and rng_[("z", 0.001)][0] <= pred1 <= rng_[("z", 0.001)][1]
      and f"{pred01:.2f}" == "0.16", f"alpha {al:.3e}, beta {be:.3f}")
zb = {r["p"]: float(r["ratio"]) for r in B if r["basis"] == "z" and r["distance"] == "3"}
xb = {r["p"]: float(r["ratio"]) for r in B if r["basis"] == "x" and r["distance"] == "3"}
check("D.3 sampled change-over at d = 3: Z worse at 0.001-0.003, better at 0.004; X worse at 0.001, undecided at 0.002, better at 0.003",
      [v for v, b_, d, p in v3 if b_ == "z" and d == 3] == ["contradicted"] * 3 + ["supported"]
      and [v for v, b_, d, p in v3 if b_ == "x" and d == 3] == ["contradicted", "undecided", "supported", "supported"],
      f"Z {zb}, X {xb}")
pf = {(x["basis"], x["p"], x["decoder"]): x for x in EX["pairs_of_faults"]}
check("D.3 d = 5 pairs (E10.1 part 2b): plain fooled by 0 pairs at p = 0.001 but 24 (Z) and 300 (X) at 0.004; correlated by 1,253 / 1,109 (Z) "
      "and 1,324 / 1,279 (X) of 1.4 million",
      [pf[("z", 0.001, "plain")]["failing_2"], pf[("z", 0.004, "plain")]["failing_2"], pf[("x", 0.004, "plain")]["failing_2"],
       pf[("z", 0.001, "correlated")]["failing_2"], pf[("z", 0.004, "correlated")]["failing_2"], pf[("x", 0.001, "correlated")]["failing_2"],
       pf[("x", 0.004, "correlated")]["failing_2"]] == [0, 24, 300, 1253, 1109, 1324, 1279])

# ---------------------------------------------------------------- D.4 growth of R with d (observed; mechanism HYPOTHESIS)
R3 = {b_: [float(next(r["ratio"] for r in B if r["basis"] == b_ and r["p"] == "0.003" and r["distance"] == str(d))) for d in (3, 5, 7, 9, 11)]
      for b_ in "zx"}
steps = {b_: [round(y / x, 2) for x, y in zip(v, v[1:])] for b_, v in R3.items()}
check("D.4 at p = 0.003 each step of 2 in d multiplies R by Z 1.46, 1.44, 1.51, 1.39 and X 1.38, 1.47, 1.50, 1.56",
      steps["z"] == [1.46, 1.44, 1.51, 1.39] and steps["x"] == [1.38, 1.47, 1.50, 1.56], str(steps))
# log-linear fit over d = 5..11 (computed, not predicted)
fac = {}
for b_ in "zx":
    sl = np.polyfit([5, 7, 9, 11], np.log(R3[b_][1:]), 1)[0]
    fac[b_] = math.exp(2 * sl)
print(f"     log-linear fit d = 5..11 at p = 0.003: factor per step of 2: Z {fac['z']:.2f}, X {fac['x']:.2f}")
check("D.4 a straight line in log R over d = 5..11 gives a factor of about 1.45 (Z) and 1.51 (X) per step (computed)",
      f"{fac['z']:.2f}" == "1.45" and f"{fac['x']:.2f}" == "1.51")
xz = [(float(next(r["ratio"] for r in B if r["basis"] == "x" and r["p"] == p and r["distance"] == d)),
       float(next(r["ratio"] for r in B if r["basis"] == "z" and r["p"] == p and r["distance"] == d)),
       float(next(r["ratio_low"] for r in B if r["basis"] == "x" and r["p"] == p and r["distance"] == d)),
       float(next(r["ratio_high"] for r in B if r["basis"] == "z" and r["p"] == p and r["distance"] == d)))
      for d in ("9", "11") for p in ("0.002", "0.003", "0.004") if any(r["basis"] == "z" and r["p"] == p and r["distance"] == d for r in B)]
check("D.4 at d = 9 and 11, R is larger in the X basis at 5 of 5 points; the intervals are apart at 2 (log: exploratory)",
      len(xz) == 5 and all(x > z for x, z, _, _ in xz) and sum(lo > hi for _, _, lo, hi in xz) == 2)
seqs = {d: [float(dep[(d, p)]["ratio"]) for p in ("0.012", "0.015", "0.019", "0.023", "0.027", "0.031")] for d in ("5", "7")}
check("D.4 in DEP at d = 5 and 7, R falls monotonically as p rises (1.461 -> 1.252; 2.024 -> 1.475)",
      all(all(x > y for x, y in zip(v, v[1:])) for v in seqs.values())
      and [f"{seqs[d][i]:.3f}" for d in ("5", "7") for i in (0, -1)] == ["1.461", "1.252", "2.024", "1.475"])
check("D.4 smallest correlated count in part B: 491 failures (Z, d = 11, p = 0.003); R there 4.09 (3.75-4.47)",
      min(int(r["correlated"]) for r in B) == 491)

# ---------------------------------------------------------------- D.5 crossings outside the window
tab = {(t_["basis"], t_["metric"], t_["pair"]): t_ for t_ in H5["table"]}
fails = {k: t_["correlated_failed_redraws"] for k, t_ in tab.items()}
check("D.5 failed redraws of the correlated per-shot estimates: Z 2000, 2000, 963; X 2000, 1998, 0 (rule: fewer than 5% = 100)",
      [fails[("z", "per_shot", p)] for p in ("3_5", "5_7", "7_9")] == [2000, 2000, 963]
      and [fails[("x", "per_shot", p)] for p in ("3_5", "5_7", "7_9")] == [2000, 1998, 0])
rough = {k: t_["correlated_rough_grid_crossings"][0] for k, t_ in tab.items() if t_["correlated_rough_grid_crossings"]}
above = [rough[k] >= tab[k]["window_high"] - 1e-4 for k in [("z", "per_shot", "3_5"), ("z", "per_shot", "5_7"), ("z", "per_shot", "7_9"),
                                                             ("x", "per_shot", "3_5"), ("x", "per_shot", "5_7")]]
check("D.5 at the 5 pairs without an estimate the rough grid crossing lies at or above the window's upper end "
      "(Z 0.0076 > 0.007, 0.0086 > 0.0082, 0.0088 = 0.0088; X 0.0077 > 0.007, 0.0083 > 0.0082)", all(above),
      str({k[0] + k[2]: round(v, 5) for k, v in rough.items() if k[1] == "per_shot"}))
z79 = tab[("z", "per_shot", "7_9")]
check("D.5 Z, 7-9: the fitted crossing 0.008800 sits on the window's end 0.0088, and its 'interval' [0.008721, 0.008799] does not even contain it",
      f"{z79['correlated_value']:.6f}" == "0.008800" and z79["correlated_high"] < z79["correlated_value"])
cr = json.load(open(RES / "phase10_compare.json"))["summary"]["part_c"]["crossings"]
check("D.5 plain crossings of part C equal E9.3's seeded values exactly (difference 0 at all 12, per shot and per round)",
      len(cr) == 12 and all(t_["plain_value_minus_e93"] == 0.0 for t_ in cr))
sup = [t_ for t_ in cr if t_["verdict"] == "supported"]
check("D.5 per round (described, not part of H5): correlated crossings higher at 5 of 6 pairs, by 0.00109 to 0.00184",
      sum(t_["metric"] == "per_round" for t_ in sup) == 5
      and f"{min(t_['correlated_value'] - t_['plain_value'] for t_ in sup if t_['metric'] == 'per_round'):.5f}" == "0.00109"
      and f"{max(t_['correlated_value'] - t_['plain_value'] for t_ in sup if t_['metric'] == 'per_round'):.5f}" == "0.00184")

# ---------------------------------------------------------------- D.6 post hoc checks E10.4 and E10.5
fu = list(csv.DictReader(open(RES / "phase10_followup.csv")))
FJ = json.load(open(RES / "phase10_followup.json"))
s = json.dumps(FJ)
check("D.6 E10.4 part 1: Sinter's correlated decoder 13,333 vs ours 13,335 failures in 5,000,000 shots each; Fisher p 0.995",
      f"{stats.two_sample_p_value(13333, 5_000_000, 13335, 5_000_000):.3f}" == "0.995" and "13333" in s and "13335" in s)
cp = {(r["decoder"], r["p"]): r for r in fu}
check("D.6 E10.4 part 2: correlated failing pairs 220 at p = 0.019 and 216 at 0.023 (plain 280 throughout); L rises by 0.031",
      cp[("correlated", "0.019")]["failing_2"] == "220" and cp[("correlated", "0.023")]["failing_2"] == "216"
      and all(cp[("plain", p)]["failing_2"] == "280" for p in ("0.012", "0.015", "0.019", "0.023", "0.027", "0.031"))
      and f"{float(cp[('plain', '0.023')]['lower']) / float(cp[('correlated', '0.023')]['lower']) - float(cp[('plain', '0.019')]['lower']) / float(cp[('correlated', '0.019')]['lower']):.3f}" == "0.031")
check("D.6 E10.4 part 2: all 12 sampled counts of E10.3 lie inside the exact bounds for up to 5 faults (smallest p-value 0.93)",
      all(r["inside_wilson"] == "True" for r in fu) and f"{min(float(r['p_value']) for r in fu):.2f}" == "0.93")
cc = list(csv.DictReader(open(RES / "phase10_crosscheck.csv")))
pcc = [float(r["p_value"]) for r in cc]
check("D.6 E10.5: 0 of 34 disagree (limit 0.01/34); 2 below 0.05 (chance of >= 2: 0.51); smallest 0.0025 at X, d = 7, p = 0.004",
      len(cc) == 34 and min(pcc) > 0.01 / 34 and sum(x < 0.05 for x in pcc) == 2
      and f"{stats.binomial_tail(2, 34, 0.05):.2f}" == "0.51" and f"{min(pcc):.4f}" == "0.0025"
      and (lambda r: (r["basis"], r["distance"], r["p"]))(min(cc, key=lambda r: float(r["p_value"]))) == ("x", "7", "0.004"))
check("D.6 a smallest p-value of 0.0025 among 34 independent tests happens in about 8% of runs: 1 - (1 - 0.0025)^34 = 0.082",
      f"{1 - (1 - 0.0025) ** 34:.3f}" == "0.082")
exp = 51891 / 1e7 * 1e6
check("D.6 the low sample: 4,962 plain failures where E9.3's rate predicts 5,189: 3.2 standard deviations low",
      f"{exp:.0f}" == "5189" and f"{(4962 - exp) / math.sqrt(exp):.1f}" == "-3.2")
R103 = float(next(r["ratio"] for r in B if r["basis"] == "x" and r["distance"] == "7" and r["p"] == "0.004"))
r104 = stats.paired_ratio_interval(8605, 17401, 4730)
check("D.6 R at that point is hardly affected: 2.011 in E10.3, 1.950 (1.920-1.981) in E10.4; the E10.3 interval (1.939-2.086) overlaps",
      f"{R103:.3f}" == "2.011" and [f"{x:.3f}" for x in r104] == ["1.950", "1.920", "1.981"])

# ---------------------------------------------------------------- D.7 limits of generality
tot = 1_789_000_000 + 954_000_000 + 10_000_000 + 4_000_000
check("D.7 Phase 10 sampled about 2.76e9 shots: E10.1 1.789e9 + E10.3 0.954e9 + E10.4 1e7 + Sinter 4e6 (pilot not counted)",
      f"{tot / 1e9:.2f}" == "2.76" and json.load(open(RES / "phase10_exact.json"))["summary"]["total_shots"] == 1_789_000_000)
pil = list(csv.DictReader(open(RES / "phase10_pilot.csv")))
print("     pilot columns:", list(pil[0].keys())[:14])

# ---------------------------------------------------------------- examples and exercises
check("Example 25.3 exact mid-values (Z): R = 0.2852 at 0.0002 and 0.5100 at 0.0005", f"{mid[0.0002]:.4f}" == "0.2852" and f"{mid[0.0005]:.4f}" == "0.5100")
midx = {p_: sum(rng_[("x", p_)]) / 2 for p_ in (0.0002, 0.0005, 0.001)}
alx = (1 / midx[0.0002] - 1 / midx[0.0005]) / (1 / 0.0002 - 1 / 0.0005)
bex = 1 / midx[0.0002] - alx / 0.0002
px = 1 / (alx / 0.001 + bex)
print(f"     Ex 25.5: alpha {alx:.3e}, beta {bex:.3f}, R(0.001) {px:.3f}")
check("Ex 25.5 X basis two-term model predicts R(0.001) inside the exact range 0.8404-0.8934 (computed)",
      rng_[("x", 0.001)][0] <= px <= rng_[("x", 0.001)][1], f"{px:.3f}")
c_ = math.exp((math.log(R3["z"][4]) - math.log(R3["z"][1])) / 3)
check("Ex 25.6 c from d = 5 and 11 (Z, p = 0.003): 1.444 per step; 'prediction' for d = 13: 5.91 (a hypothesis, not a result)",
      f"{c_:.3f}" == "1.444" and f"{R3['z'][4] * c_:.2f}" == "5.91", f"{c_:.4f}, {R3['z'][4] * c_:.3f}")
# (my hand value for P(>= 5), 0.093, was wrong; it is 0.026)
check("Ex 25.7 34 tests at 0.05: P(>= 2) = 0.51, P(>= 5) = 0.026", f"{stats.binomial_tail(2, 34, 0.05):.2f}" == "0.51"
      and f"{stats.binomial_tail(5, 34, 0.05):.3f}" == "0.026", f"{stats.binomial_tail(5, 34, 0.05):.4f}")
h4c = []
for basis in "zx":
    for p_ in ("0.002", "0.003", "0.004"):
        pts = sorted((r for r in B if r["basis"] == basis and r["p"] == p_), key=lambda r: int(r["distance"]))
        h4c.append(float(pts[-1]["ratio_low"]) > float(pts[2]["ratio_high"]))
check("Ex 25.10 H4 with d = 7 as baseline (6 combinations where a larger d exists): 6 of 6", sum(h4c) == 6, f"{sum(h4c)} of 6")
z35 = tab[("z", "per_shot", "7_9")]
check("Ex 25.9 the closest miss: Z, 7-9 with 963 failed redraws (48%)", fails[("z", "per_shot", "7_9")] == 963)

print()
if bad:
    print(f"{len(bad)} check(s) FAILED:", bad)
    sys.exit(1)
print("All checks passed.")
