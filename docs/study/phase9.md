# Phase 9 study note: thresholds

Written by Claude Code for Kshitij. Claim labels as in the README. Every number below
was worked by hand or printed by the code in this repo on 2026-11-12.

Code: `src/qec/threshold.py`, the "sets of faults" part of `src/qec/decoders.py`,
`stats.two_sample_p_value`. Tests: `tests/test_threshold.py` and the Phase 9 parts of
`tests/test_decoders.py`, `tests/test_stats.py`, `tests/test_experiment.py`.
Experiments: `logs/experiment_log.md`, entries E9.1 to E9.4.
Figures: `figures/phase9_threshold.png`, `figures/phase9_low_p_check.png`.

## Prerequisites

- Phase 7: the memory circuit (prepare, measure the checks for r rounds, read out),
  detectors, and the four places where Stim puts noise.
- Phase 8: decoding by matching, built from Stim's list of error mechanisms; one
  basis counts one kind of logical error.
- Phases 0 and 1: failure counts are binomial; Wilson intervals.

## The idea in plain language

**Two forces.** A larger code has more qubits and more operations, so more things go
wrong in every shot. It also needs more things to go wrong before it fails (about
d/2 faults). At small noise p the second effect wins and the larger code is better.
At large p the first wins and the larger code is worse. The p where this turns over,
for codes growing without limit, is the **threshold**. (ESTABLISHED idea.)

**How it is looked for.** Take distances 3, 5, 7, ... and several values of p. For
each pair (d, p) run the memory circuit many times, decode every shot, count the wrong
ones. Plot the failure rate against p, one curve per distance. Below the threshold
the curves are ordered "larger is lower", above it "larger is higher", so somewhere
they cross.

**What we can and cannot measure.** We can measure where the curves of two finite
distances cross. The threshold is a statement about distances going to infinity. The
two are the same only if the crossing has stopped moving with d. Checking that is
most of the work of this phase.

**Noise model.** Circuit-level depolarizing noise: every gate, every reset, every
measurement and every round of waiting can fail, all with the same p
(`surface.memory_circuit(d, d, p=p)`, details in `docs/noise_models.md`). The checks
are measured d times (rounds = d), because a single wrong measurement must not be
believed.

**Per shot and per round.** A shot of the experiment has d rounds. Suppose each round
flips the stored bit with chance e, independently. The bit is wrong at the end if an
odd number of rounds flipped it, which has chance

    s = (1 - (1 - 2e)^d) / 2        (about d times e when e is small)

(DERIVED; tested against a listing of all outcomes.) So "failure rate per shot" charges
the larger code for running longer, and "failure rate per round" (e, obtained by
solving the formula) does not. Both are legitimate, they answer different questions,
and **their curves cross at different p**. The formula treats all rounds alike, which
the first and last round are not, so e is a convention.

**The decoder with noisy checks.** Stim lists every independent fault of the circuit:
its probability, the detectors it fires, whether it flips the observable. For
distance 3 with 3 rounds there are 219 of them (Z basis). PyMatching turns the list
into a graph in space and time and pairs up the fired detectors, as in Phase 8.

