# Chapter 23. The Phase 9 Investigation, Read Critically

*Volume III, Chapter 23. Version 1 (2026-11-26). Status: drafted and checked. Estimated study time: 4–6 hours.
Target level: L4 (judge a research result: what the plan allowed, what the data show, what would change the conclusion).*

*Section numbering.* The syllabus outline numbers this chapter's topics 23.1–23.7; here they are D.1–D.7 in the same order. Chapter 22 explained the *methods*
(crossings, per shot vs per round, scaling fits, bootstrap, pilot windows). This chapter applies them to experiment E9.3 and asks what the result is worth.

---

## A. Learning objectives

After this chapter you should be able to:

1. **State** E9.3's plan and its headline rule, and apply the rule to the stored results yourself.
2. **Read** every panel of `figures/phase9_threshold.png` and say which numbers each one shows.
3. **Reconstruct** the main numbers of E9.3 from the raw counts: crossings, steps, the Sinter-vs-seeded check, and the scaling-fit misfit.
4. **Explain** why no threshold is claimed, and why that is the honest outcome rather than a failure.
5. **Name** what would change the conclusion (more distances, other numbers of rounds, other decoders) and estimate what it would cost.
6. **Describe** the unexplained difference between the $X$ and $Z$ bases and the hypotheses about it.
7. **Work** with the raw data files to check a claim of your own.

## B. Prerequisite check

| Topic | Source | Used in |
|---|---|---|
| Crossings, drift, per shot vs per round (22.3), estimators, $\chi^2$, bootstrap, pilot rule | Chapter 22 (all of it) | everywhere |
| Fisher's test, Bonferroni, the follow-up rule | Chapter 21 §D.4–D.6 | D.3 |
| E9.1: the decoding pipeline checked against exact bounds at $d = 3$ | Chapter 21 §D.8 | D.4, D.6 |
| The $X$/$Z$ detector firing gap and its position effect (C8) | Chapter 17 §D.6 | D.6 |
| The noise convention behind every number | Chapter 20 §D.2 | D.4, D.5 |

Every number below was recomputed by `docs/learning_companion/verification/verify_ch23.py` from `results/phase9_threshold.csv`, `results/phase9_threshold.json`,
`results/phase9_pilot.json` and `results/phase9_low_p_check.csv` (L24).

## C. Motivation and intuition

Phase 9 spent 1.284 billion shots and 93 minutes on 10 cores to find where the logical-error curves of the surface code cross. Its conclusion is a *list of crossings
that are still moving*, plus the sentence "no number of this phase is called a threshold estimate".

It is tempting to read that as "the experiment failed". It did not. The plan said in advance what result would count as a threshold estimate, and the data did not meet
it. Reporting that faithfully is what makes the other numbers trustworthy. This chapter teaches you to read a result the way a referee would:
- What exactly was promised?
- What exactly was found?
- Where could it be wrong?
- What would it take to say more?

## D. Formal theory

### D.1 The plan and the headline rule (D9.16)

**The plan** (docstring of `scripts/phase9_threshold.py`, committed before the run; E9.3):
- rotated surface code, $d = 3, 5, 7, 9, 11$, $r = d$ rounds;
- circuit-level noise with all four Stim settings equal to $p$; MWPM;
- both bases, analysed separately;
- two samplers: Sinter (no seed) and the repository's seeded pipeline;
- fit points $p = 0.0050, 0.0052, \ldots, 0.0136$ (44 values), $10^6$ shots per point and sampler;
- windows from the pilot (Chapter 22 §D.8);
- pair crossings and scaling fits, per shot and per round, with 2,000 bootstrap redraws each;
- Sinter against seeded at all 440 fit points, by Fisher's test with Bonferroni level $0.01/440$.

**The headline rule.** The scaling fit of all five distances (Z basis, Sinter, per shot) is reported as "the crossing of these five curves". It may be called a **threshold
estimate** only if *both* hold:
- (i) its $\chi^2/\text{dof} < 2$;
- (ii) the 95% intervals of the two largest pairs, (7,9) and (9,11), overlap.

The per-round analysis is reported with the same weight.

**Applied** (verified from the JSON):

