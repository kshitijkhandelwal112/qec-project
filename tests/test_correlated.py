"""Phase 10 tests: plain against correlated matching on the same shots (plan: docs/experiment_plan.md).

Library code under test: additions to decoders.py, surface.py, stats.py, threshold.py, experiment.py.

Verification plan (written before the implementation existed)
-------------------------------------------------------------
A. The three noise models (surface.noise_model_circuit, surface.uncorrelated_twin).
   "circuit" is the Phase 9 circuit. "dep" has noise only on the data qubits before each
   round (DEPOLARIZE1) and on measurement results. "twin" is "dep" with every
   DEPOLARIZE1(p) replaced by X_ERROR(2p/3) and Z_ERROR(2p/3).
   By hand, distance 3, 3 rounds: 9 data qubits x 3 rounds = 27 depolarizing places, so
   the twin has 27 X_ERROR(2p/3) and 27 Z_ERROR(2p/3) places and no DEPOLARIZE1.
   A circuit with two-qubit depolarizing noise has no twin: ValueError.
B. Why the twin is a fair control (DERIVED in the plan, section 3; tested here exactly).
   X or Y happens with probability p/3 + p/3 = 2p/3 in "dep", and X with 2p/3 in "twin".
   Faults are independent, so the fired Z-type detectors together with the observable
   have the same distribution in both models exactly when, for every possible effect on
   (Z-type detectors, observable), the combined probability of the faults with that
   effect is the same. Two independent faults with the same effect combine to
   q1 (1 - q2) + q2 (1 - q1). (This assumes Stim turns DEPOLARIZE1 into independent X,
   Y, Z faults exactly; the test finds out.)
   Consequences tested: the same combined probabilities; the same matching graph for the
   plain decoder; the same plain predictions on the same detection events.
C. Wiring of the correlated decoder (decoders.stim_matching(circuit, correlated=True),
   decoders.predict). PyMatching must be told twice: when the graph is built and when
   it decodes. Tested by recording the arguments PyMatching receives.
D. What correlated matching may and may not change.
   - No fired detector: no predicted flip.
   - Prediction from PyMatching's documentation (it re-weights the other half of a
     linked error): where the error list has no linked errors, there is nothing to
     re-weight, so the predictions equal the plain ones on EVERY syndrome. Tested on all
     2^16 syndromes of the twin at distance 3 with 2 rounds. This is hypothesis H1 of
     the plan in miniature. If it fails, H1 is in doubt before the main run and that
     must be reported, not patched.
   - On "dep" (linked errors exist) at least one of the 2^16 syndromes gets a different
     prediction. Otherwise the option would do nothing.
   - A single fault never fools the correlated decoder at distance 3 with 3 rounds of
     circuit-level noise (0 of 219, as for the plain decoder in Phase 9). Expected,
     not derived: the re-weighting makes the true fault cheaper.
     ** THIS EXPECTATION WAS WRONG. ** First run: 6 single faults fool it in the Z basis
     and 4 in the X basis at p = 0.001. Checked on two other routes (one syndrome at a
     time, and Sinter's own "pymatching-correlated" decoder): the same faults. The
     number depends on p (Z basis: 0 at p = 0.01; X basis: 6). The test now pins what
     was found and keeps the Sinter cross-check; the plan was amended (section 12).
     With "dep" and "twin" noise no single fault fools either decoder.
E. Paired counting (decoders.count_paired_failures): the same seed and batch size give
   the same shots as count_stim_failures, so "plain" equals its count exactly, and
   "correlated" equals count_stim_failures(..., correlated=True).
   plain = both + only_plain, correlated = both + only_correlated.
F. Paired statistics (stats.paired_p_value, stats.paired_ratio_interval), by hand.
   McNemar's exact test: of the shots where exactly one decoder fails, each is the
   failing one with probability 1/2 if they are equally good.
     (5, 0): 2 x (1/2)^5 = 1/16.     (3, 1): (1 + 4 + 4 + 1) / 16 = 5/8.     (0, 0): 1.
   Ratio: a = both fail = 50, b = only the first = 30, c = only the second = 10.
     R = 80 / 60 = 1.33333;  se(log R) = sqrt((b + c) / ((a + b)(a + c))) = sqrt(40 / 4800)
     = 0.0912871;  1.959964 x se = 0.178919;  exp(0.178919) = 1.195924;
     interval 1.33333 / 1.195924 = 1.114898 to 1.33333 x 1.195924 = 1.594565.
   No disagreement (b = c = 0): R = 1 with interval (1, 1). No failure of one decoder:
   no ratio (nan).
   The formula is tested against synthetic paired data with a known ratio (1.2): of 400
   experiments at least 366 intervals must contain it (95% of 400 is 380; 366 is three
   standard deviations below), and (log R - log 1.2) / se must have spread 0.88 to 1.12.
G. Sweep and verdict (threshold.paired_sweep, experiment.paired_verdict): rows equal
   direct calls; a checkpoint file keeps finished points; the verdict is "supported"
   only if the paired p-value is below the limit AND the second decoder fails less.
"""

