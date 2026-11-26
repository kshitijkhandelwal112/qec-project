"""Checks for Chapter 23 (the Phase 9 investigation, read critically).

Run from the repository root:  python docs/learning_companion/verification/verify_ch23.py
Read-only: imports the repository and SciPy; reads results/phase9_threshold.csv/.json and results/phase9_pilot.json. Writes nothing.
Exits 1 if a check fails. Deterministic. Written BEFORE the chapter text (decision L11): expected values are hand predictions from
the experiment log and study note, to be re-derived from the raw files (L24). A few seconds.
"""

import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

from qec import stats, threshold

bad = []
RES = Path("results")


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not ok:
        bad.append(name)


rows = list(csv.DictReader(open(RES / "phase9_threshold.csv")))
for r in rows:
    r["distance"], r["shots"], r["count"], r["p"] = int(r["distance"]), int(r["shots"]), int(r["count"]), float(r["p"])
J = json.load(open(RES / "phase9_threshold.json"))
EST = {(e["sampler"], e["basis"], e["metric"], e["estimate"]): e for e in J["estimates"]}
PAIRS = ["crossing_3_5", "crossing_5_7", "crossing_7_9", "crossing_9_11"]
v = lambda s, b, m, e: EST[(s, b, m, e)]["value"]

# ---------------------------------------------------------------- D.1 the headline rule, evaluated from the stored estimates
H = J["summary"]["headline"]
for metric, chi_pred in (("per_shot", "86.4"), ("per_round", "91.7")):
    sc = EST[("sinter", "z", metric, "scaling_all")]
    a, b = EST[("sinter", "z", metric, "crossing_7_9")], EST[("sinter", "z", metric, "crossing_9_11")]
    overlap = a["low"] <= b["high"] and b["low"] <= a["high"]
    check(f"D.1 headline rule, {metric}: chi2/dof {chi_pred} > 2 and intervals of 7-9 and 9-11 do not overlap -> no threshold estimate",
          f"{sc['chi2_per_dof']:.1f}" == chi_pred and not overlap and H[metric]["may_be_called_a_threshold_estimate"] is False
          and H[metric]["two_largest_pairs_overlap"] is False, f"7-9 [{a['low']:.6f}, {a['high']:.6f}], 9-11 [{b['low']:.6f}, {b['high']:.6f}]")
check("D.1 the headline numbers: per shot 0.007167 [0.007159, 0.007174]; per round 0.011206 [0.011198, 0.011214]",
      f"{H['per_shot']['scaling_fit_p_th']:.6f}" == "0.007167" and [f"{x:.6f}" for x in H["per_shot"]["scaling_fit_interval"]] == ["0.007159", "0.007174"]
      and f"{H['per_round']['scaling_fit_p_th']:.6f}" == "0.011206" and [f"{x:.6f}" for x in H["per_round"]["scaling_fit_interval"]] == ["0.011198", "0.011214"])
# The rule would also fail with either condition alone -- each one on its own is decisive
check("D.1 either condition alone decides: chi2/dof is 43 times the limit; the 7-9 and 9-11 gap is 0.000079 (per shot)",
      f"{EST[('sinter', 'z', 'per_shot', 'scaling_all')]['chi2_per_dof'] / 2:.0f}" == "43"
      and f"{EST[('sinter', 'z', 'per_shot', 'crossing_9_11')]['low'] - EST[('sinter', 'z', 'per_shot', 'crossing_7_9')]['high']:.6f}" == "0.000079")

# ---------------------------------------------------------------- D.2 what the figure shows: points, failures, which are used
fit = [r for r in rows if r["fit_point"] == "True"]
wide = [r for r in rows if r["fit_point"] == "False"]
check("D.2 940 points: 440 fit points per sampler + 60 Sinter-only points for the figure; 1,284,000,000 shots",
      len(fit) == 880 and len(wide) == 60 and all(r["sampler"] == "sinter" for r in wide) and sum(r["shots"] for r in rows) == 1_284_000_000)
check("D.2 no figure-only point is used in an estimate", all(r["used_in_an_estimate"] == "False" for r in wide))
few = [r for r in rows if r["count"] < 1000]
check("D.2 ten points have fewer than 1000 failures, all figure-only (d = 7 at 0.001; d = 9, 11 at 0.001 and 0.002; both bases)",
      len(few) == 10 and all(r["fit_point"] == "False" for r in few)
      and sorted((r["basis"], r["distance"], r["p"]) for r in few) == sorted((b, d, p) for b in "zx" for d, p in
                                                                           ((7, 0.001), (9, 0.001), (11, 0.001), (9, 0.002), (11, 0.002))))
