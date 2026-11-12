"""Decoders for one kind of error on a CSS code (Phase 8).

In a CSS code the two kinds of error can be handled apart. X errors are seen
only by the Z-type checks, and what they can damage is logical Z. Z errors are
seen only by the X-type checks and can damage logical X. Each half is a
`Problem`:

    checks    one row per check, one column per data qubit: which qubits it looks at
    logical   the qubits whose parity tells whether a leftover error is a logical error

A decoder gets the syndrome (which checks fired) and returns a correction (which
qubits to flip). Error plus correction always has no syndrome left. Decoding
failed if it flips the logical parity. Three decoders, same interface
(`decode(syndromes) -> corrections`, one row per shot):

    LookupDecoder     a table with one lightest correction for every syndrome.
                      Exact minimum weight, but the table has 2^(number of checks) rows.
    MatchingDecoder   minimum-weight perfect matching, by the PyMatching library.
                      Each qubit is an edge between the (one or two) checks that
                      look at it; fired checks are paired up along the shortest paths.
    UnionFindDecoder  our own simple union-find decoder: grow a cluster around every
                      fired check until each cluster can be cleared, then clear it.

A Y error is an X error and a Z error on the same qubit. Decoding the letters
separately treats it as two errors; the full lookup table of Phase 4
(codes.StabilizerCode) counts it as one. `pauli_failures` does the separate
decoding for errors given as Pauli codes (0 = I, 1 = X, 2 = Y, 3 = Z).
"""

import itertools
import math
from dataclasses import dataclass

import numpy as np
import pymatching

from qec import noise, surface


@dataclass(frozen=True)
class Problem:
    """Decoding one kind of error: what the checks look at, and what counts as failure."""
    name: str
    checks: np.ndarray    # (number of checks, number of qubits), entries 0 or 1
    logical: np.ndarray   # (number of qubits,), entries 0 or 1

    @property
    def n(self):
        return self.checks.shape[1]

    @property
    def m(self):
        return self.checks.shape[0]

    def syndromes(self, errors):
        """Which checks fire for each error pattern (rows of 0/1)."""
        return ((np.asarray(errors, dtype=np.int64) @ self.checks.T.astype(np.int64)) % 2).astype(np.uint8)

    def logical_flips(self, patterns):
        """1 for each pattern that flips the logical parity."""
        return ((np.asarray(patterns, dtype=np.int64) @ self.logical.astype(np.int64)) % 2).astype(np.uint8)

    def syndrome_index(self, syndromes):
        """A syndrome as a table position: the first check is the most significant bit."""
        weights = 2 ** np.arange(self.m - 1, -1, -1, dtype=np.int64)
        return np.asarray(syndromes, dtype=np.int64) @ weights


def surface_problems(distance):
    """(X-error problem, Z-error problem) of the rotated surface code."""
    layout = surface.rotated_layout(distance)
    hx, hz = surface.parity_matrices(layout)
    logical_x, logical_z = surface.logical_labels(layout)
    return (Problem(f"surface code d={distance}: X errors", hz, _support(logical_z)),
            Problem(f"surface code d={distance}: Z errors", hx, _support(logical_x)))


def code_problems(code):
    """(X-error problem, Z-error problem) of a CSS code given as a codes.StabilizerCode.

    X errors are seen by the checks made of Z, and they flip the logical
    operator made of Z (whatever the code calls it).
    """
    x_type = [label for label in code.stabilizers if set(label) <= set("XI")]
    z_type = [label for label in code.stabilizers if set(label) <= set("ZI")]
    if len(x_type) + len(z_type) != len(code.stabilizers):
        raise ValueError(f"{code.name} is not a CSS code: a check mixes X and Z")
    logicals = (code.logical_x, code.logical_z)
    made_of_x = [label for label in logicals if set(label) <= set("XI")]
    made_of_z = [label for label in logicals if set(label) <= set("ZI")]
    if len(made_of_x) != 1 or len(made_of_z) != 1:
        raise ValueError(f"{code.name}: need one logical operator made of X and one made of Z")

    def matrix(labels):
        return np.array([_support(label) for label in labels], dtype=np.uint8).reshape(len(labels), code.n)

    return (Problem(f"{code.name}: X errors", matrix(z_type), _support(made_of_z[0])),
            Problem(f"{code.name}: Z errors", matrix(x_type), _support(made_of_x[0])))


def _support(label):
    return np.array([letter != "I" for letter in label], dtype=np.uint8)


