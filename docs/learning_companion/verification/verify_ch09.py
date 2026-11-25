"""Checks for Chapter 9 (phase flips, the Shor code, discretisation of errors, failing patterns, break-even).

Run from the repository root:  python docs/learning_companion/verification/verify_ch09.py
Read-only: imports the repository and reads results/phase4_logical_error.json; writes nothing.
Exits 1 if a check fails. Every number quoted in Chapter 9 and its solutions is produced or checked here.
Written BEFORE the chapter text (decision L11).
"""

import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np

from qec import codes, gf2, noise, pauli, stabilizer
from qec import statevector as sv

REPO = Path(__file__).resolve().parents[3]
bad = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not ok:
        bad.append(name)


I2, X, Y, Z, H = sv.I2, sv.X, sv.Y, sv.Z, sv.H
s2 = np.sqrt(2)
rng = np.random.default_rng(20261126)
shor = codes.shor_code()
three = codes.three_qubit_code()


def rqubit():
    a = rng.normal(size=2) + 1j * rng.normal(size=2)
    return a / np.linalg.norm(a)


def runitary():
    q, _ = np.linalg.qr(rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2)))
    return q


def ket(bits):
    return sv.basis_state([int(b) for b in bits])


def P(label):
    return pauli.pauli_matrix(label)


def fid(a, b):
    return abs(np.vdot(a, b)) ** 2


# ---------------------------------------------------------------- D.1 the phase-flip code
plus, minus = np.array([1, 1]) / s2, np.array([1, -1]) / s2
pf = codes.StabilizerCode(name="phase-flip code (companion-defined)", stabilizers=["XXI", "IXX"],
                          logical_x="ZZZ", logical_z="XII",
                          encoding_circuit=[(sv.CNOT, [0, 1]), (sv.CNOT, [0, 2]), (sv.H, 0), (sv.H, 1), (sv.H, 2)])
p0 = pf.encode([1, 0])
p1 = pf.encode([0, 1])
ppp = np.kron(np.kron(plus, plus), plus)
mmm = np.kron(np.kron(minus, minus), minus)
check("D.1 phase-flip code: |0> -> |+++>, |1> -> |--->", np.allclose(p0, ppp) and np.allclose(p1, mmm))
H3 = np.kron(np.kron(H, H), H)
ok = all(np.allclose(H3 @ P(b) @ H3, P(a)) for a, b in (("XXI", "ZZI"), ("IXX", "IZZ"), ("ZZZ", "XXX"), ("XII", "ZII")))
check("D.1 H(x)H(x)H maps the bit-flip code's ZZI, IZZ, XXX, ZII to XXI, IXX, ZZZ, XII", ok)
check("D.1 phase-flip code: syndromes of ZII, IZI, IIZ are 10, 11, 01; X errors give 00",
      [pf.syndrome_of(e) for e in ("ZII", "IZI", "IIZ", "XII", "IXI", "IIX")]
      == [(1, 0), (1, 1), (0, 1), (0, 0), (0, 0), (0, 0)])
# The library's minimum-weight table breaks ties by the smallest base-4 index (I=0, X=1, Y=2, Z=3):
# for the phase-flip code, YII comes before ZII, so the table holds Y's (the Exercise 8.13 trap).
check("D.1 StabilizerCode table for the phase-flip code holds YII, IYI, IIY (tie-break Y before Z)",
      [pf.correction_for(s) for s in ((1, 0), (1, 1), (0, 1))] == ["YII", "IYI", "IIY"])
check("D.1 ... so under pure phase flips that table fails at 1-(1-p)^3 = 0.271 at p = 0.1",
      abs(pf.exact_logical_error_rate(noise.phase_flip(0.1)) - 0.271) < 1e-12)
ztab = {(0, 0): "III", (1, 0): "ZII", (1, 1): "IZI", (0, 1): "IIZ"}


def pf_fails(err):
    _, res = pauli.pauli_multiply(err, ztab[pf.syndrome_of(err)])
    return (not pauli.paulis_commute(res, "ZZZ")) or (not pauli.paulis_commute(res, "XII"))


def pf_rate(channel):
    tot = 0.0
    for e in ("".join(t) for t in itertools.product("IXYZ", repeat=3)):
        pr = 1.0
        for c in e:
            pr *= channel[c]
        tot += pr * pf_fails(e)
    return tot


ok = True
for p in (0.01, 0.1, 0.3):
    ok &= abs(pf_rate(noise.phase_flip(p)) - (3 * p**2 - 2 * p**3)) < 1e-15
    ok &= abs(pf_rate(noise.bit_flip(p)) - (3 * p - 6 * p**2 + 4 * p**3)) < 1e-15