| Metric | Scaling fit $p_{th}$ [95%] | $\chi^2/\text{dof}$ | (7,9) interval | (9,11) interval | Overlap? | Threshold estimate? |
|---|---|---|---|---|---|---|
| per shot | 0.007167 [0.007159, 0.007174] | 86.4 | [0.007541, 0.007646] | [0.007725, 0.007821] | no | **no** |
| per round | 0.011206 [0.011198, 0.011214] | 91.7 | [0.010834, 0.010936] | [0.010242, 0.010333] | no | **no** |

Either condition alone decides:
- (i) $\chi^2/\text{dof}$ is 43 times the limit;
- (ii) per shot, the (9,11) interval starts 0.000079 above the end of the (7,9) interval.

**Is the rule sensible? (L4 judgement.)**
- *Condition (i)* tests whether one formula with one meeting point describes all curves. It is the natural test of (22.4).
- *Condition (ii)* asks whether the crossings have stopped moving at the largest sizes available. That is the operational meaning of "finite size no longer matters".

Both were fixed before the data. Two weaknesses are worth seeing:
- (ii) is a test of *no detectable drift*. With more shots the intervals shrink, so a drift too small to matter could still fail it. With fewer shots, a real drift could pass.
- The rule was written for the $Z$ basis only (D9.17).

Neither weakness matters here: both conditions fail by wide margins.

### D.2 A walk-through of the figure

`figures/phase9_threshold.png` has six panels.
1. **Top left: all points, per shot, log-log** ($Z$, Sinter). The curves fan out at small $p$ (Chapter 22 §D.2) and cross inside the shaded window (0.005–0.0088). At
   $p = 0.001$ the $d = 11$ point shows a long error bar: 3 failures in $10^7$ shots, Wilson $[1.0, 8.8]\times10^{-7}$.
2. **Top right: the same per round.** The crossing region sits near 0.01; the curves are closer together because the per-round rate does not charge the larger code for its
   extra rounds.
3. **Middle left: the per-shot window on linear axes, with the scaling fit** ($\chi^2/\text{dof} = 86.4$). The fitted curves meet at one dashed line by construction. The points do
   not follow them, and the misses are systematic (computed from the residuals): **every** $d = 3$ point lies below its fitted curve, every $d = 5$ and $d = 7$ point above,
   and all but one $d = 11$ point below, by up to 15.6 standard errors. A model that fitted would scatter its misses at random. This pattern is what $\chi^2/\text{dof} = 86$ measures. (My
   first reading of the figure, "$d = 3$ below at large $p$, above at small $p$", was wrong; the residuals settled it.)
4. **Middle right: the same per round** (91.7).
5. **Bottom left: the pair crossings with intervals.** Per shot (blue) rising, per round (orange) falling; squares ($X$) below circles ($Z$); open symbols (seeded) next to filled
   ones (Sinter). The intervals are smaller than the markers.
6. **Bottom right: Sinter minus seeded, in standard errors**, at all 440 fit points. 419 of 440 (95.2%) lie within ±1.96, and the largest $|z|$ is 3.2 (computed).

**What counts and what does not** (verified):
- 940 points in all: 440 fit points per sampler, plus 60 Sinter-only points for panels 1–2.
- No figure-only point is used in an estimate.
- The ten points with fewer than 1,000 failures are all figure-only. Every point used in an estimate has at least 4,469 failures.

### D.3 The numbers

**Pair crossings (Sinter; SIMULATED, recomputed in Chapter 22 §D.5):**

| Pair | Z, per shot | Z, per round | X, per shot | X, per round |
|---|---|---|---|---|
| 3, 5 | 0.00624 | 0.01228 | 0.00613 | 0.01152 |
| 5, 7 | 0.00740 | 0.01168 | 0.00677 | 0.01068 |
| 7, 9 | 0.00759 | 0.01089 | 0.00700 | 0.00983 |
| 9, 11 | 0.00777 | 0.01029 | 0.00705 | 0.00932 |

**How they move** (verified):

