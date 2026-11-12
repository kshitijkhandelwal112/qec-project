"""Phase 8 tests: decoders for the surface code at code capacity (library: src/qec/decoders.py).

A CSS code lets us treat the two kinds of error apart. X errors are seen only
by the Z checks and can only flip logical Z; Z errors are seen only by the X
checks. So "decode the X errors" is a problem with three ingredients
(decoders.Problem): which qubits each check looks at, and the row or column
whose parity says whether what is left over is a logical error.

Verification plan (written before the implementation existed)
-------------------------------------------------------------
Distance 3, qubits numbered row by row:   0 1 2      Z checks: {0,1,3,4} {2,5} {3,6} {4,5,7,8}
                                          3 4 5      X checks: {0,1} {1,2,4,5} {3,4,6,7} {7,8}
                                          6 7 8      logical Z = {0,1,2}, logical X = {0,3,6}

A. Counting that holds for ANY decoder that depends only on the syndrome.
   All 2^9 X-patterns fall into 2^4 syndromes with 32 patterns each; half of the
   32 differ from the decoder's correction by a logical X. So exactly 256 of
   the 512 patterns fail. X on all nine qubits is itself a logical X, so a
   pattern fails exactly when its complement succeeds: N_w + N_(9-w) = C(9, w).
   For all 4^9 Pauli errors: 2^8 syndromes, four logical classes each, one
   right, so 3/4 of 262,144 = 196,608 patterns fail.
B. Minimum-weight decoding of one letter, by hand.
   Lightest correction: weight 0 for 1 syndrome, 1 for 7, 2 for the other 8
   (qubits 0, 1 share a syndrome, and so do 7, 8; the eight remaining syndromes
   are each reached by a pair). Distance 5: 21 syndromes of weight 1.
   The eight weight-3 logical X operators are
       {0,4,7} {0,4,8} {1,4,7} {1,4,8} {2,5,7} {2,5,8} {0,3,6} {1,3,6}.
   Two qubits of one of them look like the third alone, so a minimum-weight
   decoder fails on exactly the 18 pairs contained in them: N_2 = 18. Likewise
   for Z errors, with {2,3,4} {3,4,5} {2,4,6} {4,5,6} {0,1,2} {0,1,5} {3,7,8} {6,7,8}.
   The two sets of 18 pairs are disjoint and together are all 36 pairs.
C. No ties that matter. Every X check has even weight and a column has odd
   weight d, so every logical X operator has odd weight. Two corrections of the
   same weight for the same syndrome differ by an even-weight operator, hence by
   a product of checks. So all minimum-weight decoders act identically:
   MWPM (PyMatching) must equal the lookup on EVERY syndrome, for d = 3 (16
   syndromes per letter) and d = 5 (4096).
D. Pauli errors with X and Z decoded separately. A pair of qubits carries 9
   letter combinations: XX, XY, YX fail if the pair is one of the 18 X pairs,
   ZZ, ZY, YZ if it is one of the 18 Z pairs, YY in both cases, XZ and ZX never.
   Every pair is in exactly one set, so N_2 = 36 * (3 + 1) = 144.
   Earlier hand results now checked by code: separate decoding fails on 144
   weight-2 errors of the Shor code and 147 of the Steane code.
E. The full lookup of Phase 4 (lightest Pauli error, Y counted once) on X-only
   errors must act like the X lookup: a lighter or equal mixed alternative would
   need a logical Z of weight <= 2 inside the support.
F. Union-find (our own): returns a valid correction for every syndrome, corrects
   every error of weight <= (d-1)/2 for d = 3, 5, 7, and has N_2 >= 18.
G. Stim's route. One round with only data depolarizing p is code-capacity noise
   with flip probability q = 2p/3. Qubits 0 and 1 have the same effect (one
   detector and the observable), so do 7 and 8: Stim should list 7 error
   mechanisms, five with probability q and two with 2q(1-q), two of them
   flipping the observable. PyMatching built from that list uses weights
   log((1-P)/P), so the doubled edges are cheaper. For d = 3 it can prefer two
   doubled edges to one single edge only when 2*w(2q(1-q)) < w(q), which needs
   q > 0.228 (p > 0.34): equal to the lookup for p <= 0.3, different at p = 0.36.
H. Sampled failure counts agree with the exact rates (plus a negative control).
"""

import itertools
import math
import types

import numpy as np
import pytest

from qec import codes, decoders, noise, stats, surface

X_PAIRS = [{0, 4}, {1, 4}, {4, 7}, {4, 8}, {0, 7}, {0, 8}, {1, 7}, {1, 8}, {2, 5}, {2, 7}, {5, 7}, {2, 8}, {5, 8},
           {3, 6}, {0, 3}, {0, 6}, {1, 3}, {1, 6}]
Z_PAIRS = [{3, 4}, {4, 6}, {2, 4}, {4, 5}, {2, 3}, {3, 5}, {2, 6}, {5, 6}, {0, 1}, {0, 2}, {1, 2}, {0, 5}, {1, 5},
           {7, 8}, {3, 7}, {3, 8}, {6, 7}, {6, 8}]
X_TRIPLES = [{0, 4, 7}, {0, 4, 8}, {1, 4, 7}, {1, 4, 8}, {2, 5, 7}, {2, 5, 8}, {0, 3, 6}, {1, 3, 6}]
Z_TRIPLES = [{2, 3, 4}, {3, 4, 5}, {2, 4, 6}, {4, 5, 6}, {0, 1, 2}, {0, 1, 5}, {3, 7, 8}, {6, 7, 8}]

_CACHE = {}


def problem(distance, letter):
    return decoders.surface_problems(distance)["XZ".index(letter)]