check("D.1 with the Z-table: 3p^2-2p^3 under phase flips, 3p-6p^2+4p^3 under bit flips (mirror of Ch 8)", ok)
check("D.1 with the Z-table under depolarizing: counts 0, 6, 18, 24",
      [sum(pf_fails(e) for e in ("".join(t) for t in itertools.product("IXYZ", repeat=3))
           if sum(c != "I" for c in e) == w) for w in range(4)] == [0, 6, 18, 24])
check("D.1 phase-flip code under depolarizing: failing counts 0, 6, 18, 24 (same as the bit-flip code)",
      pf.count_failing_patterns_by_weight() == [0, 6, 18, 24])
check("D.1 ZII maps |+++> to |-++> (leaves the code space); ZZZ maps |+++> to |--->",
      np.allclose(P("ZII") @ ppp, np.kron(minus, np.kron(plus, plus))) and np.allclose(P("ZZZ") @ ppp, mmm))

# ---------------------------------------------------------------- D.2 the Shor code: encoding
g0 = (ket("000") + ket("111")) / s2
g1 = (ket("000") - ket("111")) / s2
zero_L = np.kron(np.kron(g0, g0), g0)
one_L = np.kron(np.kron(g1, g1), g1)
check("D.2 encode(1,0) = ((|000>+|111>)/sqrt2)^(x)3", np.allclose(shor.encode([1, 0]), zero_L))
check("D.2 encode(0,1) = ((|000>-|111>)/sqrt2)^(x)3", np.allclose(shor.encode([0, 1]), one_L))
a, b = 0.6, 0.8j
check("D.2 encode(a,b) = a|0_L> + b|1_L>", np.allclose(shor.encode([a, b]), a * zero_L + b * one_L))
# Step by step: after the two outer CNOTs: a|0..0> + b|100100100>
st = np.zeros(512, complex)
st[0], st[int("100000000", 2)] = a, b
st = sv.apply_circuit(st, shor.encoding_circuit[:2])
check("D.2 after CNOT(0->3), CNOT(0->6): a|000000000> + b|100100100>",
      np.allclose(st, a * ket("000000000") + b * ket("100100100")))
st = sv.apply_circuit(st, shor.encoding_circuit[2:5])
pz = np.kron(plus, np.kron(ket("00"), np.ones(1)))  # |+00>
mz = np.kron(minus, ket("00"))
check("D.2 after H on 0, 3, 6: a|+00+00+00> + b|-00-00-00>",
      np.allclose(st, a * np.kron(np.kron(pz, pz), pz) + b * np.kron(np.kron(mz, mz), mz)))
check("D.2 |0_L> has 8 non-zero amplitudes, each 1/(2 sqrt2) = 0.35355",
      np.count_nonzero(np.abs(zero_L) > 1e-12) == 8 and np.allclose(np.abs(zero_L[np.abs(zero_L) > 1e-12]), 1 / (2 * s2)))

# ---------------------------------------------------------------- D.3 stabilizers, logicals, distance
stabs = shor.stabilizers
check("D.3 eight generators: six ZZ (two per block) and two six-qubit X checks",
      stabs == ["ZZIIIIIII", "IZZIIIIII", "IIIZZIIII", "IIIIZZIII", "IIIIIIZZI", "IIIIIIIZZ",
                "XXXXXXIII", "IIIXXXXXX"])
check("D.3 all 28 pairs of generators commute", all(pauli.paulis_commute(s, t) for s, t in itertools.combinations(stabs, 2)))
clashes = sum(1 for k in range(9) if stabs[0][k] == "Z" and stabs[6][k] == "X")
check("D.3 ZZIIIIIII and XXXXXXIII clash on exactly 2 positions", clashes == 2)
M = stabilizer.check_matrix(stabs)
check("D.3 generators independent: GF(2) rank 8", gf2.rank(M) == 8)
Pi = np.eye(512)
for s in stabs:
    Pi = Pi @ (np.eye(512) + P(s)) / 2
check("D.3 code space dimension 2 = 2^(9-8)", abs(np.trace(Pi) - 2) < 1e-9)
check("D.3 code space projector = |0_L><0_L| + |1_L><1_L|",
      np.allclose(Pi, np.outer(zero_L, zero_L.conj()) + np.outer(one_L, one_L.conj())))
