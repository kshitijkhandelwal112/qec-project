"""Checks for Chapter 14 (Clifford circuits and stabilizer simulation: tableaux, Stim).

Run from the repository root:  python docs/learning_companion/verification/verify_ch14.py
Read-only: imports the repository and Stim, reads results/phase6_*.csv and .json; writes nothing.
Exits 1 if a check fails. Deterministic. Written BEFORE the chapter text (decision L11).
"""

import csv
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
import stim

from qec import clifford, pauli, stats, tableau
from qec import statevector as sv

REPO = Path(__file__).resolve().parents[3]
bad = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not ok:
        bad.append(name)


rng = np.random.default_rng(20261128)
M = pauli.pauli_matrix
I2, X, Y, Z, H, S = sv.I2, sv.X, sv.Y, sv.Z, sv.H, sv.S


def conj(U, P):
    return U @ P @ U.conj().T


def as_signed_pauli(A, n):
    """Return (sign, label) if A = sign * Pauli string, else None."""
    for lab in ("".join(t) for t in itertools.product("IXYZ", repeat=n)):
        P = M(lab)
        for sgn in (1, -1):
            if np.allclose(A, sgn * P):
                return sgn, lab
    return None


# ---------------------------------------------------------------- D.1 memory of a state vector
check("D.1 n = 30: 2^30 amplitudes x 16 bytes = 17.18 GB", abs(2**30 * 16 / 1e9 - 17.18) < 0.01)
check("D.1 n = 17 (d = 3 surface code with measure qubits): 2^17 x 16 B = 2.1 MB", abs(2**17 * 16 / 1e6 - 2.097) < 0.001)
check("D.1 n = 49: 2^49 x 16 B = 9.0e15 B (9 petabytes)", abs(2**49 * 16 / 9.007e15 - 1) < 1e-3)
check("D.1 n = 97 (d = 7 with measure qubits): 2^97 amplitudes = 1.6e29",
      abs(2**97 / 1.585e29 - 1) < 1e-3)
check("D.1 tableau bits for n = 97: (2n)(2n+1) = 37,830 (about 4.7 kB)", (2 * 97) * (2 * 97 + 1) == 37_830)

# ---------------------------------------------------------------- D.2 Clifford conjugation tables
check("D.2 H: X -> Z, Y -> -Y, Z -> X",
      as_signed_pauli(conj(H, X), 1) == (1, "Z") and as_signed_pauli(conj(H, Y), 1) == (-1, "Y") and as_signed_pauli(conj(H, Z), 1) == (1, "X"))
check("D.2 S: X -> Y, Y -> -X, Z -> Z",
      as_signed_pauli(conj(S, X), 1) == (1, "Y") and as_signed_pauli(conj(S, Y), 1) == (-1, "X") and as_signed_pauli(conj(S, Z), 1) == (1, "Z"))
check("D.2 S = diag(1, i), S^2 = Z, H^2 = I", np.allclose(S, np.diag([1, 1j])) and np.allclose(S @ S, Z) and np.allclose(H @ H, I2))
CN = sv.CNOT
table = {}
for lab in ("".join(t) for t in itertools.product("IXYZ", repeat=2)):
    table[lab] = as_signed_pauli(conj(CN, M(lab)), 2)
check("D.2 CNOT maps every two-qubit Pauli to a signed Pauli (all 16)", all(v is not None for v in table.values()))
check("D.2 CNOT: XI -> XX, IX -> IX, ZI -> ZI, IZ -> ZZ",
      table["XI"] == (1, "XX") and table["IX"] == (1, "IX") and table["ZI"] == (1, "ZI") and table["IZ"] == (1, "ZZ"))
neg = sorted(l for l, v in table.items() if v[0] == -1)
check("D.2 CNOT: exactly two strings change sign: XZ -> -YY and YY -> -XZ",
      neg == ["XZ", "YY"] and table["XZ"] == (-1, "YY") and table["YY"] == (-1, "XZ"), str(neg))
T = np.diag([1, np.exp(1j * np.pi / 4)])
check("D.2 T is not Clifford: T X T^dagger = (X + Y)/sqrt 2, not a signed Pauli",
      np.allclose(conj(T, X), (X + Y) / np.sqrt(2)) and as_signed_pauli(conj(T, X), 1) is None)
# Conjugation preserves products and commutation (it is a homomorphism)
ok = True
for _ in range(50):
    a = "".join(rng.choice(list("IXYZ"), size=2))
    b = "".join(rng.choice(list("IXYZ"), size=2))
    ok &= np.allclose(conj(CN, M(a) @ M(b)), conj(CN, M(a)) @ conj(CN, M(b)))