def decoder(kind, distance, letter):
    """Decoders are built once per test session (the distance-5 lookup takes a moment)."""
    key = (kind, distance, letter)
    if key not in _CACHE:
        make = {"lookup": decoders.LookupDecoder, "mwpm": decoders.MatchingDecoder, "uf": decoders.UnionFindDecoder}
        _CACHE[key] = make[kind](problem(distance, letter))
    return _CACHE[key]


def all_syndromes(m):
    return decoders.all_patterns(m)


def pattern(n, qubits):
    row = np.zeros(n, dtype=np.uint8)
    row[list(qubits)] = 1
    return row


def patterns_up_to_weight(n, weight):
    rows = [pattern(n, subset) for w in range(weight + 1) for subset in itertools.combinations(range(n), w)]
    return np.array(rows, dtype=np.uint8)


# ---------------------------------------------------------------- problems

def test_surface_problems_distance_three_by_hand():
    x_errors, z_errors = decoders.surface_problems(3)
    assert x_errors.checks.tolist() == [[1, 1, 0, 1, 1, 0, 0, 0, 0], [0, 0, 1, 0, 0, 1, 0, 0, 0],
                                        [0, 0, 0, 1, 0, 0, 1, 0, 0], [0, 0, 0, 0, 1, 1, 0, 1, 1]]
    assert x_errors.logical.tolist() == [1, 1, 1, 0, 0, 0, 0, 0, 0]
    assert z_errors.checks.tolist() == [[1, 1, 0, 0, 0, 0, 0, 0, 0], [0, 1, 1, 0, 1, 1, 0, 0, 0],
                                        [0, 0, 0, 1, 1, 0, 1, 1, 0], [0, 0, 0, 0, 0, 0, 0, 1, 1]]
    assert z_errors.logical.tolist() == [1, 0, 0, 1, 0, 0, 1, 0, 0]
    assert (x_errors.n, x_errors.m, z_errors.n, z_errors.m) == (9, 4, 9, 4)


