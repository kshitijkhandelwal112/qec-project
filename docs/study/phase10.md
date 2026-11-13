# Phase 10 study note: one question of our own (does correlated matching help?)

Written by Claude Code for Kshitij. Claim labels as in the README. Every number below
was worked by hand or printed by the code in this repo on 2026-11-13.

Plan: `docs/experiment_plan.md` (written and committed before any code; later text is
marked there as an amendment).
Code: `decoders.stim_matching(..., correlated=True)`, `decoders.predict`,
`decoders.count_paired_failures`, `surface.noise_model_circuit`, `surface.uncorrelated_twin`,
`stats.paired_p_value`, `stats.paired_ratio_interval`, `threshold.paired_sweep`,
`experiment.paired_verdict`. Tests: `tests/test_correlated.py`.
Experiments: `logs/experiment_log.md`, entries E10.1 to E10.5 (E10.4 and E10.5 were added
after the main run and are exploratory).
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

## What came out (E10.1 to E10.5)

2.76×10⁹ shots in all (the pilot's 4 million not counted); the main run took 80 minutes
on 10 cores. Every sampled number is SIMULATED, every "exact" one DERIVED by trying sets of faults.

**1. From distance 5 on, correlated matching wins, and the gain grows with the distance.**
CIRCUIT noise, R = failures of plain / failures of correlated on the same shots:

| Basis | p | R at d = 3 | 5 | 7 | 9 | 11 |
|---|---|---|---|---|---|---|
| Z | 0.001 | 0.67 | 1.25 | 2.18 | not run | not run |
| Z | 0.002 | 0.88 | 1.39 | 2.18 | 3.19 | not run |
| Z | 0.003 | 0.93 | 1.36 | 1.95 | 2.94 | 4.09 |
| Z | 0.004 | 1.03 | 1.33 | 1.86 | 2.49 | 3.63 |
| X | 0.001 | 0.87 | 1.29 | 1.99 | not run | not run |
| X | 0.002 | 0.98 | 1.44 | 2.17 | 3.57 | not run |
| X | 0.003 | 1.04 | 1.43 | 2.10 | 3.14 | 4.89 |
| X | 0.004 | 1.05 | 1.42 | 2.01 | 2.78 | 3.92 |

- Distances 5 to 11: better at 26 of 26 points, R from 1.25 to 4.89.
- At p = 0.003 and distance 11, plain MWPM fails 2,009 times in 10,000,000 shots and
  correlated matching 491 times (Z basis): R = 4.09, 95% interval 3.75 to 4.47.
- R grows with the distance at all 8 combinations of basis and p (hypothesis H4). I
  have no derivation for how fast, and nothing says how it goes on beyond distance 11.

**2. At distance 3 it loses at small p.** Exact, Z basis: at p = 0.0002 R is about
0.285 (plain fails 3.5 times *less* often), at p = 0.001 it is 0.67 to 0.71. Sampled
in the main run: 0.67 at p = 0.001, 0.88 at 0.002, 0.93 at 0.003, 1.03 at 0.004. The cause
is worked example 3: single faults that fool only the correlated decoder. So the
hypothesis "better at every point" (H3) is **false**: 29 better, 4 worse, 1 undecided of
34, and every exception is at distance 3. The plan's amendment had predicted
this before the sampled runs, from the unit tests.

**3. The control: the gain comes from the link.**

| p | R in DEP, d = 3 | 5 | 7 | TWIN shots (15,000,000) decoded differently |
|---|---|---|---|---|
| 0.012 | 1.085 | 1.461 | 2.024 | 0 |
| 0.015 | 1.083 | 1.425 | 1.875 | 0 |
| 0.019 | 1.075 | 1.381 | 1.749 | 0 |
| 0.023 | 1.103 | 1.341 | 1.659 | 0 |
| 0.027 | 1.094 | 1.295 | 1.563 | 0 |
| 0.031 | 1.082 | 1.252 | 1.475 | 0 |

- DEP: correlated better at 18 of 18 points.
- TWIN (same rates, no link): plain MWPM fails as often as in DEP (0 of 18 points
  disagree), and the two decoders gave the same prediction on every one of
  90,000,000 shots.
- So for noise on the data qubits the gain is caused by the X-Z link. For CIRCUIT
  noise this is only suggested: there is no twin model for gate noise.

**4. The crossings move to higher p, but mostly out of the window.** p at which
neighbouring distances cross, with 95% intervals (statistical only); the plain column
is Phase 9's:

| Basis | Rate | Pair | Plain MWPM | Correlated matching |
|---|---|---|---|---|
| Z | per shot | 3, 5 | 0.00618 [0.00612, 0.00623] | no estimate in the window; roughly 0.0076 |
| Z | per shot | 5, 7 | 0.00739 [0.00735, 0.00744] | no estimate in the window; roughly 0.0086 |
| Z | per shot | 7, 9 | 0.00762 [0.00756, 0.00767] | no estimate in the window; roughly 0.0088 |
| Z | per round | 3, 5 | 0.01226 [0.01220, 0.01232] | no estimate in the window; roughly above 0.0136 |
| Z | per round | 5, 7 | 0.01172 [0.01167, 0.01177] | 0.01283 [0.01276, 0.01291] |
| Z | per round | 7, 9 | 0.01085 [0.01080, 0.01090] | 0.01194 [0.01188, 0.01200] |
| X | per shot | 3, 5 | 0.00617 [0.00611, 0.00622] | no estimate in the window; roughly 0.0077 |
| X | per shot | 5, 7 | 0.00670 [0.00665, 0.00675] | no estimate in the window; roughly 0.0083 |
| X | per shot | 7, 9 | 0.00705 [0.00701, 0.00709] | 0.00840 [0.00835, 0.00845] |
| X | per round | 3, 5 | 0.01153 [0.01147, 0.01158] | 0.01336 [0.01330, 0.01344] |
| X | per round | 5, 7 | 0.01071 [0.01066, 0.01076] | 0.01220 [0.01216, 0.01224] |
| X | per round | 7, 9 | 0.00987 [0.00983, 0.00992] | 0.01121 [0.01117, 0.01125] |

- The windows had been fixed in Phase 9 around the *plain* crossings. With correlated
  matching the per-shot curves cross above the window at 5 of 6 pairs, so by the rule
  written beforehand there is no estimate there, only a rough value without interval.
  Hypothesis H5 is "supported" at 1 of 6 pairs and undecided at the rest.
- The crossings still move with the distance for the correlated decoder too. **No
  threshold is estimated in this phase**, and "correlated matching raises the threshold
  by so much" is not a result.

**5. Three checks made afterwards (exploratory, rules written before each ran).**

- Our correlated decoder against Sinter's own, 5,000,000 fresh shots each: 13,335 and
  13,333 failures. They agree (E10.4).
- R in DEP at distance 3 jumps between p = 0.019 and 0.023 (table above). Exact
  counting shows why: the correlated decoder fails on 220 pairs of faults up to
  p = 0.019 and on 216 from p = 0.023; plain fails on 280 throughout. The decoder's answers
  on particular sets of faults switch as p changes. A real step, not noise (E10.4).
- One sample of the main run (X basis, distance 7, p = 0.004) was low by about three
  standard deviations. All 34 plain counts of part B were then compared with Phase 9's
  independent samples: 0 disagree (E10.5). The low sample moved both decoders' counts
  together, so R barely changed (2.01 there, 1.95 in the recheck).

**Reproduced and new.** Reproduced: Phase 9's plain counts (352 of 352 points, same
seeds) and PyMatching's statement that correlated matching is more accurate (here: from
distance 5 on). New to this repo, **not claimed new to the field**: the sizes of the
gain, the control experiment, the exception at distance 3. Whether these numbers are
published somewhere is UNVERIFIED; I did not search.

