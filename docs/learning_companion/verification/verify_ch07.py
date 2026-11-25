"""Checks for Chapter 7 (quantum noise: Pauli channels, depolarizing noise, sampling vs exact, noise levels, E3.1).

Run from the repository root:  python docs/learning_companion/verification/verify_ch07.py
Read-only: imports the repository and reads results/phase3_channel_statistics.csv and .json; writes nothing.
Exits 1 if a check fails. Every number quoted in Chapter 7 and its solutions is produced or checked here.
"""

import csv
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np

from qec import codes, noise, pauli, stats
from qec import statevector as sv

REPO = Path(__file__).resolve().parents[3]
bad = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not ok:
        bad.append(name)


I2, X, Y, Z, H = sv.I2, sv.X, sv.Y, sv.Z, sv.H
s2 = np.sqrt(2)
zero, one = np.array([1, 0], dtype=complex), np.array([0, 1], dtype=complex)
plus, minus = np.array([1, 1]) / s2, np.array([1, -1]) / s2
rng = np.random.default_rng(20261125)


def rstate(n):
    a = rng.normal(size=2**n) + 1j * rng.normal(size=2**n)
    return a / np.linalg.norm(a)


def binom_tail(k, n, q):
    return sum(math.comb(n, j) * q**j * (1 - q) ** (n - j) for j in range(k, n + 1))


# --- D.2 channel tables ------------------------------------------------------
check("D.2: bit_flip(0.1) = {I: 0.9, X: 0.1, Y: 0, Z: 0}", noise.bit_flip(0.1) == {"I": 0.9, "X": 0.1, "Y": 0.0, "Z": 0.0})
dep = noise.depolarizing(0.3)
check("D.2: depolarizing(0.3) = {I: 0.7, X: 0.1, Y: 0.1, Z: 0.1}", all(abs(dep[k] - v) < 1e-12 for k, v in
      {"I": 0.7, "X": 0.1, "Y": 0.1, "Z": 0.1}.items()))
check("D.2: pauli_channel(0.1, 0.05, 0.2) leaves I with 0.65", abs(noise.pauli_channel(0.1, 0.05, 0.2)["I"] - 0.65) < 1e-12)

# --- D.3 which errors flip which readout --------------------------------------
check("D.3: X|0>=|1>, Y|0>=i|1>, Z|0>=|0>: X and Y flip a 0/1 readout of |0>, Z does not",
      sv.probability_of_one(X @ zero, 0) == 1 and abs(sv.probability_of_one(Y @ zero, 0) - 1) < 1e-12 and sv.probability_of_one(Z @ zero, 0) == 0)
check("D.3: X|+>=|+>, Z|+>=|->, Y|+>=-i|->", np.allclose(X @ plus, plus) and np.allclose(Z @ plus, minus) and np.allclose(Y @ plus, -1j * minus))
ok = True
for code, letter in enumerate("IXYZ"):
    after_z = pauli.apply_pauli(zero, letter)
    after_x = H @ pauli.apply_pauli(plus, letter)
    ok &= abs(sv.probability_of_one(after_z, 0) - noise.has_x(np.array(code))) < 1e-12
    ok &= abs(sv.probability_of_one(after_x, 0) - noise.has_z(np.array(code))) < 1e-12
check("D.3: has_x = flips the Z-basis (0/1) readout; has_z = flips the X-basis (+/-) readout (all four Paulis)", ok)
flip = {}
for name, ch in (("bit flip", noise.bit_flip), ("phase flip", noise.phase_flip), ("depolarizing", noise.depolarizing)):
    c = ch(0.3)
    flip[name] = (c["X"] + c["Y"], c["Z"] + c["Y"])
check("D.3: flip probabilities at p = 0.3: bit flip (0.3, 0), phase flip (0, 0.3), depolarizing (0.2, 0.2)",
      np.allclose(flip["bit flip"], (0.3, 0)) and np.allclose(flip["phase flip"], (0, 0.3)) and np.allclose(flip["depolarizing"], (0.2, 0.2)))