def all_patterns(n):
    """All 2^n rows of n bits, in counting order (first bit most significant)."""
    if n > 20:
        raise ValueError("too many bits to list every pattern")
    return ((np.arange(2**n)[:, None] >> np.arange(n - 1, -1, -1)) & 1).astype(np.uint8)


# ---------------------------------------------------------------- the three decoders

class LookupDecoder:
    """One lightest correction for every syndrome.

    Built by listing error patterns in order of weight until every syndrome has
    been reached. Among equally light patterns the first in dictionary order of
    their qubits is stored. Also recorded for every syndrome:
      min_weight  the weight of its lightest correction
      ambiguous   True if lightest corrections of both logical classes exist
                  (then the choice between them is a coin toss for any decoder)
    """

    def __init__(self, problem):
        self.problem = problem
        n, size = problem.n, 2**problem.m
        single = problem.syndrome_index(problem.checks.T)        # syndrome of one error on each qubit
        self.table = np.zeros((size, n), dtype=np.uint8)
        self.min_weight = np.full(size, -1, dtype=np.int64)
        self.ambiguous = np.zeros(size, dtype=bool)
        for weight in range(n + 1):
            subsets = np.array(list(itertools.combinations(range(n), weight)), dtype=np.int64)
            subsets = subsets.reshape(math.comb(n, weight), weight)   # also right for weight 0: one empty row
            index = np.bitwise_xor.reduce(single[subsets], axis=1)
            flips = problem.logical[subsets].sum(axis=1, dtype=np.int64) % 2
            new = self.min_weight[index] < 0                     # syndromes no lighter pattern has reached
            classes = np.bincount(2 * index[new] + flips[new], minlength=2 * size).reshape(size, 2) > 0
            self.ambiguous |= classes.all(axis=1)
            syndromes, first = np.unique(index[new], return_index=True)
            self.table[syndromes[:, None], subsets[new][first]] = 1
            self.min_weight[syndromes] = weight
            if (self.min_weight >= 0).all():
                return
        raise ValueError("some syndromes can never occur: the checks are not independent")

    def decode(self, syndromes):
        return self.table[self.problem.syndrome_index(np.atleast_2d(syndromes))]


def _require_graph(problem):
    looked_at = problem.checks.sum(axis=0)
    if ((looked_at < 1) | (looked_at > 2)).any():
        raise ValueError(f"{problem.name}: this decoder needs every qubit to be looked at by one or two checks")


class MatchingDecoder:
    """Minimum-weight perfect matching (PyMatching), every qubit counted with the same weight."""

    def __init__(self, problem):
        _require_graph(problem)
        self.problem = problem
        self._matching = pymatching.Matching(problem.checks)

    def decode(self, syndromes):
        return self._matching.decode_batch(np.atleast_2d(syndromes)).astype(np.uint8)


