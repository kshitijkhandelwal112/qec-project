"""Small quantum error-correcting codes (Phase 4): the 3-qubit bit-flip code and
the Shor 9-qubit code, under code-capacity noise.

A code is described by
  stabilizers   Pauli strings that every encoded state satisfies with value +1.
                Measuring them tells us about the error without revealing the data.
  logical_x/z   Pauli strings that act as X and Z on the encoded qubit.
  encoding      a circuit that turns |psi>|0...0> into the encoded state.

Two ways of working with a code, compared against each other in the tests:

  simulation   apply the error to the state vector, measure every stabilizer,
               apply the correction, compare with the original state.
  algebra      an error is a Pauli string, so everything follows from letters:
               the syndrome says which stabilizers the error anticommutes with;
               after the correction, decoding has failed exactly when what is
               left over anticommutes with a logical operator.

The decoder is a lookup table: for every syndrome it stores one Pauli error of
the lowest possible weight (fewest non-identity letters) with that syndrome.
It is built by listing all 4^n Pauli strings, so it only works for small n.
"""

import math

import numpy as np

from qec import noise, pauli, stabilizer
from qec import statevector as sv


def _label_to_codes(label):
    return np.array([noise.LETTERS.index(letter) for letter in label], dtype=np.uint8)


def _anticommutes(x, z, other):
    """1 for each row (x, z) that anticommutes with the Pauli `other` = (other_x, other_z)."""
    other_x, other_z = other
    return (x @ other_z + z @ other_x) % 2


def random_qubit_state(rng):
    """A random single-qubit state a|0> + b|1>."""
    amplitudes = rng.normal(size=2) + 1j * rng.normal(size=2)
    return amplitudes / np.linalg.norm(amplitudes)


