"""Worked examples and exercise answers for Chapters 3 (GF(2)) and 4 (linear codes).

Run from the repository root:  python docs/learning_companion/verification/verify_ch03_ch04.py
Read-only. Exits 1 if a self-check fails.
"""

import csv
import itertools
import math
import sys
from pathlib import Path

import numpy as np

from qec import classical, gf2

REPO = Path(__file__).resolve().parents[3]
bad = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not ok:
        bad.append(name)


def bits(s):
    return np.array([int(c) for c in s], dtype=np.uint8)


def s(v):
    return "".join(str(int(x)) for x in np.ravel(v))


print("== Chapter 3")
# Worked example 3.1: the matrix A of the chapter, step by step
A = np.array([[1, 1, 0, 1], [0, 1, 1, 1], [1, 0, 1, 0]], dtype=np.uint8)
R1, R2, R3 = A.copy()
R3 = R3 ^ R1
check("step 1: R3 + R1 = 0111", s(R3) == "0111")
R1 = R1 ^ R2
R3 = R3 ^ R2
check("step 2: R1 + R2 = 1010 and R3 + R2 = 0000", s(R1) == "1010" and s(R3) == "0000")
r, piv = gf2.rref(A)
check("gf2.rref(A) gives rows 1010, 0111, 0000 and pivots [0, 1]",
      [s(x) for x in r] == ["1010", "0111", "0000"] and piv == [0, 1])

# Hamming rows: all dot products even (H H^T = 0)
H = classical.hamming_7_4().H
HHt = gf2.matmul(H, H.T)
check("Hamming(7,4): H H^T = 0 over GF(2) (rows have even overlaps, even weights)", not HHt.any(),
      f"integer overlaps:\n{(H.astype(int) @ H.T.astype(int))}")

# Self-orthogonal vector
v = bits("1100")
check("1100 . 1100 = 0 over GF(2)", int(gf2.matmul(v, v)) == 0)

# Exercise 3.4
u, w = bits("1011001"), bits("0111010")
print(f"3.4 u+v = {s(u ^ w)}, weight {int((u ^ w).sum())}, u.v = {int(gf2.matmul(u, w))}, overlap {int((u & w).sum())}")

# Exercise 3.5 / 3.6
B = np.array([[1, 0, 1, 1, 0], [1, 1, 0, 1, 1], [0, 1, 1, 0, 1]], dtype=np.uint8)
rB, pB = gf2.rref(B)
NB = gf2.nullspace(B)
print("3.5 rref(B) rows:", [s(x) for x in rB], "pivots", pB, "rank", gf2.rank(B))
print("    nullspace basis:", [s(x) for x in NB])
brute = [x for x in itertools.product([0, 1], repeat=5) if not gf2.matmul(B, x).any()]
check("3.5 null space has 2^(5-rank) elements (brute force)", len(brute) == 2 ** (5 - gf2.rank(B)),
      f"{len(brute)} solutions: {[''.join(map(str, x)) for x in brute]}")
for b in ([1, 1, 0], [1, 0, 0]):
    x = gf2.solve(B, b)
    allsol = [y for y in itertools.product([0, 1], repeat=5) if (gf2.matmul(B, y) == np.array(b)).all()]
    print(f"3.6 B x = {b}: solve -> {None if x is None else s(x)}; all solutions: {[''.join(map(str, y)) for y in allsol]}")

# Exercise 3.10
rep5 = classical.repetition_code(5)
print("3.10 repetition_code(5).H:\n", rep5.H, "\n     rank", gf2.rank(rep5.H), "k", rep5.k)

# Exercise 3.11 reference: random rref properties
rng = np.random.default_rng(311)
ok = True
for _ in range(500):
    m, n = rng.integers(1, 6), rng.integers(1, 7)
    M = rng.integers(0, 2, size=(m, n), dtype=np.uint8)
    N = gf2.nullspace(M)
    cnt = sum(1 for x in itertools.product([0, 1], repeat=n) if not gf2.matmul(M, x).any())
    ok &= cnt == 2 ** (n - gf2.rank(M)) and (N.shape[0] == 0 or not gf2.matmul(M, N.T).any())
check("3.11 reference: 500 random matrices, |null space| = 2^(n - rank) and basis vectors solve M x = 0", bool(ok))