for p in (0.01, 0.1, 0.3):
    out = noise.apply_channel(noise.density_matrix(zero), noise.depolarizing(p), 0)
    if not np.allclose(out, [[1 - 2 * p / 3, 0], [0, 2 * p / 3]]):
        bad.append("dep on |0>")
check("D.3: exact density matrix: depolarizing(p) on |0><0| = diag(1 - 2p/3, 2p/3) for p = 0.01, 0.1, 0.3", "dep on |0>" not in bad)

# --- D.4 sampling and independence ---------------------------------------------
p = 0.1
dep = noise.depolarizing(p)
check("D.4: P('XIZ') under independent depolarizing(0.1) on 3 qubits = (p/3)(1-p)(p/3) = 0.001",
      abs(dep["X"] * dep["I"] * dep["Z"] - (p / 3) * (1 - p) * (p / 3)) < 1e-15 and abs((p / 3) ** 2 * (1 - p) - 0.001) < 1e-15)
n = 3
counts = [math.comb(n, w) * 3**w for w in range(n + 1)]
check("D.4: number of Pauli errors of weight w on 3 qubits = C(3,w) 3^w = 1, 9, 27, 27; total 4^3 = 64",
      counts == [1, 9, 27, 27] and sum(counts) == 64)
weights = [math.comb(n, w) * p**w * (1 - p) ** (n - w) for w in range(n + 1)]
brute = [0.0] * 4
for lab in ("".join(t) for t in itertools.product("IXYZ", repeat=3)):
    pr = 1.0
    for ch in lab:
        pr *= dep[ch]
    brute[pauli.weight(lab)] += pr
check("D.4/Ex 7.2: P(weight w) at p = 0.1 = binomial: 0.729, 0.243, 0.027, 0.001 (and brute force over 64 labels)",
      np.allclose(weights, [0.729, 0.243, 0.027, 0.001]) and np.allclose(brute, weights))
code3 = codes.three_qubit_code()
fails = [0] * 4
for lab in ("".join(t) for t in itertools.product("IXYZ", repeat=3)):
    fails[pauli.weight(lab)] += code3.is_logical_error(lab)
check("Ex 7.2 preview: three-qubit code failing patterns by weight = 0, 6, 18, 24 (codes.is_logical_error)", fails == [0, 6, 18, 24], str(fails))
exact = sum(fails[w] * (p / 3) ** w * (1 - p) ** (3 - w) for w in range(4))
check("Ex 7.2 preview: so P_L(0.1) = 6(p/3)(1-p)^2 + 18(p/3)^2(1-p) + 24(p/3)^3 = 0.162 + 0.018 + 0.000889 = 0.180889 > p",
      abs(exact - 0.180889) < 1e-6 and abs(6 * (p / 3) * (1 - p) ** 2 - 0.162) < 1e-12 and abs(18 * (p / 3) ** 2 * (1 - p) - 0.018) < 1e-12
      and exact > p, f"{exact:.6f}")
rs = np.random.default_rng(7)
codes_sample = noise.sample_codes(noise.depolarizing(0.3), (200_000, 2), rs)
fx = noise.has_x(codes_sample).astype(float)
cov = np.mean(fx[:, 0] * fx[:, 1]) - np.mean(fx[:, 0]) * np.mean(fx[:, 1])
check("D.4: sample_codes with shape (shots, 2): errors on the two qubits are independent (|covariance| < 0.003)", abs(cov) < 0.003, f"cov = {cov:.5f}")

# --- D.5 density matrices --------------------------------------------------------
rho0 = noise.density_matrix(zero)
check("D.5: |0><0| = [[1,0],[0,0]]; |+><+| = [[1/2,1/2],[1/2,1/2]]",
      np.allclose(rho0, [[1, 0], [0, 0]]) and np.allclose(noise.density_matrix(plus), [[0.5, 0.5], [0.5, 0.5]]))
mix = 0.5 * noise.density_matrix(zero) + 0.5 * noise.density_matrix(one)
check("D.5: the 50/50 mixture of |0>, |1> is I/2, different from |+><+| (off-diagonal 0 vs 1/2)",
      np.allclose(mix, I2 / 2) and not np.allclose(mix, noise.density_matrix(plus)))