Xb, Zb = shor.logical_x, shor.logical_z
check("D.3 repository: logical X = ZIIZIIZII, logical Z = XXXIIIIII", (Xb, Zb) == ("ZIIZIIZII", "XXXIIIIII"))
check("D.3 Z on qubit 0 of a block: (|000>+|111>) -> (|000>-|111>)", np.allclose(P("ZII") @ g0, g1))
check("D.3 XXX on a block: (|000>+|111>) -> same, (|000>-|111>) -> minus",
      np.allclose(P("XXX") @ g0, g0) and np.allclose(P("XXX") @ g1, -g1))
check("D.3 X-bar swaps |0_L>, |1_L>; Z-bar gives +1, -1",
      np.allclose(P(Xb) @ zero_L, one_L) and np.allclose(P(Xb) @ one_L, zero_L)
      and np.allclose(P(Zb) @ zero_L, zero_L) and np.allclose(P(Zb) @ one_L, -one_L))
check("D.3 logicals commute with all generators, anticommute with each other",
      all(pauli.paulis_commute(L, s) for L in (Xb, Zb) for s in stabs) and not pauli.paulis_commute(Xb, Zb))
for lab in ("IIIXXXIII", "IIIIIIXXX", "XXXXXXXXX"):
    check(f"D.3 {lab} acts as Z-bar on the code space", np.allclose(P(lab) @ Pi, P(Zb) @ Pi))
for lab in ("ZZZZZZZZZ", "IZIIZIIIZ"):
    check(f"D.3 {lab} acts as X-bar on the code space", np.allclose(P(lab) @ Pi, P(Xb) @ Pi))
check("D.3 Z-bar is the X check XXXXXXIII times IIIXXXIII (sign +1)",
      pauli.pauli_multiply("XXXXXXIII", "IIIXXXIII") == (1, Zb))


def in_group(label):
    return stabilizer.in_group(M, label)


low = []
for w in (1, 2):
    for pos in itertools.combinations(range(9), w):
        for letters in itertools.product("XYZ", repeat=w):
            lab = ["I"] * 9
            for q, l in zip(pos, letters):
                lab[q] = l
            lab = "".join(lab)
            if all(pauli.paulis_commute(lab, s) for s in stabs) and not in_group(lab):
                low.append(lab)
check("D.3 no undetectable non-trivial Pauli of weight 1 or 2 (all 351 checked)", low == [])
check("D.3 weight-3 logicals exist (X-bar, Z-bar): distance 3", pauli.weight(Xb) == 3 and pauli.weight(Zb) == 3)
undetect2 = [lab for lab in ("ZZIIIIIII", "ZIZIIIIII", "ZIIZIIIII") if all(pauli.paulis_commute(lab, s) for s in stabs)]
check("D.3 weight-2 undetectable strings such as ZZIIIIIII are stabilizers (harmless)",
      in_group("ZZIIIIIII") and in_group("ZIZIIIIII") and "ZIIZIIIII" not in undetect2)
check("D.3 repository stabilizer.distance agrees: 3", stabilizer.distance(M) == 3)

# ---------------------------------------------------------------- D.4 every single-qubit error corrected
singles = ["".join(l if k == q else "I" for k in range(9)) for q in range(9) for l in "XYZ"]
check("D.4 27 single-qubit Paulis; none fails (library)", len(singles) == 27 and not any(shor.is_logical_error(e) for e in singles))
ok = True
for e in singles:
    psi = shor.encode(rqubit())
    rec, syn, _ = shor.recover(pauli.apply_pauli(psi, e), rng)
    ok &= any(syn) and abs(fid(rec, psi) - 1) < 1e-9
check("D.4 statevector: each of the 27 errors detected and corrected on a random state", ok)
synd = {e: shor.syndrome_of(e) for e in singles}
check("D.4 21 distinct syndromes among the 27 single errors", len(set(synd.values())) == 21)
check("D.4 Z0, Z1, Z2 share syndrome (0,0,0,0,0,0,1,0); X0 has (1,0,0,0,0,0,0,0); Y0 the sum",
      synd["ZIIIIIIII"] == synd["IZIIIIIII"] == synd["IIZIIIIII"] == (0, 0, 0, 0, 0, 0, 1, 0)
      and synd["XIIIIIIII"] == (1, 0, 0, 0, 0, 0, 0, 0) and synd["YIIIIIIII"] == (1, 0, 0, 0, 0, 0, 1, 0))
check("D.4 Z in block 2 gives (..,1,1), block 3 gives (..,0,1)",
      synd["IIIZIIIII"][6:] == (1, 1) and synd["IIIIIIZII"][6:] == (0, 1))