| Metric, basis | Steps from pair to pair | Shrinking? |
|---|---|---|
| per shot, $Z$ | +0.00115, +0.00020, +0.00018 | yes |
| per shot, $X$ | +0.00064, +0.00023, +0.00005 | yes |
| per round, $Z$ | −0.00061, −0.00079, −0.00060 | no |
| per round, $X$ | −0.00084, −0.00085, −0.00051 | not clearly |

Among all neighbouring intervals (2 samplers × 2 bases × 2 metrics × 3 neighbours), the only overlap is $X$, per shot, (7,9) with (9,11), in both samples (verified). The
rule would still fail there: the $X$ scaling fit has $\chi^2/\text{dof} = 41.4$, and per round the same pairs are 0.0005 apart.

**The scaling fits fail everywhere**: $\chi^2/\text{dof}$ from 41.4 to 155.9 with all five distances, 6.2 to 56.4 without $d = 3$ (verified). Dropping the smallest code helps, but not
enough.

**Sinter against seeded: PASS** (recomputed from the CSV with Fisher's test):
- None of 440 p-values is below $0.01/440 = 2.3\times10^{-5}$; the smallest is 0.0015.
- 21 are below 0.05, where 22 are expected; $\Pr(\ge 21) = 0.62$, so no follow-up.
- Of the 24 pairs of estimates (16 crossings and 8 scaling fits per sampler), the largest difference is 1.98 combined bootstrap standard deviations ($X$, per shot, (5,7)). One of 24 exceeds
  1.96, where 1.2 would be expected by chance.

*What the agreement shows, and what it does not.* Two samplers with different random numbers agree, so the counts are not distorted by the sampling code. But **both use the same
Stim circuit, the same detector error model and the same PyMatching decoder**. A mistake shared by those (in the circuit, the error model or the decoder) would pass this check unnoticed.
The only independent check of the pipeline is E9.1's exact bounds, and only at $d = 3$ and small $p$ (Chapter 21 §D.8; open question B5).

### D.4 Why no threshold is claimed

Three independent reasons, each enough on its own.
1. **The crossings are still moving.** Per shot, the drift from (3,5) to (9,11) is 0.00153 in the $Z$ basis. That is 16 times the full width of the (9,11) interval (verified). Nothing in five
   distances shows where the drift stops.
2. **The two metrics disagree.** For the largest pair the per-round crossing is 0.0025 ($Z$) and 0.0023 ($X$) above the per-shot one. A threshold, the limit $d\to\infty$, should not depend on
   the metric. At these sizes it does.
3. **The one-formula model does not fit.** $\chi^2/\text{dof} = 86$: the fitted $p_{th}$ and its ±0.00001 interval belong to a model the data reject (Chapter 22 §D.6).

**What can be said** (HYPOTHESIS in the repository, not an estimate). If the per-shot crossings keep rising and the per-round crossings keep falling towards a common limit,
that limit lies between the two values for the largest pair: **about 0.0078 to 0.0103** in the $Z$ basis, **0.0071 to 0.0093** in the $X$ basis (verified). Chapter 22's toy model
(22.2) gives one reason to expect the per-shot crossings to rise. Nothing in the data shows that the per-round ones keep falling.

**The comparison with "around 1%".** The repository puts its crossings (0.6%–1.2%) next to an UNVERIFIED recollection that circuit-level thresholds are "around 1%" (open question A1). The
crossings are in that region, and that is all: the recollection is for an unknown noise model, convention and decoder (Chapter 20 §D.2).

*Was this the right call?* The alternatives were recorded and rejected (D9.16):
- quoting the fit without $d = 3$ ($\chi^2/\text{dof}$ still 6–56);
- extrapolating the crossings in $1/d$, a new estimator chosen after seeing the data.

Either would have produced a number. Neither number would have been supported by a rule fixed in advance. Reporting the list is the result the plan allowed.

### D.5 What would change the conclusion

**More distances.** If the crossings of (11,13) and (13,15) moved by much less than their intervals, condition (ii) could pass. *Cost.* The pilot measured 0.8, 6.2, 22.7, 59.1 and 134.2
core-seconds per million shots for $d = 3$ to 11 (verified). Between $d = 9$ and 11 the cost grows like $d^{4.1}$. Extrapolated (HYPOTHESIS): $d = 13$ costs about 260 core-seconds per
million shots, so one more distance on the same grid (44 points, two bases, $10^6$ shots) is about 6 core-hours with one sampler. To keep the crossing intervals as narrow at larger $d$ would
need more shots (Chapter 21 §D.9).

**Other numbers of rounds.** $r = d$ was a choice. With $r = 2d$, or a fixed $r$, the per-shot rates and their crossings change. The per-round conversion (22.3) assumes all rounds alike, and
the first and last rounds weigh less as $r$ grows. Whether the crossings depend on $r$ is open question **B4**. It is the top-ranked advanced contribution in the consolidated document.

**A better scaling model.** Finite-size scaling analyses in the literature often add correction terms for small $d$ (recalled, UNVERIFIED). Adding one now would be a new estimator chosen after the
data, and would need its own plan.

**Other decoders.** Correlated matching moves the crossings to higher $p$ (Phase 10; Chapter 25). The per-shot crossings fell outside Phase 9's windows (open item R1).

**What would not change it.** Re-running the same five distances with more shots. The intervals would shrink and the drift would become *more* significant, not less.

### D.6 Unexplained: the $X$ basis versus the $Z$ basis

**Observation** (SIMULATED, re-derived):
- *Crossings.* The $X$ basis crosses at lower $p$ than the $Z$ basis in all 12 Sinter rows (8 pair crossings and 4 scaling fits), by 0.0001 to 0.0011. The exception in spirit
  is (3,5) per shot in the seeded sample, where the two differ by only 0.00001.
- *Failures.* The $X$ basis fails more often than the $Z$ basis at 249 of 250 Sinter points. The one exception is $d = 9$ at $p = 0.001$, which rests on 16 vs 24 failures.
- *Size of the gap at $d = 3$.* At $p = 0.001$ the $X$ basis has 11% more failures (8,574 vs 7,730). E9.1's exact lower bounds differ by 13.0–13.2% between the bases for
  $p = 0.0002$–0.001 (verified). So at $d = 3$ the gap is *exact*, not noise.

**Why?** Open question **B1**. The repository's HYPOTHESIS: the $X$-type measure qubits have two extra H gates per round, each with its own depolarizing noise (Chapter 20 §D.1: 24 H
locations at $d = r = 3$), and the $X$-basis memory is decided by the $X$-type checks. Chapter 17 §D.6 found a related asymmetry in detector firing rates, part of which is a position effect
(proposal C8). Neither explains the size of the logical gap. A clean test would remove the noise after the H gates and see whether the gap closes. That is a controlled experiment, B1's
suggested route, not yet done.