check("D.5: the 50/50 mixture of |+>, |-> is also I/2", np.allclose(0.5 * noise.density_matrix(plus) + 0.5 * noise.density_matrix(minus), I2 / 2))
ok = True
for _ in range(10):
    Mx = rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2))
    ok &= np.allclose(sum(P @ Mx @ P for P in (I2, X, Y, Z)), 2 * np.trace(Mx) * I2)
check("D.5: sum over P in {I,X,Y,Z} of P M P = 2 tr(M) I for any 2x2 M (10 random)", ok)
ok = True
for pp in (0.0, 0.01, 0.1, 0.3, 0.5, 0.75):
    rho = noise.density_matrix(rstate(1))
    ok &= np.allclose(noise.apply_channel(rho, noise.depolarizing(pp), 0), (1 - 4 * pp / 3) * rho + (4 * pp / 3) * I2 / 2)
check("D.5: depolarizing(p) rho = (1 - 4p/3) rho + (4p/3) I/2 (six p values)", ok)
check("D.5: depolarizing(3/4) sends a random state to I/2", np.allclose(noise.apply_channel(noise.density_matrix(rstate(1)), noise.depolarizing(0.75), 0), I2 / 2))
ok = True
for pp in (0.05, 0.2):
    rho = noise.density_matrix(rstate(1))
    b0 = noise.bloch_vector(rho)
    for ch, f in ((noise.bit_flip(pp), [1, 1 - 2 * pp, 1 - 2 * pp]), (noise.phase_flip(pp), [1 - 2 * pp, 1 - 2 * pp, 1]),
                  (noise.depolarizing(pp), [1 - 4 * pp / 3] * 3)):
        ok &= np.allclose(noise.bloch_vector(noise.apply_channel(rho, ch, 0)), b0 * np.array(f))
check("D.5: Bloch shrink factors: bit flip (1, 1-2p, 1-2p), phase flip (1-2p, 1-2p, 1), depolarizing (1-4p/3)x3", ok)
check("D.5: <Z> shrinks by 1 - 2f where f = flip probability of the 0/1 readout (depolarizing: f = 2p/3 -> 1 - 4p/3)",
      abs((1 - 2 * (2 * 0.3 / 3)) - (1 - 4 * 0.3 / 3)) < 1e-15)
ok = True
for ch in (noise.bit_flip(0.2), noise.depolarizing(0.3), noise.pauli_channel(0.1, 0.05, 0.2), noise.two_qubit_depolarizing(0.3)):
    K = noise.kraus_operators(ch)
    ok &= np.allclose(sum(k.conj().T @ k for k in K), np.eye(K[0].shape[0]))
check("D.5: Kraus operators sqrt(p_P) P satisfy sum K^dag K = I (four channels)", ok)
# sampled average -> channel
rho = noise.density_matrix(rstate(1))
samp = noise.sample_codes(noise.depolarizing(0.3), 100_000, np.random.default_rng(11))
avg = np.zeros((2, 2), dtype=complex)
mats = [I2, X, Y, Z]
for c, cnt in zip(*np.unique(samp, return_counts=True)):
    avg += cnt * mats[c] @ rho @ mats[c].conj().T
avg /= samp.size
err = np.max(np.abs(avg - noise.apply_channel(rho, noise.depolarizing(0.3), 0)))
check("D.5: the average of P rho P over 100,000 sampled Paulis approaches the exact channel (max entry error < 0.01)", err < 0.01, f"{err:.4f}")
check("D.5: other convention: (1-L) rho + L I/2 is our depolarizing(p) with p = 3L/4 (L = 0.4 -> p = 0.3)",
      np.allclose(noise.apply_channel(rho, noise.depolarizing(0.3), 0), 0.6 * rho + 0.4 * I2 / 2))