import json
import math

import numpy as np
import pymatching
import pytest
import sinter

from qec import decoders, experiment, stats, surface, threshold

P = 0.03


def flat_counts(circuit):
    """{(instruction name, rounded argument): number of qubit targets}, repeat blocks unrolled."""
    counts = {}
    for instruction in circuit.flattened():
        arguments = instruction.gate_args_copy()
        key = (instruction.name, round(arguments[0], 12) if arguments else None)
        counts[key] = counts.get(key, 0) + len(instruction.targets_copy())
    return counts


def z_type_detectors(circuit, distance):
    z_checks = set(surface.rotated_layout(distance).z_checks)
    return np.array([(x, y) in z_checks for x, y, _ in surface.detector_table(circuit)])


def combined_effects(circuit, keep):
    """{effect on (kept detectors, observable): combined probability of the faults with that effect}."""
    probabilities, detectors, observables = decoders.fault_list(circuit)
    combined = {}
    for q, fired, flipped in zip(probabilities, detectors, observables):
        key = (tuple(int(v) for v in fired[keep]), tuple(int(v) for v in flipped))
        if not any(key[0]) and not any(key[1]):
            continue
        old = combined.get(key, 0.0)
        combined[key] = old * (1 - q) + q * (1 - old)
    return combined


def graph(matching):
    edges = []
    for first, second, data in matching.edges():
        ends = sorted(-1 if node is None else node for node in (first, second))
        edges.append((ends[0], ends[1], tuple(sorted(data["fault_ids"])), data["weight"]))
    return sorted(edges)


def all_syndromes(number):
    return ((np.arange(2 ** number)[:, None] >> np.arange(number)) & 1).astype(bool)


# ---------------------------------------------------------------- A. the noise models

def test_circuit_model_is_the_phase_nine_circuit():
    assert surface.noise_model_circuit("circuit", 5, 5, "x", 0.004) == surface.memory_circuit(5, 5, "x", p=0.004)


def test_dep_model_has_noise_on_data_qubits_and_measurements_only():
    counts = flat_counts(surface.noise_model_circuit("dep", 3, 3, "z", P))
    names = {name for name, _ in counts}
    assert "DEPOLARIZE2" not in names
    assert counts[("DEPOLARIZE1", P)] == 27                     # 9 data qubits, 3 rounds
    # measurement flips: 8 measure qubits x 3 rounds + 9 data qubits at the end; no reset flips
    assert counts[("X_ERROR", P)] == 8 * 3 + 9
    assert {name for name in names if name.endswith("_ERROR")} == {"X_ERROR"}


def test_twin_replaces_every_depolarizing_place_by_independent_x_and_z():
    dep = surface.noise_model_circuit("dep", 3, 3, "z", P)
    twin = surface.noise_model_circuit("twin", 3, 3, "z", P)
    assert twin == surface.uncorrelated_twin(dep)
    counts = flat_counts(twin)
    assert not any(name.startswith("DEPOLARIZE") for name, _ in counts)
    assert counts[("X_ERROR", round(2 * P / 3, 12))] == 27
    assert counts[("Z_ERROR", round(2 * P / 3, 12))] == 27
    assert counts[("X_ERROR", P)] == 8 * 3 + 9                   # the measurement flips are untouched
    assert twin.without_noise() == dep.without_noise()
    assert (twin.num_detectors, twin.num_observables) == (dep.num_detectors, dep.num_observables)