corrZ = shor.correction_for(synd["IZIIIIIII"])
check("D.4 a Z on block 1 is 'corrected' with Z2 (the table's tie-break); residuals Z0Z2, Z1Z2 are stabilizers",
      corrZ == "IIZIIIIII" and in_group(pauli.pauli_multiply("ZIIIIIIII", corrZ)[1])
      and in_group(pauli.pauli_multiply("IZIIIIIII", corrZ)[1]))

# ---------------------------------------------------------------- D.6 discretisation of errors
ok_rec, ok_prob, ok_dist = True, True, True
for trial in range(27):
    q = trial % 9
    U = runitary()
    c = {l: np.trace(pauli.pauli_matrix(l) @ U) / 2 for l in "IXYZ"}
    ok_dist &= np.allclose(sum(c[l] * pauli.pauli_matrix(l) for l in "IXYZ"), U)
    psi = shor.encode(rqubit())
    damaged = sv.apply_gate(psi, U, q)
    # syndrome probabilities: each Pauli on qubit q has its own syndrome
    labels = {l: "".join(l if k == q else "I" for k in range(9)) for l in "IXYZ"}
    syn_of = {l: shor.syndrome_of(labels[l]) for l in "IXYZ"}
    ok_dist &= len(set(syn_of.values())) == 4
    for l in "IXYZ":
        proj = np.eye(512)
        for s, bit in zip(stabs, syn_of[l]):
            proj = proj @ (np.eye(512) + (-1) ** bit * P(s)) / 2
        prob = np.vdot(damaged, proj @ damaged).real
        ok_prob &= abs(prob - abs(c[l]) ** 2) < 1e-9
    rec, _, _ = shor.recover(damaged, rng)
    ok_rec &= abs(fid(rec, psi) - 1) < 1e-9
check("D.6 random U = sum c_P P (Pauli decomposition), and I, X, Y, Z on one qubit have 4 different syndromes", ok_dist)
check("D.6 Pr(syndrome of P) = |c_P|^2 for 27 random single-qubit unitaries", ok_prob)
check("D.6 recovery returns the encoded state (fidelity 1) for all 27", ok_rec)
# Example: rotation exp(-i theta X/2) with theta = pi/3: probabilities 0.75 / 0.25
theta = math.pi / 3
U = math.cos(theta / 2) * I2 - 1j * math.sin(theta / 2) * X
psi = shor.encode(rqubit())
damaged = sv.apply_gate(psi, U, 4)
proj = np.eye(512)
for s, bit in zip(stabs, shor.syndrome_of("IIIIXIIII")):
    proj = proj @ (np.eye(512) + (-1) ** bit * P(s)) / 2
pr = np.vdot(damaged, proj @ damaged).real
check("D.6 Example: R_x(pi/3) on qubit 4 -> syndrome of X4 with probability sin^2(pi/6) = 0.25", abs(pr - 0.25) < 1e-12)
# Non-unitary single-qubit error (amplitude-damping Kraus operator K1 = sqrt(g)|0><1|)
g = 0.3
K1 = np.array([[0, math.sqrt(g)], [0, 0]], dtype=complex)
ok = True
for q in (0, 5):
    psi = shor.encode(rqubit())
    v = sv.apply_gate(psi, K1, q)
    v = v / np.linalg.norm(v)
    rec, _, _ = shor.recover(v, rng)
    ok &= abs(fid(rec, psi) - 1) < 1e-9
check("D.6 a non-unitary single-qubit error (amplitude-damping jump) is also corrected", ok)
# Degenerate superposition: (Z0 + Z1)/sqrt2 on the code space equals sqrt2 * Z0 there
E = (P("ZIIIIIIII") + P("IZIIIIIII")) / s2
psi = shor.encode(rqubit())
v = E @ psi
check("D.6 (Z0+Z1)/sqrt2 acts on code states as sqrt2 * Z0 (because Z0 Z1 is a stabilizer)",
      np.allclose(v, s2 * P("ZIIIIIIII") @ psi))
rec, _, _ = shor.recover(v / np.linalg.norm(v), rng)
check("D.6 ... and is corrected", abs(fid(rec, psi) - 1) < 1e-9)

# ---------------------------------------------------------------- D.7 failing patterns
counts = shor.count_failing_patterns_by_weight()
N = [0, 0, 117, 1437, 7677, 23949, 46791, 57519, 43335, 15783]
check("D.7 failing counts by weight N = 0,0,117,1437,7677,23949,46791,57519,43335,15783", counts == N, str(counts))
totals = [math.comb(9, w) * 3**w for w in range(10)]
check("D.7 patterns per weight C(9,w) 3^w: 1, 27, 324, 2268, ...; sum 4^9 = 262144",
      totals[:4] == [1, 27, 324, 2268] and sum(totals) == 262144)