check("D.2 U(AB)U^dagger = (UAU^dagger)(UBU^dagger) (50 random pairs)", ok)

# ---------------------------------------------------------------- D.3 tracking stabilizers
psi = rng.normal(size=4) + 1j * rng.normal(size=4)
psi /= np.linalg.norm(psi)
check("D.3 if g psi = psi then (U g U^dag) (U psi) = U psi (Bell example via matrices)",
      np.allclose(conj(CN @ np.kron(H, I2), M("ZI")) @ (CN @ np.kron(H, I2) @ sv.zero_state(2)),
                  CN @ np.kron(H, I2) @ sv.zero_state(2)))
rec, tb, nr = tableau.run([("H", [0]), ("CNOT", [0, 1])], 2)
check("D.3 Bell pair in the tableau: stabilizers +XX, +ZZ", tb.stabilizers() == ["+XX", "+ZZ"], str(tb.stabilizers()))
rec, tb, nr = tableau.run([("H", [0]), ("CNOT", [0, 1]), ("CNOT", [0, 2])], 3)
stabs = tb.stabilizers()
print("     GHZ tableau stabilizers:", stabs)
ghz = (sv.basis_state([0, 0, 0]) + sv.basis_state([1, 1, 1])) / np.sqrt(2)
check("D.3 GHZ: every tableau stabilizer (with sign) fixes (|000> + |111>)/sqrt2",
      all(np.allclose((1 if s[0] == "+" else -1) * M(s[1:]) @ ghz, ghz) for s in stabs))
check("D.3 GHZ tableau rows are +XXX, +ZZI, +ZIZ", stabs == ["+XXX", "+ZZI", "+ZIZ"], str(stabs))
# Random circuits: tableau stabilizers fix the state vector
ok = True
for i in range(40):
    n = 2 + i % 4
    c = clifford.random_clifford_circuit(n, 6 * n, rng, measure_all=False)
    st = clifford.final_state(c, n)
    _, tb, _ = tableau.run(c, n)
    ok &= all(np.allclose((1 if s[0] == "+" else -1) * M(s[1:]) @ st, st) for s in tb.stabilizers())
check("D.3 40 random Clifford circuits (2-5 qubits): every tableau stabilizer fixes the final state", ok)

# ---------------------------------------------------------------- D.4 the update rules, sign bits included
def rule_image(name, lab):
    """Apply the repository's tableau update to a single signed row and read it back."""
    n = len(lab)
    t = tableau.Tableau(n)
    x, z = pauli.label_to_xz(lab)
    t.x[n] = x
    t.z[n] = z
    t.r[n] = 0
    t.apply(name, [0, 1] if name == "CNOT" else [0])
    sgn = -1 if t.r[n] else 1
    return sgn, pauli.xz_to_label(t.x[n], t.z[n])


ok = all(rule_image("CNOT", l) == table[l] for l in table)
check("D.4 repository CNOT rule (x, z and sign r ^= x_a z_b (x_b xor z_a xor 1)) = matrices, all 16", ok)
ok = True
for g, U in (("H", H), ("S", S), ("X", X), ("Y", Y), ("Z", Z)):
    for l in "IXYZ":
        ok &= rule_image(g, l) == as_signed_pauli(conj(U, M(l)), 1)
check("D.4 repository rules for H, S, X, Y, Z = matrices, all 4 Paulis each", ok)
check("D.4 CNOT sign formula is 1 exactly for (x_a,z_a,x_b,z_b) = (1,0,0,1) [XZ] and (1,1,1,1) [YY]",
      sorted((xa, za, xb, zb) for xa, za, xb, zb in itertools.product((0, 1), repeat=4)
             if xa & zb & (xb ^ za ^ 1)) == [(1, 0, 0, 1), (1, 1, 1, 1)])
check("D.4 S rule: r ^= x z flips the sign only for Y (Y -> -X)",
      [l for l in "IXYZ" if rule_image("S", l)[0] == -1] == ["Y"])

# ---------------------------------------------------------------- D.5 measurement
# Random outcome: Z_a anticommutes with a stabilizer => <Z_a> = 0
ok = True
for i in range(30):
    n = 2 + i % 3
    c = clifford.random_clifford_circuit(n, 6 * n, rng, measure_all=False)
    st = clifford.final_state(c, n)
    _, tb, _ = tableau.run(c, n)
    for a in range(n):
        za = "I" * a + "Z" + "I" * (n - a - 1)
        anti = any(not pauli.paulis_commute(s[1:], za) for s in tb.stabilizers())
        p1 = sv.probability_of_one(st, a)
        ok &= (abs(p1 - 0.5) < 1e-9) if anti else (min(p1, 1 - p1) < 1e-9)