## Three questions

1. In worked example 1 both decoders fail on 8,041 shots. Suppose it had been 80,410
   and the two "only" counts were unchanged. Is the evidence that correlated matching
   is better now stronger, weaker or the same? What happens to R?
2. At distance 3 under CIRCUIT noise (Z basis) the exact R is 0.285 at p = 0.0002 and
   0.510 at p = 0.0005 (middles of narrow exact ranges). Without running anything:
   roughly what is R at p = 0.0001?
3. TWIN gave 0 differing predictions in 90 million shots. Why is that still not a
   proof that the two decoders are the same under TWIN noise? What would be?

## Pitfalls

- **Comparing two decoders on different samples.** It works, but wastes most of the
  information (worked example 2: the interval is two and a half times wider). Decode
  the same shots and count the four cases.
- **"Better on average" can hide "worse somewhere".** Correlated matching is better at
  29 of 34 points and worse exactly where one might use a small code at low noise.
  Always look at the smallest distance and the smallest p separately.
- **A control must change one thing.** TWIN keeps every rate that plain MWPM can see
  and removes only the link. A control with different rates would prove nothing.
- **Moving the window after seeing the data.** The correlated crossings fell outside
  Phase 9's windows. The honest outcome is "no estimate", plus a rough description. A
  new window chosen now would be a new experiment and would have to be labelled so.