used = [r for r in rows if r["used_in_an_estimate"] == "True"]
check("D.2 every point used in an estimate has at least 4,469 failures (Z, d = 11, p = 0.005, Sinter)",
      min(r["count"] for r in used) == 4469, str(min((r["count"], r["sampler"], r["basis"], r["distance"], r["p"]) for r in used)))
lo, hi = stats.wilson_interval(3, 10**7)
check("D.2 3 failures in 1e7 shots: rate 3.0e-7, Wilson 1.0e-7 to 8.8e-7", f"{lo:.1e}" == "1.0e-07" and f"{hi:.1e}" == "8.8e-07")

# Residual signs of the headline scaling fit (computed after a wrong reading of the figure, see the chapter's record)
def curv(d):
    pts = sorted((r for r in rows if r["sampler"] == "sinter" and r["basis"] == "z" and r["distance"] == d and r["fit_point"] == "True"
                  and 0.005 - 1e-9 <= r["p"] <= 0.0088 + 1e-9), key=lambda r: r["p"])
    pp = np.array([r["p"] for r in pts]); kk = np.array([r["count"] for r in pts])
    return pp, kk / 1e6, threshold.binomial_sigma(kk, 1e6)
cs = {d: curv(d) for d in (3, 5, 7, 9, 11)}
dist = np.concatenate([[d] * len(c[0]) for d, c in cs.items()])
P, R, S = (np.concatenate([c[i] for c in cs.values()]) for i in range(3))
fitd = threshold.scaling_fit(dist, P, R, S)
res = (R - threshold.scaling_curve(fitd["parameters"], dist, P)) / S
signs = {d: "".join("+" if x > 0 else "-" for x in res[dist == d]) for d in cs}
check("D.2 scaling-fit residuals are systematic: all 20 d = 3 points below the fit, all d = 5 and d = 7 above, 19 of 20 d = 11 below; "
      "largest 15.6 standard errors", signs[3] == "-" * 20 and signs[5] == signs[7] == "+" * 20 and signs[11].count("-") == 19
      and f"{np.abs(res).max():.1f}" == "15.6", str(signs))

# ---------------------------------------------------------------- D.3 the numbers
# Sinter vs seeded at 440 points, recomputed with Fisher's test from the CSV
pv = []
for r in fit:
    if r["sampler"] != "sinter":
        continue
    s2 = next(x for x in fit if x["sampler"] == "seeded" and (x["basis"], x["distance"], x["p"]) == (r["basis"], r["distance"], r["p"]))
    pv.append(stats.two_sample_p_value(r["count"], r["shots"], s2["count"], s2["shots"]))
pv = np.array(pv)
chance = stats.binomial_tail(int((pv < 0.05).sum()), 440, 0.05)
check("D.3 Sinter vs seeded, 440 Fisher p-values recomputed: none below 0.01/440 = 2.3e-5; smallest 0.0015; 21 below 0.05 "
      "(22 expected); chance of >= 21 is 0.62", len(pv) == 440 and (pv < 0.01 / 440).sum() == 0 and f"{pv.min():.4f}" == "0.0015"
      and (pv < 0.05).sum() == 21 and f"{chance:.2f}" == "0.62", f"min {pv.min():.5f}, below 0.05: {(pv < 0.05).sum()}, chance {chance:.3f}")
# z-scores of the figure's bottom-right panel: Sinter minus seeded in standard errors; about 95% within +-1.96
zs = []
for r in fit:
    if r["sampler"] == "sinter":
        s2 = next(x for x in fit if x["sampler"] == "seeded" and (x["basis"], x["distance"], x["p"]) == (r["basis"], r["distance"], r["p"]))
        a, b = r["count"] / r["shots"], s2["count"] / s2["shots"]
        zs.append((a - b) / math.sqrt(a * (1 - a) / r["shots"] + b * (1 - b) / s2["shots"]))
zs = np.array(zs)
check("D.3 figure panel 6: 419 of 440 normalised differences (95.2%) within +-1.96; largest |z| 3.2",
      (np.abs(zs) <= 1.96).sum() == 419 and f"{np.abs(zs).max():.1f}" == "3.2", f"{(np.abs(zs) <= 1.96).sum()}, max {np.abs(zs).max():.2f}")
