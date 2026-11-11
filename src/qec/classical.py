"""Classical binary linear codes with syndrome decoding (Phase 1).

A linear code is described by a parity-check matrix H: a word c is a codeword
exactly when H c = 0 over GF(2). Everything else follows from H:

  codewords   = null space of H                 (gf2.nullspace)
  syndrome    = H r for a received word r        (zero means "looks fine")
  decoding    = find the most likely error with that syndrome and undo it

The noise model in this phase is the binary symmetric channel: every transmitted
bit flips independently with probability p. For p < 1/2 fewer flips are more
likely, so the most likely error for a syndrome is the one with the fewest 1s.
The decoder below stores that error for every syndrome in a table. This only
works for small codes: the table has 2^(number of checks) rows.
"""

import itertools
import math

import numpy as np

from qec import gf2, stats


class LinearCode:
    """A binary linear code defined by its parity-check matrix.

    Attributes
      H               parity-check matrix, shape (number of checks, n)
      G               generator matrix, shape (k, n); its rows span the codewords
      n, k            block length and number of message bits
      data_positions  where the message bits sit inside a codeword
    """

    def __init__(self, parity_check, name="linear code"):
        self.name = name
        self.H = gf2.as_gf2(parity_check)
        if self.H.ndim != 2:
            raise ValueError("the parity-check matrix must be 2-D")
        self.n = self.H.shape[1]
        self.G = gf2.nullspace(self.H)
        self.k = self.G.shape[0]
        # gf2.nullspace builds one basis vector per free column of H, with a 1 in
        # that column and 0 in the other free columns. So message bit i appears
        # unchanged at position data_positions[i] of the codeword.
        _, pivots = gf2.rref(self.H)
        self.data_positions = [c for c in range(self.n) if c not in pivots]
        # Read a syndrome as a binary number, first check = most significant bit.
        n_checks = self.H.shape[0]
        self._syndrome_weights = 2 ** np.arange(n_checks - 1, -1, -1, dtype=np.int64)
        self._leaders, self._reachable = self._build_decoding_table(rank=len(pivots))

    # -- encoding ----------------------------------------------------------

    def encode(self, message):
        """Codeword(s) for message(s) of shape (k,) or (shots, k)."""
        return gf2.matmul(message, self.G)

    def extract_message(self, codeword):
        """Inverse of encode: read the message bits out of codeword(s)."""
        return gf2.as_gf2(codeword)[..., self.data_positions]

    def codewords(self):
        """All 2^k codewords as the rows of an array."""
        messages = np.array(list(itertools.product([0, 1], repeat=self.k)), dtype=np.uint8)
        return self.encode(messages)

    def distance(self):
        """Minimum distance: the smallest number of 1s in a non-zero codeword."""
        weights = self.codewords().sum(axis=1)
        return int(weights[weights > 0].min())

    # -- syndromes and decoding -------------------------------------------

    def syndrome(self, word):
        """H @ word over GF(2), for word(s) of shape (n,) or (shots, n)."""
        return gf2.matmul(word, self.H.T)

    def is_codeword(self, word):
        return not self.syndrome(word).any()

    def _syndrome_index(self, syndrome):
        return syndrome.astype(np.int64) @ self._syndrome_weights

    def _build_decoding_table(self, rank):
        """For every syndrome, store one error of minimum weight that causes it.

        Errors are tried in order of increasing weight, so the first error seen
        for a syndrome is a lightest one (a "coset leader"). There are 2^rank
        different syndromes; stop as soon as all of them have an entry.
        """
        n_checks = self.H.shape[0]
        leaders = np.zeros((2**n_checks, self.n), dtype=np.uint8)
        found = np.zeros(2**n_checks, dtype=bool)
        missing = 2**rank
        for weight in range(self.n + 1):
            for positions in itertools.combinations(range(self.n), weight):
                error = np.zeros(self.n, dtype=np.uint8)
                error[list(positions)] = 1
                index = self._syndrome_index(self.syndrome(error))
                if not found[index]:
                    found[index] = True
                    leaders[index] = error
                    missing -= 1
                    if missing == 0:
                        return leaders, found
        return leaders, found

    def correction(self, syndrome):
        """The minimum-weight error stored for the given syndrome(s)."""
        index = self._syndrome_index(gf2.as_gf2(syndrome))
        if not np.all(self._reachable[index]):
            raise ValueError("this syndrome cannot be produced by any error")
        return self._leaders[index]

    def decode(self, received):
        """Best guess of the sent codeword(s) for received word(s)."""
        received = gf2.as_gf2(received)
        return received ^ self.correction(self.syndrome(received))

    # -- exact performance -------------------------------------------------

    def exact_block_error_rate(self, p):
        """Probability that decode() returns the wrong codeword when every bit
        flips independently with probability p. Exact: a finite sum, no sampling.

        Decoding succeeds exactly when the error is the stored table entry for
        its syndrome. So an error of weight w fails unless it is one of the
        table entries of weight w.
        """
        entry_weights = self._leaders[self._reachable].sum(axis=1)
        entries_of_weight = np.bincount(entry_weights, minlength=self.n + 1)
        return math.fsum(
            (math.comb(self.n, w) - int(entries_of_weight[w])) * p**w * (1 - p) ** (self.n - w)
            for w in range(self.n + 1)
        )