class UnionFindDecoder:
    """A simple union-find decoder (after Delfosse and Nickerson; no weighted growth).

    The graph: one node per check and one extra "boundary" node. Qubit q is an
    edge between the two checks that look at it, or between its one check and
    the boundary. A fired check is a "defect".

      Grow   Every cluster with an odd number of defects that does not touch
             the boundary grows by half an edge in all directions. An edge that
             is fully grown joins the clusters at its two ends. Repeat until no
             such cluster is left.
      Peel   Inside each cluster take a tree of fully grown edges (rooted at
             one of its boundary edges if the cluster reaches the boundary) and
             work from the leaves inwards: if a leaf is a defect, flip the
             qubit on its edge and pass the defect to the parent.

    The result explains the syndrome but is not always a lightest correction:
    which defect of an odd cluster is sent to the boundary depends on the tree.
    """

    def __init__(self, problem):
        _require_graph(problem)
        self.problem = problem
        boundary = problem.m
        self._ends = []
        for qubit in range(problem.n):
            nodes = np.flatnonzero(problem.checks[:, qubit]).tolist()
            self._ends.append((nodes[0], nodes[1] if len(nodes) == 2 else boundary))
        self._edges_at = [[] for _ in range(boundary + 1)]
        for edge, (a, b) in enumerate(self._ends):
            self._edges_at[a].append(edge)
            self._edges_at[b].append(edge)

    def decode(self, syndromes):
        # The decoder is slow (plain Python), so each different syndrome is decoded once.
        syndromes = np.atleast_2d(np.asarray(syndromes, dtype=np.uint8))
        _, first, where = np.unique(self.problem.syndrome_index(syndromes), return_index=True, return_inverse=True)
        corrections = np.array([self._decode_one(row) for row in syndromes[first]], dtype=np.uint8)
        return corrections.reshape(len(first), self.problem.n)[where]

    def _decode_one(self, syndrome):
        boundary = self.problem.m
        root = list(range(boundary + 1))

        def find(node):
            while root[node] != node:
                root[node] = root[root[node]]
                node = root[node]
            return node

        members = {node: [node] for node in range(boundary + 1)}       # the nodes of each cluster
        odd = {node: bool(syndrome[node]) for node in range(boundary)}  # odd number of defects?
        odd[boundary] = False
        at_boundary = {node: node == boundary for node in range(boundary + 1)}
        growth = [0] * self.problem.n                                   # 0, 1 (half) or 2 (fully grown)
        while True:
            growing = [cluster for cluster in members if odd[cluster] and not at_boundary[cluster]]
            if not growing:
                break
            for cluster in growing:
                for node in members[cluster]:
                    for edge in self._edges_at[node]:
                        growth[edge] = min(2, growth[edge] + 1)
            for edge, (a, b) in enumerate(self._ends):
                first, second = find(a), find(b)
                if growth[edge] == 2 and first != second:
                    root[second] = first
                    members[first] += members.pop(second)
                    odd[first] ^= odd.pop(second)
                    at_boundary[first] |= at_boundary.pop(second)

        # Peel. Here every edge to the boundary ends in a boundary node of its own (number
        # boundary + 1 + edge), so a tree uses one of them as its root and the others are
        # harmless leaves. Trees are started from boundary nodes first.
        def neighbours(node):
            if node > boundary:                                         # a boundary node has one edge
                edge = node - boundary - 1
                return [(edge, self._ends[edge][0])]
            result = []
            for edge in self._edges_at[node]:
                a, b = self._ends[edge]
                result.append((edge, boundary + 1 + edge if b == boundary else (b if a == node else a)))
            return result

        boundary_nodes = [boundary + 1 + edge for edge, (_, b) in enumerate(self._ends) if b == boundary]
        reached = set()
        tree = []                                                       # (child, edge, parent), parents first
        for start in boundary_nodes + list(range(boundary)):
            if start in reached or (start > boundary and growth[start - boundary - 1] < 2):
                continue
            reached.add(start)
            queue = [start]
            for node in queue:
                for edge, other in neighbours(node):
                    if growth[edge] == 2 and other not in reached:
                        reached.add(other)
                        tree.append((other, edge, node))
                        queue.append(other)
        defect = {node: bool(syndrome[node]) for node in range(boundary)}
        correction = np.zeros(self.problem.n, dtype=np.uint8)
        for child, edge, parent in reversed(tree):                      # leaves first
            if defect.get(child, False):
                correction[edge] = 1
                defect[child] = False
                defect[parent] = not defect.get(parent, False)
        return correction


# ---------------------------------------------------------------- did decoding fail?

def failures(problem, decoder, errors):
    """For each error pattern (rows of 0/1): True if the decoder leaves a logical error."""
    errors = np.atleast_2d(np.asarray(errors, dtype=np.uint8))
    left_over = errors ^ decoder.decode(problem.syndromes(errors))
    if problem.syndromes(left_over).any():
        raise ValueError("the decoder returned a correction that does not explain the syndrome")
    return problem.logical_flips(left_over).astype(bool)


def class_weights(problem, block_bits=20):
    """table[s, b, w] = number of error patterns with syndrome number s, logical parity b and weight w.

    All 2^n patterns are counted (in blocks of 2^block_bits to save memory), so
    n is limited to about 26. Uses that the syndrome and the logical parity of
    a pattern are the XOR of those of its single errors.
    """
    n, size = problem.n, 2**problem.m
    if n > 26:
        raise ValueError("too many qubits to count every error pattern")
    key = 2 * problem.syndrome_index(problem.checks.T) + problem.logical     # (syndrome, parity) of one error
    low_bits = min(n, block_bits)

    def keys_and_weights(numbers, qubits):
        keys = np.zeros(numbers.size, dtype=np.int64)
        weights = np.zeros(numbers.size, dtype=np.int64)
        for bit, qubit in enumerate(qubits):
            on = (numbers >> bit) & 1
            keys ^= on * key[qubit]
            weights += on
        return keys, weights

    low_keys, low_weights = keys_and_weights(np.arange(2**low_bits), range(low_bits))
    high_keys, high_weights = keys_and_weights(np.arange(2 ** (n - low_bits)), range(low_bits, n))
    table = np.zeros(2 * size * (n + 1), dtype=np.int64)
    for high_key, high_weight in zip(high_keys, high_weights):
        table += np.bincount((low_keys ^ high_key) * (n + 1) + low_weights + high_weight, minlength=table.size)
    return table.reshape(size, 2, n + 1)


