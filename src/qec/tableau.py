"""A stabilizer ("tableau") simulator in NumPy (Phase 6, the optional part of the plan).

The statevector simulator stores 2^n amplitudes. For circuits made only of
Clifford gates and measurements there is a far cheaper description: the list of
n signed Pauli strings that the state satisfies with value +1 (its stabilizers).
  |00>        is fixed by  +ZI, +IZ
  Bell state  is fixed by  +XX, +ZZ
A Clifford gate turns Pauli strings into Pauli strings, so applying a gate just
rewrites the list. Memory is about n^2 bits instead of 2^n numbers. This is how
Stim works (with many refinements).

The method is the one of Aaronson and Gottesman. Each row is a Pauli string in
the binary form of Phase 5 (x bits, z bits) plus one sign bit r (0 for +, 1 for -).
There are 2n rows: rows n .. 2n-1 are the stabilizers; rows 0 .. n-1 are
"destabilizers", bookkeeping partners that make measurements fast. Row 2n is
scratch space.

This simulator is written for clarity, checked against the statevector simulator
and against Stim. It is not meant to be fast.
"""

import numpy as np

from qec import pauli


def _phase_exponent(x1, z1, x2, z2):
    """Qubit by qubit: the power of i picked up when Pauli (x1, z1) is multiplied by (x2, z2).

    For example X times Y = iZ gives +1, and Y times X = -iZ gives -1.
    """
    return np.where((x1 == 0) & (z1 == 0), 0,
                    np.where((x1 == 1) & (z1 == 1), z2 - x2,
                             np.where((x1 == 1) & (z1 == 0), z2 * (2 * x2 - 1), x2 * (1 - 2 * z2))))


class Tableau:
    """The state of n qubits, starting in |00...0>."""

    def __init__(self, n):
        self.n = n
        self.x = np.zeros((2 * n + 1, n), dtype=np.int64)
        self.z = np.zeros((2 * n + 1, n), dtype=np.int64)
        self.r = np.zeros(2 * n + 1, dtype=np.int64)
        for i in range(n):
            self.x[i, i] = 1        # destabilizer i is X on qubit i
            self.z[n + i, i] = 1    # stabilizer i is Z on qubit i

    # -- gates -------------------------------------------------------------

    def apply(self, name, targets):
        """Apply one of H, S, X, Y, Z (one target) or CNOT (control, target)."""
        a = targets[0]
        if name == "H":             # X <-> Z, and Y -> -Y
            self.r ^= self.x[:, a] & self.z[:, a]
            self.x[:, a], self.z[:, a] = self.z[:, a].copy(), self.x[:, a].copy()
        elif name == "S":           # X -> Y, Y -> -X, Z stays
            self.r ^= self.z[:, a] & self.x[:, a]
            self.z[:, a] ^= self.x[:, a]
        elif name == "X":           # flips the sign of anything with a Z part here
            self.r ^= self.z[:, a]
        elif name == "Z":           # flips the sign of anything with an X part here
            self.r ^= self.x[:, a]
        elif name == "Y":
            self.r ^= self.x[:, a] ^ self.z[:, a]
        elif name == "CNOT":        # X spreads control -> target, Z spreads target -> control
            b = targets[1]
            self.r ^= self.x[:, a] & self.z[:, b] & (self.x[:, b] ^ self.z[:, a] ^ 1)
            self.x[:, b] ^= self.x[:, a]
            self.z[:, a] ^= self.z[:, b]
        else:
            raise ValueError(f"unknown gate {name!r}")

    # -- measurement -------------------------------------------------------

    def _multiply_into(self, h, i):
        """Replace row h by (row i) times (row h), keeping track of the sign."""
        exponent = 2 * self.r[h] + 2 * self.r[i] + _phase_exponent(self.x[i], self.z[i], self.x[h], self.z[h]).sum()
        self.r[h] = (exponent % 4) // 2
        self.x[h] ^= self.x[i]
        self.z[h] ^= self.z[i]

    def measure(self, a, rng=None, forced=None):
        """Measure qubit a in the 0/1 basis. Returns (outcome, was_random).

        If some stabilizer anticommutes with Z on qubit a, the outcome is a fair
        coin flip (or `forced`, to follow a chosen branch) and that stabilizer is
        replaced by +Z or -Z. Otherwise Z on qubit a is already (plus or minus) a
        product of stabilizers and the outcome is certain.
        """
        n = self.n
        anticommuting = np.nonzero(self.x[n:2 * n, a])[0]
        if anticommuting.size:
            p = n + int(anticommuting[0])
            for i in range(2 * n):
                if i != p and self.x[i, a]:
                    self._multiply_into(i, p)
            self.x[p - n], self.z[p - n], self.r[p - n] = self.x[p].copy(), self.z[p].copy(), self.r[p]
            if forced is None:
                if rng is None:
                    raise ValueError("this measurement is random: give an rng or a forced outcome")
                outcome = int(rng.integers(2))
            else:
                outcome = int(forced)
            self.x[p], self.z[p] = 0, 0
            self.z[p, a] = 1
            self.r[p] = outcome
            return outcome, True
        scratch = 2 * n
        self.x[scratch], self.z[scratch], self.r[scratch] = 0, 0, 0
        for i in range(n):
            if self.x[i, a]:
                self._multiply_into(scratch, i + n)
        outcome = int(self.r[scratch])
        if forced is not None and int(forced) != outcome:
            raise ValueError(f"qubit {a} is certain to give {outcome}; it cannot give {forced}")
        return outcome, False

    # -- reading the state -------------------------------------------------

    def stabilizers(self):
        """The n stabilizers as signed labels such as "+XX" or "-ZI"."""
        n = self.n
        return [("-" if self.r[i] else "+") + pauli.xz_to_label(self.x[i], self.z[i]) for i in range(n, 2 * n)]


def run(circuit, n, rng=None, forced_record=None):
    """Run a circuit of (name, targets) with "M" measurements, as in qec.clifford.

    Returns (record, tableau, number of measurements whose outcome was random).
    With forced_record, the run follows that record and raises ValueError if the
    record is impossible. The probability of a record is 2^-(number of random outcomes).
    """
    state = Tableau(n)
    forced = iter(forced_record) if forced_record is not None else None
    record = []
    n_random = 0
    for name, targets in circuit:
        if name == "M":
            wanted = next(forced) if forced is not None else None
            outcome, was_random = state.measure(targets[0], rng, forced=wanted)
            record.append(outcome)
            n_random += was_random
        else:
            state.apply(name, targets)
    return tuple(record), state, n_random
