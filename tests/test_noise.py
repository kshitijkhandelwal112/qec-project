"""Phase 3 tests: noise channels (library: src/qec/noise.py).

Verification plan (written before the implementation existed)
-------------------------------------------------------------
1. Definitions by hand: the probability table of each channel; Kraus operators
   satisfy sum K^dagger K = I.
2. Exact action on states (density matrices, no sampling) against results worked
   out by hand: bit flip on |0> gives diag(1-p, p); depolarizing on |0> gives
   diag(1-2p/3, 2p/3); the Bloch-vector shrink factors; depolarizing(p) equals
   "replace the state by I/2 with probability 4p/3".
3. "Apply a random Pauli" really is the channel: the probability-weighted average
   of P|psi><psi|P equals the Kraus formula, rebuilt here with np.kron.
4. Which Paulis flip which measurement, through the Phase 2 simulator.
5. Sampler statistics with fixed seeds: exact binomial test; a count disagrees if
   its p-value is below 0.01 / (number of counts in that test). Negative control:
   the common mistake "depolarizing(p) flips a bit with probability p" must be rejected.
"""

import itertools

import numpy as np
import pytest

from qec import noise, pauli, stats
from qec import statevector as sv

SQRT2 = np.sqrt(2)
ZERO = sv.basis_state("0")
PLUS = np.array([1, 1], dtype=complex) / SQRT2
P_VALUES = (0.0, 0.01, 0.1, 0.3, 0.75, 1.0)


def random_state(n, rng):
    amplitudes = rng.normal(size=2**n) + 1j * rng.normal(size=2**n)
    return amplitudes / np.linalg.norm(amplitudes)


def single_qubit_channels(p):
    return [noise.bit_flip(p), noise.phase_flip(p), noise.depolarizing(p)]


# ---------------------------------------------------------------------------
# Definitions
# ---------------------------------------------------------------------------

def test_channel_tables_by_hand():
    assert noise.bit_flip(0.1) == pytest.approx({"I": 0.9, "X": 0.1, "Y": 0.0, "Z": 0.0})
    assert noise.phase_flip(0.1) == pytest.approx({"I": 0.9, "X": 0.0, "Y": 0.0, "Z": 0.1})
    assert noise.depolarizing(0.3) == pytest.approx({"I": 0.7, "X": 0.1, "Y": 0.1, "Z": 0.1})
    assert noise.pauli_channel(0.05, 0.1, 0.2) == pytest.approx({"I": 0.65, "X": 0.05, "Y": 0.1, "Z": 0.2})
    assert list(noise.depolarizing(0.3)) == ["I", "X", "Y", "Z"]  # fixed order: code 0, 1, 2, 3


def test_probabilities_sum_to_one():
    for p in P_VALUES:
        for channel in single_qubit_channels(p) + [noise.two_qubit_depolarizing(p)]:
            assert sum(channel.values()) == pytest.approx(1.0)
            assert all(0.0 <= value <= 1.0 for value in channel.values())


def test_invalid_probabilities_are_rejected():
    for make in (noise.bit_flip, noise.phase_flip, noise.depolarizing, noise.two_qubit_depolarizing):
        for bad in (-0.1, 1.1):
            with pytest.raises(ValueError):
                make(bad)
    with pytest.raises(ValueError):
        noise.pauli_channel(0.6, 0.6, 0.0)  # adds up to more than 1


def test_kraus_operators_by_hand_and_completeness():
    kraus = noise.kraus_operators(noise.bit_flip(0.1))
    assert len(kraus) == 2
    assert np.allclose(kraus[0], np.sqrt(0.9) * sv.I2)
    assert np.allclose(kraus[1], np.sqrt(0.1) * sv.X)
    for p in P_VALUES:
        for channel in single_qubit_channels(p) + [noise.two_qubit_depolarizing(p)]:
            kraus = noise.kraus_operators(channel)
            total = sum(k.conj().T @ k for k in kraus)
            assert np.allclose(total, np.eye(total.shape[0]))


# ---------------------------------------------------------------------------
# Exact action on states (density matrices)
# ---------------------------------------------------------------------------