check("D.5 every Z measurement is 50/50 iff Z_a anticommutes with some stabilizer, else certain (30 circuits)", ok)
t = tableau.Tableau(2)
t.apply("H", [0]); t.apply("CNOT", [0, 1])
o, rnd = t.measure(0, forced=1)
after = t.stabilizers()
o2, rnd2 = t.measure(1)
check("Example 14.1 Bell: measure q0 (forced 1) -> stabilizers -ZI, +ZZ; q1 then certain = 1",
      rnd and after == ["-ZI", "+ZZ"] and (o2, rnd2) == (1, False), str(after))
t = tableau.Tableau(2)
for g, q in (("H", [0]), ("CNOT", [0, 1]), ("X", [1])):
    t.apply(g, q)
check("Ex 14.3 H, CNOT, X on q1 gives +XX, -ZZ = (|01> + |10>)/sqrt2",
      t.stabilizers() == ["+XX", "-ZZ"])
o, rnd = t.measure(0, forced=0)
o2, rnd2 = t.measure(1)
check("Ex 14.3 measure q0 = 0 (random) -> q1 certain = 1", rnd and (o2, rnd2) == (1, False))
# Records are equally likely: 2^-r
ok = True
for i in range(40):
    n = 2 + i % 4
    c = clifford.random_clifford_circuit(n, 6 * n, rng, measure_probability=0.15)
    dist = clifford.record_distribution(c, n)
    probs = set(round(p, 9) for p in dist.values())
    ok &= len(probs) == 1 and abs(list(probs)[0] * len(dist) - 1) < 1e-9 and (len(dist) & (len(dist) - 1)) == 0
    for record, p in dist.items():
        _, _, nrand = tableau.run(c, n, forced_record=record)
        ok &= abs(p - 2.0 ** -nrand) < 1e-9
check("D.5 40 random circuits: all possible records equally likely, number = 2^r, tableau gives 2^-r for each", ok)

# ---------------------------------------------------------------- D.6 Pauli frames
# Noisy run = noiseless run followed by the propagated error. Check: deterministic measurement flips predicted by the frame.
ok = True
for trial in range(60):
    n = 3
    U = clifford.random_clifford_circuit(n, 10, rng, measure_all=False)
    Uinv = []
    for name, tg in reversed(U):
        Uinv += [("S", tg), ("S", tg), ("S", tg)] if name == "S" else [(name, tg)]
    e = "".join(rng.choice(list("IXYZ"), size=n))
    st0 = sv.zero_state(n)
    for name, tg in U:
        st0 = sv.apply_gate(st0, clifford.GATES[name], tg)
    st1 = pauli.apply_pauli(st0, e)
    for name, tg in Uinv:
        st1 = sv.apply_gate(st1, clifford.GATES[name], tg)
    # noiseless result would be |000>; with the error, the state is a basis state whose bits are the frame's x part
    probs = np.abs(st1) ** 2
    k = int(np.argmax(probs))
    ok &= probs[k] > 1 - 1e-9
    # predicted: x bits of U^dag e U (frame after the inverse circuit)
    Umat = np.eye(2**n, dtype=complex)
    for name, tg in U:
        Umat = np.column_stack([sv.apply_gate(Umat[:, j], clifford.GATES[name], tg) for j in range(2**n)])
    F = as_signed_pauli(Umat.conj().T @ M(e) @ Umat, n)
    xbits = "".join("1" if c in "XY" else "0" for c in F[1])
    ok &= format(k, f"0{n}b") == xbits
check("D.6 60 trials: U, error E, U^-1, measure -> flips = x part of the frame U^dag E U (deterministic)", ok)
# The same with Stim: X_ERROR(1) inserted, measurement flips equal the frame's x bits
ok = True
for trial in range(30):
    n = 4
    U = clifford.random_clifford_circuit(n, 12, rng, measure_all=False)
    e = "".join(rng.choice(list("IXYZ"), size=n))
    c = stim.Circuit()
    for name, tg in U:
        c.append({"CNOT": "CX"}.get(name, name), tg)
    for q, l in enumerate(e):
        if l != "I":
            c.append(f"{l}_ERROR", [q], 1.0)
    inv = stim.Circuit()
    for name, tg in reversed(U):
        inv.append({"CNOT": "CX", "S": "S_DAG"}.get(name, name), tg)
    c += inv
    c.append("M", list(range(n)))
    rec = c.compile_sampler(seed=1).sample(4)
    Ustim = stim.Circuit()
    for name, tg in U:
        Ustim.append({"CNOT": "CX"}.get(name, name), tg)
    frame = stim.PauliString("".join("_" if l == "I" else l for l in e)).after(Ustim.inverse())
    xb = np.array([1 if frame[q] in (1, 2) else 0 for q in range(n)], dtype=bool)
    ok &= (rec == xb).all()