class StabilizerCode:
    """A code encoding one qubit into n, with a minimum-weight lookup decoder."""

    def __init__(self, name, stabilizers, logical_x, logical_z, encoding_circuit, data_qubit=0):
        self.name = name
        self.stabilizers = list(stabilizers)
        self.logical_x = logical_x
        self.logical_z = logical_z
        self.encoding_circuit = list(encoding_circuit)
        self.data_qubit = data_qubit   # where the encoding circuit expects the qubit to be stored
        self.n = len(self.stabilizers[0])
        # Binary form (see pauli.label_to_xz), as integer arrays for matrix products.
        self._stab_x = np.array([pauli.label_to_xz(s)[0] for s in self.stabilizers], dtype=np.int64)
        self._stab_z = np.array([pauli.label_to_xz(s)[1] for s in self.stabilizers], dtype=np.int64)
        self._logicals = [tuple(part.astype(np.int64) for part in pauli.label_to_xz(label))
                          for label in (logical_x, logical_z)]
        n_checks = len(self.stabilizers)
        # Read a syndrome as a binary number, first stabilizer = most significant bit.
        self._syndrome_weights = 2 ** np.arange(n_checks - 1, -1, -1, dtype=np.int64)
        # Every Pauli string on n qubits as a row of codes (0=I, 1=X, 2=Y, 3=Z).
        self._patterns = np.indices((4,) * self.n).reshape(self.n, -1).T.astype(np.uint8)
        self._table = self._build_table()
        self._pattern_fails = self.failures(self._patterns).astype(bool)
        self._fail_classes = self._group_failing_patterns()

    # -- algebra on arrays of Pauli codes ----------------------------------

    def _syndrome_bits(self, codes):
        x = noise.has_x(codes).astype(np.int64)
        z = noise.has_z(codes).astype(np.int64)
        return (x @ self._stab_z.T + z @ self._stab_x.T) % 2

    def _syndrome_index(self, codes):
        return self._syndrome_bits(codes) @ self._syndrome_weights

    def _build_table(self):
        """For every syndrome, the lightest Pauli string that produces it."""
        index = self._syndrome_index(self._patterns)
        weight = (self._patterns != 0).sum(axis=1)
        lightest_first = np.argsort(weight, kind="stable")
        syndromes, first = np.unique(index[lightest_first], return_index=True)
        if syndromes.size != 2 ** len(self.stabilizers):
            raise ValueError("some syndromes can never occur: the stabilizers are not independent")
        table = np.zeros((syndromes.size, self.n), dtype=np.uint8)
        table[syndromes] = self._patterns[lightest_first[first]]
        return table

    def failures(self, codes):
        """For each row of Pauli codes (one error per row): 1 if decoding it fails.

        The decoder applies the table entry for the error's syndrome. What is
        left (error times correction) has no syndrome. It is harmless if it
        commutes with both logical operators, and a logical error otherwise.
        """
        codes = np.atleast_2d(np.asarray(codes))
        correction = self._table[self._syndrome_index(codes)]
        x = (noise.has_x(codes) ^ noise.has_x(correction)).astype(np.int64)
        z = (noise.has_z(codes) ^ noise.has_z(correction)).astype(np.int64)
        failed = np.zeros(codes.shape[0], dtype=np.int64)
        for logical in self._logicals:
            failed |= _anticommutes(x, z, logical)
        return failed.astype(np.uint8)

    def syndrome_index(self, bits):
        """Syndrome bits, one row per shot, as table positions (first stabilizer = most significant bit)."""
        return np.asarray(bits, dtype=np.int64) @ self._syndrome_weights

    def table_logical_flips(self):
        """For every table position: does the stored correction anticommute with
        logical X, and with logical Z? Returns two 0/1 arrays."""
        x = noise.has_x(self._table).astype(np.int64)
        z = noise.has_z(self._table).astype(np.int64)
        return tuple(_anticommutes(x, z, logical).astype(np.uint8) for logical in self._logicals)

    # -- the same, one labelled error at a time ----------------------------

    def syndrome_of(self, error):
        """Syndrome of a Pauli label: a tuple with 1 where the error anticommutes with a stabilizer."""
        return tuple(int(bit) for bit in self._syndrome_bits(_label_to_codes(error)[None, :])[0])

    def correction_for(self, syndrome):
        """The Pauli label the decoder applies for a syndrome."""
        index = int(np.array(syndrome, dtype=np.int64) @ self._syndrome_weights)
        return noise.codes_to_label(self._table[index])

    def is_logical_error(self, error):
        """True if this Pauli error, after decoding, leaves a logical error behind."""
        return bool(self.failures(_label_to_codes(error))[0])

    # -- exact performance -------------------------------------------------

    def count_failing_patterns_by_weight(self):
        """How many Pauli errors of weight 0, 1, ..., n the decoder fails on."""
        weight = (self._patterns != 0).sum(axis=1)
        return np.bincount(weight[self._pattern_fails], minlength=self.n + 1).tolist()

    def _group_failing_patterns(self):
        """Failing patterns grouped by how many X, Y and Z they contain."""
        failing = self._patterns[self._pattern_fails]
        counts = np.stack([(failing == code).sum(axis=1) for code in (1, 2, 3)], axis=1)
        groups, multiplicity = np.unique(counts, axis=0, return_counts=True)
        return [(tuple(int(c) for c in group), int(m)) for group, m in zip(groups, multiplicity)]

    def exact_logical_error_rate(self, channel):
        """Probability of a logical error when every qubit independently suffers
        the single-qubit Pauli `channel`. Exact: a sum over all failing patterns."""
        p_i, p_x, p_y, p_z = (channel[letter] for letter in noise.LETTERS)
        return math.fsum(
            m * p_x**nx * p_y**ny * p_z**nz * p_i ** (self.n - nx - ny - nz)
            for (nx, ny, nz), m in self._fail_classes)

    def sample_failures(self, channel, shots, rng, batch_size=500_000):
        """Monte Carlo, fast path: sample `shots` error patterns and count the failures."""
        failures = 0
        remaining = shots
        while remaining > 0:
            batch = min(batch_size, remaining)
            failures += int(self.failures(noise.sample_codes(channel, (batch, self.n), rng)).sum())
            remaining -= batch
        return failures

    # -- on the statevector simulator --------------------------------------

    def encode(self, qubit_state):
        """Encoded n-qubit state for a single-qubit state (a, b).

        The qubit is placed on `data_qubit`, every other qubit starts in |0>,
        and the encoding circuit is applied.
        """
        a, b = np.asarray(qubit_state, dtype=complex)
        state = np.zeros(2**self.n, dtype=complex)
        state[0] = a                                         # |00...0>
        state[1 << (self.n - 1 - self.data_qubit)] = b       # the same with the data qubit set to 1
        return sv.apply_circuit(state, self.encoding_circuit)

    def measure_syndrome(self, state, rng):
        """Measure every stabilizer. Returns (syndrome, state after the measurements).

        A syndrome bit is 1 when the stabilizer gave -1.
        """
        bits = []
        for stabilizer in self.stabilizers:
            outcome, state = pauli.measure_pauli(state, stabilizer, rng)
            bits.append((1 - outcome) // 2)
        return tuple(bits), state

    def recover(self, state, rng):
        """One round of error correction. Returns (state, syndrome, correction applied)."""
        syndrome, state = self.measure_syndrome(state, rng)
        correction = self.correction_for(syndrome)
        return pauli.apply_pauli(state, correction), syndrome, correction


# ---------------------------------------------------------------------------
# The two codes of this phase
# ---------------------------------------------------------------------------

def three_qubit_code():
    """|0> -> |000>, |1> -> |111>. Protects against one bit flip, not against phase flips."""
    return StabilizerCode(
        name="3-qubit bit-flip code",
        stabilizers=["ZZI", "IZZ"],
        logical_x="XXX",
        logical_z="ZII",
        encoding_circuit=[(sv.CNOT, [0, 1]), (sv.CNOT, [0, 2])],
    )


def shor_code():
    """Shor's 9-qubit code: three blocks of three qubits.

    Inside a block, two ZZ checks catch bit flips (as in the 3-qubit code).
    Between blocks, two six-qubit X checks catch phase flips.
    """
    encoding = [(sv.CNOT, [0, 3]), (sv.CNOT, [0, 6]), (sv.H, 0), (sv.H, 3), (sv.H, 6)]
    for first in (0, 3, 6):
        encoding += [(sv.CNOT, [first, first + 1]), (sv.CNOT, [first, first + 2])]
    return StabilizerCode(
        name="Shor 9-qubit code",
        stabilizers=["ZZIIIIIII", "IZZIIIIII", "IIIZZIIII", "IIIIZZIII", "IIIIIIZZI", "IIIIIIIZZ",
                     "XXXXXXIII", "IIIXXXXXX"],
        logical_x="ZIIZIIZII",
        logical_z="XXXIIIIII",
        encoding_circuit=encoding,
    )


def steane_code():
    """Steane's 7-qubit code, [[7,1,3]]: the CSS code built from the Hamming(7,4) code.

    The three rows of the Hamming check matrix are used twice: as X-type checks
    and as Z-type checks. That works because any two rows overlap on an even
    number of positions. Logical X and Z are X and Z on all seven qubits.

    Encoding circuit: the stored qubit sits on qubit 2 and is first spread over
    qubits 2, 4, 5 (the support of a weight-3 logical X). Then each X-type check
    is "switched on" by a Hadamard on one of its qubits (0, 1 or 3, each of which
    belongs to that check only) and CNOTs from it to the rest of the check.
    """
    hamming = [[0, 0, 0, 1, 1, 1, 1],
               [0, 1, 1, 0, 0, 1, 1],
               [1, 0, 1, 0, 1, 0, 1]]
    encoding = [(sv.CNOT, [2, 4]), (sv.CNOT, [2, 5]), (sv.H, 3), (sv.H, 1), (sv.H, 0)]
    for pivot, others in ((3, (4, 5, 6)), (1, (2, 5, 6)), (0, (2, 4, 6))):
        encoding += [(sv.CNOT, [pivot, other]) for other in others]
    return StabilizerCode(
        name="Steane 7-qubit code",
        stabilizers=stabilizer.css_stabilizers(hamming, hamming),
        logical_x="XXXXXXX",
        logical_z="ZZZZZZZ",
        encoding_circuit=encoding,
        data_qubit=2,
    )


def measure_syndrome_with_ancillas(state, rng):
    """Syndrome of the 3-qubit code measured the way hardware would: with two helper qubits.

    Helper 3 collects the parity of data qubits 0 and 1, helper 4 that of 1 and 2
    (two CNOTs each); then only the helpers are measured.
    Returns (syndrome, 3-qubit data state after the measurement).
    """
    full = np.kron(np.asarray(state, dtype=complex), sv.zero_state(2))
    full = sv.apply_circuit(full, [(sv.CNOT, [0, 3]), (sv.CNOT, [1, 3]), (sv.CNOT, [1, 4]), (sv.CNOT, [2, 4])])
    first, full = sv.measure(full, 3, rng)
    second, full = sv.measure(full, 4, rng)
    data = full.reshape(8, 4)[:, 2 * first + second]  # the helpers are now in the state |first second>
    return (first, second), data


def count_failures_by_simulation(code, channel, shots, rng):
    """Monte Carlo, slow path: every shot goes through the statevector simulator.

    Each shot: encode a random qubit state, apply a sampled Pauli error to each
    qubit, measure the stabilizers, apply the correction, and compare the
    result with the encoded original.
    """
    errors = noise.sample_codes(channel, (shots, code.n), rng)
    failures = 0
    for row in errors:
        encoded = code.encode(random_qubit_state(rng))
        damaged = pauli.apply_pauli(encoded, noise.codes_to_label(row))
        recovered, _, _ = code.recover(damaged, rng)
        failures += int(abs(np.vdot(encoded, recovered)) ** 2 < 1 - 1e-9)
    return failures


def pseudo_threshold(code, make_channel, low=1e-6, high=0.5):
    """The p below which the encoded qubit fails less often than a bare qubit.

    Solves exact_logical_error_rate(make_channel(p)) = p by bisection. Raises
    ValueError if the code is not better than a bare qubit at p = `low`.
    """
    def gain(p):
        return code.exact_logical_error_rate(make_channel(p)) - p

    if gain(low) >= 0 or gain(high) <= 0:
        raise ValueError(f"{code.name} has no crossing with the bare qubit between {low} and {high}")
    for _ in range(60):
        middle = (low + high) / 2
        if gain(middle) < 0:
            low = middle
        else:
            high = middle
    return (low + high) / 2