def test_twin_refuses_two_qubit_noise_and_unknown_models():
    with pytest.raises(ValueError):
        surface.uncorrelated_twin(surface.memory_circuit(3, 3, "z", p=0.01))
    with pytest.raises(ValueError):
        surface.noise_model_circuit("phenomenological", 3, 3, "z", 0.01)


def test_twin_of_a_noiseless_circuit_is_the_circuit():
    circuit = surface.memory_circuit(3, 2, "z", p=0.0)
    assert surface.uncorrelated_twin(circuit) == circuit


# ---------------------------------------------------------------- B. why the twin is a fair control

@pytest.mark.parametrize("distance, rounds", [(3, 3), (5, 2)])
def test_z_type_detectors_and_observable_have_the_same_distribution_in_dep_and_twin(distance, rounds):
    dep = surface.noise_model_circuit("dep", distance, rounds, "z", P)
    twin = surface.noise_model_circuit("twin", distance, rounds, "z", P)
    keep = z_type_detectors(dep, distance)
    assert 0 < keep.sum() < keep.size
    in_dep, in_twin = combined_effects(dep, keep), combined_effects(twin, keep)
    assert set(in_dep) == set(in_twin)
    for effect, probability in in_dep.items():
        assert in_twin[effect] == pytest.approx(probability, rel=1e-9, abs=0)


def test_the_x_basis_experiment_sees_only_the_x_type_detectors():
    """Mirror image: in the X basis the observable depends on the Z parts and the X-type detectors."""
    dep = surface.noise_model_circuit("dep", 3, 3, "x", P)
    twin = surface.noise_model_circuit("twin", 3, 3, "x", P)
    keep = ~z_type_detectors(dep, 3)
    in_dep, in_twin = combined_effects(dep, keep), combined_effects(twin, keep)
    assert set(in_dep) == set(in_twin)
    for effect, probability in in_dep.items():
        assert in_twin[effect] == pytest.approx(probability, rel=1e-9, abs=0)


def test_the_joint_distribution_of_all_detectors_differs_between_dep_and_twin():
    """The link is really gone: with all detectors kept, dep has effects (the Y errors) that twin lacks."""
    dep = surface.noise_model_circuit("dep", 3, 3, "z", P)
    twin = surface.noise_model_circuit("twin", 3, 3, "z", P)
    everything = np.ones(dep.num_detectors, dtype=bool)
    assert len(combined_effects(dep, everything)) > len(combined_effects(twin, everything))


@pytest.mark.parametrize("distance", [3, 5])
def test_plain_matching_graph_is_the_same_for_dep_and_twin(distance):
    dep = graph(decoders.stim_matching(surface.noise_model_circuit("dep", distance, distance, "z", P)))
    twin = graph(decoders.stim_matching(surface.noise_model_circuit("twin", distance, distance, "z", P)))
    assert [edge[:3] for edge in dep] == [edge[:3] for edge in twin]
    assert [edge[3] for edge in dep] == pytest.approx([edge[3] for edge in twin], rel=1e-9, abs=0)


def test_plain_predictions_are_the_same_for_dep_and_twin_on_the_same_events():
    dep = surface.noise_model_circuit("dep", 5, 5, "z", P)
    twin = surface.noise_model_circuit("twin", 5, 5, "z", P)
    detectors, _ = dep.compile_detector_sampler(seed=11).sample(20_000, separate_observables=True)
    from_dep = decoders.predict(decoders.stim_matching(dep), detectors)
    from_twin = decoders.predict(decoders.stim_matching(twin), detectors)
    assert (from_dep == from_twin).all()


# ---------------------------------------------------------------- C. wiring

