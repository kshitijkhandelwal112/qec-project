"""Checks for Chapter 24 (correlated errors, correlated matching and paired comparisons).

Run from the repository root:  python docs/learning_companion/verification/verify_ch24.py
Read-only: imports the repository, NumPy, SciPy; reads results/phase10_exact.json and results/phase10_compare.csv. Writes nothing.
Exits 1 if a check fails. Deterministic (fixed seeds). Written BEFORE the chapter text (decision L11): expected values are hand
predictions, derived in the comments. About half a minute.
"""

import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import stats as sps

from qec import decoders, stats, surface

bad = []
RES = Path("results")


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not ok:
        bad.append(name)


# ---------------------------------------------------------------- D.1 Y errors link the X and Z problems
# Hand prediction: in DEP (d = 3, r = 3, Z basis) a Y on a data qubit fires Z-type AND X-type detectors, except before the first
# round, where no X-type detector exists yet (the data start in |0>), so that Y merges with X. Linked mechanisms: 9 qubits x 2
# rounds = 18; and 76 - 18 = 58 = TWIN's mechanism count (Chapter 20).
lay = surface.rotated_layout(3)


def types(circ):
    tab = surface.detector_table(circ)
    probs, dets, obs = decoders.fault_list(circ)
    out = []
    for i in range(len(probs)):
        fired = np.nonzero(dets[i])[0]
        out.append(({"Z" if (tab[j][0], tab[j][1]) in lay.z_checks else "X" for j in fired}, probs[i], obs[i].any()))
    return out


dep = surface.noise_model_circuit("dep", 3, 3, "z", 0.001)
twin = surface.noise_model_circuit("twin", 3, 3, "z", 0.001)
td, tt = types(dep), types(twin)
linked_d = sum(t == {"Z", "X"} for t, _, _ in td)
linked_t = sum(t == {"Z", "X"} for t, _, _ in tt)
check("D.1 DEP has 18 linked mechanisms (fire Z-type and X-type detectors) = 76 - 58; TWIN has none",
      linked_d == 18 and len(td) == 76 and len(tt) == 58 and linked_t == 0, f"DEP {linked_d} of {len(td)}, TWIN {linked_t} of {len(tt)}")
q1 = (1 - math.sqrt(1 - 4 * 0.001 / 3)) / 2
yp = sorted({round(p, 12) for t, p, _ in td if t == {"Z", "X"}})
check("D.1 each linked mechanism has probability q1 = 3.3344e-4 (Stim's Y component, Chapter 20 (20.2))",
      len(yp) == 1 and abs(yp[0] - q1) < 1e-12, str(yp))

# ---------------------------------------------------------------- D.2 correlated matching: two passes, and single faults that fool it
circ = surface.memory_circuit(3, 3, "z", p=0.001)
probs, dets, obs = decoders.fault_list(circ)
plain_m, corr_m = decoders.stim_matching(circ), decoders.stim_matching(circ, correlated=True)
pp = decoders.predict(plain_m, dets)
pc = decoders.predict(corr_m, dets, correlated=True)
wrong_p = (pp != obs).any(axis=1)
wrong_c = (pc != obs).any(axis=1)
check("D.2 circuit noise, d = 3, Z, p = 0.001: plain matching is fooled by 0 of 219 single faults, correlated by 6 (E10.1)",
      wrong_p.sum() == 0 and wrong_c.sum() == 6 and len(probs) == 219)
tab = surface.detector_table(circ)
shapes = []
for i in np.nonzero(wrong_c)[0]:
    fired = np.nonzero(dets[i])[0]
    z = sum((tab[j][0], tab[j][1]) in lay.z_checks for j in fired)
    shapes.append((z, len(fired) - z, bool(obs[i].any())))
# Hand prediction: every one of the 6 fires detectors of both types (the X-type ones are what misleads the second pass)
check("D.2 each of the 6 fires both Z-type and X-type detectors (shapes: #Z, #X, flips observable)",
      all(z > 0 and x > 0 for z, x, _ in shapes), str(sorted(shapes)))