**Consequence.** Each basis counts one kind of logical error (D9.9). A memory that must survive both kinds is limited by the worse one, here the $X$ basis. Its crossings are the
more relevant ones for "keep a qubit", and they are the lower ones.

### D.7 Working with the raw data

Every claim in this chapter can be checked from four files:

| File | What it holds | Use |
|---|---|---|
| `results/phase9_threshold.csv` | all 940 points: sampler, basis, $d$, $r$, $p$, shots, count, Wilson interval, flags `fit_point` and `used_in_an_estimate`, Stim seed, core-seconds | rates, crossings, tests |
| `results/phase9_threshold.json` | all estimates (value, interval, sd, failures), all 440 comparisons, the windows, the headline evaluation | the stored answers to compare with |
| `results/phase9_threshold_sinter_raw.csv`, `results/phase9_threshold_seeded_raw.jsonl` | the counts as each sampler saved them | provenance |
| `results/phase9_pilot.csv`, `results/phase9_pilot.json` | the pilot's counts and the windows it produced | Chapter 22 §D.8 |

A good habit (L24): **recompute before you quote**. The verification scripts of Chapters 22–23 recompute all 32 pair crossings, the scaling fit, all 440 Fisher tests and the windows from these
files, and they agree with the stored values. The seeded half can even be regenerated shot for shot, because each row stores its Stim seed, built by the documented formula (verified for one
point). The Sinter half cannot: Sinter takes no seed (E9.3 caveat 5).

## E. Worked examples

### Example 23.1 (introductory): applying condition (ii)

