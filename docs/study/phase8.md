# Phase 8 study note: decoders (lookup table, matching, union-find)

Written by Claude Code for Kshitij. Claim labels as in the README. Every number below
was worked by hand or printed by the code in this repo on 2026-11-12.

Code: `src/qec/decoders.py`, `surface.stabilizer_code`. Tests: `tests/test_decoders.py`.
Experiments: `logs/experiment_log.md`, entries E8.1 and E8.2.
Figures: `figures/phase8_decoders.png`, `figures/phase8_stim_matching.png`.

## Prerequisites

- Phases 4 and 5: syndrome, correction, logical error, the lookup decoder, CSS codes.
- Phase 7: the surface-code layout; X errors are seen by Z checks.
- Phase 3: depolarizing(p) applies X, Y, Z with probability p/3 each.

## The idea in plain language

**What a decoder does.** It gets the syndrome (which checks fired) and returns a
correction (which qubits to flip). It never sees the real error. Error times
correction always has no syndrome left, so it is either a product of checks
(harmless: success) or a logical operator (failure).

**No decoder can avoid failing.** Many errors share a syndrome, and they fall into
classes that differ by a logical operator. The decoder can serve only one class per
syndrome. Distance 3, X errors: 512 patterns, 16 syndromes, 32 patterns each, 16 in
each of two classes. So every decoder fails on exactly 256 of the 512 patterns. A
good decoder puts its failures on the heavy, unlikely patterns. (DERIVED; tested for
all three decoders.)

**One letter at a time.** In a CSS code, X errors are seen only by Z checks and can
only flip logical Z; Z errors are seen only by X checks. Each half is a
`decoders.Problem`: which qubits each check looks at, plus the row or column whose
parity tells whether what is left is a logical error. A Y error is an X and a Z on
the same qubit.

**Decoder 1: lookup table.** For every syndrome, store one lightest error with that
syndrome. This is exactly "minimum weight". The table has 2^(number of checks) rows
per letter: 16 for d = 3, 4096 for d = 5, 16.7 million for d = 7. It does not scale.

**Decoder 2: matching (MWPM).** Make a graph: one node per Z check, one edge per data
qubit, joining the two checks that look at it. A qubit with only one Z check gets an
edge to "the boundary". An X error fires the checks at the two ends of its edge. In a
chain of errors the inner checks are hit twice and stay silent, so only the two ends
fire. Fired checks therefore come in pairs, or pair with the boundary. Decoding means
pairing them up using as few edges as possible: a minimum-weight perfect matching.
That can be computed fast even for large graphs. (ESTABLISHED: Edmonds' blossom
algorithm. We use the PyMatching library; references recalled and to be verified:
Higgott, arXiv:2105.13082; Higgott and Gidney, arXiv:2303.15933.)

**Why MWPM equals the lookup here, exactly.** Both return a lightest correction. They
may pick different qubits, but two corrections of the same weight for the same
syndrome differ by an operator of even weight with no syndrome. Every X check has
even weight (2 or 4) and a column has odd weight d, so every logical X has odd
weight. An even-weight operator with no syndrome is therefore a product of checks.
(DERIVED; confirmed on all 16 syndromes at d = 3 and all 4096 at d = 5, for both
letters, and on every one of 1.8×10⁸ sampled errors in E8.1.)

**Decoder 3: union-find.** Same graph. A fired check is a "defect".

- *Grow.* Every cluster with an odd number of defects that does not touch the
  boundary grows by half an edge in all directions. A fully grown edge merges the
  clusters at its ends. Stop when no such cluster is left.
- *Peel.* In each cluster take a tree of fully grown edges and work from the leaves
  inwards: if a leaf is a defect, flip the qubit on its edge and hand the defect to
  the parent.

It is simpler than matching, and its running time grows almost in proportion to the
size of the graph, but it does not always find a lightest correction. (ESTABLISHED,
recalled: Delfosse and Nickerson, arXiv:1709.06218, to be verified. Ours is a simple
version without their "grow the smallest cluster first" rule, and its speed was not
measured against theirs.) It does correct every error of weight up to (d-1)/2:
tested on all such errors for d = 3, 5, 7.

**Where "both apply" ends: Y errors.** MWPM and union-find handle the letters
separately, so a Y costs them two errors. The full lookup table of Phase 4 counts Y
once. Under depolarizing noise these are different decoders with different results.