check("D.6 the same with Stim (30 trials, 4 qubits): records = x bits of the frame propagated by Stim", ok)

# ---------------------------------------------------------------- D.6 Stim matches the tableau (stabilizers)
ok = True
for i in range(30):
    n = 2 + i % 5
    c = clifford.random_clifford_circuit(n, 8 * n, rng, measure_all=False)
    _, tb, _ = tableau.run(c, n)
    sc = stim.Circuit()
    for name, tg in c:
        sc.append({"CNOT": "CX"}.get(name, name), tg)
    sim = stim.TableauSimulator()
    sim.set_num_qubits(n)                  # a random circuit may never touch its last qubit
    sim.do(sc)
    theirs = sim.state_vector(endian="big").astype(complex)   # Stim returns complex64: compare to 1e-6
    ours = clifford.final_state(c, n)
    ok &= all(np.allclose((1 if s_[0] == "+" else -1) * M(s_[1:]) @ theirs, theirs, atol=1e-6) for s_ in tb.stabilizers())
    ok &= abs(abs(np.vdot(ours, theirs)) - 1) < 1e-6
check("D.6 30 random circuits: our tableau stabilizers fix Stim's state; Stim = statevector up to phase", ok)

# ---------------------------------------------------------------- examples and exercises added with the text
check("Example 14.2 CNOT: X_aY_b -> +YZ, Y_aZ_b -> +XY (no sign change)",
      table["XY"] == (1, "YZ") and table["YZ"] == (1, "XY"), f"{table['XY']} {table['YZ']}")
fr = stim.PauliString("X__").after(stim.Circuit("CX 0 1\nCX 0 2"))
check("Example 14.4 X0 before the encoder propagates to XXX", str(fr) == "+XXX", str(fr))
t = tableau.Tableau(3)
for g, q in (("H", [0]), ("CNOT", [0, 1]), ("CNOT", [0, 2])):
    t.apply(g, q)
o, rnd = t.measure(2, forced=1)
o0, r0 = t.measure(0)
o1, r1 = t.measure(1)
check("Ex 14.6 GHZ: measuring q2 is random; after outcome 1, q0 and q1 are certain = 1",
      rnd and (o0, r0, o1, r1) == (1, False, 1, False))
from qec import codes, stim_tools
three = codes.three_qubit_code()
mc = stim_tools.memory_circuit(three, error="ZII")
recs = mc.compile_sampler(seed=0).sample(4)
check("Ex 14.10 3-qubit memory circuit with error ZII: syndrome 00, first final check (X_ref XXX) flips, second does not; shot fails",
      (recs[:, :2] == 0).all() and (recs[:, 2] == 1).all() and (recs[:, 3] == 0).all()
      and stim_tools.failed_shots(three, recs).all())
mc0 = stim_tools.memory_circuit(three, error="XII")
r0_ = mc0.compile_sampler(seed=0).sample(4)
check("Ex 14.10 control: error XII gives syndrome 10, flips the Z check, decoder restores it: no failure",
      (r0_[:, :2] == [1, 0]).all() and (r0_[:, 3] == 1).all() and not stim_tools.failed_shots(three, r0_).any())