**An exact check at small p.** No formula gives the failure rate with noisy checks.
But faults are independent, so the chance that exactly a given set of faults happens
is a product, and the failure probability is a sum over sets of faults on which the
decoder is wrong. Trying all sets of up to three faults (1.7 million at distance 3)
gives a lower bound; adding the chance of four or more faults gives an upper bound.
(DERIVED from Stim's list; E9.1 compares 2.2×10⁹ sampled shots with it.)

**Sinter.** A tool that runs such sweeps on all processor cores and saves its counts
as it goes. It has no seed, so a Sinter run cannot be repeated shot for shot. Every
fit point is therefore sampled a second time by our own seeded pipeline, and the two
samples are compared.

**Estimating a crossing.** Two methods, both written and tested before any data:

- *Pair crossing.* For two neighbouring distances, fit log(rate) as a quadratic in
  log(p) inside a window around the crossing, and solve for where the two fits are
  equal. Tested on the exact curves of Phase 8, where the answer is known (0.09252):
  off by 0.000001.
- *Scaling fit.* One formula for all distances: rate = a + b x + c x² with
  x = (p - p_th) d^(1/nu). At p = p_th every distance gives the same rate a, so p_th is
  where all the curves would meet if they met in one point. Its chi-square says
  whether they do.

**Uncertainty: the bootstrap.** Each count k out of n shots is replaced by a random
draw from Binomial(n, k/n), the whole estimate is repeated, and this is done 2000
times. The middle 95% of the results is the interval. It answers "how much would the
estimate move with fresh samples?" and nothing else: not "is the model right?".

## Worked example 1: per shot and per round, with real counts

Z basis, p = 0.0122, 1,000,000 shots each (E9.3, Sinter sample, SIMULATED):

| Distance | Rounds | Failures | Per shot s | Per round e |
|---|---|---|---|---|
| 3 | 3 | 82,563 | 0.082563 | 0.029192 |
| 5 | 5 | 129,969 | 0.129969 | 0.029214 |

By hand for d = 3: solve s = (1 - (1 - 2e)^3) / 2 for e.

    1 - 2s = 1 - 0.165126 = 0.834874
    cube root of 0.834874 = 0.941615
    e = (1 - 0.941615) / 2 = 0.029192

For d = 5 take the fifth root of 1 - 2 × 0.129969 = 0.740062, which is 0.941572, so
e = 0.029214.

Per shot, distance 5 looks much worse (13.0% against 8.3%). Per round the two are
equal (2.92%). So p = 0.0122 is where the *per-round* curves of 3 and 5 cross (the fit
gives 0.01228), while their *per-shot* curves crossed long before, near 0.0062.
Neither is wrong. "Which code keeps a bit better for one round?" and "which
experiment of d rounds fails less often?" are different questions.

## Worked example 2: the exact check at distance 3

Distance 3, 3 rounds, Z basis, p = 0.0002 (DERIVED from Stim's list of faults):

- 219 independent faults. Their probabilities add up to about 171 p = 0.034, so most
  shots have no fault at all.
- One fault alone never makes the decoder fail (0 of 219). That is what "distance 3
  corrects one fault" means with noisy checks.
- Pairs: 219 × 218 / 2 = 23,871. The decoder fails on 3,483 of them. Adding
  (chance that exactly this pair happens) over those gives 3.0596×10⁻⁵.
- Triples: 1,726,669, of which 499,285 fail. They add 0.0874×10⁻⁵.
- Lower bound = 3.1470×10⁻⁵. The chance of four or more faults adds at most
  0.0051×10⁻⁵, so the upper bound is 3.1521×10⁻⁵.

In 400,000,000 shots the bounds predict between 12,588 and 12,608 failures. Sampled
(E9.1, SIMULATED): 12,624 with Sinter and 12,617 with our seeded pipeline. One standard
deviation of such a count is about 112, so both agree with the bounds.

Because the pairs dominate, the rate goes like p²: at p = 0.0005 the bound is
1.947×10⁻⁴, which is 6.2 times larger for 2.5 times the noise (2.5² = 6.25).

## Worked example 3: one crossing from the counts

Failures in 1,000,000 shots, Z basis, per shot (E9.3, SIMULATED):

| p | d = 3, Sinter | d = 5, Sinter | d = 3, seeded | d = 5, seeded |
|---|---|---|---|---|
| 0.0060 | 23,920 | 23,085 | 24,073 | 23,216 |
| 0.0062 | 25,372 | 25,652 | 25,628 | 25,318 |
| 0.0064 | 27,118 | 27,586 | 26,960 | 27,738 |

At 0.0060 distance 5 is better in both samples, at 0.0064 it is worse in both. At
0.0062 the two samples disagree about which is better. That is noise: one standard
deviation of a count near 25,500 is about 160, so a difference of 300 between two
counts means little. Two grid points cannot place the crossing better than "between
0.0060 and 0.0064". The fit uses all 22 points of the window and gives 0.00624
[0.00619, 0.00629] (Sinter) and 0.00618 [0.00612, 0.00623] (seeded).

## What came out (E9.3, SIMULATED)

1.284×10⁹ shots, distances 3 to 11, rounds = distance, 93 minutes on 10 cores.
The p at which neighbouring distances cross, Sinter sample, with 95% intervals
(statistical only):

| Pair | Z, per shot | Z, per round | X, per shot | X, per round |
|---|---|---|---|---|
| 3, 5 | 0.00624 [0.00619, 0.00629] | 0.01228 [0.01222, 0.01233] | 0.00613 [0.00608, 0.00618] | 0.01152 [0.01147, 0.01158] |
| 5, 7 | 0.00740 [0.00735, 0.00745] | 0.01168 [0.01163, 0.01173] | 0.00677 [0.00672, 0.00682] | 0.01068 [0.01064, 0.01073] |
| 7, 9 | 0.00759 [0.00754, 0.00765] | 0.01089 [0.01083, 0.01094] | 0.00700 [0.00696, 0.00705] | 0.00983 [0.00979, 0.00987] |
| 9, 11 | 0.00777 [0.00773, 0.00782] | 0.01029 [0.01024, 0.01033] | 0.00705 [0.00701, 0.00709] | 0.00932 [0.00927, 0.00936] |

- **The crossings have not stopped moving.** Per shot they rise with the distance, per
  round they fall. The intervals of neighbouring rows do not overlap, with one
  exception: X basis, per shot, the pairs 7, 9 and 9, 11 (0.00700 and 0.00705). Per
  round the same two pairs are still 0.0005 apart, so this is not yet "stopped".
- **The one-formula fit does not describe the curves.** Chi-square per degree of
  freedom should be near 1; it is 86 (Z, per shot, all five distances). The fit's own
  answer, 0.007167 with interval [0.007159, 0.007174], is therefore the crossing of a
  model that does not fit.
- **By the rule written before the run, no number of this phase is called a threshold
  estimate.** The honest result is the table above.
- HYPOTHESIS: if the per-shot crossings keep rising and the per-round crossings keep
  falling to a common limit, the threshold of this model with this decoder lies between
  about 0.0078 and 0.0103 (Z basis). The run does not show that they do.
- The UNVERIFIED recollection "around 1%" is in the same region as these crossings
  (0.6% to 1.2%). That is all that can be said.
- Sinter and the seeded pipeline agree at all 440 fit points (E9.3), and the bootstrap
  intervals contain the truth about 95% of the time on synthetic data where the model
  is right (E9.4: 382 of 399 and 191 of 200).
- Far below the crossings the code does what it should: at p = 0.001 (Z basis) each
  step in distance divides the failure rate by 6 to 8 (7.7×10⁻⁴ at d = 3 down to
  3×10⁻⁷ at d = 11, the last from only 3 failures in 10,000,000 shots).

**Why would the per-shot crossing sit lower and creep up?** A toy model (DERIVED, by
hand; the assumption is the toy part): suppose the per-round rate were exactly
A (p / p_th)^((d+1)/2). Then all per-round curves cross at p_th. The per-shot rate is
about d times that, and d (p/p_th)^((d+1)/2) = (d+2) (p/p_th)^((d+3)/2) gives
p = p_th × d / (d + 2): 60%, 71%, 78%, 82% of p_th for our four pairs. So per-shot
crossings must lie below and approach slowly. The toy model is not accurate near the
crossing and does not explain why the per-round crossings fall. It explains a
direction, not our numbers.

## Three questions

1. At p = 0.0122 distance 5 fails in 13.0% of shots and distance 3 in 8.3%. Someone
   concludes "at this noise the larger code is worse". What is missing?
2. The scaling fit gives 0.007167 with a 95% interval of ±0.000007. Why is this not
   "the threshold, known to 0.1%"?
3. At distance 3 and p = 0.0002 the failure rate is about 3.1×10⁻⁵. Without running
   anything: roughly what do you expect at p = 0.0001, and why?

## Pitfalls

- **Mixing per shot and per round.** Here they differ by a factor 1.3 to 2 in the
  crossing. A number from a paper means nothing until you know which one it is, how
  many rounds were run, and which noise model and decoder were used.
- **Reading a threshold off a plot.** In the top row of the figure the curves seem to
  meet in one point. Zoomed in (middle row), they do not.
- **A narrow interval is not a correct answer.** The bootstrap interval says how much
  sampling noise moves the estimate. If the fitted formula is wrong, the interval is
  narrow around the wrong thing. Look at chi-square first.
- **Choosing the window after seeing the data.** The window changes the answer. That is
  why a pilot with its own shots chose the windows by a written rule, and why the
  pilot's counts are not in the estimates.
- **Few failures.** 3 failures in 10,000,000 shots is a rate "between 1×10⁻⁷ and
  9×10⁻⁷". Such points are in the figure and in no estimate.
- **One basis is one kind of error.** The X-basis experiment crosses at lower p than
  the Z-basis one here. A real memory has to survive both kinds.
- **Sinter cannot be re-run shot for shot.** It has no seed. The seeded half of the
  data can.
- **Editing code during a run.** The run records the git commit; if files change
  while it runs, that record no longer describes it (decision D9.12).

## Answers

1. A shot of distance 5 runs 5 rounds, a shot of distance 3 only 3. Per round both
   fail at 2.92%. "Worse per experiment" is true; "worse at keeping a bit for a given
   time" is not shown. The statement needs its metric.
2. The interval assumes the formula is right. Chi-square/dof is 86, so it is not: the
   five curves do not meet in one point. The pair crossings move from 0.0062 to 0.0078
   with the distance, a hundred times more than the interval. And a threshold is about
   infinite distance, which five finite distances do not reach.
3. About a quarter, so roughly 8×10⁻⁶. No single fault makes distance 3 fail; it takes
   two, and the chance of a given pair is proportional to p². (A leading-term estimate
   worked by hand, not computed by the code. The exact bounds at 0.0002 and 0.0005
   differ by a factor 6.2 where p² predicts 6.25.)

## Run it yourself

    pytest tests/test_threshold.py -q
    python scripts/phase9_low_p_check.py            # about 75 s
    python scripts/phase9_pilot.py --report         # prints the pilot's table again
    python scripts/phase9_threshold.py --plot-only  # redraws the figure from saved counts
    python scripts/phase9_bootstrap_calibration.py  # about 20 s

The full sweep (`python scripts/phase9_threshold.py`) takes about 95 minutes and
refuses to overwrite the saved counts.