def test_correlated_option_reaches_pymatching_twice(monkeypatch):
    seen = {}
    build, decode = pymatching.Matching.from_detector_error_model, pymatching.Matching.decode_batch

    def recording_build(model, **options):
        seen.setdefault("build", []).append(options.get("enable_correlations", False))
        return build(model, **options)

    def recording_decode(self, shots, **options):
        seen.setdefault("decode", []).append(options.get("enable_correlations", False))
        return decode(self, shots, **options)

    monkeypatch.setattr(pymatching.Matching, "from_detector_error_model", staticmethod(recording_build))
    monkeypatch.setattr(pymatching.Matching, "decode_batch", recording_decode)
    circuit = surface.memory_circuit(3, 2, "z", p=0.01)
    events = np.zeros((4, circuit.num_detectors), dtype=bool)
    decoders.predict(decoders.stim_matching(circuit), events)
    decoders.predict(decoders.stim_matching(circuit, correlated=True), events, correlated=True)
    assert seen == {"build": [False, True], "decode": [False, True]}


def test_error_list_is_decomposed_for_both_decoders(monkeypatch):
    """Both decoders must get the same error list, with linked errors split into graph edges."""
    seen = []
    build = pymatching.Matching.from_detector_error_model

    def recording_build(model, **options):
        seen.append(str(model))
        return build(model, **options)

    monkeypatch.setattr(pymatching.Matching, "from_detector_error_model", staticmethod(recording_build))
    circuit = surface.memory_circuit(3, 2, "z", p=0.01)
    decoders.stim_matching(circuit)
    decoders.stim_matching(circuit, correlated=True)
    assert seen[0] == seen[1] == str(circuit.detector_error_model(decompose_errors=True))
    assert "^" in seen[0]


# ---------------------------------------------------------------- D. what correlated matching changes

@pytest.mark.parametrize("model", ["circuit", "dep", "twin"])
def test_no_event_no_predicted_flip(model):
    circuit = surface.noise_model_circuit(model, 3, 3, "z", 0.01)
    matching = decoders.stim_matching(circuit, correlated=True)
    events = np.zeros((3, circuit.num_detectors), dtype=bool)
    assert not decoders.predict(matching, events, correlated=True).any()


def test_without_linked_errors_correlated_equals_plain_on_every_syndrome():
    """Hypothesis H1 of the plan in miniature (see D in the docstring)."""
    twin = surface.noise_model_circuit("twin", 3, 2, "z", P)
    assert twin.num_detectors == 16
    assert "^" not in str(twin.detector_error_model(decompose_errors=True))
    events = all_syndromes(16)
    plain = decoders.predict(decoders.stim_matching(twin), events)
    correlated = decoders.predict(decoders.stim_matching(twin, correlated=True), events, correlated=True)
    assert int((plain != correlated).sum()) == 0


def test_with_linked_errors_correlated_differs_from_plain_somewhere():
    dep = surface.noise_model_circuit("dep", 3, 2, "z", P)
    assert "^" in str(dep.detector_error_model(decompose_errors=True))
    events = all_syndromes(16)
    plain = decoders.predict(decoders.stim_matching(dep), events)
    correlated = decoders.predict(decoders.stim_matching(dep, correlated=True), events, correlated=True)
    assert int((plain != correlated).sum()) > 0


def sinter_correlated_predictions(circuit, events):
    """The same syndromes through Sinter's own correlated decoder: an independent route to PyMatching."""
    model = circuit.detector_error_model(decompose_errors=True)
    compiled = sinter.BUILT_IN_DECODERS["pymatching-correlated"].compile_decoder_for_dem(dem=model)
    packed = compiled.decode_shots_bit_packed(
        bit_packed_detection_event_data=np.packbits(events, axis=1, bitorder="little"))
    return np.unpackbits(packed, axis=1, bitorder="little")[:, :circuit.num_observables]