# --- D.6 two-qubit depolarizing, correlations ------------------------------------
p2 = 0.15
d2 = noise.two_qubit_depolarizing(p2)
check("D.6: two_qubit_depolarizing(p): II has 1-p; each of 15 others p/15",
      abs(d2["II"] - 0.85) < 1e-12 and all(abs(v - 0.01) < 1e-12 for k, v in d2.items() if k != "II") and len(d2) == 16)
check("D.6: marginal on each qubit = depolarizing(4p/5) (p = 0.15 -> 0.12)",
      all(np.allclose(list(noise.marginal(d2, q).values()), list(noise.depolarizing(0.12).values())) for q in (0, 1)))
indep = noise.tensor(noise.depolarizing(0.12), noise.depolarizing(0.12))
check("D.6/Ex 7.3: P(XX) = p/15 = 0.01 (correlated) vs (4p/15)^2 = 0.0016 (independent marginals)",
      abs(d2["XX"] - 0.01) < 1e-12 and abs(indep["XX"] - 0.0016) < 1e-12)
check("D.6: P(both qubits hit) = 9p/15 = 0.09 vs independent (4p/5)^2 = 0.0144",
      abs(sum(v for k, v in d2.items() if "I" not in k) - 0.09) < 1e-12 and abs(sum(v for k, v in indep.items() if "I" not in k) - 0.0144) < 1e-12)
check("D.6: two_qubit_depolarizing(15/16) gives I/4", np.allclose(noise.apply_channel(noise.density_matrix(rstate(2)), noise.two_qubit_depolarizing(15 / 16), [0, 1]), np.eye(4) / 4))
# X/Z correlation inside single-qubit depolarizing; TWIN comparison
pp = 0.03
dd = noise.depolarizing(pp)
px, pz, pboth = dd["X"] + dd["Y"], dd["Z"] + dd["Y"], dd["Y"]
check("D.6: depolarizing(p): P(X part) = P(Z part) = 2p/3, P(both) = p/3 (p = 0.03: 0.02, 0.02, 0.01)",
      np.allclose([px, pz, pboth], [0.02, 0.02, 0.01]))
twin = noise.pauli_channel(p_x=(2 * pp / 3) * (1 - 2 * pp / 3), p_y=(2 * pp / 3) ** 2, p_z=(2 * pp / 3) * (1 - 2 * pp / 3))
check("D.6: TWIN on one qubit (independent X, Z with 2p/3 each): same marginals 0.02, P(both) = (2p/3)^2 = 0.0004",
      np.allclose([twin["X"] + twin["Y"], twin["Z"] + twin["Y"], twin["Y"]], [0.02, 0.02, 0.0004]))
check("D.6: P(Z part | X part) = 1/2 under depolarizing vs 2p/3 under TWIN (0.5 vs 0.02 at p = 0.03)",
      abs(pboth / px - 0.5) < 1e-12 and abs(twin["Y"] / (twin["X"] + twin["Y"]) - 0.02) < 1e-12)
# Exercise 7.9
check("7.9: two-qubit depolarizing: P(qubit 0 has X part) = 8p/15 = 0.08; P(both have X part) = 4p/15 = 0.04; product 0.0064",
      abs(sum(v for k, v in d2.items() if k[0] in "XY") - 0.08) < 1e-12 and abs(sum(v for k, v in d2.items() if k[0] in "XY" and k[1] in "XY") - 0.04) < 1e-12
      and abs(0.08**2 - 0.0064) < 1e-15)

# --- D.8 Experiment E3.1 (read from results/) ------------------------------------
rows = list(csv.DictReader(open(REPO / "results/phase3_channel_statistics.csv")))
meta = json.load(open(REPO / "results/phase3_channel_statistics.json"))
check("E3.1: 42 counts, 1,000,000 shots each, seed 20261111, commit 4abdf21..., clean tree",
      len(rows) == 42 and all(int(r["shots"]) == 1_000_000 for r in rows) and meta["seed"] == 20261111
      and meta["git_commit"].startswith("4abdf21") and meta["git_dirty"] is False)