check("D.2 the study note's example shape (1 Z-type, 2 X-type detectors, flips the observable) is among them", (1, 2, True) in shapes)
cx = surface.memory_circuit(3, 3, "x", p=0.001)
px, dx, ox = decoders.fault_list(cx)
wcx = (decoders.predict(decoders.stim_matching(cx, correlated=True), dx, correlated=True) != ox).any(axis=1)
check("D.2 X basis: correlated matching is fooled by 4 of 221 single faults", wcx.sum() == 4 and len(px) == 221)
c4 = surface.memory_circuit(3, 3, "z", p=0.004)
p4, d4, o4 = decoders.fault_list(c4)
w4 = (decoders.predict(decoders.stim_matching(c4, correlated=True), d4, correlated=True) != o4).any(axis=1)
check("D.2 the number depends on p: 2 single faults at p = 0.004 (E10.1 table: 6, 6, 6, 6, 6, 2, 1, 0, 0)", w4.sum() == 2)
# Leading orders: correlated ~ (sum of 6 single-fault probabilities) ~ p; plain ~ p^2.
EX = json.load(open(RES / "phase10_exact.json"))["exact"]
b = {(x["model"], x["basis"], x["p"], x["decoder"]): x for x in EX["bounds"]}
s1 = b[("circuit", "z", 0.001, "correlated")]["probability_1"]
# (my first version compared with the plain sum of their probabilities, 4.0019e-4, and failed: the JSON stores the probability that
#  EXACTLY that fault happens and no other, p_i x prod_{j != i} (1 - p_j); the product is about exp(-0.171) = 0.84)
exact1 = sum(probs[i] * np.prod(np.delete(1 - probs, i)) for i in np.nonzero(wrong_c)[0])
check("D.2 the 6 failing single faults: sum of p_i = 4.00e-4; probability that exactly one of them (and nothing else) happens = 3.37e-4 "
      "(E10.1 JSON)", abs(s1 - exact1) < 1e-12 * s1 + 1e-18 and f"{s1:.2e}" == "3.37e-04" and f"{probs[wrong_c].sum():.2e}" == "4.00e-04",
      f"{exact1:.4e}")
# (observed, not predicted: only ONE of the 6 flips the observable; on the other five the correlated decoder predicts a flip that did not happen)
check("D.2 only 1 of the 6 flips the observable: correlated matching is fooled in both directions (computed)",
      sum(f for _, _, f in shapes) == 1)

# ---------------------------------------------------------------- D.3 paired designs: why they are powerful
# E10.1, DEP, Z, p = 0.001: both 8,041, only plain 2,035, only correlated 934 (106,000,000 shots)
P = {(x["model"], x["basis"], x["p"]): x for x in EX["paired"]}
e = P[("dep", "z", 0.001)]
a_, b_, c_ = e["both"], e["only_plain"], e["only_correlated"]
check("D.3 E10.1 DEP p = 0.001 counts: both 8,041, only plain 2,035, only correlated 934; plain 10,076, correlated 8,975",
      (a_, b_, c_, e["plain"], e["correlated"]) == (8041, 2035, 934, 10076, 8975))
se_p = math.sqrt((b_ + c_) / ((a_ + b_) * (a_ + c_)))
se_i = math.sqrt(1 / (a_ + b_) + 1 / (a_ + c_))
check("D.3 se of log R: paired 0.005730, independent samples 0.0145 (2.53 times larger; 6.4 times the shots for the same precision)",
      f"{se_p:.6f}" == "0.005730" and f"{se_i:.4f}" == "0.0145" and f"{se_i / se_p:.2f}" == "2.53" and f"{(se_i / se_p) ** 2:.1f}" == "6.4")

# ---------------------------------------------------------------- D.4 McNemar's test
z = (b_ - c_) / math.sqrt(b_ + c_)
mp = stats.paired_p_value(b_, c_)
ref = sps.binomtest(b_, b_ + c_, 0.5).pvalue
check("D.4 McNemar by hand: z = (2035 - 934)/sqrt(2969) = 20.2; exact p-value equals SciPy's binomtest (rel. 1e-6) and is below 1e-80",
      f"{z:.1f}" == "20.2" and abs(mp - ref) <= 1e-6 * ref and mp < 1e-80, f"exact {mp:.3e}, SciPy {ref:.3e}")
