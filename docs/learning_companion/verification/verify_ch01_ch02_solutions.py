"""Numerical answers for the exercises of Chapters 1 and 2 (used to write and check the solution files).

Run from the repository root:  python docs/learning_companion/verification/verify_ch01_ch02_solutions.py
Read-only. Prints each answer; exits 1 if a self-check fails.
"""

import csv
import itertools
import math
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

from qec import classical, stats

REPO = Path(__file__).resolve().parents[3]
bad = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not ok:
        bad.append(name)


def pmf(w, n, p):
    return math.comb(n, w) * p**w * (1 - p) ** (n - w)


def wilson(k, n, z=1.959963984540054):
    ph = k / n
    den = 1 + z * z / n
    c = (ph + z * z / (2 * n)) / den
    h = z / den * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n))
    return max(0.0, c - h), min(1.0, c + h)


print("== Chapter 1")
# 1.5
vals = [pmf(w, 5, 0.1) for w in range(6)]
print("1.5 pmf n=5 p=0.1:", [round(v, 6) for v in vals], "sum", round(sum(vals), 12), "P(W>=3) =", round(sum(vals[3:]), 6))
check("1.5 P(W>=3) = 0.00856", abs(sum(vals[3:]) - 0.00856) < 1e-12)
# 1.6
p = 0.01
exact = 1 - (1 - p) ** 7 - 7 * p * (1 - p) ** 6
print(f"1.6 n=7 p=0.01: approx 21p^2 = {21 * p * p:.6g}, exact = {exact:.6g}, ratio approx/exact = {21 * p * p / exact:.4f}")
# 1.7
print(f"1.7 1-0.998^50 = {1 - 0.998**50:.6f}; np = {50 * 0.002}")
# 1.8
k = (1 / 0.05) ** 2
print(f"1.8 failures for 5% relative error: {k:.0f}; shots at 1e-4: {k / 1e-4:.3g}")
# 1.9
lo, hi = wilson(2, 100)
rlo, rhi = stats.wilson_interval(2, 100)
wald = stats.wald_interval(2, 100)
print(f"1.9 Wilson(2,100) = [{lo:.5f}, {hi:.5f}] repo [{rlo:.5f}, {rhi:.5f}]; Wald = [{wald[0]:.5f}, {wald[1]:.5f}]")
z2 = 1.959963984540054**2
print(f"    centre = {(0.02 + z2 / 200) / (1 + z2 / 100):.5f}, half = {(1.959963984540054 / (1 + z2 / 100)) * math.sqrt(0.02 * 0.98 / 100 + z2 / 40000):.5f}")
check("1.9 own Wilson = repo", math.isclose(lo, rlo, rel_tol=1e-9) and math.isclose(hi, rhi, rel_tol=1e-9))
# 1.11
rows9 = list(csv.DictReader(open(REPO / "results/phase9_threshold.csv")))
for r in rows9:
    if r["sampler"] == "sinter" and r["basis"] == "z" and r["p"] == "0.001":
        kk = int(r["count"])
        print(f"1.11 d={r['distance']}: {kk} failures of {r['shots']}; relative SE ~ 1/sqrt(k) = {1 / math.sqrt(kk):.3f}")
# 1.12
rate9 = 24 / 1e7
print(f"1.12 d=9 p=0.001 rate {rate9:.2g}: shots for 1000 failures = {1000 / rate9:.3g}")
# 1.13 coverage (reference run)
rng = np.random.default_rng(13)
for n in (2000, 200):
    p = 0.003
    ks = rng.binomial(n, p, size=10_000)
    cov_w = np.mean([wilson(int(k), n)[0] <= p <= wilson(int(k), n)[1] for k in ks])
    cov_d = np.mean([stats.wald_interval(int(k), n)[0] <= p <= stats.wald_interval(int(k), n)[1] for k in ks])
    print(f"1.13 seed 13, p=0.003, n={n}: coverage Wilson {cov_w:.4f}, Wald {cov_d:.4f}; P(k=0) = {(1 - p) ** n:.4f}")

print("\n== Chapter 2")
# 2.5
for p in (0.01, 0.2):
    print(f"2.5 n=5 p={p}: 10p^3-15p^4+6p^5 = {10 * p**3 - 15 * p**4 + 6 * p**5:.6g}")
