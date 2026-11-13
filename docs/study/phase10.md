# Phase 10 study note: one question of our own (does correlated matching help?)

Written by Claude Code for Kshitij. Claim labels as in the README. Every number below
was worked by hand or printed by the code in this repo on 2026-11-13.

Plan: `docs/experiment_plan.md` (written and committed before any code; two kinds of
later text are marked there as amendments).
Code: `decoders.stim_matching(..., correlated=True)`, `decoders.predict`,
`decoders.count_paired_failures`, `surface.noise_model_circuit`, `surface.uncorrelated_twin`,
`stats.paired_p_value`, `stats.paired_ratio_interval`, `threshold.paired_sweep`,
`experiment.paired_verdict`. Tests: `tests/test_correlated.py`.
Experiments: `logs/experiment_log.md`, entries E10.1 to E10.3.
Figures: `figures/phase10_compare.png`, `figures/phase10_exact.png`.

**Nothing here is claimed to be new to the field.** The question is ours; the method
under test is PyMatching's, and that it "is more accurate" is what its documentation
says. What this phase adds is a careful look at when that holds in our setup.

## Prerequisites

- Phase 8: decoding by matching; X errors and Z errors are decoded as two separate
  problems; a Y error is both at once.
- Phase 9: the memory circuit with noise on every operation, the list of faults, exact
  bounds from sets of faults, logical error rate per shot.
- Phase 0: binomial counts and exact binomial tests.

## The idea in plain language

**The link that plain matching ignores.** Depolarizing noise gives a qubit an X, a Y
or a Z error with the same chance. Y = X and Z together. An X error fires Z-type
checks, a Z error fires X-type checks, so a Y error fires both kinds. Plain MWPM pairs
up the fired Z-type detectors and, separately, the fired X-type detectors. If an
X-type detector next to a qubit fired, a Y there is more likely than usual, and then an
X part on that qubit is more likely too. Plain matching never uses that hint.