print("     3-qubit memory circuit:", str(mc).replace("\n", " | "))
check("Ex 14.3 6 measurements, 16 records: each 1/16 = 2^-4, so 4 coin flips", 2**-4 == 1 / 16)
check("D.5 stabilizer state: |N(S)| = 4^n / 2^n = 2^n = |S| (n = 5)", 4**5 // 2**5 == 2**5)

# ---------------------------------------------------------------- D.7 E6.1 and E6.2 from results/
rows = list(csv.DictReader(open(REPO / "results/phase6_stim_codes.csv")))
check("E6.1 36 points, 405,127,717 shots", len(rows) == 36 and sum(int(r["shots"]) for r in rows) == 405_127_717)
ok = True
for r in rows:
    n, c, pred = int(r["shots"]), int(r["count"]), float(r["expected"])
    lo, hi = stats.wilson_interval(c, n)
    ok &= abs(lo - float(r["wilson_low"])) < 1e-12 and abs(hi - float(r["wilson_high"])) < 1e-12
    ok &= abs(stats.binomial_two_sided_p_value(c, n, pred) - float(r["p_value"])) < 1e-9
check("E6.1 Wilson intervals and p-values recomputed for all 36 points", ok)
misses = sum(r["inside_wilson"] == "False" for r in rows)
pmin = min(float(r["p_value"]) for r in rows)
tail = sum(math.comb(36, k) * 0.05**k * 0.95 ** (36 - k) for k in range(3, 37))
check("E6.1 3 misses (1.8 expected), P(>= 3) = 0.268; smallest p 0.0105; Bonferroni 2.78e-4",
      misses == 3 and abs(tail - 0.2679) < 1e-4 and abs(pmin - 0.01055) < 1e-4 and abs(0.01 / 36 - 2.778e-4) < 1e-7)
low = [r for r in rows if r["below_target"] == "True"]
check("E6.1 one point below the 1000-failure target: 3-qubit bit flip p = 0.001, 289 failures in 1e8 (300 expected)",
      len(low) == 1 and int(low[0]["count"]) == 289 and int(low[0]["shots"]) == 100_000_000
      and abs(float(low[0]["expected"]) * 1e8 - 299.8) < 0.1)
js = json.loads((REPO / "results/phase6_stim_codes.json").read_text())
check("E6.1 provenance: commit 3534516, verdict PASS, 14.7 s", js["git_commit"].startswith("3534516")
      and js["summary"]["verdict"] == "PASS" and abs(js["seconds"] - 14.7) < 0.05)
rr = list(csv.DictReader(open(REPO / "results/phase6_random_clifford.csv")))
j2 = json.loads((REPO / "results/phase6_random_clifford.json").read_text())["summary"]
check("E6.2 300 circuits x 20,000 = 6,000,000 records", len(rr) == 300 and sum(int(r["shots"]) for r in rr) == 6_000_000)
check("E6.2 exact checks: 0 state mismatches, 0 impossible records, 0 possible records never seen (295 small circuits)",
      all(r["state_agrees"] == "True" for r in rr) and sum(int(r["impossible_records_from_stim"]) for r in rr) == 0
      and sum(int(r["possible_records_never_seen"]) for r in rr) == 0
      and sum(int(r["possible_records"]) <= 64 for r in rr) == 295)
single = [r for r in rr if int(r["possible_records"]) == 1]
rounded = [r for r in single if float(r["expected"]) < 1.0]
miss2 = sum(r["inside_wilson"] == "False" for r in rr)
rand_pts = [r for r in rr if int(r["possible_records"]) > 1]
print("     E6.2 single-record circuits:", len(single), "of which stored expected < 1 by rounding:",
      [(r["circuit"], r["expected"]) for r in rounded])
check("E6.2 FINDING: 13 circuits have exactly one possible record (the log says 7); in 6 of them the stored probability "
      "is 0.99999999999999xx (rounding), so the repository counted 293 'random' points instead of 287",
      len(single) == 13 and len(rounded) == 6 and all(float(r["expected"]) > 1 - 1e-14 for r in rounded)
      and j2["points_with_random_outcome"] == 293 and len(rand_pts) == 287)
check("E6.2 the 6 rounding cases: 20,000 of 20,000 shots, p-value 1, inside the interval (no effect on the verdict)",
      all(int(r["count"]) == 20_000 and float(r["p_value"]) == 1.0 and r["inside_wilson"] == "True" for r in rounded))
tail287 = sum(math.comb(287, k) * 0.05**k * 0.95 ** (287 - k) for k in range(14, 288))
check("E6.2 corrected: 14 misses of 287 (14.35 expected), P(>= 14) = 0.576 instead of 0.607; follow-up still not triggered",
      miss2 == 14 and sum(r["inside_wilson"] == "False" for r in rand_pts) == 14 and abs(tail287 - 0.5757) < 1e-4 and tail287 > 0.01)
check("E6.2 the repository's classification is 0 < expected < 1 with no tolerance (src/qec/experiment.py)",
      "0.0 < row[\"expected\"] < 1.0" in (REPO / "src/qec/experiment.py").read_text())
check("E6.2 smallest p-value 0.0017 vs threshold 3.3e-5; P(>= 14 misses) = 0.607",
      abs(j2["smallest_p_value"] - 0.001733) < 1e-5 and abs(j2["chance_of_at_least_this_many_misses"] - 0.6068) < 1e-4)
check("E6.2 every possible-record count is a power of two (largest 128)",
      all((int(r["possible_records"]) & (int(r["possible_records"]) - 1)) == 0 for r in rr) and max(int(r["possible_records"]) for r in rr) == 128)

print()
print("FAILED:" if bad else "All checks passed.", *bad, sep="\n  " if bad else "")
sys.exit(1 if bad else 0)