print("     fraction failing by weight:", [round(n / t, 4) for n, t in zip(N, totals)])
block = lambda q: q // 3
w2 = []
for i, j in itertools.combinations(range(9), 2):
    for la, lb in itertools.product("XYZ", repeat=2):
        lab = ["I"] * 9
        lab[i], lab[j] = la, lb
        w2.append(("".join(lab), i, j, la, lb))
check("D.7 324 weight-2 patterns", len(w2) == 324)
xp = lambda l: l in "XY"


def cat(entry):
    lab, i, j, la, lb = entry
    same = block(i) == block(j)
    if la == "Z" and lb == "Z":
        kind = "both Z"
    elif xp(la) and xp(lb):
        kind = "both bit-flip part"
    else:
        kind = "one Z, one X or Y"
    return ("same block" if same else "different blocks", kind)


table = {}
for e in w2:
    key = cat(e)
    n, f = table.get(key, (0, 0))
    table[key] = (n + 1, f + int(shor.is_logical_error(e[0])))
expect = {("same block", "both bit-flip part"): (36, 36), ("same block", "both Z"): (9, 0),
          ("same block", "one Z, one X or Y"): (36, 0), ("different blocks", "both Z"): (27, 27),
          ("different blocks", "one Z, one X or Y"): (108, 54), ("different blocks", "both bit-flip part"): (108, 0)}
check("D.7 category table of docs/study/phase4.md (36/36, 9/0, 36/0, 27/27, 108/54, 108/0)", table == expect, str(table))
# Which 54 of the 108 'different blocks, one Z one X/Y' fail?
diff_mixed = [e for e in w2 if cat(e) == ("different blocks", "one Z, one X or Y")]
fail_y = sum(shor.is_logical_error(e[0]) for e in diff_mixed if "Y" in (e[3], e[4]))
fail_x = sum(shor.is_logical_error(e[0]) for e in diff_mixed if "X" in (e[3], e[4]))
print(f"     different blocks, Z with Y: {fail_y} of 54 fail; Z with X: {fail_x} of 54 fail")
# The decoder's choice: for Z_a X_b, the alternative explanation Y_b' ... count syndromes shared
syn_pairs = {}
for e in diff_mixed:
    syn_pairs.setdefault(shor.syndrome_of(e[0]), []).append(e[0])
sizes = sorted({len(v) for v in syn_pairs.values()})
check("D.7 the 108 mixed different-block errors fall into 18 groups of 6 sharing a syndrome; exactly 3 of each fail",
      sizes == [6] and len(syn_pairs) == 18 and all(sum(shor.is_logical_error(x) for x in v) == 3 for v in syn_pairs.values()))
ok = True
for v in syn_pairs.values():
    failing = [x for x in v if shor.is_logical_error(x)]
    passing = [x for x in v if not shor.is_logical_error(x)]
    ok &= all(in_group(pauli.pauli_multiply(failing[0], x)[1]) for x in failing)
    ok &= all(in_group(pauli.pauli_multiply(passing[0], x)[1]) for x in passing)
    ok &= not in_group(pauli.pauli_multiply(failing[0], passing[0])[1])
check("D.7 within each group: the 3 failing errors are stabilizer-equivalent, so are the 3 passing ones; the triples differ by a logical", ok)
check("D.7 of the 54 failures: 36 contain a Y, 18 an X", fail_y == 36 and fail_x == 18)
ex = syn_pairs[shor.syndrome_of("ZIIXIIIII")]
check("D.7 example group: Z on block 1 with X3, or Y3 with Z on block 3; table picks IIIYIIIIZ, so the Z+X triple fails",
      sorted(ex) == sorted(["ZIIXIIIII", "IZIXIIIII", "IIZXIIIII", "IIIYIIZII", "IIIYIIIZI", "IIIYIIIIZ"])
      and shor.correction_for(shor.syndrome_of("ZIIXIIIII")) == "IIIYIIIIZ" and shor.is_logical_error("ZIIXIIIII"))
print("     partner of ZIIXIIIII:", ex)
# leading coefficient
check("D.7 117 (p/3)^2 = 13 p^2", abs(117 / 9 - 13) < 1e-15)
ok = True
for p in (0.001, 0.005, 0.01, 0.05, 0.1, 0.2, 0.3):
    poly = math.fsum(n * (p / 3) ** w * (1 - p) ** (9 - w) for w, n in enumerate(N))
    ok &= abs(poly - shor.exact_logical_error_rate(noise.depolarizing(p))) < 1e-15