- **Expecting smooth curves.** At distance 3 the decoder's choices switch at particular
  p. A step in a curve deserves a check, not a smoothing.
- **Explaining away an odd sample, or quietly replacing it.** The low sample was
  checked against independent data and left in the table, with a note.
- **Four comparisons, one p-value of 0.009.** With several tests, one small p-value
  is expected now and then. Decide the limit before looking (here 0.01 / 4), and
  recheck with more shots if it matters.
- **A ratio from few failures.** At distance 11 and p = 0.003 correlated matching failed
  only 491 (Z) and 572 (X) times in 10,000,000 shots. The intervals say how far to trust such an R.
- **Believing a mechanism for a black box.** What PyMatching does inside in worked
  example 3 is my reading (HYPOTHESIS). That its prediction is wrong is a fact.

## Answers

1. The same. The test looks only at the shots where exactly one decoder fails
   (2,035 against 934), and those did not change. R moves towards 1:
   (80,410 + 2,035) / (80,410 + 934) = 82,445 / 81,344 = 1.0135. The same absolute
   advantage is a smaller share of a larger number of failures.
2. About 0.16. One fault alone can fool the correlated decoder, so its failure rate
   has a part proportional to p; plain needs two faults, so its rate goes like p².
   Then 1/R = (something)/p + (a constant). From the two exact values:
   1/0.285 = 3.51 and 1/0.510 = 1.96, so the "something" is 0.000515 and the
   constant 0.93; at p = 0.0001 that gives 1/R = 5.15 + 0.93 = 6.08. (A two-term estimate by
   hand, not computed by the repo's code. The same formula gives 0.69 at p = 0.001,
   inside the exact range 0.67 to 0.71.) At still smaller p, halving p nearly halves R.
3. A sample shows only the syndromes that occurred. Rare syndromes on which the
   decoders might differ could be missing. A proof needs every syndrome: the unit test
   does that for distance 3 with 2 rounds (65,536 syndromes, all equal). For distances
   5 and 7 we have only the samples.

## Run it yourself

    pytest tests/test_correlated.py -q
    python scripts/phase10_exact.py                 # E10.1, about 80 s
    python scripts/phase10_pilot.py --report        # prints the pilot's tables again
    python scripts/phase10_compare.py --plot-only   # redraws the figure from saved counts
    python scripts/phase10_followup.py --report     # E10.4 again from the saved results
    python scripts/phase10_crosscheck.py            # E10.5, under a second, no sampling

The main run (`python scripts/phase10_compare.py`) takes about 80 minutes and refuses to
overwrite the saved counts.
