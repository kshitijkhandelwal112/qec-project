"""Phase 4 tests: the 3-qubit bit-flip code and the Shor code (library: src/qec/codes.py).

Verification plan (written before the implementation existed)
-------------------------------------------------------------
1. Hand-computed: the encoded states, the syndrome table of the 3-qubit code,
   and how the logical operators act.
2. Exhaustive, through the statevector simulator: every one of the 27
   single-qubit Pauli errors on the Shor code is corrected; every one of the 64
   Pauli patterns on the 3-qubit code behaves as predicted.
3. Two routes that share no code must agree:
     letters      "which stabilizers does this error anticommute with", using the
                  Phase 2 rule on Pauli labels (written out again in this file)
     simulation   measuring each stabilizer on the actual state vector
   They are compared for syndromes and for "did the decoder fail".
4. Exact logical error rates from enumerating every error pattern, against
   numbers derived by hand BEFORE running:
     3-qubit code, bit-flip noise:     3p^2 - 2p^3
     3-qubit code, depolarizing noise: 6 of the 9 single errors fail, so about 2p
     Shor code, depolarizing noise:    no failures at weight 0 or 1, and 117 of
                                       the 324 weight-2 patterns fail, so about 13 p^2
   (The count 117 is derived in docs/study/phase4.md.)
5. Monte Carlo with fixed seeds (exact binomial test, Bonferroni), including a
   slow test in which every shot goes through the simulator, and negative controls.
"""

import itertools

import numpy as np
import pytest

from qec import codes, noise, pauli, stats
from qec import statevector as sv

SQRT2 = np.sqrt(2)


def random_qubit(rng):
    amplitudes = rng.normal(size=2) + 1j * rng.normal(size=2)
    return amplitudes / np.linalg.norm(amplitudes)


def random_unitary(rng):
    q, _ = np.linalg.qr(rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2)))
    return q


def fidelity(a, b):
    return abs(np.vdot(a, b)) ** 2


def syndrome_by_letters(code, error):
    """Independent of the library: 1 where the error anticommutes with a stabilizer."""
    return tuple(0 if pauli.paulis_commute(error, s) else 1 for s in code.stabilizers)


def single_qubit_errors(n):
    for qubit in range(n):
        for letter in "XYZ":
            yield "I" * qubit + letter + "I" * (n - qubit - 1)


def two_qubit_errors(n):
    for i, j in itertools.combinations(range(n), 2):
        for a, b in itertools.product("XYZ", repeat=2):
            label = ["I"] * n
            label[i], label[j] = a, b
            yield "".join(label)


def all_errors(n):
    for letters in itertools.product("IXYZ", repeat=n):
        yield "".join(letters)


@pytest.fixture(scope="module")
def three():
    return codes.three_qubit_code()


@pytest.fixture(scope="module")
def shor():
    return codes.shor_code()


# ---------------------------------------------------------------------------
# Definitions and encoded states
# ---------------------------------------------------------------------------

def test_code_definitions(three, shor):
    assert three.n == 3 and three.stabilizers == ["ZZI", "IZZ"]
    assert shor.n == 9 and len(shor.stabilizers) == 8
    assert shor.stabilizers[:2] == ["ZZIIIIIII", "IZZIIIIII"]
    assert shor.stabilizers[6:] == ["XXXXXXIII", "IIIXXXXXX"]


def test_stabilizers_commute_and_logicals_behave(three, shor):
    for code in (three, shor):
        for a, b in itertools.combinations(code.stabilizers, 2):
            assert pauli.paulis_commute(a, b)
        for stabilizer in code.stabilizers:
            assert pauli.paulis_commute(stabilizer, code.logical_x)
            assert pauli.paulis_commute(stabilizer, code.logical_z)
        assert not pauli.paulis_commute(code.logical_x, code.logical_z)


def test_three_qubit_encoding_by_hand(three):
    psi = np.array([0.6, 0.8j])
    expected = np.zeros(8, dtype=complex)
    expected[0b000], expected[0b111] = 0.6, 0.8j   # a|000> + b|111>
    assert np.allclose(three.encode(psi), expected)