zeros = [r for r in rows if float(r["expected"]) == 0]
check("E3.1: 14 counts with theory 0, all exactly 0", len(zeros) == 14 and all(int(r["count"]) == 0 for r in zeros))
rand = [r for r in rows if float(r["expected"]) > 0]
miss = [r for r in rand if r["inside_wilson"] == "False"]
check("E3.1: 28 random-outcome counts; 4 Wilson intervals miss the theory", len(rand) == 28 and len(miss) == 4,
      "; ".join(f"{r['channel']} p={r['p']} {r['test']}" for r in miss))
check("E3.1: no count disagrees (smallest p-value 0.0088 > 0.01/42 = 2.38e-4)",
      all(r["disagrees"] == "False" for r in rows) and abs(min(float(r["p_value"]) for r in rand) - 0.0088) < 0.0001
      and abs(0.01 / 42 - 2.38e-4) < 1e-6, f"min p = {min(float(r['p_value']) for r in rand):.5f}")
check("E3.1: expected misses 28 x 0.05 = 1.4; P(>= 4 misses) = 4.9% (binomial)", abs(binom_tail(4, 28, 0.05) - 0.049) < 0.0005,
      f"{binom_tail(4, 28, 0.05):.4f}")
check("E3.1 caveat 2: P(>= 9 of 64) = 0.44%, P(>= 12 of 106) = 0.68%",
      abs(binom_tail(9, 64, 0.05) - 0.0044) < 0.0001 and abs(binom_tail(12, 106, 0.05) - 0.0068) < 0.0001,
      f"{binom_tail(9, 64, 0.05):.5f}, {binom_tail(12, 106, 0.05):.5f}")
row = next(r for r in rows if r["channel"] == "depolarizing" and r["p"] == "0.1" and r["test"] == "X")
lo, hi = stats.wilson_interval(int(row["count"]), 1_000_000)
check("E3.1 Ex 7.5: depolarizing p=0.1 X test: 67214 flips, Wilson [0.06672, 0.06771] misses 0.06667, p-value 0.029 > 2.38e-4",
      int(row["count"]) == 67214 and abs(lo - 0.06672) < 5e-6 and abs(hi - 0.06771) < 5e-6 and lo > 0.2 / 3
      and abs(float(row["p_value"]) - 0.029) < 0.0005, f"[{lo:.5f}, {hi:.5f}]")
pv = stats.binomial_two_sided_p_value(67214, 1_000_000, 0.2 / 3)
check("E3.1 Ex 7.5: repository p-value recomputed = 0.029", abs(pv - float(row["p_value"])) < 1e-9, f"{pv:.4f}")
se = math.sqrt((0.2 / 3) * (1 - 0.2 / 3) / 1e6)
check("E3.1 Ex 7.5: standard error at theory 0.0667 with 1e6 shots = 0.000249; deviation = 2.2 SE",
      abs(se - 0.000249) < 5e-7 and abs((0.067214 - 0.2 / 3) / se - 2.19) < 0.02, f"SE = {se:.6f}, z = {(0.067214 - 0.2 / 3) / se:.2f}")
row_bf = next(r for r in rows if r["channel"] == "bit flip" and r["p"] == "0.5" and r["test"] == "Z")
check("E3.1: smallest p-value row is bit flip p=0.5 Z test (498690 flips)", int(row_bf["count"]) == 498690 and abs(float(row_bf["p_value"]) - 0.0088) < 0.0001)

zs = {}
for r in rand:
    th = float(r["expected"])
    zs[(r["channel"], r["p"], r["test"])] = (float(r["rate"]) - th) / math.sqrt(th * (1 - th) / 1e6)
outside = sorted((k, round(z, 1)) for k, z in zs.items() if abs(z) > 2)
check("E3.1 figure: exactly 4 dots outside [-2, 2]: bit flip 0.02 Z +2.3, bit flip 0.5 Z -2.6, phase flip 0.3 X -2.3, depolarizing 0.1 X +2.2",
      outside == [(("bit flip", "0.02", "Z"), 2.3), (("bit flip", "0.5", "Z"), -2.6), (("depolarizing", "0.1", "X"), 2.2),
                  (("phase flip", "0.3", "X"), -2.3)], str(outside))