# the 24 pairs of estimates, Sinter vs seeded, in combined bootstrap sd
diffs = []
for (s, b, m, e), x in EST.items():
    if s == "sinter":
        y = EST[("seeded", b, m, e)]
        diffs.append((abs(x["value"] - y["value"]) / math.hypot(x["sd"], y["sd"]), b, m, e))
diffs.sort(reverse=True)
check("D.3 24 pairs of estimates: largest difference 1.98 combined sd (X, per shot, 5-7); one of 24 above 1.96",
      len(diffs) == 24 and f"{diffs[0][0]:.2f}" == "1.98" and diffs[0][1:] == ("x", "per_shot", "crossing_5_7")
      and sum(d[0] > 1.96 for d in diffs) == 1, str([(round(d[0], 2),) + d[1:] for d in diffs[:3]]))
# steps between successive crossings
st = lambda b, m: [round(v("sinter", b, m, y) - v("sinter", b, m, x), 5) for x, y in zip(PAIRS, PAIRS[1:])]
check("D.3 steps per shot: Z +0.00115, +0.00020, +0.00018 (shrinking); X +0.00064, +0.00023, +0.00005",
      st("z", "per_shot") == [0.00115, 0.0002, 0.00018] and st("x", "per_shot") == [0.00064, 0.00023, 0.00005], f"{st('z', 'per_shot')}, {st('x', 'per_shot')}")
check("D.3 steps per round: Z -0.00061, -0.00079, -0.00060 (not shrinking); X -0.00084, -0.00085, -0.00051",
      st("z", "per_round") == [-0.00061, -0.00079, -0.0006] and st("x", "per_round") == [-0.00084, -0.00085, -0.00051],
      f"{st('z', 'per_round')}, {st('x', 'per_round')}")
# neighbouring intervals: overlap only for X per shot 7-9 / 9-11
ov = []
for s in ("sinter", "seeded"):
    for b in "zx":
        for m in ("per_shot", "per_round"):
            for x, y in zip(PAIRS, PAIRS[1:]):
                A, B = EST[(s, b, m, x)], EST[(s, b, m, y)]
                if A["low"] <= B["high"] and B["low"] <= A["high"]:
                    ov.append((s, b, m, x, y))
check("D.3 the only overlapping neighbouring intervals: X, per shot, 7-9 and 9-11, in both samples",
      ov == [("sinter", "x", "per_shot", "crossing_7_9", "crossing_9_11"), ("seeded", "x", "per_shot", "crossing_7_9", "crossing_9_11")], str(ov))
sx = EST[("sinter", "x", "per_shot", "scaling_all")]["chi2_per_dof"]
check("D.3 the X basis would still fail the rule on chi2 (41.4), and per round its 7-9 and 9-11 crossings are 0.0005 apart",
      f"{sx:.1f}" == "41.4" and f"{v('sinter', 'x', 'per_round', 'crossing_7_9') - v('sinter', 'x', 'per_round', 'crossing_9_11'):.4f}" == "0.0005")
chis = [e["chi2_per_dof"] for e in J["estimates"] if e["estimate"] == "scaling_all"]
chis3 = [e["chi2_per_dof"] for e in J["estimates"] if e["estimate"] == "scaling_without_3"]
check("D.3 scaling fits fail everywhere: chi2/dof 41-156 with all five distances, 6-56 without distance 3",
      41 <= min(chis) and max(chis) < 156.5 and 6 <= min(chis3) and max(chis3) < 56.5,
      f"all five {min(chis):.1f}-{max(chis):.1f}; without 3 {min(chis3):.1f}-{max(chis3):.1f}")

# ---------------------------------------------------------------- D.4 why no threshold: the hypothesis range and the metric gap
gz = v("sinter", "z", "per_round", "crossing_9_11") - v("sinter", "z", "per_shot", "crossing_9_11")
gx = v("sinter", "x", "per_round", "crossing_9_11") - v("sinter", "x", "per_shot", "crossing_9_11")
check("D.4 HYPOTHESIS range between the last per-shot and per-round crossings: Z 0.0078-0.0103, X 0.0071-0.0093; gap 0.0025 / 0.0023",
      f"{v('sinter', 'z', 'per_shot', 'crossing_9_11'):.4f}" == "0.0078" and f"{v('sinter', 'z', 'per_round', 'crossing_9_11'):.4f}" == "0.0103"
      and f"{v('sinter', 'x', 'per_shot', 'crossing_9_11'):.4f}" == "0.0071" and f"{v('sinter', 'x', 'per_round', 'crossing_9_11'):.4f}" == "0.0093"
      and f"{gz:.4f}" == "0.0025" and f"{gx:.4f}" == "0.0023")