# ---------------------------------------------------------------------------
# The two codes of this phase
# ---------------------------------------------------------------------------

def repetition_code(n):
    """Repeat one bit n times. Check i compares bit i with bit i + 1."""
    if n < 2:
        raise ValueError("a repetition code needs at least 2 bits")
    parity_check = np.zeros((n - 1, n), dtype=np.uint8)
    for i in range(n - 1):
        parity_check[i, i] = 1
        parity_check[i, i + 1] = 1
    return LinearCode(parity_check, name=f"repetition n={n}")


def hamming_7_4():
    """The Hamming(7,4) code. Column j (counting from 1) of H is j in binary,
    so the syndrome of a single flipped bit spells out its position."""
    parity_check = [[0, 0, 0, 1, 1, 1, 1],
                    [0, 1, 1, 0, 0, 1, 1],
                    [1, 0, 1, 0, 1, 0, 1]]
    return LinearCode(parity_check, name="Hamming(7,4)")


def majority_vote(received):
    """Decode repetition-code word(s) by majority: 1 if more than half the bits are 1."""
    received = gf2.as_gf2(received)
    n = received.shape[-1]
    if n % 2 == 0:
        raise ValueError("majority vote needs an odd number of bits (no ties)")
    return (2 * received.sum(axis=-1, dtype=np.int64) > n).astype(np.uint8)


# ---------------------------------------------------------------------------
# Exact formulas (DERIVED in docs/study/phase1.md)
# ---------------------------------------------------------------------------

def repetition_failure_probability(n, p):
    """Majority vote over n bits (n odd) fails when (n + 1) / 2 or more bits flip."""
    if n < 1 or n % 2 == 0:
        raise ValueError("the majority-vote formula needs an odd n")
    return stats.binomial_tail((n + 1) // 2, n, p)


def hamming_7_4_failure_probability(p):
    """Hamming(7,4) decodes to the wrong codeword when 2 or more of the 7 bits flip."""
    return stats.binomial_tail(2, 7, p)


# ---------------------------------------------------------------------------
# Monte Carlo
# ---------------------------------------------------------------------------

def sample_bit_flips(shots, n, p, rng):
    """Errors of a binary symmetric channel: a (shots, n) array of 0/1, each 1 with probability p."""
    if not 0.0 <= p <= 1.0:
        raise ValueError(f"a probability must be between 0 and 1, got {p}")
    return (rng.random((shots, n)) < p).astype(np.uint8)


def count_block_errors(code, p, shots, rng, batch_size=500_000):
    """Simulate `shots` transmissions and count how many are decoded to the wrong codeword.

    Each shot: random message -> encode -> flip each bit with probability p ->
    decode -> compare with what was sent.
    """
    failures = 0
    remaining = shots
    while remaining > 0:
        batch = min(batch_size, remaining)
        messages = rng.integers(0, 2, size=(batch, code.k), dtype=np.uint8)
        sent = code.encode(messages)
        received = sent ^ sample_bit_flips(batch, code.n, p, rng)
        decoded = code.decode(received)
        failures += int((decoded != sent).any(axis=1).sum())
        remaining -= batch
    return failures