check("D.7 sum_w N_w (p/3)^w (1-p)^(9-w) equals exact_logical_error_rate at 7 points", ok)
PL = lambda p: math.fsum(n * (p / 3) ** w * (1 - p) ** (9 - w) for w, n in enumerate(N))
vals = {p: PL(p) for p in (0.001, 0.005, 0.01, 0.05, 0.1, 0.2)}
print("     P_L:", {p: f"{v:.4e}" for p, v in vals.items()}, " 13p^2:", {p: f"{13*p*p:.4e}" for p in vals})
check("D.7 P_L(0.005) = 3.2031e-4 vs 13p^2 = 3.25e-4", abs(PL(0.005) - 3.2031e-4) < 5e-9 and abs(13 * 0.005**2 - 3.25e-4) < 1e-15)
check("D.7 P_L(0.01) = 1.2627e-3 vs 13p^2 = 1.3e-3 (2.9% high)", abs(PL(0.01) - 1.2627e-3) < 5e-8
      and abs(13e-4 / PL(0.01) - 1 - 0.0295) < 0.001, f"{13e-4 / PL(0.01) - 1:.4f}")
check("D.7 P_L(0.001) = 1.2962e-5", abs(PL(0.001) - 1.2962e-5) < 5e-10, f"{PL(0.001):.5e}")

# ---------------------------------------------------------------- D.7 optional: separate X / Z decoding (phase4.md side remark)
pats = shor._patterns   # all 4^9 patterns as letter codes (read-only use of the enumeration)
xs = noise.has_x(pats).astype(np.int64)
zs_ = noise.has_z(pats).astype(np.int64)


def correct_x_part(x):
    """Bit flips: majority vote inside each block of three (the Z checks of a block)."""
    out = x.copy()
    for b in range(3):
        blk = x[:, 3 * b:3 * b + 3]
        maj = (blk.sum(axis=1) >= 2)
        # residual after minimum-weight correction inside the block: 000 if <=1 flip, 111 if >= 2
        out[:, 3 * b:3 * b + 3] = np.where(maj[:, None], 1, 0)
    return out   # residual X part, per block 000 or 111


def correct_z_part(z):
    """Phase flips: a block's phase is the parity of its Z parts; majority over the three blocks."""
    phase = np.stack([z[:, 3 * b:3 * b + 3].sum(axis=1) % 2 for b in range(3)], axis=1)
    flipped_blocks = phase.sum(axis=1)
    return (flipped_blocks >= 2).astype(np.int64)   # 1 = residual is a logical X (Z on every block)


resX = correct_x_part(xs)
fail_sep = (resX[:, 0] | resX[:, 3] | resX[:, 6]).astype(bool) | correct_z_part(zs_).astype(bool)
weights = (pats != 0).sum(axis=1)
sep_counts = np.bincount(weights[fail_sep], minlength=10).tolist()
print("     separate X/Z decoder failing counts by weight:", sep_counts)
check("D.7 separate X/Z decoding fails on 0 single errors and 144 weight-2 errors (phase4.md side remark)",
      sep_counts[:3] == [0, 0, 144])
yy_diff = [e for e in w2 if e[3] == "Y" and e[4] == "Y" and block(e[1]) != block(e[2])]
check("D.7 the 27 extra failures are YY on two different blocks (joint decoder: all 27 succeed)",
      len(yy_diff) == 27 and not any(shor.is_logical_error(e[0]) for e in yy_diff))
idx = {tuple(row): k for k, row in enumerate(pats[np.isin(weights, [2])].tolist())}
codes_of = lambda lab: tuple("IXYZ".index(c) for c in lab)
mask = {codes_of(e[0]) for e in yy_diff}
sep_fail_set = {tuple(r) for r in pats[fail_sep & (weights == 2)].tolist()}
joint_fail_set = {codes_of(e[0]) for e in w2 if shor.is_logical_error(e[0])}
sep_mixed = {codes_of(e[0]) for e in diff_mixed} & sep_fail_set
check("D.7 separate decoder on the 108 mixed different-block errors: fails on all 54 with a Y, none with an X",
      len(sep_mixed) == 54 and all(("Y" in (e[3], e[4])) == (codes_of(e[0]) in sep_fail_set) for e in diff_mixed))
check("D.7 so its 144 = 36 + 27 + 54 + 27 (same-block flips, Z-Z, Z-Y, Y-Y), versus the joint 117 = 36 + 27 + 54",
      len(sep_fail_set) == 144 and mask <= sep_fail_set)