## Worked example: distance 3, X errors

    qubits   0 1 2      Z checks   A = {0,1,3,4}   B = {2,5}   C = {3,6}   D = {4,5,7,8}
             3 4 5      logical Z = top row {0,1,2}
             6 7 8
    edges    0: A-boundary   1: A-boundary   2: B-boundary
             3: A-C          4: A-D          5: B-D
             6: C-boundary   7: D-boundary   8: D-boundary

| Real error | Fired checks | Lookup | MWPM | Union-find | Outcome |
|---|---|---|---|---|---|
| X on 4 | A, D | {4} | {4} | {4} | all succeed |
| X on 0 and 4 | D (A is hit twice) | {7} | {7} | {7} | all fail: {0,4,7} is a logical X |
| X on 3 and 7 | A, C, D | {3,7} | {4,6} | {0,3,4} | lookup and MWPM succeed, union-find fails |

Row 3: {3,7} and {4,6} differ by the X check {3,4,6,7}, so both are right. Union-find
merges the three defects into one cluster, which then reaches the boundary; peeling
returns three qubits, off by the logical operator {0,4,7}.

**Counting the failures by hand.** There are eight logical X operators of weight 3:

    {0,4,7} {0,4,8} {1,4,7} {1,4,8} {2,5,7} {2,5,8} {0,3,6} {1,3,6}

Two qubits of one of them have the same syndrome as the third alone (row 2 above). A
minimum-weight decoder flips the third and completes the logical operator. These
eight triples contain 18 different pairs, and no other pair fails: N_2 = 18 of the 36
pairs. The same count for Z errors gives another 18 pairs, and the two sets do not
overlap. For Pauli errors decoded letter by letter, a pair of qubits carries 9 letter
combinations, of which 4 fail (for an X pair: XX, XY, YX, YY): N_2 = 36 × 4 = 144.
(DERIVED by hand, then confirmed by listing all patterns.)

**Exact numbers** (DERIVED by listing all 2⁹, 4⁹ or 2²⁵ error patterns; N_w = number
of failing patterns of weight w; "break-even" = the p below which the encoded qubit
fails less often than a bare one):

| Code and noise | Decoder | First non-zero N_w | Next | Break-even p |
|---|---|---|---|---|
| d = 3, bit flip | lookup = MWPM | N_2 = 18 | N_3 = 56 | 0.0753 |
| d = 3, bit flip | union-find | N_2 = 21 | N_3 = 49 | 0.0646 |
| d = 3, depolarizing | full lookup (Y once) | N_2 = 132 | N_3 = 1592 | 0.0899 |
| d = 3, depolarizing | lookup = MWPM, letters apart | N_2 = 144 | N_3 = 1576 | 0.0828 |
| d = 3, depolarizing | union-find, letters apart | N_2 = 153 | N_3 = 1581 | 0.0777 |
| d = 5, bit flip | lookup = MWPM | N_3 = 292 | N_4 = 4333 | 0.0826 |
| d = 5, bit flip | union-find | N_3 = 473 | N_4 = 5103 | 0.0676 |

Bit-flip rows are for X errors. For Z errors the lookup and MWPM give the same
numbers; our union-find gives N_2 = 18 (d = 3) and N_3 = 452 (d = 5), only because it
visits the qubits in a different order.

Reading the table at small p: the logical error rate is about N_2 p² for d = 3 and
N_3 p³ for d = 5. At p = 0.01 with minimum-weight decoding: 1.73×10⁻³ for d = 3 and
2.71×10⁻⁴ for d = 5 (exact). The two exact curves cross at p = 0.0925: below it the
larger code is better. That is one crossing of two distances, not a threshold
estimate.

**Full lookup against separate decoding at weight 2.** 132 against 144, but not
because one set contains the other: the full table succeeds on 50 weight-2 errors
where separate decoding fails, and fails on 38 where separate decoding succeeds.
Example of a tie: Z on 0 with X on 2, and Z on 1 with Y on 2, have the same syndrome
and the same weight but differ by logical Z. Each decoder gets one of the two right.
The net gain of the full table comes mostly from YY pairs. (DERIVED by listing.)

**Sampled, same errors for every decoder** (SIMULATED, E8.1), two of the 81 points:

| Point | Shots | Lookup | MWPM | Union-find |
|---|---|---|---|---|
| d = 5, bit flip, p = 0.01 | 3,685,305 | 980 failures (2.66×10⁻⁴) | 980 | 1,547 (4.20×10⁻⁴) |
| d = 3, depolarizing, p = 0.01 | 1,000,000 | 1,520 (1.52×10⁻³) | 1,520 | 1,602 (1.60×10⁻³) |

In the second row the full lookup had 1,374 failures (1.37×10⁻³). All 81 points agree
with their exact predictions, and MWPM gave the lookup's verdict on every shot.

## Stim's route to matching (what Phase 9 uses)

For circuits one does not build the graph by hand. Stim turns a noisy circuit into a
list of **error mechanisms**: for each one, its probability, the detectors it fires,
and whether it flips the observable. PyMatching turns that list into a graph. For
distance 3, one round, data depolarizing p = 0.03 (flip probability q = 2p/3 = 0.02),
the predicted list had 7 entries, and Stim printed exactly that:

    error(0.02)   D0            qubit 6         error(0.0392) D1 L0    qubits 0 and 1
    error(0.02)   D0 D1         qubit 3         error(0.0392) D2       qubits 7 and 8
    error(0.02)   D1 D2         qubit 4         error(0.02)   D3 L0    qubit 2
    error(0.02)   D2 D3         qubit 5

Qubits 0 and 1 have the same effect, so they become one entry with probability
2q(1-q) = 0.0392. Each entry gets the weight log((1-P)/P): likelier errors are
cheaper. So this matcher looks for the most likely set of errors, which is not always
the smallest set. For d = 3 at code capacity the two agree on all 16 syndromes as long
as p ≤ 0.3 (tested); by hand they first differ at p = 0.34, where two doubled edges
become cheaper than one single edge (tested at p = 0.36). E8.2 sampled this pipeline
with Stim: 18 points, 3.4×10⁸ shots, all in agreement with the exact rates.

## Three questions

1. Distance 3, X errors: only check C = {3,6} fires. What does a minimum-weight
   decoder flip? Which errors of weight 2 have this syndrome, and what happens to them?
2. MWPM returned {4,6} where the lookup table says {3,7}. Is one of them wrong? Why
   can this never change the outcome for this code?
3. Under depolarizing noise at small p, which fails less often: the full lookup or
   MWPM on X and Z separately? By roughly how much, and is the full lookup better on
   every error?

Answers are at the bottom.

## Common pitfalls

- **A decoder does not remove failures, it moves them.** Half of all patterns fail
  whatever you do; the aim is to fail on the rare ones.
- **Minimum weight is not "most likely class".** The best possible decoder would add
  up the probabilities of all errors in a class. None of ours does that. (ESTABLISHED)
- **"MWPM" is not one decoder.** With equal weights it finds the fewest errors; with
  weights from probabilities (Stim's route) the most likely set. They can differ.
- **The same samples make a fair comparison but dependent points.** Three decoders on
  one sample are three looks at the same shots.
- **E8.1's predictions come from the decoders being run.** Agreement checks the
  sampling and the bookkeeping. The decoders are checked by the hand counts and the
  exhaustive tests.
- **The union-find numbers describe our simple implementation.** Its X and Z results
  differ only through the order in which it visits qubits. A full implementation may
  do better.
- **Everything here is code capacity:** one error per data qubit and perfect checks.
  With noisy checks the graph gains a time direction (Phase 7's detectors). Phase 9.
- **E8.2 counts one kind of logical error per basis;** the depolarizing arm of E8.1
  counts any. Their numbers are not directly comparable.
- **The lookup table stops at distance 5** (and the full Pauli table at distance 3).

## Answers

1. It flips qubit 6, the only single qubit that fires C alone. The pairs {0,3} and
   {1,3} have the same syndrome (A is hit twice). After flipping 6 they become
   {0,3,6} and {1,3,6}, both logical X operators: failure. Both pairs are among the 18.
2. Neither is wrong: they differ by the X check {3,4,6,7}. In general two lightest
   corrections differ by an even-weight operator without syndrome, and here every
   logical operator has odd weight, so the difference is always a product of checks.
3. The full lookup: 132 failing weight-2 errors against 144, so about 9% fewer
   logical errors at small p (exact ratio of the rates at p = 0.001: 1.09). Not on
   every error: it loses 38 weight-2 errors that separate decoding gets right and
   wins 50 others.