def test_shor_encoding_by_hand(shor):
    # |0_L> = (|000> + |111>)^3 / (2 sqrt 2),  |1_L> = (|000> - |111>)^3 / (2 sqrt 2)
    zero_l = shor.encode(sv.basis_state("0"))
    one_l = shor.encode(sv.basis_state("1"))
    expected_zero = np.zeros(512, dtype=complex)
    expected_one = np.zeros(512, dtype=complex)
    for blocks in itertools.product(["000", "111"], repeat=3):
        index = int("".join(blocks), 2)
        expected_zero[index] = 1 / (2 * SQRT2)
        expected_one[index] = (-1) ** blocks.count("111") / (2 * SQRT2)
    assert np.allclose(zero_l, expected_zero)
    assert np.allclose(one_l, expected_one)


def test_encoded_states_are_plus_one_eigenstates_of_every_stabilizer(three, shor):
    rng = np.random.default_rng(1)
    for code in (three, shor):
        state = code.encode(random_qubit(rng))
        assert abs(np.linalg.norm(state) - 1) < 1e-12
        for stabilizer in code.stabilizers:
            assert pauli.pauli_expectation(state, stabilizer) == pytest.approx(1.0)


def test_logical_operators_act_as_x_and_z_on_the_encoded_qubit(three, shor):
    rng = np.random.default_rng(2)
    for code in (three, shor):
        psi = random_qubit(rng)
        encoded = code.encode(psi)
        assert sv.equal_up_to_global_phase(pauli.apply_pauli(encoded, code.logical_x), code.encode(sv.X @ psi))
        assert sv.equal_up_to_global_phase(pauli.apply_pauli(encoded, code.logical_z), code.encode(sv.Z @ psi))


# ---------------------------------------------------------------------------
# Syndromes
# ---------------------------------------------------------------------------

def test_three_qubit_syndrome_table_by_hand(three):
    assert three.syndrome_of("III") == (0, 0)
    assert three.syndrome_of("XII") == (1, 0)
    assert three.syndrome_of("IXI") == (1, 1)
    assert three.syndrome_of("IIX") == (0, 1)
    assert three.syndrome_of("ZII") == (0, 0)   # a phase flip is invisible to this code
    assert three.correction_for((1, 0)) == "XII"
    assert three.correction_for((1, 1)) == "IXI"
    assert three.correction_for((0, 1)) == "IIX"
    assert three.correction_for((0, 0)) == "III"


def test_syndromes_agree_between_letters_library_and_simulation(three, shor):
    rng = np.random.default_rng(3)
    cases = [(three, list(all_errors(3))),
             (shor, list(single_qubit_errors(9)) + list(two_qubit_errors(9))[::7])]
    for code, errors in cases:
        encoded = code.encode(random_qubit(rng))
        for error in errors:
            expected = syndrome_by_letters(code, error)
            assert code.syndrome_of(error) == expected, error
            measured, after = code.measure_syndrome(pauli.apply_pauli(encoded, error), rng)
            assert measured == expected, error
            # A Pauli error leaves the state in a definite syndrome: measuring changes nothing.
            assert sv.equal_up_to_global_phase(after, pauli.apply_pauli(encoded, error))


def test_ancilla_circuit_gives_the_same_syndrome_as_direct_measurement(three):
    rng = np.random.default_rng(4)
    encoded = three.encode(random_qubit(rng))
    for error in all_errors(3):
        damaged = pauli.apply_pauli(encoded, error)
        syndrome, after = codes.measure_syndrome_with_ancillas(damaged, rng)
        assert syndrome == syndrome_by_letters(three, error), error
        assert sv.equal_up_to_global_phase(after, damaged)   # the data qubits are not disturbed