def test_problem_syndromes_and_logical_flips_by_hand():
    x_errors = problem(3, "X")
    errors = np.array([pattern(9, [4]), pattern(9, [0]), pattern(9, [0, 4, 7]), pattern(9, [0, 1])])
    assert x_errors.syndromes(errors).tolist() == [[1, 0, 0, 1], [1, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
    assert x_errors.logical_flips(errors).tolist() == [0, 1, 1, 0]       # {0,4,7} is a logical X, {0,1} a check
    assert x_errors.syndrome_index(np.array([[1, 0, 0, 1], [0, 0, 0, 1]])).tolist() == [9, 1]


def test_code_problems_for_the_earlier_codes():
    x_errors, z_errors = decoders.code_problems(codes.shor_code())
    assert x_errors.checks.shape == (6, 9) and z_errors.checks.shape == (2, 9)
    assert x_errors.logical.tolist() == [1, 0, 0, 1, 0, 0, 1, 0, 0]      # the Z-type logical, "ZIIZIIZII"
    assert z_errors.logical.tolist() == [1, 1, 1, 0, 0, 0, 0, 0, 0]      # the X-type logical, "XXXIIIIII"
    x_errors, z_errors = decoders.code_problems(codes.steane_code())
    assert x_errors.checks.shape == z_errors.checks.shape == (3, 7)
    assert (x_errors.checks == z_errors.checks).all()
    not_css = types.SimpleNamespace(name="fake", n=2, stabilizers=["XZ"], logical_x="XI", logical_z="ZI")
    with pytest.raises(ValueError):
        decoders.code_problems(not_css)
    mixed_logical = types.SimpleNamespace(name="fake", n=2, stabilizers=["ZZ"], logical_x="XX", logical_z="YI")
    with pytest.raises(ValueError):
        decoders.code_problems(mixed_logical)


def test_code_problems_agree_with_surface_problems():
    from_code = decoders.code_problems(surface.stabilizer_code(3))
    direct = decoders.surface_problems(3)
    for a, b in zip(from_code, direct):
        assert (a.checks == b.checks).all() and (a.logical == b.logical).all()


def test_all_patterns():
    assert decoders.all_patterns(2).tolist() == [[0, 0], [0, 1], [1, 0], [1, 1]]
    assert decoders.all_patterns(9).shape == (512, 9)


# ---------------------------------------------------------------- lookup decoder

def test_lookup_table_distance_three_by_hand():
    lookup = decoder("lookup", 3, "X")
    syndromes = np.array([[0, 0, 0, 0], [1, 0, 0, 0], [0, 1, 0, 0], [1, 0, 1, 0], [1, 0, 0, 1], [0, 1, 0, 1],
                          [0, 0, 1, 0], [0, 0, 0, 1]])
    expected = [[], [0], [2], [3], [4], [5], [6], [7]]      # qubit 0 stands for {0, 1}, qubit 7 for {7, 8}
    assert lookup.decode(syndromes).tolist() == [pattern(9, qubits).tolist() for qubits in expected]
    assert lookup.decode(np.array([0, 1, 0, 1])).tolist() == [pattern(9, [5]).tolist()]   # one syndrome also works


@pytest.mark.parametrize("letter", ["X", "Z"])
def test_lightest_correction_weights(letter):
    assert np.bincount(decoder("lookup", 3, letter).min_weight).tolist() == [1, 7, 8]
    by_weight = np.bincount(decoder("lookup", 5, letter).min_weight)
    assert by_weight[0] == 1 and by_weight[1] == 21 and by_weight.sum() == 4096


@pytest.mark.parametrize("letter", ["X", "Z"])
@pytest.mark.parametrize("d", [3, 5])
def test_lookup_corrections_are_valid_and_lightest(d, letter):
    task, lookup = problem(d, letter), decoder("lookup", d, letter)
    syndromes = all_syndromes(task.m)
    corrections = lookup.decode(syndromes)
    assert (task.syndromes(corrections) == syndromes).all()
    assert (corrections.sum(axis=1) == lookup.min_weight).all()
    if d == 3:      # nothing lighter exists: check against every one of the 512 patterns
        everything = decoders.all_patterns(9)
        index = task.syndrome_index(task.syndromes(everything))
        lightest = np.full(16, 99)
        np.minimum.at(lightest, index, everything.sum(axis=1))
        assert (lightest == lookup.min_weight).all()


@pytest.mark.parametrize("letter", ["X", "Z"])
@pytest.mark.parametrize("d", [3, 5])
def test_no_syndrome_has_lightest_corrections_of_both_logical_classes(d, letter):
    assert not decoder("lookup", d, letter).ambiguous.any()


def test_ambiguous_ties_are_reported_when_they_exist():
    # Four qubits in a ring with two checks {0,1} and {2,3}, logical = {0,2}: the syndrome (1,1)
    # has the lightest corrections {0,2} (flips the logical twice: 0) and {0,3} (flips it once).
    ring = decoders.Problem("ring", np.array([[1, 1, 0, 0], [0, 0, 1, 1]], dtype=np.uint8),
                            np.array([1, 0, 1, 0], dtype=np.uint8))
    lookup = decoders.LookupDecoder(ring)
    assert lookup.min_weight.tolist() == [0, 1, 1, 2]
    assert lookup.ambiguous.tolist() == [False, True, True, True]


def test_lookup_rejects_dependent_checks():
    dependent = decoders.Problem("dependent", np.array([[1, 1, 0], [1, 1, 0]], dtype=np.uint8),
                                 np.array([1, 0, 0], dtype=np.uint8))
    with pytest.raises(ValueError):
        decoders.LookupDecoder(dependent)


# ---------------------------------------------------------------- exact failure counts, one letter

@pytest.mark.parametrize("kind", ["lookup", "mwpm", "uf"])
@pytest.mark.parametrize("letter", ["X", "Z"])
def test_counts_that_hold_for_any_decoder(kind, letter):
    counts = decoders.failing_counts(problem(3, letter), decoder(kind, 3, letter))
    assert len(counts) == 10 and sum(counts) == 256
    assert all(counts[w] + counts[9 - w] == math.comb(9, w) for w in range(10))


@pytest.mark.parametrize("kind", ["lookup", "mwpm"])
@pytest.mark.parametrize("letter,pairs,triples", [("X", X_PAIRS, X_TRIPLES), ("Z", Z_PAIRS, Z_TRIPLES)])
def test_minimum_weight_decoders_fail_on_exactly_the_hand_derived_pairs(kind, letter, pairs, triples):
    task, chosen = problem(3, letter), decoder(kind, 3, letter)
    counts = decoders.failing_counts(task, chosen)
    assert counts[:3] == [0, 0, 18] and counts[7:] == [18, 9, 1]
    failing = [set(pair) for pair in itertools.combinations(range(9), 2)
               if decoders.failures(task, chosen, pattern(9, pair))[0]]
    assert sorted(map(sorted, failing)) == sorted(map(sorted, pairs))
    # the weight-3 logical operators themselves: no syndrome, flip the logical
    light_logicals = [set(t) for t in itertools.combinations(range(9), 3)
                      if not task.syndromes(pattern(9, t)).any() and task.logical_flips(pattern(9, t))[()] == 1]
    assert sorted(map(sorted, light_logicals)) == sorted(map(sorted, triples))


def test_the_two_sets_of_failing_pairs_split_all_pairs():
    assert len(X_PAIRS) == len(Z_PAIRS) == 18
    everything = [set(pair) for pair in itertools.combinations(range(9), 2)]
    assert all((pair in X_PAIRS) != (pair in Z_PAIRS) for pair in everything)


def test_exact_counts_for_bit_flip_noise_are_pinned():
    # N_0 .. N_2 and N_7 .. N_9 are hand-derived (plan, parts A and B). N_3 .. N_6 were
    # produced by the enumeration on 2026-11-12 and are pinned so that a change is noticed.
    for letter in "XZ":
        assert decoders.failing_counts(problem(3, letter), decoder("lookup", 3, letter)) == LOOKUP_COUNTS
        assert decoders.failing_counts(problem(3, letter), decoder("mwpm", 3, letter)) == LOOKUP_COUNTS


LOOKUP_COUNTS = [0, 0, 18, 56, 57, 69, 28, 18, 9, 1]
UNION_FIND_COUNTS = {"X": [0, 0, 21, 49, 63, 63, 35, 15, 9, 1], "Z": [0, 0, 18, 56, 57, 69, 28, 18, 9, 1]}
# Distance 5 (both letters give the same list for the lookup and for MWPM).
LOOKUP_COUNTS_D5 = [0, 0, 0, 292, 4333, 25814, 88170, 254740, 539644, 1042924, 1591492, 2240902, 2549751, 2650549,
                    2216498, 1677268, 1000051, 541931, 225960, 88930, 27316, 8317, 2008, 300, 25, 1]
UNION_FIND_COUNTS_D5 = {
    "X": [0, 0, 0, 473, 5103, 25562, 90331, 246886, 545002, 1029650, 1610374, 2233522, 2567729, 2632571, 2223878,
          1658386, 1013325, 536573, 233814, 86769, 27568, 7547, 1827, 300, 25, 1],
    "Z": [0, 0, 0, 452, 5082, 25538, 90388, 246884, 545763, 1027747, 1614144, 2227036, 2575206, 2625094, 2230364,
          1654616, 1015228, 535812, 233816, 86712, 27592, 7568, 1848, 300, 25, 1],
}


def test_union_find_counts_are_pinned():
    # Produced by the enumeration on 2026-11-12; they describe this implementation, not union-find in general.
    for letter in "XZ":
        assert decoders.failing_counts(problem(3, letter), decoder("uf", 3, letter)) == UNION_FIND_COUNTS[letter]
        assert decoders.failing_counts(problem(5, letter), decoder("uf", 5, letter)) == UNION_FIND_COUNTS_D5[letter]


@pytest.mark.parametrize("kind", ["lookup", "uf"])
def test_failing_counts_equal_a_direct_listing_of_all_patterns(kind):
    for letter in "XZ":
        task, chosen = problem(3, letter), decoder(kind, 3, letter)
        everything = decoders.all_patterns(9)
        failed = decoders.failures(task, chosen, everything)
        direct = np.bincount(everything.sum(axis=1)[failed], minlength=10).tolist()
        assert decoders.failing_counts(task, chosen) == direct


def test_class_weights_by_hand():
    # Two qubits, one check on both, logical = qubit 0.
    #   00: syndrome 0, parity 0, weight 0      01: syndrome 1, parity 0, weight 1
    #   10: syndrome 1, parity 1, weight 1      11: syndrome 0, parity 1, weight 2
    tiny = decoders.Problem("tiny", np.array([[1, 1]], dtype=np.uint8), np.array([1, 0], dtype=np.uint8))
    expected = [[[1, 0, 0], [0, 0, 1]], [[0, 1, 0], [0, 1, 0]]]
    assert decoders.class_weights(tiny).tolist() == expected
    assert decoders.class_weights(tiny, block_bits=1).tolist() == expected      # counted in two blocks
    table = decoders.class_weights(problem(3, "X"), block_bits=4)
    assert table.shape == (16, 2, 10) and table.sum() == 512
    assert (table.sum(axis=(1, 2)) == 32).all()                                  # 32 patterns per syndrome


@pytest.mark.parametrize("letter", ["X", "Z"])
def test_distance_five_counts(letter):
    task = problem(5, letter)
    # Independent count of N_3: a weight-3 error fails exactly when it is three qubits of a
    # weight-5 logical operator (the other two then look the same and are lighter).
    subsets = np.array(list(itertools.combinations(range(25), 5)))
    logicals = subsets[~task.syndromes(np.array([pattern(25, s) for s in subsets])).any(axis=1)
                       & (task.logical[subsets].sum(axis=1) % 2 == 1)]
    triples = {triple for row in logicals for triple in itertools.combinations(row.tolist(), 3)}
    assert len(logicals) == 52                      # produced by this listing, not derived by hand
    for kind in ("lookup", "mwpm"):
        counts = decoders.failing_counts(task, decoder(kind, 5, letter))
        assert counts[:4] == [0, 0, 0, len(triples)] == [0, 0, 0, 292]
        assert sum(counts) == 2**24
        assert all(counts[w] + counts[25 - w] == math.comb(25, w) for w in range(26))
        assert counts == LOOKUP_COUNTS_D5
    union_find = decoders.failing_counts(task, decoder("uf", 5, letter))
    assert union_find[:3] == [0, 0, 0] and union_find[3] >= len(triples) and sum(union_find) == 2**24


def test_rate_from_counts_and_break_even():
    assert decoders.rate_from_counts([0, 0, 3, 1], 0.1, 0.9) == pytest.approx(3 * 0.01 * 0.9 + 0.001, abs=1e-15)
    assert decoders.rate_from_counts([0, 0, 3, 1], 0.0, 1.0) == 0.0
    # 3-qubit majority vote: 3p^2(1-p) + p^3 = p at p = 1/2 (the search range must contain the crossing)
    majority = lambda p: decoders.rate_from_counts([0, 0, 3, 1], p, 1 - p)
    assert decoders.break_even(majority, high=0.9) == pytest.approx(0.5)
    with pytest.raises(ValueError):
        decoders.break_even(lambda p: 2 * p)


# ---------------------------------------------------------------- MWPM against the lookup

@pytest.mark.parametrize("letter", ["X", "Z"])
@pytest.mark.parametrize("d", [3, 5])
def test_mwpm_equals_the_lookup_on_every_syndrome(d, letter):
    task = problem(d, letter)
    syndromes = all_syndromes(task.m)
    ours = decoder("lookup", d, letter).decode(syndromes)
    theirs = decoder("mwpm", d, letter).decode(syndromes)
    assert theirs.shape == ours.shape
    assert (task.syndromes(theirs) == syndromes).all()                       # a valid correction
    assert (theirs.sum(axis=1) == ours.sum(axis=1)).all()                    # of the lowest weight
    assert (task.logical_flips(theirs) == task.logical_flips(ours)).all()    # with the same logical effect


@pytest.mark.parametrize("kind", ["mwpm", "uf"])
@pytest.mark.parametrize("d,letters", [(3, "XZ"), (5, "XZ"), (7, "X")])
def test_every_error_of_weight_up_to_half_the_distance_is_corrected(kind, d, letters):
    for letter in letters:
        task = problem(d, letter)
        errors = patterns_up_to_weight(task.n, (d - 1) // 2)
        assert not decoders.failures(task, decoder(kind, d, letter), errors).any()


@pytest.mark.parametrize("d", [3, 5])
def test_lookup_corrects_every_error_of_weight_up_to_half_the_distance(d):
    for letter in "XZ":
        task = problem(d, letter)
        assert not decoders.failures(task, decoder("lookup", d, letter),
                                     patterns_up_to_weight(task.n, (d - 1) // 2)).any()


def test_mwpm_distance_seven_gives_valid_corrections():
    task = problem(7, "Z")
    errors = (np.random.default_rng([20261112, 8, 0]).random((3000, task.n)) < 0.08).astype(np.uint8)
    syndromes = task.syndromes(errors)
    corrections = decoder("mwpm", 7, "Z").decode(syndromes)
    assert (task.syndromes(corrections) == syndromes).all()
    assert (corrections.sum(axis=1) <= errors.sum(axis=1)).all()             # never heavier than the true error


def test_graph_decoders_reject_a_qubit_in_three_checks():
    steane_x, _ = decoders.code_problems(codes.steane_code())
    with pytest.raises(ValueError):
        decoders.MatchingDecoder(steane_x)
    with pytest.raises(ValueError):
        decoders.UnionFindDecoder(steane_x)


def test_failures_refuses_a_correction_that_does_not_explain_the_syndrome():
    class Lazy:
        def decode(self, syndromes):
            return np.zeros((len(syndromes), 9), dtype=np.uint8)

    task = problem(3, "X")
    assert not decoders.failures(task, Lazy(), np.zeros((1, 9), dtype=np.uint8)).any()
    with pytest.raises(ValueError):
        decoders.failures(task, Lazy(), pattern(9, [4]))


# ---------------------------------------------------------------- union-find

@pytest.mark.parametrize("letter", ["X", "Z"])
@pytest.mark.parametrize("d", [3, 5])
def test_union_find_gives_a_valid_correction_for_every_syndrome(d, letter):
    task = problem(d, letter)
    syndromes = all_syndromes(task.m)
    corrections = decoder("uf", d, letter).decode(syndromes)
    assert (task.syndromes(corrections) == syndromes).all()
    assert (corrections.sum(axis=1) >= decoder("lookup", d, letter).min_weight).all()


def test_union_find_by_hand():
    uf = decoder("uf", 3, "X")
    # One error in the middle: the two clusters meet on the shared qubit after one step.
    assert uf.decode(np.array([1, 0, 0, 1])).tolist() == [pattern(9, [4]).tolist()]
    # A lone defect on check {0,1,3,4} grows two steps, reaches the edge, and is matched to it
    # through qubit 0 or 1 (both differ from each other by the X check {0,1}).
    lone = uf.decode(np.array([1, 0, 0, 0]))[0]
    assert lone.sum() == 1 and lone[[0, 1]].sum() == 1
    assert uf.decode(np.array([0, 0, 0, 0])).tolist() == [[0] * 9]


def test_union_find_is_not_always_lightest_an_example():
    # Three fired checks: {0,1,3,4}, {3,6} and {4,5,7,8}. Two errors explain them (qubits 3 and 7,
    # or 4 and 6). Our union-find merges all three into one cluster, which then reaches the
    # boundary; peeling returns three qubits, and the result differs from the lightest
    # correction by the logical operator {0,4,7}. (Observed on 2026-11-12, then pinned.)
    task = problem(3, "X")
    syndrome = np.array([1, 0, 1, 1])
    lightest = decoder("lookup", 3, "X").decode(syndrome)[0]
    matched = decoder("mwpm", 3, "X").decode(syndrome)[0]
    grown = decoder("uf", 3, "X").decode(syndrome)[0]
    assert np.flatnonzero(lightest).tolist() == [3, 7] and np.flatnonzero(matched).tolist() == [4, 6]
    assert np.flatnonzero(grown).tolist() == [0, 3, 4]
    assert task.logical_flips(lightest) == task.logical_flips(matched) != task.logical_flips(grown)
    # Different corrections, same effect: {3,7} and {4,6} differ by the X check {3,4,6,7}.
    z_task = problem(3, "Z")
    assert (lightest ^ matched).tolist() == z_task.checks[2].tolist()


def test_break_even_points_are_pinned():
    # p below which the encoded qubit fails less often than a bare one; computed 2026-11-12.
    x3, z3 = decoders.surface_problems(3)
    x5, _ = decoders.surface_problems(5)

    def bit_flip(task, kind, d):
        counts = decoders.failing_counts(task, decoder(kind, d, "X"))
        return decoders.break_even(lambda p: decoders.rate_from_counts(counts, p, 1 - p), high=0.4)

    def depolarizing(counts):
        return decoders.break_even(lambda p: decoders.rate_from_counts(counts, p / 3, 1 - p))

    assert bit_flip(x3, "lookup", 3) == pytest.approx(0.07528, abs=1e-5)
    assert bit_flip(x3, "uf", 3) == pytest.approx(0.06460, abs=1e-5)
    assert bit_flip(x5, "lookup", 5) == pytest.approx(0.08262, abs=1e-5)
    assert bit_flip(x5, "uf", 5) == pytest.approx(0.06764, abs=1e-5)
    assert depolarizing(FULL_LOOKUP_COUNTS) == pytest.approx(0.08985, abs=1e-5)
    assert depolarizing(SEPARATE_COUNTS) == pytest.approx(0.08278, abs=1e-5)
    assert depolarizing(UNION_FIND_PAULI_COUNTS) == pytest.approx(0.07771, abs=1e-5)


def test_union_find_handles_no_shots_and_repeated_syndromes():
    uf = decoder("uf", 3, "X")
    assert uf.decode(np.zeros((0, 4), dtype=np.uint8)).shape == (0, 9)
    repeated = np.array([[1, 0, 0, 1], [0, 0, 0, 0], [1, 0, 0, 1]])
    assert uf.decode(repeated).tolist() == [pattern(9, [4]).tolist(), [0] * 9, pattern(9, [4]).tolist()]


def test_union_find_distance_seven_gives_valid_corrections():
    task = problem(7, "X")
    errors = (np.random.default_rng([20261112, 8, 1]).random((300, task.n)) < 0.08).astype(np.uint8)
    syndromes = task.syndromes(errors)
    assert (task.syndromes(decoder("uf", 7, "X").decode(syndromes)) == syndromes).all()


def test_union_find_fails_on_at_least_the_eighteen_pairs():
    for letter in "XZ":
        counts = decoders.failing_counts(problem(3, letter), decoder("uf", 3, letter))
        assert counts[:2] == [0, 0] and counts[2] >= 18


# ---------------------------------------------------------------- Pauli errors: X and Z decoded separately

def separate(kind, distance=3):
    return decoder(kind, distance, "X"), decoder(kind, distance, "Z")


def codes_of(label):
    return np.array([noise.LETTERS.index(letter) for letter in label], dtype=np.uint8)


@pytest.mark.parametrize("kind", ["lookup", "mwpm", "uf"])
def test_separate_decoding_corrects_every_single_qubit_pauli(kind):
    x_errors, z_errors = decoders.surface_problems(3)
    singles = np.array([codes_of("I" * q + letter + "I" * (8 - q)) for q in range(9) for letter in "XYZ"])
    assert not decoders.pauli_failures(x_errors, z_errors, *separate(kind), singles).any()


def test_pauli_failures_by_hand():
    x_errors, z_errors = decoders.surface_problems(3)
    examples = {
        "XIIIXIIII": True,     # X pair {0,4} looks like X on 7: logical X
        "XIIIZIIII": False,    # one X and one Z: each letter sees a single error
        "YIIIYIIII": True,     # its X part is the pair {0,4}
        "IIIZZIIII": True,     # Z pair {3,4} looks like Z on 2 (or 5): logical Z
        "IIIXZIIII": False,
        "XXIIIIIII": False,    # an X check
        "XIIXIIXII": True,     # logical X itself: no syndrome, nothing to correct
    }
    labels = list(examples)
    result = decoders.pauli_failures(x_errors, z_errors, *separate("lookup"), np.array([codes_of(l) for l in labels]))
    assert dict(zip(labels, result.tolist())) == examples


@pytest.mark.parametrize("kind", ["lookup", "mwpm"])
def test_separate_decoding_fails_on_144_weight_two_paulis(kind):
    x_errors, z_errors = decoders.surface_problems(3)
    counts = decoders.pauli_failing_counts(x_errors, z_errors, *separate(kind))
    assert counts[:3] == [0, 0, 144]
    assert sum(counts) == 196_608


def test_separate_decoding_of_the_shor_and_steane_codes():
    # Hand results from Phases 4 and 5 (listed as "hand-derived only" until now).
    for code, weight_two, total in ((codes.shor_code(), 144, 196_608), (codes.steane_code(), 147, 12_288)):
        x_errors, z_errors = decoders.code_problems(code)
        counts = decoders.pauli_failing_counts(x_errors, z_errors, decoders.LookupDecoder(x_errors),
                                               decoders.LookupDecoder(z_errors))
        assert counts[:3] == [0, 0, weight_two]
        assert sum(counts) == total


def test_exact_counts_for_depolarizing_noise_are_pinned():
    # N_0 .. N_2 of separate decoding are hand-derived; everything else was produced by the
    # enumeration on 2026-11-12 and is pinned so that a change is noticed.
    x_errors, z_errors = decoders.surface_problems(3)
    assert decoders.pauli_failing_counts(x_errors, z_errors, *separate("lookup")) == SEPARATE_COUNTS
    assert decoders.pauli_failing_counts(x_errors, z_errors, *separate("mwpm")) == SEPARATE_COUNTS
    assert surface.stabilizer_code(3).count_failing_patterns_by_weight() == FULL_LOOKUP_COUNTS
    assert FULL_LOOKUP_COUNTS[2] < SEPARATE_COUNTS[2]        # counting Y once helps at the leading order


SEPARATE_COUNTS = [0, 0, 144, 1576, 7704, 23424, 46656, 58152, 43416, 15536]
FULL_LOOKUP_COUNTS = [0, 0, 132, 1592, 7692, 23424, 46716, 58104, 43380, 15568]
UNION_FIND_PAULI_COUNTS = [0, 0, 153, 1581, 7713, 23373, 46611, 58239, 43443, 15495]


def test_union_find_pauli_counts():
    x_errors, z_errors = decoders.surface_problems(3)
    counts = decoders.pauli_failing_counts(x_errors, z_errors, *separate("uf"))
    # 3 * 21 (X pairs) + 3 * 18 (Z pairs) + 36 (YY on any pair) = 153
    assert counts[:3] == [0, 0, 153] and sum(counts) == 196_608
    assert counts == UNION_FIND_PAULI_COUNTS


# ---------------------------------------------------------------- the full lookup of Phase 4 on the surface code

def test_surface_code_as_a_stabilizer_code():
    code = surface.stabilizer_code(3)
    assert code.n == 9 and len(code.stabilizers) == 8
    assert code.stabilizers[0] == "XXIIIIIII" and code.stabilizers[4] == "ZZIZZIIII"
    assert (code.logical_x, code.logical_z) == ("XIIXIIXII", "ZZZIIIIII")
    for qubit in range(9):
        for letter in "XYZ":
            assert not code.is_logical_error("I" * qubit + letter + "I" * (8 - qubit))
    counts = code.count_failing_patterns_by_weight()
    assert counts[:2] == [0, 0] and sum(counts) == 196_608
    with pytest.raises(ValueError):
        surface.stabilizer_code(5)


def test_full_lookup_acts_like_the_letter_lookup_on_one_letter_errors():
    code = surface.stabilizer_code(3)
    everything = decoders.all_patterns(9)
    for letter, code_number in (("X", 1), ("Z", 3)):
        expected = decoders.failures(problem(3, letter), decoder("lookup", 3, letter), everything)
        assert (code.failures(everything * code_number).astype(bool) == expected).all()


# ---------------------------------------------------------------- Stim's route: circuit -> error list -> PyMatching

def code_capacity_circuit(distance, basis, p):
    return surface.memory_circuit(distance, 1, basis=basis, before_round_data_depolarization=p)


def detectors_for(circuit, check_coordinates, syndromes):
    """Detection events of the first time slice set to `syndromes` (columns in our check order)."""
    slot = {(x, y): index for index, (x, y, t) in enumerate(surface.detector_table(circuit)) if t == 0}
    events = np.zeros((len(syndromes), circuit.num_detectors), dtype=bool)
    for column, coordinate in enumerate(check_coordinates):
        events[:, slot[coordinate]] = syndromes[:, column]
    return events


def test_stims_error_list_for_code_capacity_noise():
    p = 0.03
    q = 2 * p / 3
    model = code_capacity_circuit(3, "z", p).detector_error_model(decompose_errors=True)
    found = []
    for instruction in model.flattened():
        if instruction.type == "error":
            targets = instruction.targets_copy()
            found.append((instruction.args_copy()[0],
                          sum(target.is_relative_detector_id() for target in targets),
                          sum(target.is_logical_observable_id() for target in targets)))
    assert len(found) == 7
    assert sorted(chance for chance, _, _ in found) == pytest.approx([q] * 5 + [2 * q * (1 - q)] * 2, abs=1e-12)
    assert all(1 <= detectors <= 2 for _, detectors, _ in found)
    assert sum(observables for _, _, observables in found) == 2


@pytest.mark.parametrize("basis,letter", [("z", "X"), ("x", "Z")])
@pytest.mark.parametrize("p", [0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3])
def test_matching_built_from_stim_equals_the_lookup_distance_three(p, basis, letter):
    layout = surface.rotated_layout(3)
    task = problem(3, letter)
    circuit = code_capacity_circuit(3, basis, p)
    syndromes = all_syndromes(4)
    events = detectors_for(circuit, layout.z_checks if letter == "X" else layout.x_checks, syndromes)
    predicted = decoders.stim_matching(circuit).decode_batch(events)[:, 0]
    assert (predicted == task.logical_flips(decoder("lookup", 3, letter).decode(syndromes))).all()


def test_matching_built_from_stim_differs_from_the_lookup_at_very_strong_noise():
    # Predicted in the plan (part G): above p = 0.34 two doubled edges are cheaper than one single edge.
    layout = surface.rotated_layout(3)
    task = problem(3, "X")
    circuit = code_capacity_circuit(3, "z", 0.36)
    syndromes = all_syndromes(4)
    predicted = decoders.stim_matching(circuit).decode_batch(detectors_for(circuit, layout.z_checks, syndromes))[:, 0]
    differs = predicted != task.logical_flips(decoder("lookup", 3, "X").decode(syndromes))
    assert differs[task.syndrome_index(np.array([1, 0, 0, 1]))]              # the syndrome of the middle qubit
    assert differs.any()


def test_matching_built_from_stim_equals_the_lookup_distance_five():
    layout = surface.rotated_layout(5)
    task = problem(5, "X")
    circuit = code_capacity_circuit(5, "z", 0.01)
    syndromes = all_syndromes(12)
    predicted = decoders.stim_matching(circuit).decode_batch(detectors_for(circuit, layout.z_checks, syndromes))[:, 0]
    assert (predicted == task.logical_flips(decoder("lookup", 5, "X").decode(syndromes))).all()


def test_count_stim_failures_matches_the_exact_rate():
    p, shots = 0.06, 400_000
    q = 2 * p / 3
    exact = decoders.rate_from_counts(decoders.failing_counts(problem(3, "X"), decoder("lookup", 3, "X")), q, 1 - q)
    failures = decoders.count_stim_failures(code_capacity_circuit(3, "z", p), shots, seed=20261112)
    assert stats.binomial_two_sided_p_value(failures, shots, exact) > 0.001
    assert decoders.count_stim_failures(code_capacity_circuit(3, "z", p), shots, seed=20261112) == failures
    # Negative control: the rate for flip probability p instead of 2p/3 is rejected.
    wrong = decoders.rate_from_counts(decoders.failing_counts(problem(3, "X"), decoder("lookup", 3, "X")), p, 1 - p)
    assert stats.binomial_two_sided_p_value(failures, shots, wrong) < 1e-6
    # A noiseless circuit never fails, in several batches.
    assert decoders.count_stim_failures(surface.memory_circuit(3, 1), 2500, seed=1, batch_size=1000) == 0


# ---------------------------------------------------------------- sampled errors

@pytest.mark.parametrize("kind", ["lookup", "mwpm", "uf"])
def test_sampled_bit_flip_failures_match_the_exact_rate(kind):
    p, shots = 0.05, 300_000
    task, chosen = problem(3, "X"), decoder(kind, 3, "X")
    exact = decoders.rate_from_counts(decoders.failing_counts(task, chosen), p, 1 - p)
    errors = (np.random.default_rng([20261112, 8, 2]).random((shots, 9)) < p).astype(np.uint8)
    failures = int(decoders.failures(task, chosen, errors).sum())
    assert stats.binomial_two_sided_p_value(failures, shots, exact) > 0.001
    assert stats.binomial_two_sided_p_value(failures, shots, 3 * p**2 - 2 * p**3) < 1e-6   # wrong formula


def test_sampled_depolarizing_failures_match_the_exact_rates():
    p, shots = 0.06, 300_000
    x_errors, z_errors = decoders.surface_problems(3)
    sampled = noise.sample_codes(noise.depolarizing(p), (shots, 9), np.random.default_rng([20261112, 8, 3]))
    counts = decoders.pauli_failing_counts(x_errors, z_errors, *separate("mwpm"))
    exact = decoders.rate_from_counts(counts, p / 3, 1 - p)
    failures = int(decoders.pauli_failures(x_errors, z_errors, *separate("mwpm"), sampled).sum())
    assert stats.binomial_two_sided_p_value(failures, shots, exact) > 0.001
    code = surface.stabilizer_code(3)
    full_exact = code.exact_logical_error_rate(noise.depolarizing(p))
    assert stats.binomial_two_sided_p_value(int(code.failures(sampled).sum()), shots, full_exact) > 0.001


# ---------------------------------------------------------------- sets of faults (added in Phase 9)
#
# Plan, written before the code existed. Stim lists a circuit's error mechanisms
# ("faults"): each has a probability, the detectors it fires and whether it flips
# the observable, and they happen independently. So the probability that the
# decoder fails is a sum over SETS of faults:
#     P(fail) = sum over sets S on which the decoder is wrong of
#               prod_{i in S} P_i * prod_{k not in S} (1 - P_k).
# Listing all sets up to some size gives a lower bound; adding the chance of
# more faults than that gives an upper bound. With noisy checks this is the only
# exact statement about the logical error rate that we have.
#   - Code capacity, d = 3: Stim merges qubits 0, 1 and qubits 7, 8, so there are
#     7 faults, not 9. Summing over all 2^7 sets must still give the exact rate
#     of Phase 8, sum_w N_w q^w (1-q)^(9-w), although "number of faults" is not
#     "number of flipped qubits".
#   - Number of faults for probabilities 0.1 and 0.2: 0.72, 0.26, 0.02 by hand.
#   - d = 3, three rounds, every operation noisy, p = 0.001. Prediction: no
#     single fault fools the matcher (the circuit keeps distance 3), and some
#     pairs do (two faults of a three-fault logical error look like the third).
#   - Sampled failures at that p must lie between the two bounds.

def test_fault_list_for_code_capacity_noise():
    p = 0.03
    q = 2 * p / 3
    probabilities, detectors, observables = decoders.fault_list(code_capacity_circuit(3, "z", p))
    assert sorted(probabilities) == pytest.approx([q] * 5 + [2 * q * (1 - q)] * 2, abs=1e-12)
    assert detectors.shape == (7, 8) and observables.shape == (7, 1)
    assert set(detectors.sum(axis=1).tolist()) <= {1, 2}
    assert observables.sum() == 2


def test_fault_number_distribution():
    assert decoders.fault_number_distribution(np.array([0.1, 0.2]), 2) == pytest.approx([0.72, 0.26, 0.02])
    assert decoders.fault_number_distribution(np.array([0.1, 0.2]), 4) == pytest.approx([0.72, 0.26, 0.02, 0, 0])
    equal = decoders.fault_number_distribution(np.full(12, 0.07), 5)
    assert equal == pytest.approx([stats.binomial_pmf(k, 12, 0.07) for k in range(6)], rel=1e-12)


@pytest.mark.parametrize("basis", ["z", "x"])
@pytest.mark.parametrize("p", [0.01, 0.1, 0.3])
def test_all_fault_sets_together_give_the_exact_code_capacity_rate(basis, p):
    q = 2 * p / 3
    exact = decoders.rate_from_counts(LOOKUP_COUNTS, q, 1 - q)
    terms = decoders.fault_set_terms(code_capacity_circuit(3, basis, p), max_weight=7)
    assert [term["weight"] for term in terms] == list(range(8))
    assert [term["sets"] for term in terms] == [math.comb(7, w) for w in range(8)]
    assert terms[0]["failing"] == 0 and terms[1]["failing"] == 0
    assert math.fsum(term["probability"] for term in terms) == pytest.approx(exact, rel=1e-12)


def test_failure_bounds_bracket_the_exact_rate_and_close_in():
    p = 0.05
    q = 2 * p / 3
    exact = decoders.rate_from_counts(LOOKUP_COUNTS, q, 1 - q)
    circuit = code_capacity_circuit(3, "z", p)
    probabilities, _, _ = decoders.fault_list(circuit)
    previous = (0.0, 1.0)
    for max_weight in (1, 2, 3, 4):
        lower, upper = decoders.failure_bounds(circuit, max_weight)
        assert lower <= exact * (1 + 1e-12) and exact <= upper * (1 + 1e-12)
        more_faults = 1 - math.fsum(decoders.fault_number_distribution(probabilities, max_weight))
        assert upper - lower == pytest.approx(more_faults, rel=1e-9)
        assert previous[0] <= lower and upper <= previous[1]
        previous = (lower, upper)
    assert decoders.failure_bounds(circuit, 1)[0] == 0.0
    assert decoders.failure_bounds(circuit, 7) == pytest.approx((exact, exact), rel=1e-12)


@pytest.mark.parametrize("basis", ["z", "x"])
def test_one_fault_never_fools_the_matcher_at_distance_three_with_noisy_checks(basis):
    circuit = surface.memory_circuit(3, 3, basis=basis, p=0.001)
    probabilities, detectors, observables = decoders.fault_list(circuit)
    number = len(probabilities)
    assert detectors.shape == (number, 24) and observables.shape == (number, 1)
    assert (detectors.sum(axis=1) + observables.sum(axis=1) > 0).all()     # every listed fault does something
    terms = decoders.fault_set_terms(circuit, max_weight=2)
    assert [term["sets"] for term in terms] == [1, number, number * (number - 1) // 2]
    assert terms[0]["failing"] == 0
    assert terms[1]["failing"] == 0            # predicted: one fault is always corrected
    assert terms[2]["failing"] > 0             # predicted: two faults can look like one
    assert 0 < terms[2]["probability"] < 1e-2


def test_sampled_failures_with_noisy_checks_lie_between_the_exact_bounds():
    circuit = surface.memory_circuit(3, 3, basis="z", p=0.001)
    lower, upper = decoders.failure_bounds(circuit, max_weight=3)
    assert 0 < lower < upper < 1.15 * lower                                # tight enough to mean something
    shots = 4_000_000
    failures = decoders.count_stim_failures(circuit, shots, seed=20261112)
    assert stats.binomial_cdf(failures, shots, lower) > 1e-4               # not clearly below the lower bound
    assert stats.binomial_tail(failures, shots, upper) > 1e-4              # not clearly above the upper bound
    # Negative control: bounds that are off by a factor 1.5 would be rejected.
    assert stats.binomial_tail(failures, shots, lower / 1.5) < 1e-6
    assert stats.binomial_cdf(failures, shots, 1.5 * upper) < 1e-6