def test_density_matrix_and_bloch_vector_hand_cases():
    assert np.allclose(noise.density_matrix(ZERO), [[1, 0], [0, 0]])
    assert np.allclose(noise.density_matrix(PLUS), [[0.5, 0.5], [0.5, 0.5]])
    assert np.allclose(noise.bloch_vector(noise.density_matrix(ZERO)), [0, 0, 1])
    assert np.allclose(noise.bloch_vector(noise.density_matrix(PLUS)), [1, 0, 0])
    plus_i = np.array([1, 1j]) / SQRT2
    assert np.allclose(noise.bloch_vector(noise.density_matrix(plus_i)), [0, 1, 0])


def test_bit_flip_by_hand():
    for p in P_VALUES:
        flipped = noise.apply_channel(noise.density_matrix(ZERO), noise.bit_flip(p), 0)
        assert np.allclose(flipped, [[1 - p, 0], [0, p]])
        untouched = noise.apply_channel(noise.density_matrix(PLUS), noise.bit_flip(p), 0)
        assert np.allclose(untouched, noise.density_matrix(PLUS))  # X|+> = |+>


def test_phase_flip_by_hand():
    for p in P_VALUES:
        untouched = noise.apply_channel(noise.density_matrix(ZERO), noise.phase_flip(p), 0)
        assert np.allclose(untouched, noise.density_matrix(ZERO))  # Z|0> = |0>
        dephased = noise.apply_channel(noise.density_matrix(PLUS), noise.phase_flip(p), 0)
        assert np.allclose(dephased, [[0.5, 0.5 - p], [0.5 - p, 0.5]])


def test_depolarizing_on_zero_flips_with_probability_two_thirds_p():
    # X and Y flip |0> to |1>; Z does not. So P(1) = p/3 + p/3, not p.
    for p in P_VALUES:
        out = noise.apply_channel(noise.density_matrix(ZERO), noise.depolarizing(p), 0)
        assert np.allclose(out, [[1 - 2 * p / 3, 0], [0, 2 * p / 3]])


def test_bloch_vector_shrink_factors():
    # DERIVED: a Pauli P keeps the Bloch component along its own axis and flips the
    # sign of the other two. Averaging over the table gives these factors.
    rng = np.random.default_rng(1)
    for p in P_VALUES:
        expected_factors = {
            "bit flip": (noise.bit_flip(p), [1, 1 - 2 * p, 1 - 2 * p]),
            "phase flip": (noise.phase_flip(p), [1 - 2 * p, 1 - 2 * p, 1]),
            "depolarizing": (noise.depolarizing(p), [1 - 4 * p / 3] * 3),
        }
        rho = noise.density_matrix(random_state(1, rng))
        before = noise.bloch_vector(rho)
        for name, (channel, factors) in expected_factors.items():
            after = noise.bloch_vector(noise.apply_channel(rho, channel, 0))
            assert np.allclose(after, before * np.array(factors)), (name, p)


def test_depolarizing_is_mixing_with_the_maximally_mixed_state():
    # DERIVED: (1-L) rho + L I/2 with L = 4p/3, because I/2 = (rho + X rho X + Y rho Y + Z rho Z)/4.
    rng = np.random.default_rng(2)
    for p in (0.0, 0.01, 0.1, 0.3, 0.75):
        rho = noise.density_matrix(random_state(1, rng))
        mixing = 4 * p / 3
        expected = (1 - mixing) * rho + mixing * np.eye(2) / 2
        assert np.allclose(noise.apply_channel(rho, noise.depolarizing(p), 0), expected)
    # At p = 3/4 every input becomes I/2.
    assert np.allclose(noise.apply_channel(rho, noise.depolarizing(0.75), 0), np.eye(2) / 2)


def test_apply_channel_on_one_qubit_of_two_matches_the_kron_formula():
    rng = np.random.default_rng(3)
    rho = noise.density_matrix(random_state(2, rng))
    channel = noise.pauli_channel(0.05, 0.1, 0.2)
    singles = {"I": sv.I2, "X": sv.X, "Y": sv.Y, "Z": sv.Z}
    for qubit in (0, 1):
        expected = np.zeros((4, 4), dtype=complex)
        for letter, probability in channel.items():
            full = np.kron(singles[letter], sv.I2) if qubit == 0 else np.kron(sv.I2, singles[letter])
            expected += probability * full @ rho @ full.conj().T
        assert np.allclose(noise.apply_channel(rho, channel, qubit), expected)