def test_shor_code_is_degenerate(shor):
    # Z on any qubit of the same block gives the same syndrome, and the same fix works.
    assert shor.syndrome_of("ZIIIIIIII") == shor.syndrome_of("IZIIIIIII") == shor.syndrome_of("IIZIIIIII")
    assert shor.syndrome_of("ZIIIIIIII") != shor.syndrome_of("IIIZIIIII")
    distinct = {shor.syndrome_of(error) for error in single_qubit_errors(9)}
    assert len(distinct) == 21          # 9 (X) + 9 (Y) + 3 (Z): fewer than the 27 errors
    assert (0,) * 8 not in distinct     # every single error is detected


def test_every_syndrome_has_a_minimum_weight_correction(three, shor):
    for code in (three, shor):
        n_checks = len(code.stabilizers)
        for syndrome in itertools.product([0, 1], repeat=n_checks):
            correction = code.correction_for(syndrome)
            assert syndrome_by_letters(code, correction) == syndrome
    # No lighter error has the same syndrome (checked for everything up to weight 2).
    for error in list(single_qubit_errors(9)) + list(two_qubit_errors(9)):
        assert pauli.weight(shor.correction_for(shor.syndrome_of(error))) <= pauli.weight(error)


# ---------------------------------------------------------------------------
# Correction, through the simulator
# ---------------------------------------------------------------------------

def test_three_qubit_code_corrects_one_bit_flip_and_fails_on_two(three):
    rng = np.random.default_rng(5)
    psi = random_qubit(rng)
    encoded = three.encode(psi)
    logical_flip = three.encode(sv.X @ psi)
    for bits in itertools.product("IX", repeat=3):
        error = "".join(bits)
        recovered, _, _ = three.recover(pauli.apply_pauli(encoded, error), rng)
        if error.count("X") <= 1:
            assert fidelity(recovered, encoded) == pytest.approx(1.0), error
        else:   # the decoder "corrects" the wrong way and completes a logical X
            assert sv.equal_up_to_global_phase(recovered, logical_flip), error


def test_three_qubit_code_does_not_see_phase_flips(three):
    rng = np.random.default_rng(6)
    psi = random_qubit(rng)
    encoded = three.encode(psi)
    for error in ("ZII", "IZI", "IIZ"):
        recovered, syndrome, correction = three.recover(pauli.apply_pauli(encoded, error), rng)
        assert syndrome == (0, 0) and correction == "III"
        assert sv.equal_up_to_global_phase(recovered, three.encode(sv.Z @ psi))  # a logical Z slipped through


def test_shor_code_corrects_every_single_qubit_pauli_error(shor):
    rng = np.random.default_rng(7)
    errors = list(single_qubit_errors(9))
    assert len(errors) == 27
    for error in errors:
        encoded = shor.encode(random_qubit(rng))
        recovered, syndrome, _ = shor.recover(pauli.apply_pauli(encoded, error), rng)
        assert any(syndrome), error
        assert fidelity(recovered, encoded) == pytest.approx(1.0), error


def test_shor_code_corrects_an_arbitrary_single_qubit_error(shor):
    # ESTABLISHED ("digitisation of errors"): measuring the syndrome turns any
    # single-qubit error into I, X, Y or Z on that qubit, which is then corrected.
    rng = np.random.default_rng(8)
    seen_syndromes = set()
    for trial in range(36):
        qubit = trial % 9
        encoded = shor.encode(random_qubit(rng))
        damaged = sv.apply_gate(encoded, random_unitary(rng), qubit)
        assert fidelity(damaged, encoded) < 0.999          # the error really did something
        recovered, syndrome, _ = shor.recover(damaged, rng)
        seen_syndromes.add(syndrome)
        assert fidelity(recovered, encoded) == pytest.approx(1.0), (trial, syndrome)
    assert len(seen_syndromes) > 9                         # the outcomes are random


# ---------------------------------------------------------------------------
# "Did decoding fail?" by algebra and by simulation
# ---------------------------------------------------------------------------

