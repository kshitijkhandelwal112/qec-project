# Chapter 25. The Phase 10 Investigation, Read Critically

*Volume III, Chapter 25. Version 1 (2026-11-26). Status: drafted and checked. Estimated study time: 4–6 hours.
Target level: L4 (judge a comparison of two decoders: what was planned, what was found, what follows and what does not).*

*Section numbering.* The syllabus outline numbers this chapter's topics 25.1–25.7; here they are D.1–D.7 in the same order. Chapter 24 taught the *methods* of
Phase 10 (the link, correlated matching, paired counts, McNemar, the ratio $R$, the TWIN control). This chapter reads the investigation itself:
`docs/experiment_plan.md` and experiments E10.1–E10.5.

**A warning before you start.** Phase 10 is the part of the repository that most resembles "research", so it is the easiest to overstate. The repository itself
claims **no novelty**:
- the direction of the main effect is what PyMatching's documentation says;
- the literature was not searched (open question A5);
- every number is about one simulated noise model, one decoder implementation and distances up to 11.

This chapter keeps to that.

---

## A. Learning objectives

After this chapter you should be able to:

1. **Describe** the Phase 10 plan, its two amendments, and what the git history can and cannot prove about when they were written.
2. **Apply** the written rules for H0–H5 to the stored counts and get the published verdicts.
3. **Explain** the distance-3 exception exactly: why correlated matching *must* lose at small $p$ there, and how large the effect is.
4. **Describe** the observed growth of $R$ with $d$, and say what is observation and what is hypothesis.
5. **Explain** why the correlated crossings were not re-estimated, and why that was right.
6. **Assess** the post hoc checks E10.4 and E10.5: what they settled and why they are labelled exploratory.
7. **State** the limits of generality of every Phase 10 conclusion, and phrase the result without overstating it.

## B. Prerequisite check

| Topic | Source | Used in |
|---|---|---|
| Correlated matching; paired counts; McNemar; $R$ and its interval; TWIN | Chapter 24 (all of it) | everywhere |
| DEP, TWIN, Theorem 20.1 | Chapter 20 §D.5 | D.2 |
| Exact fault-set bounds | Chapter 21 §D.8 | D.3, D.6 |
| Crossings, windows, the pilot rule, the bootstrap | Chapter 22 §D.5–D.8 | D.5 |
| E9.3's crossings and their drift | Chapter 23 §D.3–D.4 | D.5 |
| Pre-registration, Bonferroni, follow-up rules | Chapter 21 §D.5–D.6 | D.1, D.2, D.6 |

Every number below was recomputed by `docs/learning_companion/verification/verify_ch25.py` from `results/phase10_compare.csv` and `.json`,
`results/phase10_exact.json`, `results/phase10_followup.csv` and `.json`, `results/phase10_crosscheck.csv`, and from read-only `git` commands (L24).

## C. Motivation and intuition

Phase 10 asked one question of its own: *does correlated matching beat plain matching on the same shots, and is the gain caused by the $X$/$Z$ link?* The answer
has three parts:
- **yes, from distance 5 on**, and by a growing margin;
- **no, at distance 3** under circuit noise and small $p$, for an exact reason;
- **the link is the cause** for data-qubit noise, and only *suggested* for gate noise.

Reading this well means separating four kinds of statement:
- what the written rules decided;
- what was computed exactly;
- what was observed but not predicted;
- what is a hypothesis about a mechanism.

It also means asking what the git history really shows about "planned before". That question matters more here than anywhere else, because the plan was amended.

## D. Formal theory

### D.1 The plan and its amendments