check("D.4 McNemar ignores the 'both' shots: the p-value is the same with both = 80,410", stats.paired_p_value(b_, c_) == mp)
# Type I error of the exact test under H0 (b, c each with probability q): simulated, 20,000 experiments, alpha 0.05
rng = np.random.default_rng([2026, 24, 4])
q, n = 1e-4, 100000
cnt = rng.multinomial(n, [q, q, 1 - 2 * q], size=20000)
rej = np.mean([stats.paired_p_value(int(x), int(y)) < 0.05 for x, y, _ in cnt])
lo, hi = stats.wilson_interval(int(round(rej * 20000)), 20000)
check("D.4 exact McNemar is conservative: under H0 it rejects at most 5% (simulated with 20 expected discordant shots)",
      hi < 0.0525 and rej > 0.02, f"rejection rate {rej:.4f} [{lo:.4f}, {hi:.4f}]")

# ---------------------------------------------------------------- D.5 the ratio R and its delta-method interval
R, Rl, Rh = stats.paired_ratio_interval(a_, b_, c_)
check("D.5 R = 10,076 / 8,975 = 1.1227, 95% interval 1.1101 to 1.1354 (E10.1)",
      f"{R:.4f}" == "1.1227" and f"{Rl:.4f}" == "1.1101" and f"{Rh:.4f}" == "1.1354")
pl, cl = b[("dep", "z", 0.001, "plain")], b[("dep", "z", 0.001, "correlated")]
check("D.5 exact range of R from the fault-set bounds: plain lower / correlated upper to plain upper / correlated lower = 1.1121 to 1.1215",
      f"{pl['lower'] / cl['upper']:.4f}" == "1.1121" and f"{pl['upper'] / cl['lower']:.4f}" == "1.1215")
check("D.5 study note question 1: with 'both' = 80,410 R becomes 82,445 / 81,344 = 1.0135",
      f"{(80410 + 2035) / (80410 + 934):.4f}" == "1.0135")
# Delta-method variance vs simulation (multinomial with E10.1's proportions, n = 106e6)
N = 106_000_000
pa, pb, pc_ = a_ / N, b_ / N, c_ / N
trueR = (pa + pb) / (pa + pc_)
sim = rng.multinomial(N, [pa, pb, pc_, 1 - pa - pb - pc_], size=4000)
logR = np.log((sim[:, 0] + sim[:, 1]) / (sim[:, 0] + sim[:, 2]))
cover = np.mean([lo_ <= trueR <= hi_ for lo_, hi_ in ((stats.paired_ratio_interval(int(x), int(y), int(w))[1:]) for x, y, w, _ in sim)])
check("D.5 simulated sd of log R (4000 experiments) agrees with the delta-method 0.00573 within 5%; coverage 0.94-0.96",
      abs(logR.std(ddof=1) / se_p - 1) < 0.05 and 0.94 <= cover <= 0.96, f"sd {logR.std(ddof=1):.5f}, coverage {cover:.4f}")
# small counts: expected both 8, only plain 4, only correlated 2  (computed, not predicted: how the interval behaves with few failures)
Ns = 1_000_000
sm = rng.multinomial(Ns, [8e-6, 4e-6, 2e-6, 1 - 14e-6], size=4000)
tr = 12 / 10
ints = [stats.paired_ratio_interval(int(x), int(y), int(w)) for x, y, w, _ in sm]
ok_ = [(l, h) for _, l, h in ints if not math.isnan(l)]
cov_s = np.mean([l <= tr <= h for l, h in ok_])
print(f"     small counts: {len(ok_)} of 4000 with an interval; coverage {cov_s:.3f}")
check("D.5 with few failures (about 14 per experiment) the delta interval's coverage is still within 0.92-0.98 (computed)",
      0.92 <= cov_s <= 0.98, f"{cov_s:.3f}")
# E10.3: every ratio, interval and McNemar p-value recomputed from the paired counts
rows = list(csv.DictReader(open(RES / "phase10_compare.csv")))
ok, nr = True, 0
for r in rows:
    A, B, C = int(r["both"]), int(r["only_plain"]), int(r["only_correlated"])
    rr = stats.paired_ratio_interval(A, B, C)
    ok &= int(r["plain"]) == A + B and int(r["correlated"]) == A + C
    ok &= all(abs(x - float(y)) <= 1e-9 * abs(x) for x, y in zip(rr, (r["ratio"], r["ratio_low"], r["ratio_high"])))
    pvr = stats.paired_p_value(B, C)
    ok &= abs(pvr - float(r["paired_p_value"])) <= 1e-9 * max(pvr, 1e-300)
    nr += 1