def failed_in_simulation(code, error, rng):
    encoded = code.encode(random_qubit(rng))
    recovered, _, _ = code.recover(pauli.apply_pauli(encoded, error), rng)
    return fidelity(recovered, encoded) < 1 - 1e-9


def test_failure_rule_matches_simulation_for_every_three_qubit_error(three):
    rng = np.random.default_rng(9)
    for error in all_errors(3):
        assert three.is_logical_error(error) == failed_in_simulation(three, error, rng), error


def test_failure_rule_matches_simulation_for_the_shor_code(shor):
    rng = np.random.default_rng(10)
    errors = list(single_qubit_errors(9)) + list(two_qubit_errors(9))
    errors += ["".join(rng.choice(list("IXYZ"), size=9)) for _ in range(150)]
    for error in errors:
        assert shor.is_logical_error(error) == failed_in_simulation(shor, error, rng), error


def test_vectorised_failures_match_the_one_at_a_time_rule(three, shor):
    rng = np.random.default_rng(11)
    for code in (three, shor):
        sampled = noise.sample_codes(noise.depolarizing(0.4), (300, code.n), rng)
        expected = [code.is_logical_error(noise.codes_to_label(row)) for row in sampled]
        assert np.array_equal(code.failures(sampled).astype(bool), expected)


# ---------------------------------------------------------------------------
# Exact logical error rates
# ---------------------------------------------------------------------------

P_GRID = (0.0, 0.001, 0.01, 0.1, 0.25, 0.5, 1.0)


def test_three_qubit_code_under_bit_flips_is_3p2_minus_2p3(three):
    for p in P_GRID:
        exact = three.exact_logical_error_rate(noise.bit_flip(p))
        assert exact == pytest.approx(3 * p**2 - 2 * p**3, rel=1e-9, abs=1e-18)
        # the same number as the classical 3-bit repetition code of Phase 1
        assert exact == pytest.approx(stats.binomial_tail(2, 3, p), rel=1e-9, abs=1e-18)


def test_three_qubit_code_under_depolarizing_noise_is_worse_than_no_code(three):
    # DERIVED: Z or Y on any one qubit already causes a logical error (6 of the 9
    # single errors), so the rate starts as 6 * p/3 = 2p. An unprotected qubit fails with p.
    assert three.count_failing_patterns_by_weight()[:2] == [0, 6]
    assert three.exact_logical_error_rate(noise.depolarizing(1e-6)) == pytest.approx(2e-6, rel=1e-4, abs=0)
    for p in (0.001, 0.01, 0.1, 0.3):
        assert three.exact_logical_error_rate(noise.depolarizing(p)) > p


def test_shor_failing_patterns_by_weight(shor):
    counts = shor.count_failing_patterns_by_weight()
    assert len(counts) == 10
    assert counts[0] == 0 and counts[1] == 0      # every single-qubit error is corrected
    assert counts[2] == 117                       # derived by hand before running
    total_patterns = [len(list(itertools.combinations(range(9), w))) * 3**w for w in range(10)]
    assert all(0 <= c <= t for c, t in zip(counts, total_patterns))


def test_shor_exact_rate_is_the_polynomial_built_from_the_counts(shor):
    counts = shor.count_failing_patterns_by_weight()
    for p in (0.0, 0.001, 0.01, 0.05, 0.2, 0.5):
        polynomial = sum(c * (p / 3) ** w * (1 - p) ** (9 - w) for w, c in enumerate(counts))
        assert shor.exact_logical_error_rate(noise.depolarizing(p)) == pytest.approx(polynomial, rel=1e-9, abs=1e-18)
    # leading term 117 * (p/3)^2 = 13 p^2
    assert shor.exact_logical_error_rate(noise.depolarizing(1e-5)) == pytest.approx(13e-10, rel=1e-3, abs=0)