Per shot, (7,9) is $[0.007541, 0.007646]$ and (9,11) is $[0.007725, 0.007821]$. Two intervals overlap if each starts before the other ends. Here $0.007725 > 0.007646$: no overlap, so condition
(ii) fails (verified).

### Example 23.2 (introductory): is 21 of 440 suspicious?

At level 0.05, a correct pair of samplers gives about $0.05\times440 = 22$ small p-values, with standard deviation $\sqrt{440\times0.05\times0.95} = 4.6$. 21 is entirely ordinary;
$\Pr(\ge 21) = 0.62$ (verified).

### Example 23.3 (project-related): one $p$, two stories

At $p = 0.0074$ ($Z$, Sinter) the per-shot counts are 34,927, 40,452, 40,587, 39,624 and 37,835 for $d = 3$ to 11. They rise up to $d = 7$ and then fall: 0.0074 lies above the (3,5) and (5,7)
per-shot crossings and below (7,9) and (9,11). Per round the same counts give 0.01192, 0.00837, 0.00601, 0.00457, 0.00356: every larger code is better, because 0.0074 is below all per-round
crossings (verified).

### Example 23.4 (project-related): the cost of one more distance

Using the pilot's growth $d^{4.1}$ between 9 and 11: $134\times(13/11)^{4.1} \approx 266$ core-seconds per million shots at $d = 13$. On 44 points × 2 bases × $10^6$ shots that is about 6.5
core-hours for one sampler (HYPOTHESIS: an extrapolation, not a measurement).

## F. Visual summary

```
  PLAN        d = 3..11, r = d, circuit noise (one p), MWPM, Z and X, Sinter + seeded, 44 fit points x 1e6 shots
  RULE        "threshold estimate" iff chi2/dof < 2 AND (7,9) and (9,11) intervals overlap   (Z, Sinter, per shot)
  RESULT      chi2/dof 86.4 (per round 91.7); no overlap  ->  NO threshold claimed; result = the list of crossings
  CROSSINGS   per shot rising   Z 0.00624 0.00740 0.00759 0.00777   (steps shrinking)
              per round falling Z 0.01228 0.01168 0.01089 0.01029   (steps not shrinking)
              X lower than Z in 12/12 rows; X fails more at 249/250 points; at d=3 the gap is exact (13%)
  CHECK       Sinter vs seeded: 0/440 disagree, 21 below 0.05 (22 expected)   -- same circuit, DEM, decoder!
  HYPOTHESIS  limit between 0.0078 and 0.0103 (Z), 0.0071 and 0.0093 (X)
  WOULD HELP  d = 13, 15 (~6 core-h per distance and sampler), other r (B4), X/Z test (B1), independent pipeline check (B5)
```

## G. Connection to the repository

| Concept | Where | Notes |
|---|---|---|
| Plan, headline rule | `scripts/phase9_threshold.py` (docstring); `logs/decisions.md` D9.16–D9.17 | fixed before the run |
| Result | `logs/experiment_log.md` E9.3; `docs/study/phase9.md` "What came out" | |
| Figure | `figures/phase9_threshold.png` | redrawn once from saved results (D9.18), no number changed |
| Data | `results/phase9_threshold.csv`, `results/phase9_threshold.json`, raw sampler files | D.7 |
| Sinter vs seeded | `threshold.collect`, `threshold.seeded_sweep`, `experiment.compare_counts` | D.3 |
| Cost guide | `results/phase9_pilot.json`; `project-state.md` §7 | D.5 |
| Open questions | B1 ($X$ vs $Z$), B4 (rounds), B5 (independent check at $d \ge 5$); A1 ("around 1%") | `docs/learning_companion/05_reference_material/open_questions.md` |

**Annotated excerpt** (`scripts/phase9_threshold.py`, docstring):

```text
Headline    ... the scaling fit over all five distances, Z basis, Sinter sample, per shot. It is
            reported as "the crossing of these five curves". It may be called a threshold
            estimate only if its chi-square/dof is below 2 AND the 95% intervals of the two
            largest pairs (7, 9 and 9, 11) overlap. Otherwise the result of this phase is the
            list of crossings and how they move with the distance.
```

Purpose: it decides the wording of the result before the data exist, so that the result cannot be talked up afterwards.

