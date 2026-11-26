"""Checks for Chapter 8 (the three-qubit bit-flip code).

Run from the repository root:  python docs/learning_companion/verification/verify_ch08.py
Read-only: imports the repository and reads results/phase4_logical_error.csv and .json; writes nothing.
Exits 1 if a check fails. Every number quoted in Chapter 8 and its solutions is produced or checked here.
Written BEFORE the chapter text (decision L11).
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


I2, X, Y, Z = sv.I2, sv.X, sv.Y, sv.Z
rng = np.random.default_rng(20261125)
three = codes.three_qubit_code()


def rqubit():
    a = rng.normal(size=2) + 1j * rng.normal(size=2)
    return a / np.linalg.norm(a)


def ket(bits):
    return sv.basis_state([int(b) for b in bits])


def P(label):
    return pauli.pauli_matrix(label)


ALL3 = ["".join(t) for t in itertools.product("IXYZ", repeat=3)]

# ---------------------------------------------------------------- D.1 encoding and code space
a, b = 0.6, 0.8j
enc = three.encode([a, b])
check("D.1 encode(a,b) = a|000> + b|111>", np.allclose(enc, a * ket("000") + b * ket("111")))
# Step by step: CNOT(0->1) then CNOT(0->2) on (a|0>+b|1>)|00>
s0 = np.kron(np.array([a, b]), ket("00"))
s1 = sv.apply_gate(s0, sv.CNOT, [0, 1])
check("D.1 after first CNOT: a|000> + b|110>", np.allclose(s1, a * ket("000") + b * ket("110")))
s2 = sv.apply_gate(s1, sv.CNOT, [0, 2])
check("D.1 after second CNOT: a|000> + b|111>", np.allclose(s2, enc))

Pi = (np.eye(8) + P("ZZI")) @ (np.eye(8) + P("IZZ")) / 4
check("D.1 code-space projector = |000><000| + |111><111|",
      np.allclose(Pi, np.outer(ket("000"), ket("000")) + np.outer(ket("111"), ket("111"))))
check("D.1 trace of projector = 2 = 2^(3-2)", abs(np.trace(Pi) - 2) < 1e-12)
# The four syndrome spaces
spaces = {}
for s1b, s2b in itertools.product((0, 1), repeat=2):
    proj = (np.eye(8) + (-1) ** s1b * P("ZZI")) @ (np.eye(8) + (-1) ** s2b * P("IZZ")) / 4
    basis = [format(k, "03b") for k in range(8) if abs(proj[k, k] - 1) < 1e-12]
    spaces[(s1b, s2b)] = basis
check("D.1 syndrome spaces: 00:{000,111} 10:{011,100} 11:{010,101} 01:{001,110}",
      spaces == {(0, 0): ["000", "111"], (1, 0): ["011", "100"], (1, 1): ["010", "101"], (0, 1): ["001", "110"]},
      str(spaces))
stab_group = {"III", "ZZI", "IZZ", "ZIZ"}
prods = {pauli.pauli_multiply("ZZI", "IZZ")}
check("D.1 ZZI * IZZ = ZIZ (sign +1)", prods == {(1, "ZIZ")})

# ---------------------------------------------------------------- D.2 measuring checks reveals nothing about a, b
ok = True
for _ in range(20):
    psi = three.encode(rqubit())
    for s in ("ZZI", "IZZ", "ZIZ"):
        if abs(pauli.pauli_expectation(psi, s) - 1) > 1e-12:
            ok = False
check("D.2 every stabilizer has expectation +1 on 20 random encoded states", ok)
# Measuring Z0 alone collapses: probability |a|^2 and post-state |000>
psi = three.encode([a, b])
p1 = sv.probability_of_one(psi, 0)
check("D.2 measuring Z0 alone: Pr(1) = |b|^2 = 0.64 (reveals data)", abs(p1 - 0.64) < 1e-12)
prob0, post = sv.project(psi, 0, 0)
check("D.2 after Z0 outcome 0 (probability |a|^2 = 0.36) the state is |000> (superposition destroyed)",
      abs(prob0 - 0.36) < 1e-12 and sv.equal_up_to_global_phase(post, ket("000")))

# ---------------------------------------------------------------- D.3 syndrome table and decoder
table = {s: three.correction_for(s) for s in itertools.product((0, 1), repeat=2)}
check("D.3 lookup table 00:III 10:XII 11:IXI 01:IIX",
      table == {(0, 0): "III", (1, 0): "XII", (1, 1): "IXI", (0, 1): "IIX"}, str(table))
# Tie-break: syndrome 10 has two weight-1 candidates, XII and YII; stable sort picks XII (code 1 < 2)
cands = sorted(e for e in ALL3 if pauli.weight(e) == 1 and three.syndrome_of(e) == (1, 0))
check("D.3 weight-1 errors with syndrome 10 are exactly XII and YII", cands == ["XII", "YII"], str(cands))
# Outcome of all 9 single errors
single = [e for e in ALL3 if pauli.weight(e) == 1]
fails1 = sorted(e for e in single if three.is_logical_error(e))
check("D.3 the six failing single errors are the three Y and three Z",
      fails1 == sorted(["YII", "IYI", "IIY", "ZII", "IZI", "IIZ"]), str(fails1))


def residual(error):
    corr = three.correction_for(three.syndrome_of(error))
    return pauli.pauli_multiply(error, corr)


check("D.3 YII is corrected by XII, leaving ZII up to phase", residual("YII")[1] == "ZII", str(residual("YII")))
check("D.3 XXI: syndrome 01, correction IIX, residual XXX",
      three.syndrome_of("XXI") == (0, 1) and residual("XXI")[1] == "XXX")
# Statevector: random state, each single error, recover -> which logical?
psi_q = rqubit()
encd = three.encode(psi_q)
ok = True
for e in single:
    rec, syn, corr = three.recover(pauli.apply_pauli(encd, e), rng)
    expect = encd if e[0] == "X" or e[1] == "X" or e[2] == "X" else three.encode(Z @ psi_q)
    if not sv.equal_up_to_global_phase(rec, expect):
        ok = False
check("D.3 statevector: X errors fixed; Y and Z errors leave exactly a logical Z", ok)

# ---------------------------------------------------------------- D.4 ancilla extraction (repository function)
ok_syn, ok_dist, ok_det = True, True, True
for e in ALL3:
    damaged = pauli.apply_pauli(encd, e)
    syn, after = codes.measure_syndrome_with_ancillas(damaged, rng)
    ok_syn &= syn == three.syndrome_of(e)
    ok_dist &= sv.equal_up_to_global_phase(after, damaged)
check("D.4 measure_syndrome_with_ancillas gives the letters syndrome for all 64 errors", ok_syn)
check("D.4 ... and leaves the data state undisturbed (up to global phase)", ok_dist)
# Before measurement, the 5-qubit state is (damaged data) (x) |s1 s2>: ancillas deterministic
e = "IXI"
full = np.kron(pauli.apply_pauli(encd, e), sv.zero_state(2))
full = sv.apply_circuit(full, [(sv.CNOT, [0, 3]), (sv.CNOT, [1, 3]), (sv.CNOT, [1, 4]), (sv.CNOT, [2, 4])])
check("D.4 for IXI the ancillas end in |11> with certainty",
      abs(sv.probability_of_one(full, 3) - 1) < 1e-12 and abs(sv.probability_of_one(full, 4) - 1) < 1e-12)
# Index arithmetic of the reshape: index = 4*data_index + 2*a3 + a4
check("D.4 reshape(8,4)[:, 2*s1+s2] picks the data amplitudes",
      np.allclose(full.reshape(8, 4)[:, 3], pauli.apply_pauli(encd, e)))

# Faults on the ancilla (preview of fault tolerance)
circ = [(sv.CNOT, [0, 3]), (sv.CNOT, [1, 3]), (sv.CNOT, [1, 4]), (sv.CNOT, [2, 4])]


def run_with_fault(data, position, label5):
    st = np.kron(data, sv.zero_state(2))
    for k, g in enumerate(circ):
        if k == position:
            st = pauli.apply_pauli(st, label5)
        st = sv.apply_circuit(st, [g])
    if position == len(circ):
        st = pauli.apply_pauli(st, label5)
    return st


# Z on ancilla 3 between CNOT(0->3) and CNOT(1->3)  ==> Z on data qubit 1 (a logical Z), syndrome 00
st = run_with_fault(encd, 1, "IIIZI")
expect = np.kron(pauli.apply_pauli(encd, "IZI"), sv.zero_state(2))
check("D.4 Z on ancilla 3 between its CNOTs becomes Z on data qubit 1 (syndrome 00)",
      sv.equal_up_to_global_phase(st, pauli.apply_pauli(expect, "IIIZI")))
check("D.4 ... and IZI acts as logical Z on the code space",
      sv.equal_up_to_global_phase(pauli.apply_pauli(encd, "IZI"), three.encode(Z @ psi_q)))
# X on ancilla 3 just before measurement: syndrome 10 on a clean state
st = run_with_fault(encd, 4, "IIIXI")
check("D.4 X on ancilla 3 at the end: measured syndrome 10 though data is clean",
      abs(sv.probability_of_one(st, 3) - 1) < 1e-12 and abs(sv.probability_of_one(st, 4)) < 1e-12)
check("D.4 ... decoder then applies XII to clean data: a weight-1 data error that a later perfect round fixes",
      three.correction_for((1, 0)) == "XII" and three.syndrome_of("XII") == (1, 0)
      and not three.is_logical_error("XII"))
# X on data qubit 0 before CNOT(0->3): it is a data error, propagates X to ancilla, gives correct syndrome 10
st = run_with_fault(encd, 0, "XIIII")
check("D.4 X on data 0 before extraction: ancilla 3 reads 1 (correct syndrome 10)",
      abs(sv.probability_of_one(st, 3) - 1) < 1e-12 and abs(sv.probability_of_one(st, 4)) < 1e-12)

# X-type check with an ancilla in |+>: H(a), CNOT(a->0), CNOT(a->1), H(a), measure a  ==  measure X0 X1
ok = True
for _ in range(10):
    a2 = rng.normal(size=4) + 1j * rng.normal(size=4)
    a2 /= np.linalg.norm(a2)
    st = np.kron(a2, sv.zero_state(1))                       # qubits 0, 1 data; qubit 2 ancilla
    st = sv.apply_circuit(st, [(sv.H, 2), (sv.CNOT, [2, 0]), (sv.CNOT, [2, 1]), (sv.H, 2)])
    pr_minus = (1 - pauli.pauli_expectation(a2, "XX")) / 2   # Pr(X0X1 = -1)
    ok &= abs(sv.probability_of_one(st, 2) - pr_minus) < 1e-12
    for outcome in (0, 1):
        prob, post = sv.project(st, 2, outcome) if (outcome == 1 and sv.probability_of_one(st, 2) > 1e-12) or (
            outcome == 0 and sv.probability_of_one(st, 2) < 1 - 1e-12) else (0, None)
        if post is None:
            continue
        data = post.reshape(4, 2)[:, outcome]
        expect = (np.eye(4) + (-1) ** outcome * P("XX")) @ a2
        expect /= np.linalg.norm(expect)
        ok &= sv.equal_up_to_global_phase(data, expect)
check("D.4 ancilla in |+> with CNOTs from the ancilla measures X0X1 (10 random states, both outcomes)", ok)

# ---------------------------------------------------------------- D.5 logical operators
Xbar_ok = np.allclose(P("XXX") @ ket("000"), ket("111")) and np.allclose(P("XXX") @ ket("111"), ket("000"))
Zbar_ok = np.allclose(P("ZII") @ ket("000"), ket("000")) and np.allclose(P("ZII") @ ket("111"), -ket("111"))
check("D.5 XXX swaps |000>,|111>; ZII gives +1, -1", Xbar_ok and Zbar_ok)
for lab in ("IZI", "IIZ", "ZZZ"):
    check(f"D.5 {lab} acts like ZII on the code space", np.allclose(P(lab) @ Pi, P("ZII") @ Pi))
check("D.5 ZZZ = ZII * IZZ", pauli.pauli_multiply("ZII", "IZZ") == (1, "ZZZ"))
sign, lab = pauli.pauli_multiply("XXX", "ZZI")
check("D.5 XXX * ZZI = -YYX", (sign, lab) == (-1, "YYX"), str((sign, lab)))
check("D.5 YYX acts as -XXX on the code space", np.allclose(P("YYX") @ Pi, -P("XXX") @ Pi))
check("D.5 XXX and ZII anticommute; both commute with ZZI, IZZ",
      not pauli.paulis_commute("XXX", "ZII")
      and all(pauli.paulis_commute(L, s) for L in ("XXX", "ZII") for s in ("ZZI", "IZZ")))
# Distance: smallest weight of an undetectable error that is not in the stabilizer group
undetectable = [e for e in ALL3 if three.syndrome_of(e) == (0, 0)]
nontrivial = [e for e in undetectable if e not in stab_group]
check("D.5 16 undetectable Paulis; 4 stabilizers, 12 nontrivial logicals",
      len(undetectable) == 16 and len(nontrivial) == 12, f"{len(undetectable)}, {len(nontrivial)}")
check("D.5 among undetectable Paulis, those commuting with XXX and ZII are exactly the 4 stabilizers",
      {e for e in undetectable if pauli.paulis_commute(e, "XXX") and pauli.paulis_commute(e, "ZII")} == stab_group)
check("D.3 zero-syndrome strings = {I,Z}^3 (8) union {X,Y}^3 (8)",
      set(undetectable) == {"".join(t) for t in itertools.product("IZ", repeat=3)}
      | {"".join(t) for t in itertools.product("XY", repeat=3)})
classes = {}
for e in nontrivial:
    key = (not pauli.paulis_commute(e, "ZII"), not pauli.paulis_commute(e, "XXX"))  # (X-bar-like, Z-bar-like)
    classes[key] = classes.get(key, 0) + 1
check("D.5 the 12 nontrivial logicals: 4 each of X-bar, Y-bar, Z-bar classes",
      classes == {(True, False): 4, (True, True): 4, (False, True): 4}, str(classes))
dmin = min(pauli.weight(e) for e in nontrivial)
dX = min(pauli.weight(e) for e in nontrivial if set(e) <= {"I", "X"})
check("D.5 distance 1 (ZII etc.), distance against X-only errors 3 (XXX)", dmin == 1 and dX == 3)
wt1 = sorted(e for e in nontrivial if pauli.weight(e) == 1)
check("D.5 weight-1 logicals are exactly ZII, IZI, IIZ", wt1 == ["IIZ", "IZI", "ZII"])

# ---------------------------------------------------------------- D.6 bit-flip noise: 3p^2 - 2p^3
xpat = ["".join(t) for t in itertools.product("IX", repeat=3)]
xfail = [e for e in xpat if three.is_logical_error(e)]
check("D.6 X-only patterns that fail: weight 2 and 3 (4 of 8)",
      sorted(xfail) == sorted(["XXI", "XIX", "IXX", "XXX"]))
ok = True
for p in (0.01, 0.05, 0.1, 0.2, 0.3, 0.5):
    exact = three.exact_logical_error_rate(noise.bit_flip(p))
    ok &= abs(exact - (3 * p**2 - 2 * p**3)) < 1e-15
check("D.6 exact_logical_error_rate(bit_flip) = 3p^2 - 2p^3 at 6 points", ok)
check("D.6 values 0.028 at 0.1, 0.104 at 0.2", abs(3 * .01 - 2 * .001 - 0.028) < 1e-15 and abs(3 * .04 - 2 * .008 - 0.104) < 1e-15)

# ---------------------------------------------------------------- D.7 phase flips and depolarizing
counts = three.count_failing_patterns_by_weight()
check("D.7 failing counts by weight 0, 6, 18, 24", counts == [0, 6, 18, 24], str(counts))
# By hand categories for weight 2 (27 patterns)
w2 = [e for e in ALL3 if pauli.weight(e) == 2]


def xpart(e): return sum(c in "XY" for c in e)
def zpart(e): return sum(c in "YZ" for c in e)


cat_both_x = [e for e in w2 if xpart(e) == 2]
cat_one_x = [e for e in w2 if xpart(e) == 1]
cat_zz = [e for e in w2 if xpart(e) == 0]
check("D.7 weight 2: 12 with two X parts (all fail)",
      len(cat_both_x) == 12 and all(three.is_logical_error(e) for e in cat_both_x))
check("D.7 weight 2: 12 with one X part, 6 fail (the X+Z ones)",
      len(cat_one_x) == 12 and sum(three.is_logical_error(e) for e in cat_one_x) == 6
      and all(three.is_logical_error(e) == ("X" in e and "Z" in e) for e in cat_one_x))
check("D.7 weight 2: 3 ZZ patterns, none fail (stabilizers)",
      len(cat_zz) == 3 and not any(three.is_logical_error(e) for e in cat_zz))
w3pass = sorted(e for e in ALL3 if pauli.weight(e) == 3 and not three.is_logical_error(e))
check("D.7 weight 3: the 3 surviving patterns are XZZ, ZXZ, ZZX", w3pass == ["XZZ", "ZXZ", "ZZX"], str(w3pass))
# General rule: fail iff (X-part count >= 2) or (Z-part count odd)
check("D.7 rule: fails iff >=2 X parts or odd number of Z parts (all 64)",
      all(three.is_logical_error(e) == (xpart(e) >= 2 or zpart(e) % 2 == 1) for e in ALL3))
ok = True
for p in (0.001, 0.005, 0.01, 0.1, 0.3, 0.5, 0.75, 0.9):
    exact = three.exact_logical_error_rate(noise.depolarizing(p))
    closed = 2 * p - 2 * p**2 + 8 * p**3 / 9
    ok &= abs(exact - closed) < 1e-14
check("D.7 depolarizing: P_L = 2p - 2p^2 + 8p^3/9 exactly (8 points)", ok)
check("D.7 P_L(0.1) = 0.180889", abs(three.exact_logical_error_rate(noise.depolarizing(0.1)) - 0.1808888889) < 1e-9)
# P_L - p = p(1 - 2p + 8p^2/9), roots 3/4 and 3/2
f = lambda p: 2 * p - 2 * p**2 + 8 * p**3 / 9 - p
check("D.7 P_L - p > 0 on (0, 3/4), = 0 at 3/4, < 0 on (3/4, 1]",
      all(f(p) > 0 for p in np.linspace(1e-6, 0.7499, 500)) and abs(f(0.75)) < 1e-15
      and all(f(p) < 0 for p in np.linspace(0.7501, 1, 100)))
check("D.7 ratio P_L/p -> 2 as p -> 0 (1.998 at 0.001)", abs(three.exact_logical_error_rate(noise.depolarizing(1e-3)) / 1e-3 - 1.998) < 1e-3)
ok = True
for p in (0.01, 0.1, 0.3):
    exact = three.exact_logical_error_rate(noise.phase_flip(p))
    ok &= abs(exact - (3 * p - 6 * p**2 + 4 * p**3)) < 1e-15 and abs(exact - (1 - (1 - 2 * p) ** 3) / 2) < 1e-15
check("D.7 phase flips: P_L = 3p - 6p^2 + 4p^3 = (1 - (1-2p)^3)/2", ok)
# Per-qubit flip of logical Z under depolarizing: Pr(odd Z parts) with q = 2p/3
for p in (0.1,):
    q = 2 * p / 3
    pz_odd = (1 - (1 - 2 * q) ** 3) / 2
    check("D.7 Pr(odd number of Z parts) at p=0.1 = 0.174519", abs(pz_odd - 0.174519) < 1e-6, f"{pz_odd:.6f}")

# ---------------------------------------------------------------- Exercise 8.13: tie-breaking with Y
def fails_with_table(err, tab):
    corr = tab[three.syndrome_of(err)]
    _, res = pauli.pauli_multiply(err, corr)
    return (not pauli.paulis_commute(res, "XXX")) or (not pauli.paulis_commute(res, "ZII"))


ytab = {(0, 0): "III", (1, 0): "YII", (1, 1): "IYI", (0, 1): "IIY"}
ycounts = [sum(fails_with_table(e, ytab) for e in ALL3 if pauli.weight(e) == w) for w in range(4)]
check("Ex 8.13 Y-table under all Paulis: failing counts 0, 6, 18, 24 (same as X-table)", ycounts == [0, 6, 18, 24],
      str(ycounts))
yx = [sum(fails_with_table(e, ytab) for e in xpat if pauli.weight(e) == w) for w in range(4)]
check("Ex 8.13 Y-table on X-only errors: fails on every non-identity pattern (3, 3, 1)", yx == [0, 3, 3, 1], str(yx))
pl_y = lambda p: 1 - (1 - p) ** 3
check("Ex 8.13 Y-table under bit flip: P_L = 1 - (1-p)^3 = 0.271 at p=0.1",
      abs(sum(fails_with_table(e, ytab) * 0.1 ** pauli.weight(e) * 0.9 ** (3 - pauli.weight(e)) for e in xpat) - pl_y(0.1)) < 1e-15
      and abs(pl_y(0.1) - 0.271) < 1e-12)
# depolarizing exact with Y table
pd = 0.1
ex = sum(fails_with_table(e, ytab) * (pd / 3) ** pauli.weight(e) * (1 - pd) ** (3 - pauli.weight(e)) for e in ALL3)
check("Ex 8.13 Y-table under depolarizing(0.1) also 0.180889", abs(ex - 0.1808888889) < 1e-9)

# ---------------------------------------------------------------- Exercise 8.6, 8.9 numerics
check("Ex 8.6 27 weight-2 and 27 weight-3 patterns", len(w2) == 27 and sum(pauli.weight(e) == 3 for e in ALL3) == 27)

check("Ex 8.13 Y-table: XXI gets IIY, residual XXY (a logical Y up to phase)",
      ytab[three.syndrome_of("XXI")] == "IIY" and pauli.pauli_multiply("XXI", "IIY")[1] == "XXY"
      and not pauli.paulis_commute("XXY", "XXX") and not pauli.paulis_commute("XXY", "ZII"))
# ---------------------------------------------------------------- Exercises 8.9, 8.10, 8.12
st = run_with_fault(encd, 4, "IIIIX")
check("Ex 8.9a X on ancilla 4 at the end: syndrome 01 on clean data; decoder applies IIX (a weight-1 data error)",
      abs(sv.probability_of_one(st, 3)) < 1e-12 and abs(sv.probability_of_one(st, 4) - 1) < 1e-12
      and three.correction_for((0, 1)) == "IIX")
st = run_with_fault(encd, 3, "IIIIZ")       # between CNOT(1->4) (index 2) and CNOT(2->4) (index 3)
expect = pauli.apply_pauli(np.kron(pauli.apply_pauli(encd, "IIZ"), sv.zero_state(2)), "IIIIZ")
check("Ex 8.9b Z on ancilla 4 before CNOT(2->4) becomes Z on data qubit 2 (logical Z, syndrome 00)",
      sv.equal_up_to_global_phase(st, expect) and three.is_logical_error("IIZ") and three.syndrome_of("IIZ") == (0, 0))
check("Ex 8.10b XXX * IZZ = -XYY, acting as -X-bar on the code space",
      pauli.pauli_multiply("XXX", "IZZ") == (-1, "XYY") and np.allclose(P("XYY") @ Pi, -P("XXX") @ Pi))
from math import erf, sqrt
two_sided = lambda z: 1 - erf(abs(z) / sqrt(2))
chance = 1 - (1 - two_sided(1.36)) ** 5
check("Ex 8.12 chance that the largest |z| of 5 normal points is >= 1.36 is about 0.61", abs(chance - 0.61) < 0.01,
      f"{chance:.3f}")

# ---------------------------------------------------------------- E4.1 arms A, B, E from results/
with open(REPO / "results" / "phase4_logical_error.csv") as fh:
    rows = list(csv.DictReader(fh))
info = json.loads((REPO / "results" / "phase4_logical_error.json").read_text())
check("E4.1 29 rows; summary PASS; seed 20261111", len(rows) == 29 and info["summary"]["verdict"] == "PASS"
      and info["seed"] == 20261111)
arms = {k: [r for r in rows if r["arm"] == k] for k in "ABCDE"}
check("E4.1 arm sizes A5 B7 C7 D3 E7", [len(arms[k]) for k in "ABCDE"] == [5, 7, 7, 3, 7])
zs = {}
ok = True
for k in "ABE":
    for r in arms[k]:
        p, n, c = float(r["p"]), int(r["shots"]), int(r["count"])
        pred = 3 * p**2 - 2 * p**3 if r["noise"] == "bit flip" else 2 * p - 2 * p**2 + 8 * p**3 / 9
        ok &= abs(pred - float(r["expected"])) < 1e-15
        lo, hi = stats.wilson_interval(c, n)
        ok &= abs(lo - float(r["wilson_low"])) < 1e-12 and abs(hi - float(r["wilson_high"])) < 1e-12
        pv = stats.binomial_two_sided_p_value(c, n, pred)
        ok &= abs(pv - float(r["p_value"])) < 1e-9
        zs[(k, p)] = (c / n - pred) / math.sqrt(pred * (1 - pred) / n)
check("E4.1 arms A, B, E: predictions equal the closed forms; intervals and p-values recomputed", ok)
check("E4.1 arms A, B, E: all inside their Wilson intervals",
      all(r["inside_wilson"] == "True" for k in "ABE" for r in arms[k]))
for k in "ABE":
    print("     z-scores arm", k, {p: round(z, 2) for (kk, p), z in zs.items() if kk == k})
check("E4.1 arm A z-scores -0.02, 0.25, 1.31, 1.36, 0.81",
      [round(zs[("A", p)], 2) for p in (0.05, 0.1, 0.2, 0.3, 0.5)] == [-0.02, 0.25, 1.31, 1.36, 0.81])
check("E4.1 largest |z| in arms A, B, E is 1.49 (arm E, p = 0.005, low)",
      abs(max(abs(z) for z in zs.values()) - 1.492) < 0.001 and abs(zs[("E", 0.005)] + 1.492) < 0.001, f"{zs[('E', 0.005)]:.3f}")
rA = {float(r["p"]): r for r in arms["A"]}
check("E4.1 arm A at p=0.1: 4216 / 150000 = 0.028107 vs 0.028",
      int(rA[0.1]["count"]) == 4216 and abs(4216 / 150000 - 0.0281067) < 1e-6)
rE = {float(r["p"]): r for r in arms["E"]}
check("Example 8.2: arm E p=0.01 SE 1.393e-4, z = 0.65",
      abs(math.sqrt(0.0198009 * 0.9801991 / 1e6) - 1.393e-4) < 1e-7 and round(zs[("E", 0.01)], 2) == 0.65)
check("E4.1 arm E at p=0.01: 19892 failures, rate 0.019892, prediction 0.019801",
      int(rE[0.01]["count"]) == 19892 and abs(float(rE[0.01]["expected"]) - 0.0198009) < 1e-6)
rB = {float(r["p"]): r for r in arms["B"]}
check("E4.1 arm B at p=0.01: 3,355,705 shots = ceil(1000/2.98e-4)",
      int(rB[0.01]["shots"]) == 3355705 == math.ceil(1000 / (3 * 0.01**2 - 2 * 0.01**3)))
check("E4.1 arm A total shots 750,000", sum(int(r["shots"]) for r in arms["A"]) == 750000)

# --- Session 15 (2026-11-26): the trace paragraph and its worked mini-example added to D.1 (open item D17). Written before the text.
I2 = np.eye(2)
Zm = np.diag([1.0, -1.0])
Xm = np.array([[0.0, 1.0], [1.0, 0.0]])
check("trace: tr I = 2, tr Z = 0, tr X = 0",
      np.trace(I2) == 2 and np.trace(Zm) == 0 and np.trace(Xm) == 0)
P0 = (I2 + Zm) / 2
check("trace: (I+Z)/2 = diag(1, 0) = |0><0|, a projector of trace 1",
      np.allclose(P0, np.diag([1.0, 0.0])) and np.allclose(P0 @ P0, P0) and np.trace(P0) == 1)
Pp = (I2 + Xm) / 2
check("trace: (I+X)/2 = [[1/2,1/2],[1/2,1/2]] = |+><+|, a projector, not diagonal, trace 1/2 + 1/2 = 1",
      np.allclose(Pp, 0.5 * np.ones((2, 2))) and np.allclose(Pp @ Pp, Pp) and np.isclose(np.trace(Pp), 1.0)
      and np.allclose(Pp, np.outer([1, 1], [1, 1]) / 2))
Pi = (np.eye(8) + P("ZZI")) / 2 @ ((np.eye(8) + P("IZZ")) / 2)
check("trace: Pi_code is diagonal with 1 at |000> and |111> (indices 0 and 7), 0 elsewhere; tr = 2 = rank",
      np.allclose(Pi, np.diag([1, 0, 0, 0, 0, 0, 0, 1])) and np.isclose(np.trace(Pi), 2.0)
      and np.linalg.matrix_rank(Pi) == 2)
rng_t = np.random.default_rng(15)
Q, _ = np.linalg.qr(rng_t.normal(size=(8, 8)) + 1j * rng_t.normal(size=(8, 8)))
check("trace: does not depend on the basis (tr(U Pi U^dagger) = 2 for a random unitary U)",
      np.isclose(np.trace(Q @ Pi @ Q.conj().T).real, 2.0))

print()
print("FAILED:" if bad else "All checks passed.", *bad, sep="\n  " if bad else "")
sys.exit(1 if bad else 0)