**The plan** (`docs/experiment_plan.md`; decisions D10.1–D10.4) fixed in advance:
- four questions;
- three noise models (CIRCUIT, DEP, TWIN) and two decoders (plain, correlated) on the **same shots**;
- the metric ($R$ with a delta-method interval, McNemar's exact test, Bonferroni per hypothesis);
- six hypotheses H0–H5, each with a decision rule;
- the experiments E10.1–E10.3, a shots table, a budget rule with ordered cuts, and a follow-up rule.

It also stated what would count as "reproduced", what would be "new to this repo", and that **nothing is claimed new to the field**.

**Amendment 1** (before E10.1). The unit tests found that one fault can fool correlated matching at $d = 3$ under CIRCUIT noise. The test had predicted "never" and was wrong
(D10.5). The amendment derived the consequence (correlated must lose at small $p$ at $d = 3$) and added exact enumerations. It changed **no** hypothesis, rule, $p$ value or shot number.
H3 ("better at every point") stayed as written, now *expected* to fail.

**Amendment 2** (after E10.3–E10.5). A record, not a plan: it lists the two post hoc checks and what was **not** done.

**What the git history shows** (verified with read-only `git` commands):

| Claim | Evidence | Verdict |
|---|---|---|
| The plan was committed before any Phase 10 code | commit `ee28ed2` touches only the plan and `logs/decisions.md`; the first code commit `e10bfd1` comes after | **shown** |
| The amendments did not rewrite the plan | `7055e87` and `d8d931a` add 50 and 28 lines and delete none | **shown** |
| Amendment 1 came before E10.1's results | `7055e87` is an ancestor of the results commit `cbee8ee` | **shown** |
| The code was *written* after the plan | not visible in git: amendment 1 reports unit-test results 7.7 minutes after the plan commit, but `tests/test_correlated.py` was first committed 9.4 minutes later, in `e10bfd1` | **not shown** |

So git proves the **order of commits**, not the order of writing. The tests existed, uncommitted, when amendment 1 was written. The amendment says so ("after the unit tests ran,
before E10.1"), but nothing in git can confirm that they were written after the plan.

This does not undermine the hypotheses or rules: those were committed before any result they decide. It does show the limit of "pre-registration by commit". It certifies what was
fixed before a *commit*, not before a *thought*. (A private repository gives no outside timestamp either; the commit times are the author's machine's.)

### D.2 Hypotheses H0–H5 and their verdicts

All six verdicts recomputed from the CSV/JSON by the rules of plan §7 (verified):

| | Statement (plan) | Rule | Verdict | Numbers |
|---|---|---|---|---|
| H0 | plain fails equally often in DEP and TWIN | Fisher, limit $0.01/18$ | **holds** | 0 of 18 disagree; smallest $p$ 0.021 |
| H1 | in TWIN the decoders predict the same on every shot | count differing shots | **holds** (in the sample) | 0 of 90,000,000 |
| H2 | in DEP correlated fails less often | McNemar, limit $0.01/18$ | **supported 18/18** | $R$ 1.075 to 2.024 |
| H3 | in CIRCUIT correlated fails less often *at every point* | McNemar, limit $0.01/34$ | **false**: supported 29, contradicted 4, undecided 1 | all exceptions at $d = 3$; $d \ge 5$: 26/26, $R$ 1.25–4.89 |
| H4 | $R$ grows with $d$ | intervals of $R$ at $d = 3$ and the largest $d$ apart | **supported 8/8** | e.g. Z, $p = 0.003$: 0.93 → 4.09 |
| H5 | per-shot crossings higher with correlated | bootstrap intervals apart | **supported 1/6**, no estimate at 5 | X, (7,9): 0.00705 → 0.00840 |

**Reading them critically.**
- *H0 and H1 together with H2* are the plan's criterion for "the gain is caused by the link" (data-qubit noise). H0 is also a *theorem* (Chapter 20, Theorem 20.1), so its sampled test mostly
  checks the code. H1's "0 of 90 million" is a sample, not a proof (Chapter 24 §D.6).
- *H3* was false and is reported as false, at the same length as the supported hypotheses ("negative results are results", plan §2). Its failure was predicted by amendment 1 before any
  sampled run, which makes the exception more credible, not less.
- *H4's rule has a weakness.* Its baseline is $d = 3$, exactly the distance where single faults make correlated matching anomalously bad, so the rule is easier to pass than "R grows" suggests.
  Re-checked with $d = 5$ as the baseline (not a pre-registered rule, a re-reading): the intervals are still apart at **8 of 8** (verified). The conclusion survives the objection.
- *H5* could be decided at only one pair, for a reason D.5 explains.

### D.3 The distance-3 exception, exactly

**The mechanism** (DERIVED from Stim's fault list; Chapter 24 §D.2):
- *Single faults.* 6 of 219 single faults ($Z$ basis; 4 of 221 in $X$) fool correlated matching; none fools plain matching.
- *Leading orders.* A failure from one fault has probability $\propto p$, a failure from two $\propto p^2$. So at small $p$ the correlated decoder must lose: (24.2).

**Exact ranges of $R$** (DERIVED: $[L_{\text{plain}}/U_{\text{corr}},\ U_{\text{plain}}/L_{\text{corr}}]$ from E10.1's bounds; verified):

| $p$ | $Z$ basis | $X$ basis |
|---|---|---|
| 0.0002 | 0.2849 – 0.2855 | 0.4263 – 0.4271 |
| 0.0005 | 0.5062 – 0.5137 | 0.6827 – 0.6927 |
| 0.001 | 0.6708 – 0.7139 | 0.8404 – 0.8934 |

At $p = 0.0002$ the failing single faults alone carry $7.73\times10^{-5}$ ($Z$) and $5.15\times10^{-5}$ ($X$). That is more than plain matching's *entire* failure probability ($\le 3.15\times10^{-5}$,
$3.57\times10^{-5}$).

**A two-term model** (DERIVED estimate from the study note, re-done). Write $1/R \approx \alpha/p + \beta$. Through the exact mid-values at 0.0002 and 0.0005: $\alpha = 5.15\times10^{-4}$,
$\beta = 0.93$. It predicts $R = 0.69$ at $p = 0.001$, inside the exact range 0.67–0.71 (verified). Extrapolated to $p = 0.0001$ it gives $R \approx 0.16$, an extrapolation of a two-term model, not a
computation.

**Where it changes over** (sampled, E10.3 part B):
- $Z$ basis: correlated is worse at $p = 0.001$–0.003 and better at 0.004.
- $X$ basis: worse at 0.001, undecided at 0.002, better at 0.003.

No interval is given for the change-over point (four values of $p$ only).

**It is not only a $d = 3$ story.** At $d = 5$ (E10.1 part 2b, exact) no single fault fools either decoder, but **pairs** do:
- correlated: 1,109–1,324 of 1.4 million pairs;
- plain: none at $p = 0.001$, but 24 ($Z$) and 300 ($X$) at $p = 0.004$ (verified).

The repository's own expectation "none for plain" was wrong at 0.004 and is recorded as wrong. So "a distance-$d$ decoder corrects every set of $(d-1)/2$ faults" is not guaranteed for either
decoder under this circuit noise, and which sets fail depends on $p$ through the edge weights.

**Version dependence.** The single-fault counts belong to PyMatching 2.4.0 and to Stim 1.16.0's way of splitting linked errors into edges (E10.1 caveats). Another version could change them.

### D.4 Growth of $R$ with $d$ (observed; mechanism HYPOTHESIS)

**Observed** (SIMULATED; verified). At $p = 0.003$:

| Basis | $R$ at $d = 3$ | 5 | 7 | 9 | 11 | Factor per step of 2 |
|---|---|---|---|---|---|---|
| $Z$ | 0.93 | 1.36 | 1.95 | 2.94 | 4.09 | 1.46, 1.44, 1.51, 1.39 |
| $X$ | 1.04 | 1.43 | 2.10 | 3.14 | 4.89 | 1.38, 1.47, 1.50, 1.56 |

A straight line in $\log R$ over $d = 5$–11 gives a factor of about 1.45 ($Z$) and 1.51 ($X$) per step (computed, not predicted). Two other patterns were seen but not asked beforehand (exploratory):
- $R$ falls as $p$ rises: in DEP at $d = 5$ from 1.461 to 1.252, at $d = 7$ from 2.024 to 1.475.
- At $d = 9$ and 11, $R$ is larger in the $X$ basis at 5 of 5 points, with intervals apart at 2.

**A hypothesis for the growth (HYPOTHESIS; not in the repository, not tested).** Suppose correlated matching reduces the weighted number of failing fault sets of size $t = (d+1)/2$ by a roughly constant
factor $c$ per fault in the set, by making the partner of a $Y$ cheaper. Then $R \sim c^{t} \propto c^{d/2}$: exponential in $d$, a constant factor per step of 2. That is the pattern seen, with
$c \approx 1.45$. But the hypothesis has no derivation. It ignores the $d = 3$ single faults, and it predicts nothing about how long the growth continues. The repository records the growth rate as open
question **B3**.

**What may not be said.**
- "$R$ keeps growing" (nothing beyond $d = 11$ was run).
- "$R$ grows exponentially" (four points; a straight line in $\log R$ is a description).
- "At $d = 11$ correlated matching is 4–5 times better" without the conditions: this noise model, $p = 0.003$, rounds $= d$, PyMatching 2.4.0, and only 491 ($Z$) and 572 ($X$) correlated failures behind
  it. The intervals 3.75–4.47 and 4.51–5.30 say how much those counts allow.

### D.5 Crossings outside the window: why they were not re-estimated

**What happened** (verified). Part C reused E9.3's shots and windows. Those windows were chosen around the **plain** crossings (Chapter 22 §D.8). With correlated matching the per-shot curves cross
higher:
- At 5 of 6 per-shot pairs, at least 1,998 of 2,000 bootstrap redraws failed to give exactly one crossing inside the window. The exception is $Z$ (7,9) with 963 failures. The rule allowed fewer than
  5% (100).
- At those 5 pairs the rough grid crossing lies at or above the window's upper end ($Z$: 0.0076, 0.0086, 0.0088; $X$: 0.0077, 0.0083).
- At $Z$ (7,9) the fitted value 0.008800 sits *on* the window's end, and its "interval" $[0.008721, 0.008799]$ does not even contain it: a clear sign the true crossing is outside.
- Per round (described in the plan, not part of H5), the correlated crossings are higher at 5 of 6 pairs, by 0.00109 to 0.00184.

**Why not re-estimate with wider windows? (D10.13.)** Choosing new windows *after seeing these counts* would turn a planned estimate into an exploratory one, exactly what the pilot rule of Phase 9
exists to prevent. A proper estimate needs a new pilot for the correlated decoder and new windows by a written rule (open item R1). Reported instead:
- "no estimate in the pre-set window";
- the rough grid crossings, as a description without intervals;
- the one estimate the rule accepts.

**Judgement.** This is the costly but correct choice. It cost the phase most of its secondary result. It kept every reported number a planned one. And the crossings of the correlated decoder still
drift with $d$ (as for plain in E9.3), so **"correlated matching raises the threshold by $x$" is not a result**: nothing here estimates a threshold for either decoder.

### D.6 Post hoc checks E10.4 and E10.5

Both are labelled **post hoc and exploratory** (D10.14). Each got its own script with rules committed before it ran. They change no verdict of E10.3.

**E10.4 part 1: is our correlated decoder Sinter's?** In E10.3 one of four comparisons with Sinter's own `pymatching-correlated` had $p = 0.0089$. That passed the Bonferroni limit $0.01/4$, and
the follow-up rule did not trigger. With 5,000,000 fresh shots each way: **13,333 vs 13,335** failures, $p = 0.995$ (verified). They agree.

**E10.4 part 2: the step in $R$ at $d = 3$ in DEP.** Exact enumeration of all sets of up to 5 of the 76 faults showed:
- plain matching fails on the same sets at all six $p$ (280 pairs);
- correlated matching fails on 220 pairs up to $p = 0.019$ and 216 from 0.023.

The indicator $L$ rises by 0.031, and all 12 sampled counts lie inside the exact bounds (smallest $p$ 0.93; verified). **A real step, caused by the decoder**: its choices on particular fault sets switch as
the weights change with $p$. That *why* (near-ties in edge weights) is a HYPOTHESIS; PyMatching's source was not read.

**E10.5: was part B sound?** E10.4 had found the point ($X$, $d = 7$, $p = 0.004$) low. All 34 plain counts of part B were compared with E9.3's independent Sinter samples (no new sampling):
- 0 of 34 disagree; 2 are below 0.05 (chance of at least 2: 0.51); the smallest is 0.0025, at that very point (verified).
- The low sample has 4,962 plain failures where E9.3's rate predicts 5,189: 3.2 standard deviations low.
- Among 34 independent tests, a smallest $p$-value this small happens in about 8% of runs: unusual, not alarming.
- $R$ there is hardly affected (2.011 in E10.3 vs 1.950 in E10.4, overlapping intervals), because both decoders saw the same low sample.

The point stays in its table, with a note (D10.15).

**Critical reading.**
- The checks were cheap and settled real doubts, which is why they were worth running even though no rule asked.
- They were *chosen because something looked odd*, so they cannot be counted as independent confirmations. Their results confirm specific things (the decoder wiring; the step's cause; part B's plain
  counts), not the main conclusions.
- Plan §10 admits that part B had no independent check of its plain counts. E10.5 supplied one afterwards, using counts that already existed (D10.16). The correlated counts have no such check
  beyond $d = 3$'s exact bounds and the four (later five) comparisons with Sinter.

### D.7 Limits of generality

Every Phase 10 conclusion holds under these conditions, and the honest phrasing carries them.

| Condition | Consequence |
|---|---|
| One noise family: Stim's four settings, all equal $p$; DEP/TWIN for data noise | other circuit models may give other $R$ and other exceptions (Chapter 20 §D.6) |
| Rounds $= d$; one kind of logical error per basis | per-round and two-basis memories not studied (B4, D9.9) |
| $d \le 11$ (CIRCUIT), $d \le 7$ (DEP/TWIN) | no statement about larger codes |
| PyMatching 2.4.0's correlated matching as a black box; Stim 1.16.0's splitting | single-fault counts and $R$ may change with versions (A4) |
| One run, one seed for each experiment; no replication of part B | intervals are statistical only; E10.5 checked plain counts against independent samples, nothing checks the correlated ones at $d \ge 5$ except Sinter at 4–5 points |
| Part C reused E9.3's shots | its plain counts are not independent of Phase 9 |
| TWIN exists only for data-qubit noise | "the link causes the gain" is shown for DEP, only suggested for CIRCUIT (R12) |
| Literature not searched | **no novelty claim** of any kind (A5) |

**About 2.76 billion shots** were sampled in Phase 10: E10.1 $1.789\times10^9$, E10.3 $0.954\times10^9$, E10.4 $10^7$, and $4\times10^6$ through Sinter (verified).

**One honest summary sentence**, of the kind the repository's own documents use: *In simulations of the rotated surface code under one circuit-level noise model, PyMatching's correlated matching failed
less often than plain matching at every distance from 5 to 11 that was run, by a factor that grew with distance, to 4.1–4.9 at $d = 11$, $p = 0.003$. At distance 3 and small $p$ it failed more often,
because single faults can fool it. For data-qubit noise, a control with the $X$/$Z$ link removed showed that the gain comes from the link.*

## E. Worked examples

### Example 25.1 (introductory): applying H3's rule to one row

$Z$, $d = 3$, $p = 0.002$: plain 6,080, correlated 6,877, McNemar $p = 7.7\times10^{-39} < 0.01/34$, correlated has *more* failures: **contradicted** (verified with the whole table).

### Example 25.2 (introductory): what git can show

The plan's commit time is 01:04:17, amendment 1 is 01:11:59, and the first commit containing `tests/test_correlated.py` is 01:21:23. So amendment 1 described tests that were not yet committed. Git
shows the commit order. It cannot show when the tests were written (verified).

### Example 25.3 (project-related): the two-term model

From the exact mid-values $R = 0.2852$ at 0.0002 and 0.5100 at 0.0005: $1/R = 3.506$ and 1.961. Then $\alpha = (3.506 - 1.961)/(5000 - 2000) = 5.15\times10^{-4}$ and $\beta = 3.506 - 5.15\times10^{-4}\times5000 = 0.93$.
At $p = 0.001$: $1/R = 0.515 + 0.93 = 1.445$, $R = 0.69$ (verified).

### Example 25.4 (project-related): one surprising p-value among 34

The smallest of 34 $p$-values in E10.5 is 0.0025. If all 34 points agreed, $\Pr(\text{smallest} \le 0.0025) = 1 - 0.9975^{34} = 0.082$ (verified). One expects such a value in about one run in twelve.

## F. Visual summary

```
  PLAN        questions, models, decoders on the same shots, H0-H5 with rules, shots, budget, follow-up; no novelty claimed
  HISTORY     plan ee28ed2 -> amendment 1 7055e87 -> code e10bfd1 -> E10.1 results -> E10.3 code -> amendment 2
              shown: commit order, additions only     not shown: that code was WRITTEN after the plan
  VERDICTS    H0 holds  H1 holds (sample)  H2 18/18  H3 FALSE (29/4/1; all exceptions d = 3)  H4 8/8 (also vs d = 5)  H5 1/6, 5 no estimate
  d = 3       6/219 single faults fool correlated -> P_L ~ p -> R -> 0;  exact R 0.285 (p=0.0002) .. 0.69 (0.001)
              1/R ~ alpha/p + beta (alpha 5.15e-4, beta 0.93);  change-over Z between 0.003 and 0.004
  GROWTH      R(p=0.003): Z 0.93 1.36 1.95 2.94 4.09; X 1.04 1.43 2.10 3.14 4.89 (factor ~1.45-1.5 per step)
              mechanism: HYPOTHESIS (B3); nothing beyond d = 11
  CROSSINGS   windows were plain's -> 5/6 correlated per-shot crossings outside -> NOT re-estimated (D10.13)
  POST HOC    E10.4: ours = Sinter's (13,335 vs 13,333); DEP step is the decoder's;  E10.5: 0/34 disagree, one low sample kept
  LIMITS      one noise family, r = d, d <= 11, PyMatching 2.4.0 black box, one seed, TWIN for data noise only, literature unchecked
```

## G. Connection to the repository

| Concept | Where | Notes |
|---|---|---|
| Plan and amendments | `docs/experiment_plan.md`; `git log docs/experiment_plan.md` | D.1 |
| Decisions | `logs/decisions.md` D10.1–D10.19 | |
| Exact part | `scripts/phase10_exact.py`, `results/phase10_exact.csv`, `results/phase10_exact.json` | E10.1 |
| Pilot | `scripts/phase10_pilot.py`, `results/phase10_pilot.csv`, `results/phase10_pilot.json` | E10.2 |
| Main run | `scripts/phase10_compare.py`, `results/phase10_compare.csv`, `results/phase10_compare.json`, `results/phase10_compare_raw.jsonl`, `figures/phase10_compare.png` | E10.3 |
| Post hoc | `scripts/phase10_followup.py` (E10.4), `scripts/phase10_crosscheck.py` (E10.5), their results | D.6 |
| Tests | `tests/test_correlated.py` (the pinned single-fault finding, D10.5) | |
| Study note, log | `docs/study/phase10.md`; `logs/experiment_log.md` E10.1–E10.5 | |
| Open items | A4, A5, B2, B3, R1, R3, R12, C16 | `docs/learning_companion/05_reference_material/open_questions.md` |

**Annotated excerpt** (`docs/experiment_plan.md`, §2):

```text
- So the *direction* of the answer to question 1 is expected. If it comes out, that is
  "an expected effect seen in our setup", not a discovery.
- What would be ours (new to this repo, **not claimed new to the field**): ...
- Negative results are results: "no measurable gain" or "the control also shows a gain"
  would be reported in the same place and at the same length.
```

Purpose: it fixes the *wording* of success and failure before the data, the same idea as Phase 9's headline rule.

## H. Common misconceptions

1. **"Committed first means written first."** Git shows the commit order only (D.1).
2. **"H3 failed, so the experiment failed."** H3's failure is a finding, predicted by amendment 1, with an exact explanation (D.2–D.3).
3. **"Correlated matching is better, full stop."** Not at $d = 3$ and small $p$; and only for this noise model, these distances and this implementation (D.3, D.7).
4. **"$R$ grows exponentially with $d$."** Four steps are consistent with a constant factor; the mechanism is a hypothesis; nothing beyond $d = 11$ was run (D.4).
5. **"Correlated matching raises the threshold."** No threshold was estimated for either decoder, and most correlated crossings could not be estimated at all (D.5).
6. **"E10.4 and E10.5 confirm the result."** They settle specific doubts, chosen after looking. They are not independent confirmations (D.6).
7. **"This is a new result."** Nothing is claimed new to the field; the literature was not searched (A5).

## I. Exercises

Solutions: [solutions/ch25_solutions.md](solutions/ch25_solutions.md). Hints are at the end of this section.

### Beginner (conceptual)

**25.1** Why did amendment 1 *not* change H3, even though the author then expected it to fail?

**25.2** State in one sentence each what H0, H1 and H2 together allow the plan to conclude, and what they do not.

**25.3** Rewrite the sentence "correlated matching is four times better than MWPM" so that it is true of Phase 10.

### Mathematical and computational

**25.4** Apply H3's rule to the eight $d = 3$ rows of part B and reproduce 4 contradicted, 1 undecided, 3 supported.

**25.5** Fit $1/R = \alpha/p + \beta$ through the exact mid-values of the $X$ basis at 0.0002 and 0.0005. Predict $R$ at $p = 0.001$ and compare with the exact range 0.8404–0.8934.

**25.6** ⭑ Under the hypothesis $R \propto c^{d/2}$, estimate $c$ from the $Z$-basis values at $p = 0.003$ for $d = 5$ and 11. Predict $R$ at $d = 13$, and say why you should not report the prediction as a
result.

**25.7** With 34 independent tests at level 0.05, what is the probability of at least 2 small $p$-values? Of at least 5?

### Project-related

**25.8** Run `git log --format='%h %ad %s' --date=iso -- docs/experiment_plan.md tests/test_correlated.py` and write down what it proves about the order of events and what it does not.

**25.9** From `results/phase10_compare.json`, list for each of the six per-shot pairs the number of failed redraws and the rough grid crossing of the correlated decoder. Which pair came closest to giving
an estimate?

**25.10** Recompute H4 with $d = 7$ as the baseline (where available). Does it still hold?

### Substantial independent exercise

**25.11** *A plan for R1.* Write a complete plan (in the style of `docs/experiment_plan.md`) to estimate the per-shot crossings of the correlated decoder. *Acceptance criteria:*
- (a) a pilot with its own shots and a written window rule;
- (b) a shots budget from the cost guide (Chapter 27 §D.3), including the 2.2–3.3× cost of correlated decoding;
- (c) a headline rule in the style of D9.16 that says when the result could be called anything more than a list of crossings;
- (d) a statement of what would be new to the repository and what is not claimed new to the field.

### Hints

- 25.1: what would an edit after an unexpected result do to the credibility of the rules?
- 25.2: Chapter 24 §D.6 and Chapter 20 Theorem 20.1.
- 25.3: add the conditions of D.7.
- 25.4: compare `paired_p_value` with $0.01/34$, then look at which decoder fails more.
- 25.5: as Example 25.3.
- 25.6: $\log c = (\log R_{11} - \log R_5)/3$.
- 25.7: `stats.binomial_tail(k, 34, 0.05)`.
- 25.8: compare commit order with what amendment 1 says it saw.
- 25.9: the `H5` table in `summary.part_c`.
- 25.10: intervals at $d = 7$ and at the largest $d$.
- 25.11: Chapter 22 §D.8 and Chapter 27.

## J. Chapter summary

**Main concepts.**
- The Phase 10 plan fixed hypotheses, rules and the wording of success before any code was committed. Two amendments only added text.
- Git proves commit order, not writing order: amendment 1 reported tests committed 9 minutes later.
- Verdicts: H0, H1 hold; H2 18/18; H3 false (all exceptions at $d = 3$); H4 8/8, also with $d = 5$ as baseline; H5 1/6 with 5 undecidable.
- At $d = 3$, single faults make correlated matching lose at small $p$ (exact $R$ down to 0.285). At $d = 5$, pairs fool both decoders at some $p$.
- $R$ grows by about 1.45–1.5 per step of 2 in $d$ up to 11. The mechanism is a hypothesis.
- The correlated crossings fell outside the windows and were rightly not re-estimated. No threshold claim of any kind.
- E10.4–E10.5 settled specific doubts post hoc. The conclusions carry the limits of D.7, and no novelty is claimed.

**Key conclusion.** Phase 10 is a carefully controlled comparison whose main result is expected in direction, measured in size under stated conditions, honest about its exception, and silent where its
design could not speak.

**Readiness checklist.**
- [ ] I can say what the plan fixed and what git can prove about it.
- [ ] I can reproduce the six verdicts from the CSV.
- [ ] I can explain the $d = 3$ exception with numbers.
- [ ] I can separate the observed growth of $R$ from any explanation of it.
- [ ] I can defend the decision not to re-estimate the crossings.
- [ ] I can state Phase 10's result in one honest sentence with its conditions.

**Next:** Chapter 26, reproducibility, testing and what evidence means.

## K. References

- Repository: `docs/experiment_plan.md`, `logs/experiment_log.md` (E10.1–E10.5), `logs/decisions.md` (D10.1–D10.19), `docs/study/phase10.md`, `tests/test_correlated.py`.
- A. G. Fowler, arXiv:1310.0863 (2013) (ID-checked; not read): cited by PyMatching for correlated matching (A4).
- Q. McNemar (1947), *Psychometrika* **12**, 153–157 (verified in session 11): the paired test.
- The hypothesis $R \propto c^{d/2}$ in D.4 is the companion's, untested, and not from any source.

---

### Verification record

All checks in `docs/learning_companion/verification/verify_ch25.py` (44 checks, all PASS on 2026-11-26; deterministic, a few seconds; output saved next to the script).
The script was written before the text, with predictions taken from the plan, the log and the study note. All held:
- the git order of the plan, amendments, code and results; additions only; the time gaps;
- all six verdicts recomputed by the written rules;
- the exact ranges of $R$; the single-fault probabilities; the two-term model; the change-over; the $d = 5$ pairs;
- the growth factors; the DEP trend; the $X$/$Z$ difference at large $d$;
- the redraw failures, the rough crossings and the edge-pinned estimate;
- E10.4's agreement and step; E10.5's numbers; the low sample; the shot totals.

My hand prediction for the re-reading of H4 with $d = 5$ as the baseline (8 of 8) also held. One exercise value was wrong at first: $\Pr(\ge 5 \text{ of } 34)$ (I wrote 0.093; it is 0.026). Computed, not predicted: the log-linear factors 1.45 and 1.51. Two bugs in my own script (a meaningless
slice and a vacuous `assert`-then-`True` check) were fixed before the record was made.

| Item | How checked | Result |
|---|---|---|
| D.1 git history: commits, files, ancestry, insertions, time stamps | read-only `git` | PASS |
| D.2 H0–H5 verdicts; H4 with $d = 5$ baseline | CSV, JSON, `stats` | PASS |
| D.3 exact $R$ ranges; single-fault probability; two-term model; change-over; $d = 5$ pairs | E10.1 JSON, CSV | PASS |
| D.4 growth factors; log-linear fit; $X$ vs $Z$; DEP trend; smallest count | CSV | PASS |
| D.5 redraw failures; rough crossings; edge-pinned estimate; plain = E9.3; per-round shifts | JSON | PASS |
| D.6 E10.4 parts 1–2; E10.5; low sample; $R$ at that point | CSV, JSON, `stats` | PASS |
| D.7 shot totals | JSON, arithmetic | PASS |
| Example 25.3; Exercises 25.5–25.7, 25.9, 25.10 | JSON, CSV, `stats` | PASS |