def test_shor_code_helps_only_below_its_pseudo_threshold(shor):
    crossing = codes.pseudo_threshold(shor, noise.depolarizing)
    assert 0.01 < crossing < 0.2
    assert shor.exact_logical_error_rate(noise.depolarizing(crossing)) == pytest.approx(crossing, rel=1e-6)
    assert shor.exact_logical_error_rate(noise.depolarizing(crossing / 2)) < crossing / 2
    assert shor.exact_logical_error_rate(noise.depolarizing(crossing * 1.5)) > crossing * 1.5


# ---------------------------------------------------------------------------
# Monte Carlo
# ---------------------------------------------------------------------------

def test_sample_failures_with_certain_outcomes(three, shor):
    rng = np.random.default_rng(12)
    for code in (three, shor):
        assert code.sample_failures(noise.depolarizing(0.0), 5000, rng) == 0
    assert three.sample_failures(noise.bit_flip(1.0), 5000, rng) == 5000   # XXX is a logical X


def test_sampled_failures_agree_with_the_exact_rates(three, shor):
    points = [(three, noise.bit_flip(p)) for p in (0.05, 0.2, 0.5)]
    points += [(three, noise.depolarizing(p)) for p in (0.05, 0.2)]
    points += [(shor, noise.depolarizing(p)) for p in (0.02, 0.05, 0.1, 0.3)]
    shots = 300_000
    threshold = 0.01 / len(points)
    for i, (code, channel) in enumerate(points):
        failures = code.sample_failures(channel, shots, np.random.default_rng([20261111, 4, i]))
        expected = code.exact_logical_error_rate(channel)
        p_value = stats.binomial_two_sided_p_value(failures, shots, expected)
        assert p_value >= threshold, (code.name, i, failures, expected * shots, p_value)


def test_every_shot_through_the_simulator_agrees_with_3p2_minus_2p3(three):
    # Slow path: encode a random state, apply sampled X errors, measure the two
    # stabilizers on the state vector, apply the correction, compare with the original.
    shots, p = 3000, 0.2
    failures = codes.count_failures_by_simulation(three, noise.bit_flip(p), shots, np.random.default_rng([20261111, 4, 50]))
    assert stats.binomial_two_sided_p_value(failures, shots, 3 * p**2 - 2 * p**3) >= 0.01


def test_every_shot_through_the_simulator_for_the_shor_code(shor):
    shots, p = 600, 0.15
    failures = codes.count_failures_by_simulation(shor, noise.depolarizing(p), shots, np.random.default_rng([20261111, 4, 51]))
    expected = shor.exact_logical_error_rate(noise.depolarizing(p))
    assert stats.binomial_two_sided_p_value(failures, shots, expected) >= 0.01


def test_negative_controls(three, shor):
    # Forgetting the -2p^3 term must be rejected.
    shots = 300_000
    failures = three.sample_failures(noise.bit_flip(0.2), shots, np.random.default_rng([20261111, 4, 60]))
    assert stats.binomial_two_sided_p_value(failures, shots, 3 * 0.2**2) < 0.001
    # Pretending that 144 weight-2 patterns fail (the count for a decoder that treats
    # X and Z separately) instead of 117 must be rejected.
    shots, p = 2_000_000, 0.01
    counts = shor.count_failing_patterns_by_weight()
    wrong = sum((144 if w == 2 else c) * (p / 3) ** w * (1 - p) ** (9 - w) for w, c in enumerate(counts))
    failures = shor.sample_failures(noise.depolarizing(p), shots, np.random.default_rng([20261111, 4, 61]))
    assert stats.binomial_two_sided_p_value(failures, shots, shor.exact_logical_error_rate(noise.depolarizing(p))) >= 0.01
    assert stats.binomial_two_sided_p_value(failures, shots, wrong) < 0.001