check("D.5 all 422 rows of E10.3: plain = both + only plain, correlated = both + only correlated; R, interval and McNemar p recomputed (1e-9)",
      ok and nr == 422)

# ---------------------------------------------------------------- D.6 control experiments: TWIN
tw = [P[("twin", "z", p)] for p in (0.0005, 0.001, 0.002)]
check("D.6 E10.1 TWIN: 0 shots where only one decoder fails, at all three p (533,000,000 shots)",
      all(x["only_plain"] == 0 == x["only_correlated"] for x in tw) and sum(x["shots"] for x in tw) == 533_000_000)
h0 = json.load(open(RES / "phase10_exact.json"))["summary"]["h0_plain_bounds_of_dep_and_twin_overlap"]
check("D.6 plain matching's exact bounds in DEP and TWIN overlap at all three p (Theorem 20.1)", all(x["overlap"] for x in h0) and len(h0) == 3)
A_ = [r for r in rows if r["part"] == "A"]
dep_rows = [r for r in A_ if r["model"] == "dep"]
check("D.6 E10.3 part A: in DEP all 18 intervals of R lie above 1 (smallest lower end 1.07)",
      len(dep_rows) == 18 and all(float(r["ratio_low"]) > 1 for r in dep_rows), f"{min(float(r['ratio_low']) for r in dep_rows):.4f}")
# the exact R ranges in TWIN include 1 (they come from bounds, so they are not exactly 1)
check("D.6 E10.1 exact R ranges in TWIN contain 1 (0.9985-1.0015, 0.9942-1.0058, 0.9780-1.0225)",
      all(P[("twin", "z", p)]["ratio_exact_low"] <= 1 <= P[("twin", "z", p)]["ratio_exact_high"] for p in (0.0005, 0.001, 0.002)))

# ---------------------------------------------------------------- exercises
# (hand 0.0080; it is 0.00792)
check("Ex 24.4 McNemar with 30 vs 12 discordant shots: exact two-sided p = 0.0079; normal z = 2.78",
      f"{stats.paired_p_value(30, 12):.4f}" == "0.0079" and f"{(30 - 12) / math.sqrt(42):.2f}" == "2.78",
      f"{stats.paired_p_value(30, 12):.5f}")
r5 = stats.paired_ratio_interval(100, 30, 12)
# (hand upper end 1.30; it is 1.2896)
check("Ex 24.5 both 100, only first 30, only second 12: R = 130/112 = 1.161, interval 1.04 to 1.29", f"{r5[0]:.3f}" == "1.161"
      and f"{r5[1]:.2f}" == "1.04" and f"{r5[2]:.2f}" == "1.29", str([round(x, 4) for x in r5]))

pv4 = [stats.paired_p_value(k, 4 - k) for k in range(5)]
check("Ex 24.7 m = 4: p-values 0.125, 0.625, 1, 0.625, 0.125; true rejection probability at 0.05 is 0 (the test can never reject)",
      [round(x, 3) for x in pv4] == [0.125, 0.625, 1.0, 0.625, 0.125], str([round(x, 4) for x in pv4]))
check("Ex 24.8 at p = 0.01: P(Z part | X part) = 1/2 (DEP) vs 2p/3 = 0.0067 (TWIN): 75 times", f"{0.5 / (2 * 0.01 / 3):.0f}" == "75")
check("D.6 sampled TWIN shots without a discordant one: 533,000,000 (E10.1) + 90,000,000 (E10.3) = 623,000,000",
      sum(int(r["shots"]) for r in A_ if r["model"] == "twin") == 90_000_000
      and all(int(r["only_plain"]) == 0 == int(r["only_correlated"]) for r in A_ if r["model"] == "twin"))

print()
if bad:
    print(f"{len(bad)} check(s) FAILED:", bad)
    sys.exit(1)
print("All checks passed.")