# Independent label-based implementation of the separate decoder (corrections as Pauli strings)
def sep_correction(lab):
    corr = ["I"] * 9
    for bl in range(3):
        flips = [lab[3 * bl + k] in "XY" for k in range(3)]
        if sum(flips) == 1:
            corr[3 * bl + flips.index(True)] = "X"
        elif sum(flips) == 2:
            corr[3 * bl + flips.index(False)] = "X"
    phases = [sum(lab[3 * bl + k] in "YZ" for k in range(3)) % 2 for bl in range(3)]
    if sum(phases) == 1:
        q = 3 * phases.index(1)
        corr[q] = {"I": "Z", "X": "Y"}[corr[q]]
    elif sum(phases) == 2:
        q = 3 * phases.index(0)
        corr[q] = {"I": "Z", "X": "Y"}[corr[q]]
    return "".join(corr)


ok = True
cnt = [0, 0, 0, 0]
for w in range(4):
    for pos in itertools.combinations(range(9), w):
        for letters in itertools.product("XYZ", repeat=w):
            lab = ["I"] * 9
            for q, l in zip(pos, letters):
                lab[q] = l
            lab = "".join(lab)
            corr = sep_correction(lab)
            ok &= shor.syndrome_of(corr) == shor.syndrome_of(lab)
            _, res = pauli.pauli_multiply(lab, corr)
            f = not (pauli.paulis_commute(res, Xb) and pauli.paulis_commute(res, Zb))
            ok &= f == (not in_group(res))
            cnt[w] += f
check("D.7 label-based separate decoder: same syndrome as the error; 'fails' iff residual not a stabilizer", ok)
check("D.7 label-based separate decoder agrees with the vectorised one up to weight 3: 0, 0, 144, 1464",
      cnt == sep_counts[:4], str(cnt))
pseudo_sep = None
lo, hi = 1e-6, 0.5
sepPL = lambda p: math.fsum(c * (p / 3) ** w * (1 - p) ** (9 - w) for w, c in enumerate(sep_counts))
for _ in range(80):
    mid = (lo + hi) / 2
    if sepPL(mid) < mid:
        lo = mid
    else:
        hi = mid
pseudo_sep = (lo + hi) / 2
print(f"     separate decoder: leading term 144 (p/3)^2 = 16 p^2; break-even p = {pseudo_sep:.4f}")
check("D.7 separate decoder: 144/9 = 16; break-even 0.0846", abs(144 / 9 - 16) < 1e-15 and abs(pseudo_sep - 0.0846) < 5e-5,
      f"{pseudo_sep:.5f}")

# ---------------------------------------------------------------- D.8 break-even (pseudo-threshold)
pt = codes.pseudo_threshold(shor, noise.depolarizing)
info = json.loads((REPO / "results" / "phase4_logical_error.json").read_text())
check("D.8 pseudo_threshold(shor, depolarizing) = 0.10488 and equals E4.1's JSON",
      abs(pt - 0.104877) < 1e-6 and abs(pt - info["shor_pseudo_threshold_exact"]) < 1e-12, f"{pt:.6f}")
check("D.8 crude estimate 13 p^2 = p gives p = 1/13 = 0.0769", abs(1 / 13 - 0.0769) < 1e-4)
check("D.8 P_L < p just below, > p just above the break-even", PL(pt - 1e-3) < pt - 1e-3 and PL(pt + 1e-3) > pt + 1e-3)
check("D.8 at p = 0.05: P_L = 0.02807 (1.8 times better than bare); at 0.2: 0.2856 (worse)",
      abs(PL(0.05) - 0.028071) < 1e-6 and abs(PL(0.2) - 0.285608) < 1e-6)
try:
    codes.pseudo_threshold(three, noise.depolarizing)
    raised = False
except ValueError:
    raised = True
check("D.8 codes.pseudo_threshold(three_qubit_code, depolarizing) raises ValueError (never better)", raised)

# ---------------------------------------------------------------- Worked examples 9.1, 9.2
check("Ex 9.1 Z4: syndrome ...11, correction Z5, residual IIIIZZIII is a generator",
      shor.syndrome_of("IIIIZIIII") == (0, 0, 0, 0, 0, 0, 1, 1) and shor.correction_for((0, 0, 0, 0, 0, 0, 1, 1)) == "IIIIIZIII"
      and pauli.pauli_multiply("IIIIZIIII", "IIIIIZIII")[1] == "IIIIZZIII" and "IIIIZZIII" in stabs)
check("Ex 9.2a XIXIIIIII: block-1 checks 11, correction X1, residual XXXIIIIII = Z-bar (fails)",
      shor.syndrome_of("XIXIIIIII")[:2] == (1, 1) and shor.correction_for(shor.syndrome_of("XIXIIIIII")) == "IXIIIIIII"
      and shor.is_logical_error("XIXIIIIII"))