# ===========================================================================
# Added in Phase 5: the Steane [[7,1,3]] code.
#
# Verification plan (written before the implementation existed)
#   - Hand-computed: |0_L> is an equal mix of the 8 words spanned by the rows of
#     the Hamming check matrix; |1_L> is the same with every bit flipped.
#   - The encoding circuit against an independent construction: project |0000000>
#     with (I + S) for each X-type stabilizer S.
#   - Exhaustive through the simulator: all 21 single-qubit Pauli errors corrected;
#     the algebraic failure rule matches simulation for every error of weight 1
#     and 2 (210 errors) and 100 random ones.
#   - Derived by hand before running: 147 of the 189 weight-2 errors defeat a
#     minimum-weight decoder (21 XX + 21 YY + 21 ZZ + 84 of the 126 mixed ones),
#     so the logical error rate starts as 147 (p/3)^2.
#   - ESTABLISHED: a Hadamard on every qubit acts as a Hadamard on the stored qubit.
# ===========================================================================

from qec import gf2, stabilizer  # noqa: E402

HAMMING = np.array([[0, 0, 0, 1, 1, 1, 1],
                    [0, 1, 1, 0, 0, 1, 1],
                    [1, 0, 1, 0, 1, 0, 1]])


@pytest.fixture(scope="module")
def steane():
    return codes.steane_code()


def test_steane_definition(steane):
    assert steane.n == 7
    assert steane.stabilizers == ["IIIXXXX", "IXXIIXX", "XIXIXIX", "IIIZZZZ", "IZZIIZZ", "ZIZIZIZ"]
    checks = stabilizer.check_matrix(steane.stabilizers)
    assert stabilizer.all_commute(checks)
    assert stabilizer.num_logical_qubits(checks) == 1
    assert stabilizer.distance(checks) == 3
    logicals = stabilizer.check_matrix([steane.logical_x, steane.logical_z])
    assert not stabilizer.commutation_matrix(checks, logicals).any()
    assert np.array_equal(stabilizer.commutation_matrix(logicals), [[0, 1], [1, 0]])


def test_steane_encoding_by_hand(steane):
    even_words = {tuple((np.array(mask) @ HAMMING) % 2) for mask in itertools.product([0, 1], repeat=3)}
    assert len(even_words) == 8
    expected_zero = np.zeros(128, dtype=complex)
    expected_one = np.zeros(128, dtype=complex)
    for word in even_words:
        expected_zero[int("".join(map(str, word)), 2)] = 1 / np.sqrt(8)
        flipped = [1 - bit for bit in word]
        expected_one[int("".join(map(str, flipped)), 2)] = 1 / np.sqrt(8)
    assert np.allclose(steane.encode(sv.basis_state("0")), expected_zero)
    assert np.allclose(steane.encode(sv.basis_state("1")), expected_one)


def test_steane_circuit_matches_the_projector_construction(steane):
    # |0_L> is what is left of |0000000> after projecting onto "every X check says +1".
    state = sv.zero_state(7)
    for label in steane.stabilizers[:3]:
        state = (state + pauli.apply_pauli(state, label)) / 2
    state = state / np.linalg.norm(state)
    assert sv.equal_up_to_global_phase(state, steane.encode(sv.basis_state("0")))


def test_steane_encoded_states_and_logical_operators(steane):
    rng = np.random.default_rng(20)
    psi = random_qubit(rng)
    encoded = steane.encode(psi)
    assert abs(np.linalg.norm(encoded) - 1) < 1e-12
    for label in steane.stabilizers:
        assert pauli.pauli_expectation(encoded, label) == pytest.approx(1.0)
    assert sv.equal_up_to_global_phase(pauli.apply_pauli(encoded, steane.logical_x), steane.encode(sv.X @ psi))
    assert sv.equal_up_to_global_phase(pauli.apply_pauli(encoded, steane.logical_z), steane.encode(sv.Z @ psi))


def test_steane_hadamard_on_every_qubit_is_a_logical_hadamard(steane):
    rng = np.random.default_rng(21)
    psi = random_qubit(rng)
    state = steane.encode(psi)
    for qubit in range(7):
        state = sv.apply_gate(state, sv.H, qubit)
    assert sv.equal_up_to_global_phase(state, steane.encode(sv.H @ psi))


