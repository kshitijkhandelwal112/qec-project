"""Phase 6 tests: Stim sampling for the three codes (library: src/qec/stim_tools.py).

The experiment: store half of an entangled pair in the code. The other half is a
bare "reference" qubit that never sees noise. Then X_ref * (logical X) and
Z_ref * (logical Z) are both +1. Any logical error on the stored qubit flips at
least one of them, so measuring the two at the end tells us whether a shot failed,
whatever kind of logical error it was. Stim samples the noise and measures the
stabilizers; our lookup table chooses the correction.

Verification plan (written before the implementation existed)
-------------------------------------------------------------
1. Without noise every measurement gives 0, for all three codes.
2. With one known Pauli error inserted by hand (no randomness): Stim's syndrome
   equals our algebra's, and "this shot failed" equals our algebraic failure rule.
   Checked for every error of weight 1 and 2 on every code.
3. With Stim's noise: failure counts agree with the exact rates from Phases 4
   and 5 (exact binomial test, Bonferroni), plus a negative control.
"""

import itertools

import numpy as np
import pytest
import stim

from qec import codes, noise, stats, stim_tools


def all_codes():
    return [codes.three_qubit_code(), codes.shor_code(), codes.steane_code()]


def errors_up_to_weight_two(n):
    for qubit in range(n):
        for letter in "XYZ":
            yield "I" * qubit + letter + "I" * (n - qubit - 1)
    for i, j in itertools.combinations(range(n), 2):
        for a, b in itertools.product("XYZ", repeat=2):
            label = ["I"] * n
            label[i], label[j] = a, b
            yield "".join(label)


def test_memory_circuit_layout():
    code = codes.three_qubit_code()
    circuit = stim_tools.memory_circuit(code, noise=("DEPOLARIZE1", 0.1))
    assert circuit.num_qubits == code.n + 1                          # the reference qubit is the extra one
    assert circuit.num_measurements == len(code.stabilizers) + 2
    text = str(circuit)
    assert "DEPOLARIZE1(0.1) 0 1 2" in text                          # noise on the code qubits only
    assert text.strip().split("\n")[-1].startswith("MPP")


def test_no_noise_means_no_syndrome_and_no_logical_flip():
    for code in all_codes():
        records = stim_tools.memory_circuit(code).compile_sampler(seed=1).sample(50)
        assert not records.any(), code.name
        assert not stim_tools.failed_shots(code, records).any()


def test_inserted_errors_give_our_syndromes_and_our_failure_verdicts():
    for code in all_codes():
        m = len(code.stabilizers)
        for error in errors_up_to_weight_two(code.n):
            record = stim_tools.memory_circuit(code, error=error).compile_sampler(seed=1).sample(1)
            syndrome = tuple(int(bit) for bit in record[0, :m])
            assert syndrome == code.syndrome_of(error), (code.name, error)
            assert bool(stim_tools.failed_shots(code, record)[0]) == code.is_logical_error(error), (code.name, error)


def test_memory_circuit_rejects_noise_and_error_together():
    with pytest.raises(ValueError):
        stim_tools.memory_circuit(codes.three_qubit_code(), noise=("X_ERROR", 0.1), error="XII")


def test_sampling_is_reproducible():
    code = codes.steane_code()
    first = stim_tools.sample_logical_failures(code, "DEPOLARIZE1", 0.05, 50_000, seed=3)
    second = stim_tools.sample_logical_failures(code, "DEPOLARIZE1", 0.05, 50_000, seed=3)
    assert first == second
    assert stim_tools.sample_logical_failures(code, "DEPOLARIZE1", 0.0, 10_000, seed=3) == 0


def test_stim_sampled_failures_agree_with_the_exact_rates():
    three, shor, steane = all_codes()
    points = [(three, "X_ERROR", noise.bit_flip, 0.05), (three, "X_ERROR", noise.bit_flip, 0.3),
              (three, "DEPOLARIZE1", noise.depolarizing, 0.05),
              (shor, "DEPOLARIZE1", noise.depolarizing, 0.01), (shor, "DEPOLARIZE1", noise.depolarizing, 0.1),
              (steane, "DEPOLARIZE1", noise.depolarizing, 0.01), (steane, "DEPOLARIZE1", noise.depolarizing, 0.1)]
    shots = 1_000_000
    threshold = 0.01 / len(points)
    for i, (code, stim_noise, channel, p) in enumerate(points):
        failures = stim_tools.sample_logical_failures(code, stim_noise, p, shots, seed=20261112 + i)
        expected = code.exact_logical_error_rate(channel(p))
        p_value = stats.binomial_two_sided_p_value(failures, shots, expected)
        assert p_value >= threshold, (code.name, stim_noise, p, failures, expected * shots, p_value)


def test_negative_control_wrong_decoder_table_is_rejected():
    # Decoding Stim's samples with "never correct anything" must disagree with the exact rate.
    code = codes.steane_code()
    p, shots = 0.02, 1_000_000
    records = stim_tools.memory_circuit(code, noise=("DEPOLARIZE1", p)).compile_sampler(seed=7).sample(shots)
    undecoded = int(records[:, -2:].any(axis=1).sum())               # raw logical flips, no correction
    decoded = int(stim_tools.failed_shots(code, records).sum())
    expected = code.exact_logical_error_rate(noise.depolarizing(p))
    assert stats.binomial_two_sided_p_value(decoded, shots, expected) >= 0.01
    assert stats.binomial_two_sided_p_value(undecoded, shots, expected) < 0.001
    assert undecoded > 5 * decoded                                    # decoding is what makes the code work


def test_stim_three_qubit_code_matches_3p2_minus_2p3():
    code = codes.three_qubit_code()
    p, shots = 0.1, 2_000_000
    failures = stim_tools.sample_logical_failures(code, "X_ERROR", p, shots, seed=11)
    assert stats.binomial_two_sided_p_value(failures, shots, 3 * p**2 - 2 * p**3) >= 0.01
    assert stats.binomial_two_sided_p_value(failures, shots, 3 * p**2) < 0.001