## H. Common misconceptions

1. **"No threshold estimate means the experiment failed."** The experiment measured the crossings precisely and showed that they drift. The plan said in advance that this result is
   not a threshold (D.1, D.4).
2. **"Sinter and seeded agree, so the pipeline is verified."** They share the circuit, the error model and the decoder. Only E9.1 checks the pipeline independently, at $d = 3$ (D.3).
3. **"The scaling fit gives the threshold to ±0.00001."** That is the interval of a rejected model (D.4).
4. **"More shots would settle it."** More shots make the drift more significant. Larger distances, or another design, are needed (D.5).
5. **"The $X$/$Z$ difference is noise."** At $d = 3$ it is exact (13%), and it holds at 249 of 250 points (D.6).
6. **"0.6%–1.2% confirms the 1% threshold."** It is in the same region as an unverified recollection about an unknown model (D.4).

## I. Exercises

Solutions: [solutions/ch23_solutions.md](solutions/ch23_solutions.md). Hints are at the end of this section.

### Beginner (conceptual)

**23.1** In your own words, why does the headline rule need *two* conditions? Give a situation in which (i) passes and (ii) fails, and one with the reverse.

**23.2** Why is it important that the headline rule was written before the run? What could go wrong otherwise?

**23.3** Which panel of the figure would you show to someone who claims "the curves meet in one point"? Why?

### Mathematical and computational

**23.4** With 440 independent tests at level 0.05, what is the probability of at least 30 small p-values if all points agree? Use `stats.binomial_tail`.

**23.5** If the per-shot crossings followed the toy model (22.2) exactly, with $p_{th} = 0.0103$, what would the (9,11) and (11,13) crossings be? Compare with the data.

**23.6** The (9,11) per-shot interval has full width 0.0000958 from $10^6$ shots per point. Roughly how many shots per point would halve it? (Chapter 21 §D.1.)

**23.7** ⭑ Suppose the per-round crossings fall like $c_\infty + A/d$ for the pairs (5,7), (7,9), (9,11) (take $d$ as the smaller distance). Fit $c_\infty$ and $A$ from two of them and predict the
third. Is this a legitimate estimate of the threshold? (Answer in terms of D9.16.)

### Project-related

**23.8** At $p = 0.0074$ ($Z$, Sinter), list the per-shot and per-round rates for all five distances and explain the two different orders (Example 23.3).

**23.9** Take the seeded row $Z$, $d = 11$, $p = 0.005$ and rebuild its Stim seed from the documented formula. (Optional, about 70 s: regenerate its count with
`decoders.count_stim_failures` and the batch size of `threshold.batch_size`.)

**23.10** Compute, for every $p$ in the fit grid and $d = 3$, the ratio of $X$ to $Z$ failures (Sinter). Does it change with $p$?

### Substantial independent exercise

**23.11** *A referee report on E9.3.* Write a one-page referee report on E9.3. *Acceptance criteria:*
- (a) a summary of the claim in three sentences, using the repository's own words where possible;
- (b) at least three numbers recomputed by your own code from the CSV, with the code attached;
- (c) the strongest objection you can find that this chapter does *not* raise, with a reason;
- (d) one concrete follow-up experiment, with a written pass rule and a cost estimate.

### Hints

- 23.1: a scaling form that fits but crossings that drift slightly; overlapping intervals but a bad overall fit.
- 23.2: Chapter 21 §D.6 (forking paths).
- 23.3: one panel shows the misfit pattern.
- 23.4: `stats.binomial_tail(30, 440, 0.05)`.
- 23.5: $x = d/(d+2)$.
- 23.6: the width scales like $1/\sqrt{\text{shots}}$.
- 23.7: two equations, two unknowns; was this estimator in the plan?
- 23.8: `threshold.per_round_rate`.
- 23.9: seed × 100000 + 92000 + 1000 × basis number + 100 × distance number + $p$ index, with zero-based numbers.
- 23.10: filter the CSV by sampler, basis and $d$.
- 23.11: look at what the shared decoder and error model cannot catch, or at the choice $r = d$.

## J. Chapter summary