**Correlated matching** (PyMatching's "two-pass" method, used here as a black box):

1. Match as usual.
2. Look at which errors the answer uses. For every one that is half of a linked error
   (like the Z half of a Y), make the other half cheaper.
3. Match again with the changed prices. That answer is the prediction.

**The question.** On the same shots, how much less often does the second method fail?
Does the gain grow with the distance? And is the gain really caused by the link?

**Same shots: a paired comparison.** Both decoders get the same detection events. For
each shot there are four possibilities: both right, both wrong, only plain wrong, only
correlated wrong. Shots where both are right or both wrong say nothing about which is
better. All the information is in the two "only" counts.

- *Is there a difference?* (McNemar's exact test.) If the decoders were equally good,
  a shot where exactly one fails would blame each with probability 1/2. So "only plain
  fails" out of "exactly one fails" is tested against a fair coin, with the exact
  binomial test of Phase 0.
- *How big is it?* R = (failures of plain) / (failures of correlated). R = 1: no gain.
  R = 2: half as many failures. Its uncertainty also depends only on the "only"
  counts (worked example 2).

**The control experiment.** To show that the *link* causes a gain, remove the link and
change nothing else. Three noise models:

| Name | Noise |
|---|---|
| CIRCUIT | every gate, reset, measurement and waiting step, all with p (Phase 9) |
| DEP | depolarizing noise on the data qubits before each round, flipped measurement results; perfect gates |
| TWIN | as DEP, but an X error with probability 2p/3 and, independently, a Z error with probability 2p/3 |

In DEP a qubit gets an X part (X or Y) with probability p/3 + p/3 = 2p/3. In TWIN the
same. The Z-basis experiment and its Z-type detectors see only X parts. So plain MWPM
must fail exactly as often in TWIN as in DEP (DERIVED; tested exactly: the same
matching graph). But in TWIN an X-type detector says nothing about X parts. A decoder
that wins in DEP *by using the link* has nothing to win in TWIN.

**"Fewer faults than the distance should need."** A distance-d code can correct
(d - 1)/2 errors, so with noisy circuits one hopes that fewer than (d + 1)/2 *faults*
never cause a logical error: one fault at distance 3, two at distance 5. Whether a
decoder achieves this can be checked exactly: try every single fault (and every pair)
and see whether the decoder's prediction is right (Phase 9's fault sets). If one fault
alone can fool a decoder, its failure rate is proportional to p at small p instead of
p², and for small enough p that decoder loses.

## Worked example 1: is the difference real? (McNemar by hand)

DEP noise, distance 3, 3 rounds, Z basis, p = 0.001, 106,000,000 shots, both decoders
on the same shots (E10.1, SIMULATED):

| | Count |
|---|---|
| plain fails | 10,076 |
| correlated fails | 8,975 |
| both fail | 8,041 |
| only plain fails | 2,035 |
| only correlated fails | 934 |

Exactly one decoder fails on 2,035 + 934 = 2,969 shots. If the two were equally good,
"only plain" would be about half of them: 1,484.5, give or take sqrt(2,969)/2 = 27.
The count is 2,035, which is 550 above, or 20 of those standard deviations. The exact
p-value is far below any limit. Correlated matching is better here, beyond doubt.

## Worked example 2: how big is it? (the ratio and its interval)

Same counts. R = 10,076 / 8,975 = 1.1227.

Standard error of log R (DERIVED with the delta method; tested on synthetic data):

    se = sqrt( (only plain + only correlated) / (plain failures x correlated failures) )
       = sqrt( 2,969 / (10,076 x 8,975) ) = sqrt(0.00003283) = 0.005730

95% interval: R divided and multiplied by exp(1.96 x 0.005730) = 1.01129, which gives
1.1101 to 1.1354.

Two things to notice:

- The 8,041 shots on which both fail do not appear in the numerator. They are in both
  failure counts and cancel in the comparison.
- If the two counts came from *separate* samples, the standard error would be
  sqrt(1/10,076 + 1/8,975) = 0.0145, two and a half times larger. Pairing is what makes
  a 12% difference measurable with ten thousand failures.

And the exact answer is known for this point: trying every set of at most three
faults gives R between 1.1121 and 1.1215 (DERIVED). The sample agrees.

Where the formula comes from, in three lines. Write a = both fail, b = only plain,
c = only correlated. log R = log(a + b) - log(a + c). Each count has variance about
equal to itself; a + b and a + c share the a shots, so their covariance is about a.
Var(log R) = 1/(a+b) + 1/(a+c) - 2a/((a+b)(a+c)) = (b + c)/((a+b)(a+c)).

## Worked example 3: one fault that fools correlated matching

CIRCUIT noise, distance 3, 3 rounds, Z basis, p = 0.001 (DERIVED from Stim's fault
list; found by the tests, not predicted):

- The fault: one of the 15 parts of the two-qubit noise after a CNOT (probability about
  p/15). It fires **one Z-type detector** (at (2,2)) and **two X-type detectors** (at
  (4,2) and (2,4)), all in the same time slice, and it flips the observable.
- Stim lists it as three pieces, each "one detector to the boundary".
- Plain MWPM: joins the two X-type detectors with one edge between them, which is
  cheaper than two boundary edges, and sends the Z-type detector to the boundary. That
  boundary edge flips the observable. Prediction: flipped. **Correct.**
- Correlated matching: first pass as above. But the edge between the two X-type
  detectors belongs to a *different* physical error. The second pass treats that error
  as having happened and makes its partner edges among the Z-type detectors cheap. With
  the new prices the Z-type detector takes a detour through a neighbour to the
  boundary, which does not flip the observable. Prediction: not flipped. **Wrong.**

The first pass named the wrong culprit, and the second pass trusted it. (This reading
of PyMatching's edges is a HYPOTHESIS about its internals. That the prediction is
wrong is a fact, confirmed with Sinter's own correlated decoder.)

Six of the 219 single faults do this in the Z basis and four of 221 in the X basis.
Plain MWPM is fooled by none.

#RESULTS#