# (my wording "about 30 times the width" mixed full width and half-width: the drift 0.00153 is 16 full widths (0.0000958) or 32 half-widths)
check("D.4 the drift (0.00153 per shot from 3-5 to 9-11, Z) is 16 times the full width of the 9-11 interval (0.0000958)",
      round((v("sinter", "z", "per_shot", "crossing_9_11") - v("sinter", "z", "per_shot", "crossing_3_5"))
            / (EST[("sinter", "z", "per_shot", "crossing_9_11")]["high"] - EST[("sinter", "z", "per_shot", "crossing_9_11")]["low"])) in range(14, 17),
      "computed ratio (drift / one interval width)")

# ---------------------------------------------------------------- D.5 what would change the conclusion: cost of larger distances
cost = json.load(open(RES / "phase9_pilot.json"))["settings_for_main_run"]["cost_by_distance"]
c = {int(k): val for k, val in cost.items()}
slope = math.log(c[11] / c[9]) / math.log(11 / 9)
print(f"     pilot cost per million shots: { {k: round(x, 1) for k, x in c.items()} }; local exponent 9->11: {slope:.2f}")
check("D.5 pilot cost per million shots 0.8, 6.2, 22.7, 59.1, 134.2 core-seconds; growth exponent between d = 9 and 11 about 4",
      [f"{c[d]:.1f}" for d in (3, 5, 7, 9, 11)] == ["0.8", "6.2", "22.7", "59.1", "134.2"] and 3.5 < slope < 4.5, f"{slope:.2f}")
# HYPOTHESIS extrapolation (not a measurement): d = 13 at ~ 134 x (13/11)^4 = 260 core-s per million; 44 x 1e6 x 2 bases -> ~6 core-h
est13 = c[11] * (13 / 11) ** slope
check("D.5 extrapolated (HYPOTHESIS) d = 13 cost: about 260 core-seconds per million shots; one more distance on the 44-point grid, two "
      "bases, 1e6 shots: about 6 core-hours", 240 < est13 < 290 and 5 < est13 * 44 * 2 / 3600 < 7.5, f"{est13:.0f} cs/1e6, {est13 * 88 / 3600:.1f} core-h")

# ---------------------------------------------------------------- D.6 X basis vs Z basis
xz = [(v("sinter", "z", m, e) - v("sinter", "x", m, e)) for m in ("per_shot", "per_round")
      for e in PAIRS + ["scaling_all", "scaling_without_3"]]
check("D.6 the X basis crosses lower than Z in all 12 Sinter rows, by 0.0001 to 0.0011",
      all(d > 0 for d in xz) and f"{min(xz):.4f}" == "0.0001" and f"{max(xz):.4f}" == "0.0011", f"{min(xz):.5f}..{max(xz):.5f}")
check("D.6 pair 3-5 per shot in the seeded sample: X and Z differ by only 0.00001 (within noise)",
      f"{abs(v('seeded', 'z', 'per_shot', 'crossing_3_5') - v('seeded', 'x', 'per_shot', 'crossing_3_5')):.5f}" == "0.00001")
more = [(next(x for x in rows if x["sampler"] == "sinter" and x["basis"] == "x" and x["distance"] == r["distance"] and x["p"] == r["p"])["count"], r["count"])
        for r in rows if r["sampler"] == "sinter" and r["basis"] == "z"]
frac = sum(a > b for a, b in more) / len(more)
ratios_low = [a / b for a, b in more if b > 0]
# (my guess, 246 of 250, was wrong: it is 249 of 250; the one exception is d = 9, p = 0.001, 16 vs 24 failures in 1e7 shots, where the
#  counts are too small to order the bases)
check("D.6 the X basis fails more often than Z at 249 of 250 Sinter points; the exception, d = 9 at p = 0.001, rests on 16 vs 24 failures",
      sum(a > b for a, b in more) == 249 and len(more) == 250
      and [(r["distance"], r["p"]) for (a, b), r in zip(more, [r for r in rows if r["sampler"] == "sinter" and r["basis"] == "z"]) if a <= b] == [(9, 0.001)], f"{sum(a > b for a, b in more)} of {len(more)}")