@pytest.mark.parametrize("basis, p, found", [("z", 0.001, 6), ("x", 0.001, 4), ("z", 0.01, 0), ("x", 0.01, 6)])
def test_single_faults_that_fool_the_correlated_matcher_at_distance_three(basis, p, found):
    """Found, not predicted (see D in the docstring): the plain decoder is never fooled by one fault,
    the correlated one sometimes is. The numbers are those of PyMatching 2.4.0 and Stim 1.16.0."""
    circuit = surface.memory_circuit(3, 3, basis, p=p)
    probabilities, detectors, observables = decoders.fault_list(circuit)
    assert [term["failing"] for term in decoders.fault_set_terms(circuit, 1)] == [0, 0]
    terms = decoders.fault_set_terms(circuit, 1, correlated=True)
    assert [term["failing"] for term in terms] == [0, found]
    assert terms[1]["sets"] == len(probabilities)
    events = detectors.astype(bool)
    ours = decoders.predict(decoders.stim_matching(circuit, correlated=True), events, correlated=True)
    assert (ours == sinter_correlated_predictions(circuit, events)).all()
    wrong = (ours != observables).any(axis=1)
    assert int(wrong.sum()) == found
    # every one of them is a single part of the two-qubit noise after a CNOT (probability p / 15, about)
    assert probabilities[wrong] == pytest.approx(np.full(found, p / 15), rel=0.01)
    assert terms[1]["probability"] == pytest.approx(
        float(np.prod(1 - probabilities)) * float((probabilities / (1 - probabilities))[wrong].sum()), rel=1e-9)
    # so the exact lower bound from sets of at most one fault is zero for plain and not for correlated
    assert decoders.failure_bounds(circuit, 1)[0] == 0
    assert decoders.failure_bounds(circuit, 1, correlated=True)[0] == pytest.approx(terms[1]["probability"], rel=1e-9, abs=0)


@pytest.mark.parametrize("model", ["dep", "twin"])
def test_one_fault_never_fools_either_matcher_without_gate_noise(model):
    circuit = surface.noise_model_circuit(model, 3, 3, "z", 0.001)
    assert [term["failing"] for term in decoders.fault_set_terms(circuit, 1)] == [0, 0]
    assert [term["failing"] for term in decoders.fault_set_terms(circuit, 1, correlated=True)] == [0, 0]


def test_failure_bounds_take_the_decoder():
    circuit = surface.noise_model_circuit("dep", 3, 2, "z", 0.002)
    plain = decoders.failure_bounds(circuit, 2)
    correlated = decoders.failure_bounds(circuit, 2, correlated=True)
    assert plain == decoders.failure_bounds(circuit, 2, correlated=False)
    for lower, upper in (plain, correlated):
        assert 0 < lower < upper < 1e-3
    # same faults, so the same slack between the bounds
    assert correlated[1] - correlated[0] == pytest.approx(plain[1] - plain[0], rel=1e-9, abs=0)


# ---------------------------------------------------------------- E. paired counting

@pytest.mark.parametrize("model, p", [("circuit", 0.01), ("dep", 0.04)])
def test_paired_counts_use_the_same_shots_as_the_single_decoder_counts(model, p):
    circuit = surface.noise_model_circuit(model, 3, 3, "z", p)
    paired = decoders.count_paired_failures(circuit, 2500, 7, batch_size=1000)
    assert paired["shots"] == 2500
    assert paired["plain"] == decoders.count_stim_failures(circuit, 2500, 7, batch_size=1000)
    assert paired["correlated"] == decoders.count_stim_failures(circuit, 2500, 7, batch_size=1000, correlated=True)
    assert paired["plain"] == paired["both"] + paired["only_plain"]
    assert paired["correlated"] == paired["both"] + paired["only_correlated"]
    assert 0 < paired["plain"] < 2500
    assert set(paired) == {"shots", "plain", "correlated", "both", "only_plain", "only_correlated"}


def test_paired_counts_repeat_exactly_and_depend_on_the_seed():
    circuit = surface.noise_model_circuit("dep", 3, 3, "z", 0.04)
    first = decoders.count_paired_failures(circuit, 4000, 3)
    assert first == decoders.count_paired_failures(circuit, 4000, 3)
    assert first != decoders.count_paired_failures(circuit, 4000, 4)