maxdiff = max(abs(float(r["rate"]) - float(r["expected"])) for r in rand)
check("E3.1: every |z| < 2.7; largest absolute difference 0.0013 (bit flip p = 0.5, SE 0.0005)",
      max(abs(z) for z in zs.values()) < 2.7 and abs(maxdiff - 0.00131) < 0.00001, f"max |z| = {max(abs(z) for z in zs.values()):.2f}, max diff = {maxdiff:.5f}")

# --- Example 7.4: small sampling run (numbers printed in the chapter) --------------
rng74 = np.random.default_rng(2026)
c74 = noise.sample_codes(noise.depolarizing(0.3), 10_000, rng74)
k74 = int(noise.has_x(c74).sum())
lo74, hi74 = stats.wilson_interval(k74, 10_000)
print(f"INFO | Example 7.4 output: flips = {k74}, rate = {k74 / 10_000:.4f}, Wilson = [{lo74:.4f}, {hi74:.4f}]")
check("Ex 7.4: theory 0.2 inside the Wilson interval; theory 0.3 (the common mistake) far outside", lo74 < 0.2 < hi74 and hi74 < 0.3)

# --- Solutions --------------------------------------------------------------------
gen = noise.pauli_channel(0.1, 0.05, 0.2)
z_flip = noise.apply_channel(noise.density_matrix(zero), gen, 0)[1, 1].real
x_flip = (H @ noise.apply_channel(noise.density_matrix(plus), gen, 0) @ H)[1, 1].real
check("7.5: general Pauli channel (0.1, 0.05, 0.2): exact Z-test flip = p_x + p_y = 0.15, X-test flip = p_z + p_y = 0.25",
      abs(z_flip - 0.15) < 1e-12 and abs(x_flip - 0.25) < 1e-12, f"{z_flip:.4f}, {x_flip:.4f}")
rho_p = noise.density_matrix(zero)
check("7.7: depolarizing(3/4) on |0><0|: (1/4)|0><0| + (3/4)(XX: |1><1|, YY: |1><1|, ZZ: |0><0|)/3 ... = I/2",
      np.allclose(0.25 * rho_p + 0.25 * (X @ rho_p @ X + Y @ rho_p @ Y + Z @ rho_p @ Z), I2 / 2))
check("7.8: sum_w C(n,w) 3^w = 4^n for n = 1..8", all(sum(math.comb(n, w) * 3**w for w in range(n + 1)) == 4**n for n in range(1, 9)))
a_, b_, c_, d_ = rng.normal(size=4) + 1j * rng.normal(size=4)
Mg = np.array([[a_, b_], [c_, d_]])
check("7.11: XMX = [[d,c],[b,a]], YMY = [[d,-c],[-b,a]], ZMZ = [[a,-b],[-c,d]]",
      np.allclose(X @ Mg @ X, [[d_, c_], [b_, a_]]) and np.allclose(Y @ Mg @ Y, [[d_, -c_], [-b_, a_]]) and np.allclose(Z @ Mg @ Z, [[a_, -b_], [-c_, d_]]))
lo12, hi12 = stats.wilson_interval(498690, 1_000_000)
check("7.12: bit flip p=0.5 Z: rate 0.49869, Wilson [0.49771, 0.49967] (misses 0.5), p-value 0.0088",
      abs(lo12 - 0.49771) < 5e-6 and abs(hi12 - 0.49967) < 5e-6 and hi12 < 0.5
      and abs(stats.binomial_two_sided_p_value(498690, 1_000_000, 0.5) - 0.0088) < 0.0001, f"[{lo12:.5f}, {hi12:.5f}]")
check("7.10: L = 0.2 -> p = 0.15; Stim DEPOLARIZE1(0.75) <-> L = 1", abs(3 * 0.2 / 4 - 0.15) < 1e-12 and 4 * 0.75 / 3 == 1)

print()
print('All checks passed.' if not bad else f'{len(bad)} check(s) FAILED: {bad}')
sys.exit(1 if bad else 0)