def failing_counts(problem, decoder):
    """How many error patterns of weight 0, 1, ..., n the decoder fails on. Exact.

    The decoder is asked once for every syndrome. An error then fails exactly
    when its logical parity differs from that of the correction for its syndrome.
    """
    syndromes = all_patterns(problem.m)
    corrections = decoder.decode(syndromes)
    if (problem.syndromes(corrections) != syndromes).any():
        raise ValueError("the decoder returned a correction that does not explain the syndrome")
    wrong_class = 1 - problem.logical_flips(corrections).astype(np.int64)
    return class_weights(problem)[np.arange(len(syndromes)), wrong_class].sum(axis=0).tolist()


def pauli_failures(x_problem, z_problem, x_decoder, z_decoder, codes):
    """Pauli errors (rows of codes 0..3), X part and Z part decoded separately.

    A shot fails if either part ends in a logical error.
    """
    codes = np.atleast_2d(np.asarray(codes))
    return (failures(x_problem, x_decoder, noise.has_x(codes))
            | failures(z_problem, z_decoder, noise.has_z(codes)))


def pauli_failing_counts(x_problem, z_problem, x_decoder, z_decoder):
    """How many Pauli errors of weight 0, 1, ..., n separate decoding fails on (all 4^n are tried)."""
    n = x_problem.n
    if n > 9:
        raise ValueError("too many qubits to list every Pauli error")
    patterns = np.indices((4,) * n).reshape(n, -1).T.astype(np.uint8)
    failed = pauli_failures(x_problem, z_problem, x_decoder, z_decoder, patterns)
    return np.bincount((patterns != 0).sum(axis=1)[failed], minlength=n + 1).tolist()


def rate_from_counts(counts, hit, miss):
    """Exact failure probability: sum over w of counts[w] * hit^w * miss^(n-w).

    Bit-flip noise p: hit = p, miss = 1 - p. Depolarizing noise p with Pauli
    counts: hit = p/3 (one particular letter), miss = 1 - p.
    """
    n = len(counts) - 1
    return math.fsum(count * hit**w * miss ** (n - w) for w, count in enumerate(counts))


def break_even(rate, low=1e-6, high=0.5):
    """The p at which rate(p) = p: below it the encoded qubit fails less often than a bare one."""
    if rate(low) >= low or rate(high) <= high:
        raise ValueError(f"no crossing with the bare qubit between {low} and {high}")
    for _ in range(60):
        middle = (low + high) / 2
        if rate(middle) < middle:
            low = middle
        else:
            high = middle
    return (low + high) / 2


# ---------------------------------------------------------------- Stim's route

def stim_matching(circuit, correlated=False):
    """PyMatching decoder built from a Stim circuit's list of error mechanisms.

    Unlike MatchingDecoder, the edges are weighted: an error mechanism of
    probability P gets weight log((1 - P) / P), so likelier errors are cheaper.
    Use predict(matching, detection events) to get predicted observable flips.

    correlated=True prepares the graph for PyMatching's correlated matching
    (Phase 10): errors that fire detectors of both kinds, such as a Y error, are
    remembered as linked pairs of edges. Decoding must then be asked for it too:
    predict(matching, events, correlated=True).
    """
    return pymatching.Matching.from_detector_error_model(circuit.detector_error_model(decompose_errors=True),
                                                         enable_correlations=correlated)


def predict(matching, detectors, correlated=False):
    """Predicted observable flips for detection events (one row per shot).

    correlated=True: two-pass correlated matching. Match once; make the other
    half of every linked error implied by that answer cheaper; match again.
    """
    return matching.decode_batch(detectors, enable_correlations=correlated)


def count_stim_failures(circuit, shots, seed, batch_size=250_000, correlated=False):
    """Sample the circuit with Stim, decode with stim_matching, count wrong predictions of the observable."""
    matching = stim_matching(circuit, correlated)
    sampler = circuit.compile_detector_sampler(seed=seed)
    failed = 0
    remaining = shots
    while remaining > 0:
        batch = min(batch_size, remaining)
        detectors, observables = sampler.sample(batch, separate_observables=True)
        failed += int((predict(matching, detectors, correlated) != observables).any(axis=1).sum())
        remaining -= batch
    return failed