def test_count_stim_failures_is_unchanged_by_default():
    """Phase 9's seeded counts must stay reproducible: the default is the plain decoder."""
    circuit = surface.memory_circuit(3, 3, "z", p=0.01)
    assert (decoders.count_stim_failures(circuit, 3000, 5)
            == decoders.count_stim_failures(circuit, 3000, 5, correlated=False)
            == decoders.count_paired_failures(circuit, 3000, 5)["plain"])


# ---------------------------------------------------------------- F. paired statistics

def test_paired_p_value_by_hand():
    assert stats.paired_p_value(5, 0) == pytest.approx(1 / 16)
    assert stats.paired_p_value(0, 5) == pytest.approx(1 / 16)
    assert stats.paired_p_value(3, 1) == pytest.approx(5 / 8)
    assert stats.paired_p_value(1, 3) == pytest.approx(5 / 8)
    assert stats.paired_p_value(0, 0) == 1.0
    assert stats.paired_p_value(7, 7) == pytest.approx(1.0)


def test_paired_p_value_is_the_binomial_test_at_one_half():
    for first, second in [(12, 3), (40, 55), (1, 0), (200, 150)]:
        assert stats.paired_p_value(first, second) == pytest.approx(
            stats.binomial_two_sided_p_value(first, first + second, 0.5))


def test_paired_p_value_rejects_negative_counts():
    with pytest.raises(ValueError):
        stats.paired_p_value(-1, 3)


def test_paired_ratio_interval_by_hand():
    ratio, low, high = stats.paired_ratio_interval(50, 30, 10)
    assert ratio == pytest.approx(80 / 60)
    assert low == pytest.approx(1.114898, rel=1e-5)
    assert high == pytest.approx(1.594565, rel=1e-5)


def test_paired_ratio_interval_special_cases():
    assert stats.paired_ratio_interval(40, 0, 0) == (1.0, 1.0, 1.0)
    assert all(math.isnan(value) for value in stats.paired_ratio_interval(0, 5, 0))     # second never fails
    assert all(math.isnan(value) for value in stats.paired_ratio_interval(0, 0, 5))     # first never fails
    ratio, low, high = stats.paired_ratio_interval(0, 30, 20)                             # never both
    assert ratio == pytest.approx(1.5) and low < 1.5 < high
    narrow = stats.paired_ratio_interval(50, 30, 10, confidence=0.5)
    wide = stats.paired_ratio_interval(50, 30, 10, confidence=0.99)
    assert wide[1] < narrow[1] < narrow[2] < wide[2]


def test_paired_ratio_interval_gets_narrower_when_the_decoders_fail_together():
    """Same two failure counts (80 and 60): the more shots they share, the better known the ratio."""
    independent_like = stats.paired_ratio_interval(0, 80, 60)
    mostly_shared = stats.paired_ratio_interval(55, 25, 5)
    assert independent_like[0] == pytest.approx(mostly_shared[0])
    assert mostly_shared[2] - mostly_shared[1] < independent_like[2] - independent_like[1]


def test_paired_ratio_interval_covers_a_known_ratio():
    rng = np.random.default_rng([20261113, 10, 1])
    shots, chances = 1_000_000, [0.002, 0.001, 0.0005]           # both, only first, only second
    truth = (0.002 + 0.001) / (0.002 + 0.0005)
    covered, scores = 0, []
    for _ in range(400):
        both, first, second, _ = rng.multinomial(shots, chances + [1 - sum(chances)])
        ratio, low, high = stats.paired_ratio_interval(int(both), int(first), int(second))
        covered += low <= truth <= high
        se = math.sqrt((first + second) / ((both + first) * (both + second)))
        scores.append((math.log(ratio) - math.log(truth)) / se)
    assert truth == pytest.approx(1.2)
    assert covered >= 366
    assert 0.88 < np.std(scores, ddof=1) < 1.12


# ---------------------------------------------------------------- G. sweep and verdict

POINTS = [("circuit", "z", 3, 3, 0.01, 3000, 101), ("dep", "z", 3, 3, 0.04, 3000, 102),
          ("twin", "z", 3, 2, 0.04, 2000, 103)]