r3 = next(a / b for (a, b), r in zip(more, [r for r in rows if r["sampler"] == "sinter" and r["basis"] == "z"]) if r["distance"] == 3 and r["p"] == 0.001)
e91 = list(csv.DictReader(open(RES / "phase9_low_p_check.csv")))
bx = [float(next(r["lower"] for r in e91 if r["basis"] == "x" and r["p"] == q)) / float(next(r["lower"] for r in e91 if r["basis"] == "z" and r["p"] == q))
      for q in ("0.0002", "0.0005", "0.001")]
check("D.6 at d = 3, p = 0.001 the X basis has 11% more failures (8,574 vs 7,730); E9.1's exact lower bounds differ by 13.0-13.2% (p = 0.0002-0.001)",
      f"{r3:.2f}" == "1.11" and all(1.129 < b < 1.133 for b in bx), str([round(b, 4) for b in bx]))

# ---------------------------------------------------------------- D.7 exercises on the raw data
k = {d: next(r["count"] for r in rows if r["sampler"] == "sinter" and r["basis"] == "z" and r["distance"] == d and r["p"] == 0.0074)
     for d in (3, 5, 7, 9, 11)}
check("Ex 23.8 at p = 0.0074 (Z, Sinter) the per-shot counts rise from d = 3 to 7 and fall from 7 to 11 (34,927 < 40,452 < 40,587 > 39,624 > 37,835)",
      k[3] < k[5] < k[7] and k[7] > k[9] > k[11], str(k))
e74 = {d: round(threshold.per_round_rate(k[d] / 1e6, d), 5) for d in k}
check("Ex 23.8 per round at p = 0.0074 every larger code is better (below the per-round crossings)",
      all(e74[a] > e74[b] for a, b in ((3, 5), (5, 7), (7, 9), (9, 11))), str(e74))
check("Ex 23.4 P(at least 30 of 440 below 0.05) = 0.055 if all points agree", f"{stats.binomial_tail(30, 440, 0.05):.3f}" == "0.055")
check("Ex 23.5 toy model with p_th = 0.0103: (9,11) at 0.00843, (11,13) at 0.00872 (data: 0.00777 for (9,11))",
      f"{0.0103 * 9 / 11:.5f}" == "0.00843" and f"{0.0103 * 11 / 13:.5f}" == "0.00872")
c57, c79, c911 = (v("sinter", "z", "per_round", f"crossing_{a}_{b}") for a, b in ((5, 7), (7, 9), (9, 11)))
A1 = (c57 - c79) / (1 / 5 - 1 / 7); ci1 = c57 - A1 / 5
A2 = (c79 - c911) / (1 / 7 - 1 / 9); ci2 = c79 - A2 / 7
check("Ex 23.7 c_inf + A/d through (5,7),(7,9): c_inf 0.00891, predicts 0.01045 for (9,11) (data 0.01029); through (7,9),(9,11): c_inf 0.00819",
      f"{ci1:.5f}" == "0.00891" and f"{ci1 + A1 / 9:.5f}" == "0.01045" and f"{ci2:.5f}" == "0.00819")
x3 = [next(x for x in rows if x["sampler"] == "sinter" and x["basis"] == "x" and x["distance"] == 3 and x["p"] == r["p"])["count"] / r["count"]
      for r in rows if r["sampler"] == "sinter" and r["basis"] == "z" and r["distance"] == 3]
check("Ex 23.10 X/Z failure ratio at d = 3 (Sinter, all 50 p): between 1.08 and 1.13", 1.07 < min(x3) and max(x3) < 1.14 and len(x3) == 50,
      f"{min(x3):.3f}..{max(x3):.3f}")
check("Ex 23.9 the seeded counts are reproducible from the stored seeds: Z, d = 11, p = 0.005 seed 2026111292400 (formula seed*1e5 + 92000 "
      "+ 1000*basis + 100*distance index + p index, basis z = 0, d = 11 index 4, p index 0)",
      20261112 * 100000 + 92000 + 1000 * 0 + 100 * 4 + 0 == 2026111292400
      and next(r["stim_seed"] for r in rows if r["sampler"] == "seeded" and r["basis"] == "z" and r["distance"] == 11 and r["p"] == 0.005) == "2026111292400")

print()
if bad:
    print(f"{len(bad)} check(s) FAILED:", bad)
    sys.exit(1)
print("All checks passed.")