**Main concepts.**
- The headline rule, fixed before the run, allowed "threshold estimate" only if the scaling fit fitted and the largest crossings had stopped moving. Neither held, so the result is the list of
  crossings.
- The figure shows the fan-out, the drift, the misfit of the scaling fit, and two samplers agreeing.
- The crossings drift in opposite directions for the two metrics. The only overlapping neighbours are $X$, per shot, (7,9)/(9,11), and the rule fails there anyway.
- Sinter and seeded agree, but they share the circuit, the error model and the decoder. E9.1 is the only independent check, at $d = 3$.
- More distances, other $r$, and an $X$/$Z$ test would change what can be said. More shots alone would not.

**Key conclusion.** E9.3 is a careful, reproducible measurement of finite-size crossings and their drift, reported by its own advance rule. It is not a threshold estimate, and says so.

**Connections.** Chapter 24: paired comparisons and correlated matching. Chapter 25: Phase 10 read critically. Chapter 27: designing follow-ups (B1, B4, B5).

**Readiness checklist.**
- [ ] I can apply the headline rule to the JSON.
- [ ] I can explain each panel of the figure.
- [ ] I can recompute a crossing and the Sinter-vs-seeded test from the CSV.
- [ ] I can give three independent reasons why no threshold is claimed.
- [ ] I can say what would and would not change the conclusion.
- [ ] I can describe the $X$/$Z$ gap and its open explanations.

**Next:** Chapter 24, correlated errors, correlated matching and paired comparisons.

## K. References

- Repository: `scripts/phase9_threshold.py`, `logs/experiment_log.md` (E9.2–E9.3), `logs/decisions.md` (D9.5–D9.19), `docs/study/phase9.md`, `figures/phase9_threshold.png`.
- C. Wang, J. Harrington, J. Preskill, arXiv:quant-ph/0207088 (2002): the source the repository gives for the scaling form (form UNVERIFIED, A3).
- The remark that finite-size scaling analyses often include correction terms is recalled; no source was checked (open question A16).

---

### Verification record

All checks in `docs/learning_companion/verification/verify_ch23.py` (33 checks, all PASS on 2026-11-26; deterministic, a few seconds; output saved next to the script).
The script was written before the text. Predictions taken from the log and the study note that held:
- the headline evaluation for both metrics; the point counts and failure minima;
- all 440 Fisher p-values recomputed (smallest 0.0015, 21 below 0.05, chance 0.62);
- the 24 estimate pairs (largest 1.98 sd); every step; the single overlapping pair of intervals; the $\chi^2$ ranges;
- the hypothesis range and the metric gap; the pilot's cost figures;
- the $X$-lower-than-$Z$ pattern in all 12 rows; the seeded seed formula.

Wrong at first and corrected:
1. my guess that the $X$ basis fails more often at 246 of 250 points (it is 249; the exception rests on 16 vs 24 failures);
2. my wording "the drift is about 30 times the width of one interval" (it is 16 full widths, or 32 half-widths);
3. my reading of the figure's middle-left panel (corrected from the residuals: see D.2).

Computed, not predicted: the figure's 419 of 440 normalised differences; the 13.0–13.2% gap of E9.1's bounds between the bases; the non-monotone order at $p = 0.0074$.

| Item | How checked | Result |
|---|---|---|
| D.1 headline rule, both metrics; headline numbers; each condition alone | JSON | PASS |
| D.2 point counts; figure-only points; failures; Wilson for 3 in $10^7$ | CSV, `stats` | PASS |
| D.3 440 Fisher tests; figure panel 6; 24 estimate pairs; steps; overlaps; $\chi^2$ ranges | CSV, JSON, `stats` | PASS |
| D.4 hypothesis range; metric gap; drift vs interval width | JSON | PASS |
| D.5 pilot cost; extrapolation (HYPOTHESIS) | pilot JSON | PASS |
| D.6 $X$ vs $Z$ in crossings, counts, exact bounds | CSV, JSON, E9.1 CSV | PASS |
| D.2 residual signs of the scaling fit | `threshold.scaling_fit`, CSV | PASS |
| Examples 23.3; Exercises 23.4, 23.5, 23.7–23.10 | CSV, JSON, `threshold`, `stats` | PASS |