def test_steane_syndromes(steane):
    singles = list(single_qubit_errors(7))
    syndromes = [steane.syndrome_of(error) for error in singles]
    assert len(set(syndromes)) == 21 and (0,) * 6 not in syndromes   # all different, all detected
    for error in singles + list(two_qubit_errors(7)):
        assert steane.syndrome_of(error) == syndrome_by_letters(steane, error)
    # An X error is located by the Z checks exactly as in the classical Hamming code:
    # the Z-check part of the syndrome spells the position (counting from 1) in binary.
    for qubit in range(7):
        z_part = steane.syndrome_of("I" * qubit + "X" + "I" * (6 - qubit))[3:]
        assert int("".join(map(str, z_part)), 2) == qubit + 1


def test_steane_corrects_every_single_qubit_pauli_error(steane):
    rng = np.random.default_rng(22)
    errors = list(single_qubit_errors(7))
    assert len(errors) == 21
    for error in errors:
        encoded = steane.encode(random_qubit(rng))
        recovered, syndrome, _ = steane.recover(pauli.apply_pauli(encoded, error), rng)
        assert any(syndrome), error
        assert fidelity(recovered, encoded) == pytest.approx(1.0), error


def test_steane_corrects_an_arbitrary_single_qubit_error(steane):
    rng = np.random.default_rng(23)
    for trial in range(21):
        encoded = steane.encode(random_qubit(rng))
        damaged = sv.apply_gate(encoded, random_unitary(rng), trial % 7)
        recovered, _, _ = steane.recover(damaged, rng)
        assert fidelity(recovered, encoded) == pytest.approx(1.0), trial


def test_steane_failure_rule_matches_simulation(steane):
    rng = np.random.default_rng(24)
    errors = list(single_qubit_errors(7)) + list(two_qubit_errors(7))
    assert len(errors) == 21 + 189
    errors += ["".join(rng.choice(list("IXYZ"), size=7)) for _ in range(100)]
    for error in errors:
        assert steane.is_logical_error(error) == failed_in_simulation(steane, error, rng), error


def test_steane_failing_patterns_by_weight(steane):
    counts = steane.count_failing_patterns_by_weight()
    assert len(counts) == 8
    assert counts[:3] == [0, 0, 147]          # 147 derived by hand before running
    assert sum(counts) < 4**7
    # leading term 147 (p/3)^2
    assert steane.exact_logical_error_rate(noise.depolarizing(1e-5)) == pytest.approx(147 / 9 * 1e-10, rel=1e-3, abs=0)
    for p in (0.001, 0.02, 0.3):
        polynomial = sum(c * (p / 3) ** w * (1 - p) ** (7 - w) for w, c in enumerate(counts))
        assert steane.exact_logical_error_rate(noise.depolarizing(p)) == pytest.approx(polynomial, rel=1e-9, abs=0)


def test_steane_pseudo_threshold(steane):
    crossing = codes.pseudo_threshold(steane, noise.depolarizing)
    assert 0.01 < crossing < 0.2
    assert steane.exact_logical_error_rate(noise.depolarizing(crossing / 2)) < crossing / 2
    assert steane.exact_logical_error_rate(noise.depolarizing(crossing * 1.5)) > crossing * 1.5


def test_steane_monte_carlo(steane):
    threshold = 0.01 / 3
    for i, p in enumerate((0.02, 0.1)):
        shots = 300_000
        failures = steane.sample_failures(noise.depolarizing(p), shots, np.random.default_rng([20261111, 5, i]))
        expected = steane.exact_logical_error_rate(noise.depolarizing(p))
        assert stats.binomial_two_sided_p_value(failures, shots, expected) >= threshold
    shots, p = 600, 0.15   # slow path: every shot on the simulator
    failures = codes.count_failures_by_simulation(steane, noise.depolarizing(p), shots, np.random.default_rng([20261111, 5, 9]))
    expected = steane.exact_logical_error_rate(noise.depolarizing(p))
    assert stats.binomial_two_sided_p_value(failures, shots, expected) >= threshold