def test_output_is_a_valid_density_matrix():
    rng = np.random.default_rng(4)
    rho = noise.density_matrix(random_state(2, rng))
    outputs = [noise.apply_channel(rho, channel, qubit)
               for channel in single_qubit_channels(0.2) for qubit in (0, 1)]
    outputs.append(noise.apply_channel(rho, noise.two_qubit_depolarizing(0.2), [0, 1]))
    for out in outputs:
        assert np.trace(out).real == pytest.approx(1.0)
        assert np.allclose(out, out.conj().T)
        assert np.linalg.eigvalsh(out).min() > -1e-12


def test_averaging_over_random_paulis_is_the_channel():
    # The link between the two pictures used in this project: "apply a randomly
    # chosen Pauli to a state vector" and "apply the channel to a density matrix".
    rng = np.random.default_rng(5)
    state = random_state(3, rng)
    singles = {"I": sv.I2, "X": sv.X, "Y": sv.Y, "Z": sv.Z}
    for channel in single_qubit_channels(0.3):
        average = np.zeros((8, 8), dtype=complex)
        for letter, probability in channel.items():
            branch = sv.apply_gate(state, singles[letter], 1)
            average += probability * np.outer(branch, branch.conj())
        assert np.allclose(average, noise.apply_channel(noise.density_matrix(state), channel, 1))


# ---------------------------------------------------------------------------
# Two-qubit depolarizing
# ---------------------------------------------------------------------------

def test_two_qubit_depolarizing_table():
    channel = noise.two_qubit_depolarizing(0.3)
    assert list(channel) == ["".join(pair) for pair in itertools.product("IXYZ", repeat=2)]
    assert channel["II"] == pytest.approx(0.7)
    assert all(channel[label] == pytest.approx(0.3 / 15) for label in channel if label != "II")


def test_two_qubit_depolarizing_marginal_is_depolarizing_with_four_fifths_p():
    # DERIVED: 12 of the 15 non-identity pairs act on a given qubit, 4 with each letter.
    for p in (0.01, 0.15, 0.6):
        for qubit in (0, 1):
            marginal = noise.marginal(noise.two_qubit_depolarizing(p), qubit)
            assert marginal == pytest.approx(noise.depolarizing(4 * p / 5))


def test_two_qubit_depolarizing_is_not_two_independent_channels():
    p = 0.15
    independent = noise.tensor(noise.depolarizing(4 * p / 5), noise.depolarizing(4 * p / 5))
    assert sum(independent.values()) == pytest.approx(1.0)
    assert independent["XX"] == pytest.approx((4 * p / 15) ** 2)   # 0.0016
    assert noise.two_qubit_depolarizing(p)["XX"] == pytest.approx(p / 15)  # 0.01: errors are correlated
    assert independent["XX"] != pytest.approx(noise.two_qubit_depolarizing(p)["XX"])


def test_two_qubit_depolarizing_at_fifteen_sixteenths_gives_the_maximally_mixed_state():
    # DERIVED: at p = 15/16 all 16 Pauli pairs are equally likely.
    rng = np.random.default_rng(6)
    rho = noise.density_matrix(random_state(2, rng))
    out = noise.apply_channel(rho, noise.two_qubit_depolarizing(15 / 16), [0, 1])
    assert np.allclose(out, np.eye(4) / 4)


# ---------------------------------------------------------------------------
# Pauli codes and what they flip
# ---------------------------------------------------------------------------

def test_code_helpers():
    codes = np.array([0, 1, 2, 3])  # I, X, Y, Z
    assert np.array_equal(noise.has_x(codes), [0, 1, 1, 0])
    assert np.array_equal(noise.has_z(codes), [0, 0, 1, 1])
    assert noise.codes_to_label([0, 1, 3]) == "IXZ"
    assert noise.codes_to_label(np.array([2, 2])) == "YY"