# 2.6 exact polynomial coefficients by expanding with Fractions
coeffs = [Fraction(0)] * 8
for w in range(4, 8):
    for j in range(7 - w + 1):     # (1-p)^(7-w) = sum_j C(7-w, j) (-p)^j
        coeffs[w + j] += math.comb(7, w) * math.comb(7 - w, j) * (-1) ** j
print("2.6 P_L(7) coefficients p^0..p^7:", [int(c) for c in coeffs])
check("2.6 P_L(7) = 35p^4 - 84p^5 + 70p^6 - 20p^7", [int(c) for c in coeffs] == [0, 0, 0, 0, 35, -84, 70, -20])
p = 0.01
pl7 = classical.repetition_failure_probability(7, p)
print(f"    P_L(7, 0.01) = {pl7:.6g}; 35p^4 = {35 * p**4:.6g}")
# 2.7
for n, approx in ((3, math.sqrt(1e-9 / 3)), (7, (1e-9 / 35) ** 0.25)):
    lo_, hi_ = 1e-9, 0.5
    for _ in range(200):
        mid = (lo_ + hi_) / 2
        lo_, hi_ = (mid, hi_) if classical.repetition_failure_probability(n, mid) < 1e-9 else (lo_, mid)
    print(f"2.7 n={n}: approximation p = {approx:.5g}; exact solution p = {lo_:.5g}")
# 2.8: Example 2.3 with seeds 7, 8, 9, 10
for seed in (7, 8, 9, 10):
    rng = np.random.default_rng(seed)
    shots, p = 200_000, 0.05
    e = (rng.random((shots, 3)) < p).astype(np.uint8)
    s1, s2 = e[:, 0] ^ e[:, 1], e[:, 1] ^ e[:, 2]
    corr = np.zeros_like(e)
    corr[(s1 == 1) & (s2 == 0), 0] = 1
    corr[(s1 == 1) & (s2 == 1), 1] = 1
    corr[(s1 == 0) & (s2 == 1), 2] = 1
    res = e ^ corr
    check(f"2.8 seed {seed}: every residual is 000 or 111", bool(((res.sum(axis=1) == 0) | (res.sum(axis=1) == 3)).all()))
    f = int(res.any(axis=1).sum())
    lo, hi = stats.wilson_interval(f, shots)
    ex = 3 * p**2 - 2 * p**3
    print(f"    seed {seed}: {f} failures, rate {f / shots:.5f}, [{lo:.5f}, {hi:.5f}], exact {ex:.5f}, inside {lo <= ex <= hi}")
# 2.9
rows1 = list(csv.DictReader(open(REPO / "results/phase1_classical_mc.csv")))
miss = [r for r in rows1 if r["inside_wilson"] == "False"]
print(f"2.9 points with formula outside the Wilson interval, all codes: {len(miss)}")
for r in miss:
    se = math.sqrt(float(r["formula"]) * (1 - float(r["formula"])) / int(r["shots"]))
    print(f"    {r['code']} p={r['p']}: rate {float(r['rate']):.5g}, formula {float(r['formula']):.5g}, "
          f"{(float(r['rate']) - float(r['formula'])) / se:+.2f} SE")
# 2.10 identity: P_L(n) - P_L(n-2) = C(n-2, t') p^t' (1-p)^t' (2p-1), t' = (n-1)/2
for n in (3, 5, 7, 9):
    for p in (0.05, 0.3, 0.45):
        t = (n - 1) // 2
        lhs = classical.repetition_failure_probability(n, p) - (p if n == 3 else classical.repetition_failure_probability(n - 2, p))
        rhs = math.comb(n - 2, t) * p**t * (1 - p) ** t * (2 * p - 1)
        if not math.isclose(lhs, rhs, rel_tol=1e-9, abs_tol=1e-15):
            bad.append(f"2.10 identity n={n} p={p}")
check("2.10 identity P_L(n) - P_L(n-2) = C(n-2,t) p^t (1-p)^t (2p-1) at 12 points", not any(b.startswith("2.10") for b in bad))
# 2.4 asymmetric channel by enumeration
q = 0.1
f000 = sum(q ** sum(e) * (1 - q) ** (3 - sum(e)) for e in itertools.product([0, 1], repeat=3) if sum(e) >= 2)
check("2.4 sending 000 through the Z-channel: P_L = 3q^2 - 2q^3", math.isclose(f000, 3 * q * q - 2 * q**3))

print()
if bad:
    print("FAILED:", bad)
    sys.exit(1)
print("All checks passed.")