print("\n== Chapter 4")
ham = classical.hamming_7_4()
print("Hamming H:\n", ham.H)
print("Hamming G (rows):", [s(g) for g in ham.G], " data positions (0-based):", ham.data_positions)
check("G H^T = 0", not gf2.matmul(ham.G, ham.H.T).any())
# Worked example: message 1011
c = ham.encode(bits("1011"))
r = c.copy()
r[4] ^= 1  # flip position 5 (1-based)
syn = ham.syndrome(r)
check("message 1011 -> codeword 0110011; flip position 5 -> 0110111 -> syndrome 101 -> decoded back",
      s(c) == "0110011" and s(r) == "0110111" and s(syn) == "101" and s(ham.decode(r)) == s(c))
# weight-3 codeword 1110000
check("1110000 is a codeword (columns 1+2+3 = 0)", ham.is_codeword(bits("1110000")))
# Exercise 4.4: repetition n=3 generator
rep3 = classical.repetition_code(3)
print("4.4 repetition_code(3).G:", [s(g) for g in rep3.G])
# Exercise 4.5
for word in ("1111111", "1011000", "0000011"):
    sy = ham.syndrome(bits(word))
    print(f"4.5 received {word}: syndrome {s(sy)} (= {int(s(sy), 2)}), decoded {s(ham.decode(bits(word)))}, "
          f"message {s(ham.extract_message(ham.decode(bits(word))))}")
# Exercise 4.6
for p in (0.05, 0.01):
    PH = 1 - (1 - p) ** 7 - 7 * p * (1 - p) ** 6
    print(f"4.6 Hamming block error at p={p}: {PH:.6g}; per-block of 4 bits uncoded: {1 - (1 - p) ** 4:.6g}; "
          f"rep-3 for 4 bits (12 bits): {1 - (1 - (3 * p * p - 2 * p**3)) ** 4:.6g}")
# Exercise 4.8 Hamming bound
for r_ in range(2, 6):
    print(f"4.8 r = {r_} checks: largest n with 2^r >= n + 1 is {2 ** r_ - 1} -> Hamming({2 ** r_ - 1},{2 ** r_ - 1 - r_})")
# Exercise 4.9: E1.1 Hamming rows
rows = [x for x in csv.DictReader(open(REPO / "results/phase1_classical_mc.csv")) if x["code"].startswith("Hamming")]
for x in rows:
    print(f"4.9 Hamming p={x['p']}: shots {x['shots']}, failures {x['failures']}, formula {float(x['formula']):.5g}, "
          f"inside {x['inside_wilson']}, p-value {float(x['p_value']):.3f}")
# Exercise 4.10: the table of repetition_code(3)
for idx in range(4):
    syn = [(idx >> 1) & 1, idx & 1]
    print(f"4.10 syndrome {syn} (index {idx}) -> correction {s(rep3.correction(np.array(syn, dtype=np.uint8)))}")
# Exercise 4.11 reference: Hamming(15,11)
H15 = np.array([[(j >> (3 - i)) & 1 for j in range(1, 16)] for i in range(4)], dtype=np.uint8)
code15 = classical.LinearCode(H15, name="Hamming(15,11)")
check("4.11 Hamming(15,11): n=15, k=11, d=3", code15.n == 15 and code15.k == 11 and code15.distance() == 3)
p = 0.01
f15 = 1 - (1 - p) ** 15 - 15 * p * (1 - p) ** 14
check("4.11 exact block error = 1-(1-p)^15-15p(1-p)^14 at p=0.01", math.isclose(code15.exact_block_error_rate(p), f15, rel_tol=1e-10),
      f"{f15:.6g}")
# Weight distribution of Hamming(7,4) and count of failing weight-2 / weight-3 errors
fails = {w: 0 for w in range(8)}
for e in itertools.product([0, 1], repeat=7):
    e = np.array(e, dtype=np.uint8)
    fails[int(e.sum())] += int(ham.decode(e).any())
print("Hamming failing errors by weight:", fails)
check("Hamming: fails on 0 of weight<=1, all 21 of weight 2, all 35 of weight 3",
      fails[0] == 0 and fails[1] == 0 and fails[2] == 21 and fails[3] == 35)

print()
if bad:
    print("FAILED:", bad)
    sys.exit(1)
print("All checks passed.")