def count_paired_failures(circuit, shots, seed, batch_size=250_000):
    """Decode the same sampled shots with plain and with correlated matching (Phase 10).

    The shots are those of count_stim_failures with the same seed and batch size.
    Returns counts: "plain" and "correlated" (wrong predictions of each decoder),
    "both", "only_plain", "only_correlated" (which decoder was wrong on a shot), "shots".
    """
    plain, correlated = stim_matching(circuit), stim_matching(circuit, correlated=True)
    sampler = circuit.compile_detector_sampler(seed=seed)
    both = only_plain = only_correlated = 0
    remaining = shots
    while remaining > 0:
        batch = min(batch_size, remaining)
        detectors, observables = sampler.sample(batch, separate_observables=True)
        plain_wrong = (predict(plain, detectors) != observables).any(axis=1)
        correlated_wrong = (predict(correlated, detectors, correlated=True) != observables).any(axis=1)
        both += int((plain_wrong & correlated_wrong).sum())
        only_plain += int((plain_wrong & ~correlated_wrong).sum())
        only_correlated += int((correlated_wrong & ~plain_wrong).sum())
        remaining -= batch
    return {"shots": shots, "plain": both + only_plain, "correlated": both + only_correlated, "both": both,
            "only_plain": only_plain, "only_correlated": only_correlated}


# ---------------------------------------------------------------- sets of faults (Phase 9)

def fault_list(circuit):
    """Stim's independent error mechanisms ("faults") of a circuit, as arrays.

    Returns (probabilities, detectors, observables): fault i happens with
    probability probabilities[i], fires the detectors with a 1 in detectors[i]
    and flips the observables with a 1 in observables[i]. Faults with the same
    effect are already merged by Stim. A shot's detection events are the XOR of
    the rows of the faults that happened.
    """
    probabilities, detectors, observables = [], [], []
    for instruction in circuit.detector_error_model().flattened():
        if instruction.type != "error":
            continue
        fired = np.zeros(circuit.num_detectors, dtype=np.uint8)
        flipped = np.zeros(circuit.num_observables, dtype=np.uint8)
        for target in instruction.targets_copy():
            if target.is_relative_detector_id():
                fired[target.val] ^= 1
            elif target.is_logical_observable_id():
                flipped[target.val] ^= 1
        probabilities.append(instruction.args_copy()[0])
        detectors.append(fired)
        observables.append(flipped)
    return (np.array(probabilities), np.array(detectors).reshape(len(probabilities), circuit.num_detectors),
            np.array(observables).reshape(len(probabilities), circuit.num_observables))


def fault_number_distribution(probabilities, up_to):
    """P(exactly w of the independent faults happen) for w = 0 .. up_to."""
    chances = np.zeros(up_to + 1)
    chances[0] = 1.0
    for probability in probabilities:
        shifted = chances[:-1] * probability
        chances *= 1 - probability
        chances[1:] += shifted
    return chances.tolist()


def fault_set_terms(circuit, max_weight, batch_size=200_000, correlated=False):
    """Try every set of at most `max_weight` faults on the decoder stim_matching(circuit, correlated).

    One entry per set size w: how many sets there are, on how many the decoder
    predicts the observable wrongly, and the probability that exactly such a
    failing set of faults happens (all other faults not happening).
    """
    probabilities, detectors, observables = fault_list(circuit)
    matching = stim_matching(circuit, correlated)
    odds = probabilities / (1 - probabilities)
    no_fault = float(np.prod(1 - probabilities))
    number = len(probabilities)
    terms = []
    for weight in range(max_weight + 1):
        failing, parts = 0, []
        sets = itertools.combinations(range(number), weight)
        while True:
            chunk = list(itertools.islice(sets, batch_size))
            if not chunk:
                break
            members = np.array(chunk, dtype=np.int64).reshape(len(chunk), weight)
            fired = (detectors[members].sum(axis=1) % 2).astype(bool)
            flipped = observables[members].sum(axis=1) % 2
            wrong = (predict(matching, fired, correlated) != flipped).any(axis=1)
            failing += int(wrong.sum())
            parts.append(float(odds[members][wrong].prod(axis=1).sum()))
        terms.append({"weight": weight, "sets": math.comb(number, weight), "failing": failing,
                      "probability": no_fault * math.fsum(parts)})
    return terms


def failure_bounds(circuit, max_weight, correlated=False):
    """(lower, upper) bounds on the logical error rate per shot of stim_matching(circuit, correlated). Exact, no sampling.

    lower = probability of the failing sets of at most `max_weight` faults;
    upper = lower + probability that more than `max_weight` faults happen.
    """
    lower = math.fsum(term["probability"] for term in fault_set_terms(circuit, max_weight, correlated=correlated))
    probabilities, _, _ = fault_list(circuit)
    more = 1 - math.fsum(fault_number_distribution(probabilities, max_weight))
    return lower, lower + max(0.0, more)