check("Ex 9.2b ZIIZIIIII: X checks 01, correction Z8, residual ZIIZIIIIZ (fails)",
      shor.syndrome_of("ZIIZIIIII")[6:] == (0, 1) and shor.correction_for(shor.syndrome_of("ZIIZIIIII")) == "IIIIIIIIZ"
      and shor.is_logical_error("ZIIZIIIII"))
check("Ex 9.2c YIIIIIYII: X checks 11; the table's correction is YIIIIIYII itself (corrected)",
      shor.syndrome_of("YIIIIIYII")[6:] == (1, 1) and shor.correction_for(shor.syndrome_of("YIIIIIYII")) == "YIIIIIYII"
      and not shor.is_logical_error("YIIIIIYII"))
check("Ex 9.2d ZIIIZIIII: X checks 01, fails", shor.syndrome_of("ZIIIZIIII")[6:] == (0, 1) and shor.is_logical_error("ZIIIZIIII"))
grid = np.linspace(1e-4, 0.4999, 5000)
signs = np.sign([PL(p) - p for p in grid])
check("D.8 P_L(p) - p changes sign exactly once on (0, 0.5)", int((np.diff(signs) != 0).sum()) == 1)
check("D.8 0.05 / P_L(0.05) = 1.78", abs(0.05 / PL(0.05) - 1.78) < 0.005)
check("D.3 check matrix is 8 x 18", M.shape == (8, 18))

# ---------------------------------------------------------------- Exercises
# 9.6: clash counts between X checks and Z checks
cl = {(s, t): sum(1 for k in range(9) if {s[k], t[k]} == {"X", "Z"}) for s in stabs[6:] for t in stabs[:6]}
check("Ex 9.7 each X check overlaps each Z check on 0 or 2 positions", set(cl.values()) <= {0, 2}, str(sorted(set(cl.values()))))
# 9.10 relative error of 13p^2 at p = 0.05, 0.1
print(f"     13p^2 / P_L at 0.05: {13 * 0.05**2 / PL(0.05):.3f}; at 0.1: {13 * 0.01 / PL(0.1):.3f}")
check("Ex 9.10 13p^2 overestimates P_L by 16% at p=0.05 and 34% at p=0.1",
      abs(13 * 0.05**2 / PL(0.05) - 1.158) < 0.002 and abs(13 * 0.01 / PL(0.1) - 1.344) < 0.002)

# 9.8 rotation about Z on qubit 7
theta = 0.2
U = math.cos(theta / 2) * I2 - 1j * math.sin(theta / 2) * Z
psi = shor.encode(rqubit())
damaged = sv.apply_gate(psi, U, 7)
probs = {}
for lab in ("IIIIIIIII", "IIIIIIIZI"):
    proj = np.eye(512)
    for st_, bit in zip(stabs, shor.syndrome_of(lab)):
        proj = proj @ (np.eye(512) + (-1) ** bit * P(st_)) / 2
    probs[lab] = np.vdot(damaged, proj @ damaged).real
check("Ex 9.8 Rz(0.2) on qubit 7: Pr(no syndrome) = cos^2(0.1) = 0.990033, Pr(block-3 phase) = 0.009967",
      abs(probs["IIIIIIIII"] - 0.990033) < 1e-6 and abs(probs["IIIIIIIZI"] - 0.009967) < 1e-6
      and shor.syndrome_of("IIIIIIIZI") == (0, 0, 0, 0, 0, 0, 0, 1))
# 9.15 acceptance numbers
for pp in (0.01, 0.05, 0.1):
    print(f"     p={pp}: joint P_L = {PL(pp):.6e}, separate P_L = {sepPL(pp):.6e}, ratio {sepPL(pp) / PL(pp):.3f}")
check("Ex 9.15 separate decoder P_L: 1.5433e-3 (0.01), 3.3424e-2 (0.05), 1.1197e-1 (0.1)",
      abs(sepPL(0.01) - 1.5433e-3) < 5e-8 and abs(sepPL(0.05) - 3.3424e-2) < 5e-7 and abs(sepPL(0.1) - 1.1197e-1) < 5e-6,
      f"{sepPL(0.01):.4e} {sepPL(0.05):.4e} {sepPL(0.1):.4e}")
check("Ex 9.15 separate counts 0,0,144,1464,8028,26460,56520,75600,57996,19548",
      sep_counts == [0, 0, 144, 1464, 8028, 26460, 56520, 75600, 57996, 19548])

print()
print("FAILED:" if bad else "All checks passed.", *bad, sep="\n  " if bad else "")
sys.exit(1 if bad else 0)