def test_paired_sweep_equals_direct_calls():
    rows = threshold.paired_sweep(POINTS, num_workers=2)
    assert len(rows) == 3
    for point, row in zip(POINTS, rows):
        model, basis, distance, rounds, p, shots, seed = point
        circuit = surface.noise_model_circuit(model, distance, rounds, basis, p)
        direct = decoders.count_paired_failures(circuit, shots, seed,
                                                batch_size=threshold.batch_size(circuit.num_detectors))
        assert {name: row[name] for name in direct} == direct
        assert (row["model"], row["basis"], row["distance"], row["rounds"], row["p"], row["stim_seed"]) == point[:5] + (seed,)
        assert row["seconds"] >= 0
    assert [{k: v for k, v in row.items() if k != "seconds"} for row in threshold.paired_sweep(POINTS, num_workers=1)] \
        == [{k: v for k, v in row.items() if k != "seconds"} for row in rows]


def test_paired_sweep_on_the_circuit_model_reproduces_the_seeded_sweep():
    """Part C of the plan relies on this: same seeds, same shots, same plain counts as Phase 9's sampler."""
    old = threshold.seeded_sweep([("z", 3, 3, 0.01, 3000, 101), ("x", 5, 5, 0.008, 2000, 77)], num_workers=1)
    new = threshold.paired_sweep([("circuit", "z", 3, 3, 0.01, 3000, 101), ("circuit", "x", 5, 5, 0.008, 2000, 77)],
                                 num_workers=1)
    assert [row["plain"] for row in new] == [row["count"] for row in old]


def test_paired_sweep_with_a_checkpoint_file_keeps_finished_points(tmp_path):
    checkpoint = tmp_path / "paired.jsonl"
    first = threshold.paired_sweep(POINTS[:2], num_workers=2, checkpoint_path=checkpoint)
    lines = checkpoint.read_text().splitlines()
    assert len(lines) == 2
    # mark a finished point in the file: if it is sampled again, the mark is lost
    marked = [json.loads(line) for line in lines]
    for row in marked:
        row["plain"] = -5
    checkpoint.write_text("".join(json.dumps(row) + "\n" for row in marked))
    second = threshold.paired_sweep(POINTS, num_workers=2, checkpoint_path=checkpoint)
    assert [row["plain"] for row in second[:2]] == [-5, -5]
    assert second[2]["plain"] == threshold.paired_sweep(POINTS[2:], num_workers=1)[0]["plain"]
    assert len(checkpoint.read_text().splitlines()) == 3
    assert [row["correlated"] for row in second[:2]] == [row["correlated"] for row in first]


def test_sinter_task_can_ask_for_sinters_correlated_decoder():
    """Used for an independent check of our correlated counts at distances where no exact bound exists."""
    circuit = surface.memory_circuit(3, 3, "z", p=0.01)
    assert threshold.task(circuit).decoder == "pymatching"
    task = threshold.task(circuit, max_shots=20_000, decoder="pymatching-correlated", basis="z", distance=3,
                          rounds=3, p=0.01)
    assert task.decoder == "pymatching-correlated"
    assert str(task.detector_error_model) == str(circuit.detector_error_model(decompose_errors=True))
    row, = threshold.collect([task], num_workers=1)
    assert (row["decoder"], row["shots"]) == ("pymatching-correlated", 20_000)
    ours = decoders.count_stim_failures(circuit, 20_000, 9, correlated=True)
    # different shots, same decoder: the two counts must agree statistically (false alarm 1 in 10,000)
    assert stats.two_sample_p_value(row["count"], 20_000, ours, 20_000) > 1e-4


def test_paired_verdict():
    limit = 0.01
    assert stats.paired_p_value(30, 5) < limit
    assert experiment.paired_verdict(30, 5, limit) == "supported"          # the second decoder fails less
    assert experiment.paired_verdict(5, 30, limit) == "contradicted"
    assert stats.paired_p_value(12, 8) > limit
    assert experiment.paired_verdict(12, 8, limit) == "undecided"
    assert experiment.paired_verdict(0, 0, limit) == "undecided"
    assert experiment.paired_verdict(30, 5, 1e-9) == "undecided"           # a stricter limit
