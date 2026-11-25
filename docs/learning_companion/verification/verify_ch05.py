"""Checks for Chapter 5 (qubits, measurement, ordering conventions, no-cloning).

Run from the repository root:  python docs/learning_companion/verification/verify_ch05.py
Read-only. Exits 1 if a check fails.
"""

import sys

import numpy as np
import stim

from qec import statevector as sv

bad = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not ok:
        bad.append(name)


def idx(state):
    return int(np.argmax(np.abs(state)))


# Ordering conventions
check("repo: X on qubit 0 of |00> gives index 2 (= |10>, qubit 0 leftmost)", idx(sv.apply_gate(sv.zero_state(2), sv.X, 0)) == 2)
check("repo: basis_state('10') is index 2", idx(sv.basis_state("10")) == 2)
check("repo: basis_state('011') is index 3 = 4*0 + 2*1 + 1", idx(sv.basis_state("011")) == 3)
t = stim.TableauSimulator()
t.set_num_qubits(2)
t.x(0)
check("stim: default state_vector puts X on qubit 0 at index 1 (qubit 0 = least significant)", idx(t.state_vector()) == 1)
check("stim: state_vector(endian='big') matches the repo (index 2)", idx(t.state_vector(endian="big")) == 2)
rec = stim.Circuit("X 0\nM 0 1").compile_sampler().sample(1)[0].astype(int).tolist()
check("stim: measurement record lists results in measurement order ([1, 0] for 'X 0; M 0 1')", rec == [1, 0])
# Qiskit convention (from QFF P2 sec 1.5, not run here): result string '10' means q1 = 1, q0 = 0.

# H|0> = |+>, H|1> = |->, measuring |+> in Z gives 50/50
plus = sv.apply_gate(sv.basis_state("0"), sv.H, 0)
minus = sv.apply_gate(sv.basis_state("1"), sv.H, 0)
check("H|0> = (|0> + |1>)/sqrt2", np.allclose(plus, np.array([1, 1]) / np.sqrt(2)))
check("H|1> = (|0> - |1>)/sqrt2", np.allclose(minus, np.array([1, -1]) / np.sqrt(2)))
check("Z|+> = |->  (a phase flip turns + into -)", np.allclose(sv.apply_gate(plus, sv.Z, 0), minus))
check("<+|-> = 0", abs(np.vdot(plus, minus)) < 1e-12)
check("global phase: -|psi> equals |psi> up to global phase", sv.equal_up_to_global_phase(plus, -plus))
check("relative phase: |+> and |-> are NOT equal up to global phase", not sv.equal_up_to_global_phase(plus, minus))

# Encoded state vs three copies
a, b = 0.6, 0.8
enc = sv.apply_circuit(np.kron(np.array([a, b], dtype=complex), sv.zero_state(2)),
                       [(sv.CNOT, [0, 1]), (sv.CNOT, [0, 2])])
check("CNOT(0->1), CNOT(0->2) on (0.6|0>+0.8|1>)|00> gives 0.6|000> + 0.8|111>",
      np.allclose(enc, a * sv.basis_state("000") + b * sv.basis_state("111")))
three = np.kron(np.kron([a, b], [a, b]), [a, b])
check("(0.6|0>+0.8|1>)^(x3) has 8 non-zero amplitudes (0.216 ... 0.512): not the encoded state",
      np.count_nonzero(np.abs(three) > 1e-12) == 8 and not np.allclose(three, enc))

# Measuring one qubit of the encoded state
st = a * sv.basis_state("000") + b * sv.basis_state("111")
check("P(qubit 0 = 1) for 0.6|000>+0.8|111> is 0.64", abs(sv.probability_of_one(st, 0) - 0.64) < 1e-12)
p0, post0 = sv.project(st, 0, 0)
check("after outcome 0 the state is |000> (superposition destroyed)", np.allclose(post0, sv.basis_state("000")) and abs(p0 - 0.36) < 1e-12)

# Measuring qubit 1 of a Bell-like state (|00>+|11>)/sqrt2 and of |+>|0>
bell = (sv.basis_state("00") + sv.basis_state("11")) / np.sqrt(2)
p, post = sv.project(bell, 1, 1)
check("Bell: outcome 1 on qubit 1 (prob 1/2) leaves |11>", abs(p - 0.5) < 1e-12 and np.allclose(post, sv.basis_state("11")))

# No-cloning by linearity: the CNOT 'copier' copies |0>,|1> but not |+>
copier = lambda psi: sv.apply_gate(np.kron(psi, sv.zero_state(1)), sv.CNOT, [0, 1])
check("CNOT copies |0> -> |00> and |1> -> |11>",
      np.allclose(copier(sv.basis_state("0")), sv.basis_state("00")) and np.allclose(copier(sv.basis_state("1")), sv.basis_state("11")))
out = copier(plus)
check("CNOT on |+>|0> gives (|00>+|11>)/sqrt2, not |+>|+>", np.allclose(out, bell) and not np.allclose(out, np.kron(plus, plus)),
      f"|+>|+> = {np.round(np.kron(plus, plus).real, 3)}")

print()
if bad:
    print("FAILED:", bad)
    sys.exit(1)
print("All checks passed.")