def test_which_paulis_flip_which_measurement():
    # Measuring 0/1 detects the X part of an error; measuring +/- detects the Z part.
    for code, letter in enumerate("IXYZ"):
        after = pauli.apply_pauli(ZERO, letter)
        assert sv.probability_of_one(after, 0) == pytest.approx(int(noise.has_x(np.array(code))))
        after = sv.apply_gate(pauli.apply_pauli(PLUS, letter), sv.H, 0)  # H turns +/- into 0/1
        assert sv.probability_of_one(after, 0) == pytest.approx(int(noise.has_z(np.array(code))))


# ---------------------------------------------------------------------------
# Sampling
# ---------------------------------------------------------------------------

def test_sample_codes_shape_edges_and_reproducibility():
    rng = np.random.default_rng(7)
    codes = noise.sample_codes(noise.depolarizing(0.3), (1000, 5), rng)
    assert codes.shape == (1000, 5)
    assert set(np.unique(codes).tolist()) <= {0, 1, 2, 3}
    assert not noise.sample_codes(noise.depolarizing(0.0), (1000, 5), rng).any()
    assert (noise.sample_codes(noise.bit_flip(1.0), (1000, 5), rng) == 1).all()
    first = noise.sample_codes(noise.depolarizing(0.3), (200, 3), np.random.default_rng(42))
    second = noise.sample_codes(noise.depolarizing(0.3), (200, 3), np.random.default_rng(42))
    assert np.array_equal(first, second)


def test_sampled_frequencies_match_the_tables():
    channels = [noise.bit_flip(0.1), noise.phase_flip(0.1), noise.depolarizing(0.3),
                noise.pauli_channel(0.05, 0.1, 0.2)]
    shots = 200_000
    threshold = 0.01 / (4 * len(channels))
    for i, channel in enumerate(channels):
        codes = noise.sample_codes(channel, shots, np.random.default_rng([20261111, 3, i]))
        counts = np.bincount(codes, minlength=4)
        for code, probability in enumerate(channel.values()):
            if probability == 0:
                assert counts[code] == 0
            else:
                p_value = stats.binomial_two_sided_p_value(int(counts[code]), shots, probability)
                assert p_value >= threshold, (i, code, counts[code], probability * shots)


def test_errors_on_different_qubits_are_independent():
    shots = 200_000
    codes = noise.sample_codes(noise.depolarizing(0.3), (shots, 3), np.random.default_rng([20261111, 3, 10]))
    x_part = noise.has_x(codes)
    # Each qubit has an X part with probability 2p/3 = 0.2; two qubits together 0.04.
    both = int((x_part[:, 0] & x_part[:, 1]).sum())
    assert stats.binomial_two_sided_p_value(both, shots, 0.04) >= 0.01 / 4
    for qubit in range(3):
        assert stats.binomial_two_sided_p_value(int(x_part[:, qubit].sum()), shots, 0.2) >= 0.01 / 4


def test_two_qubit_sampled_frequencies():
    channel = noise.two_qubit_depolarizing(0.3)
    shots = 300_000
    codes = noise.sample_codes(channel, shots, np.random.default_rng([20261111, 3, 20]))
    counts = np.bincount(codes, minlength=16)
    for code, probability in enumerate(channel.values()):
        p_value = stats.binomial_two_sided_p_value(int(counts[code]), shots, probability)
        assert p_value >= 0.01 / 16, (code, counts[code], probability * shots)


def test_end_to_end_through_the_statevector_simulator():
    # Slow path on purpose: every shot applies the sampled Pauli and measures.
    rng = np.random.default_rng([20261111, 3, 30])
    shots = 5000
    codes = noise.sample_codes(noise.depolarizing(0.3), shots, rng)
    ones = 0
    for code in codes:
        state = pauli.apply_pauli(ZERO, "IXYZ"[code])
        outcome, _ = sv.measure(state, 0, rng)
        ones += outcome
    assert stats.binomial_two_sided_p_value(ones, shots, 0.2) >= 0.01


def test_negative_control_depolarizing_does_not_flip_with_probability_p():
    shots = 200_000
    codes = noise.sample_codes(noise.depolarizing(0.3), shots, np.random.default_rng([20261111, 3, 40]))
    flips = int(noise.has_x(codes).sum())
    assert stats.binomial_two_sided_p_value(flips, shots, 0.2) >= 0.01      # the right answer, 2p/3
    assert stats.binomial_two_sided_p_value(flips, shots, 0.3) < 0.01 / 16  # the common mistake, p
