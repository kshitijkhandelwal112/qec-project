# Chapter 27. Designing Follow-Up Investigations

*Volume III, Chapter 27. Version 1 (2026-11-26). Status: drafted and checked. Estimated study time: 4–6 hours.
Target level: L4 (turn an open question into a plan whose result will mean something, before running anything).*

*Section numbering.* The syllabus outline numbers this chapter's topics 27.1–27.6; here they are D.1–D.6 in the same order. This is the bridge from studying the repository to contributing to it.
It uses Phase 10's plan as the model, the cost guide of Phases 9–10, and the statistics of Chapters 21–24.

**Status of every design in this chapter: a plan, not a result.** Nothing here was run. The costs are measured costs scaled by stated assumptions. The predictions are either DERIVED from a stated toy
model or labelled HYPOTHESIS. Which follow-up (if any) you carry out is your decision, and the consolidated opportunities document lists the candidates (`docs/learning_companion/04_contribution_roadmap/CONSOLIDATED_OPPORTUNITIES.md`).

---

## A. Learning objectives

After this chapter you should be able to:

1. **Turn** an open question into a written plan with the parts that Phase 10's plan has.
2. **Choose** what to vary, what to measure and what to hold fixed; reuse existing baselines; design a control that changes one thing.
3. **Estimate** a shot budget from the repository's cost guide, with the assumptions stated.
4. **Write** a pass rule with a known false-alarm rate and a stated power.
5. **Work through** a complete design for open question B4 (does the crossing depend on the number of rounds?), including what each possible outcome would mean.
6. **Work through** a design for "R beyond $d = 11$", and for the literature check that must come before any novelty claim.

## B. Prerequisite check

| Topic | Source | Used in |
|---|---|---|
| Pre-registration, Bonferroni, follow-up rules, shots for a given power (21.6) | Chapter 21 §D.5–D.6, §D.9 | D.3, D.4 |
| Crossings, per shot vs per round (22.3), the toy drift model (22.2), pilots and windows | Chapter 22 §D.3–D.5, §D.8 | D.5 |
| E9.3's crossings, drift and what would change the conclusion | Chapter 23 §D.3–D.5 | D.5 |
| Paired comparisons, $R$ and its interval (24.5), control design | Chapter 24 §D.3–D.6 | D.2, D.6 |
| The Phase 10 plan as a model; its limits | Chapter 25 §D.1, §D.7 | D.1, D.6 |
| Reproduce/replicate/confirm; provenance | Chapter 26 §D.1–D.2 | D.1, D.4 |

Every number below was computed by `docs/learning_companion/verification/verify_ch27.py`, from the repository's pilot costs (`results/phase9_pilot.json`, `results/phase10_pilot.json`) and results files,
with the assumptions written next to each estimate.

## C. Motivation and intuition

A follow-up experiment can fail in two ways.
1. **It runs and finds nothing interpretable.** The variable was wrong, the shots too few, the comparison unfair, or the result could be read either way.
2. **It finds something, but nobody can trust it.** The rule was chosen afterwards, the window moved, or the control changed two things at once.

Both are decided before the first shot. The repository's best documents (the Phase 9 docstring, `docs/experiment_plan.md`) show how: write down the question, what is already known, what would count as each answer, how many
shots it takes and what the run cannot show. Then commit, then run.

## D. Formal theory

### D.1 From open question to plan

**The anatomy of a plan** (the 12 sections of `docs/experiment_plan.md`; verified):

| Section | What it fixes | Why |
|---|---|---|
| 1. The question in plain words | one or a few questions, answerable by a number | a plan without a question measures everything and concludes nothing |
| 2. What is known, and what would be ours | the expected direction; what is "reproduced", "new to this repo", **not claimed new to the field** | prevents overstating (Chapter 25) |
| 3–4. Models and methods | noise models, decoders, circuits, and *why* each is the right one | fairness: same inputs, no tuning |
| 5. Variables | changed, measured, held fixed | D.2 |
| 6. Metric and uncertainty | the main number, its interval, the test, the multiple-comparison correction | D.4 |
| 7. Hypotheses and how each is decided | statements with rules: supported / contradicted / undecided | D.4 |
| 8. The experiments | scripts, shots, pilots, budget rule with ordered cuts, checks | D.3 |
| 9. What will be reported whatever happens | every point, every cut, every failure to estimate | negative results get equal space |
| 10. Known limits before starting | what the design cannot answer | stops later overstatement |
| 11. Order of work | plan → tests → code → run on a clean tree → results | provenance (Chapter 26) |
| 12. Amendments | dated, additions only | Chapter 25 §D.1 |

**From an open question.** Take an item of the open questions list (e.g. B4, "Do the Phase 9 crossings depend on the number of rounds?"). Then:
1. Make it **answerable**: "Do the per-shot and per-round pair crossings for (3,5), (5,7), (7,9) move by more than $\delta$ when $r = 2d$ instead of $r = d$?"
2. Write down **what each answer would mean** before running: D.5's outcome table.
3. Check the **literature** first, if a novelty claim is ever to be made (D.6): what is already known decides what "new" could mean.

### D.2 Choosing variables, baselines and controls

**Variables.**
- *Change* only what the question is about (here: the number of rounds).
- *Hold fixed* everything else: code, noise model and convention (Chapter 20 §D.2), decoder, estimator, windows rule, library versions.
- *Measure* the counts, with the seeds stored.

**Baselines you can reuse** (verified). E9.3's seeded sample is 440 points ($d = 3$–11, both bases, 44 values of $p$, rounds $= d$), each with its own Stim seed. It can serve as the $r = d$ arm of a rounds
experiment *without new sampling*, and it can be regenerated shot for shot (Chapter 26 §D.1). Reusing it saves about half the cost. The price: the new arm's shots must be generated in the same way (same
batch sizes, same Stim version) so that the two arms differ only in $r$.

**Controls.** A control changes exactly one ingredient and keeps everything else that the method can see (Chapter 24 §D.6). Examples for open questions:

| Question | Control | What must stay the same |
|---|---|---|
| B1: why does the $X$ basis fail more? | remove the depolarizing noise after the H gates of the $X$-type measure qubits (24 locations at $d = r = 3$, Chapter 20 §D.1), in *both* bases | every other location and probability |
| B4: does $r$ matter? | the $r = d$ arm (existing) | everything but $r$ |
| R12: does the link cause the gain under gate noise? | a "twin" of `DEPOLARIZE2` with the same single-qubit marginals but independent parts (does not exist yet; must be designed and proved first, as Theorem 20.1 was) | the marginals plain matching sees |

### D.3 Shot budgets from the cost guide

**Measured costs** (verified; core-seconds per million shots on the author's machine, 10 workers):
- *Plain decoding near the crossings:* 0.8, 6.2, 22.7, 59.1, 134.2 for $d = 3, 5, 7, 9, 11$. The cost grows roughly like $d^{3.9}$ over $d = 5$–11 (log-log slope 3.88; locally 4.1 between 9 and 11).
- *Correlated decoding:* 2.2 to 3.3 times plain decoding (E10.2).
- *Sampling plus both decoders at $p = 0.004$, $d = 11$:* 117.1.

**The budget formula.**

$$
\text{core-seconds} \approx \sum_{\text{points}} \frac{\text{shots}}{10^6}\times \text{cost per million}(d, r, \text{decoder}), \qquad \text{wall time} \approx \frac{\text{core-seconds}}{\text{workers}}\times1.1 . \tag{27.1}
$$

(The 10% margin is the repository's, E10.2 rule 2.)

**Assumptions to state.**
- Cost per shot grows with the number of rounds; take it as **proportional to $r$** (HYPOTHESIS: detectors grow like $d^2 r$, and decoding time is not exactly linear in them).
- Costs depend on $p$, the machine and library versions.
- A pilot measures them before the main run (E10.2 did exactly this).

**The budget rule with ordered cuts** (E10.2 rule 2): if the estimate exceeds the limit, apply pre-written cuts in a fixed order. Phase 10's estimate was 128 minutes against 120, so its first cut (part C without $d = 11$)
brought it to 80. Writing the cuts *before* the pilot means the budget cannot be used to steer the result.

**Shots for a given precision.** Two kinds of target:
- *A rate or a ratio:* the relative precision is about $1/\sqrt{\text{failures}}$ (21.1), or (24.5) for a paired ratio.
- *A crossing:* the bootstrap sd of a per-shot pair crossing at $10^6$ shots per point is 2.1–2.8$\times10^{-5}$, mean $2.50\times10^{-5}$ (E9.3, seeded; verified). It shrinks like $1/\sqrt{\text{shots}}$ (assumption, as for any average).

### D.4 Writing a pass rule

A good rule has five parts:
1. the statistic;
2. the comparison;
3. the level, corrected for the number of comparisons;
4. the **power** against an effect size you care about;
5. the **words** that each outcome allows.

**Example** (for D.5's design). Compare each of 3 pairs × 2 metrics = 6 crossings between $r = d$ and $r = 2d$. Call a crossing "moved" if $|\Delta| / (\sqrt2\,\mathrm{sd}) > z_{1 - 0.01/12} = 3.14$.
- *False alarm:* family-wise at most 0.01 (Bonferroni; $1 - (1 - 0.01/6)^6 = 0.00996$ if independent; verified).
- *Power:* the smallest shift detectable with 80% power is $(3.14 + 0.84)\sqrt2 \times 2.5\times10^{-5} = 1.4\times10^{-4}$, about 2.3% of a crossing near 0.0062. Against a shift of $2\times10^{-4}$ the power is above
  0.99 (verified).
- *More precision:* four times the shots per point halves the detectable shift to $7.1\times10^{-5}$.

**Fixing the words in advance** (as D9.16 did):
- "*The crossing depends on the number of rounds*" only if at least one pair moves by the rule.
- "*No dependence was detected*" otherwise. Never "the crossing does not depend on $r$": failing to detect a shift smaller than $1.4\times10^{-4}$ is not evidence that there is none.

**The follow-up rule** as in earlier phases: if the number of $p$-values below 0.05 is itself improbable (chance below 1%), replicate with a new seed.

### D.5 Worked design A: rounds $\neq d$ (open question B4)

**Question.** Do the per-shot and per-round crossings of E9.3 depend on the choice $r = d$?

**What theory says first (DERIVED from the toy model of Chapter 22 (22.2); the model is the assumption).** Let the per-round rate be $e = A\,x^{(d+1)/2}$, $x = p/p_{th}$. Per shot $s \approx r\,e$ for small $e$. Then:
- **$r = c\,d$ for any constant $c$:** the per-shot crossing of $d$ and $d+2$ solves $c\,d\,x^{(d+1)/2} = c\,(d+2)\,x^{(d+3)/2}$, so $x = d/(d+2)$ **whatever $c$ is**. In the toy model, $r = 2d$ gives the same per-shot crossings
  as $r = d$.
- **Fixed $r$ for all $d$:** $r\,x^{(d+1)/2} = r\,x^{(d+3)/2}$ gives $x = 1$. The per-shot crossings sit at the per-round crossing.

With the exact conversion (22.3) and $A = 0.002$, the toy crossings for $r = d$ and $r = 2d$ agree to better than 1% (0.600, 0.714, 0.778), and fixed $r$ gives $x = 1.000$ (verified).

**But the toy model is not quantitative.** E9.3's measured ratios of per-shot to per-round crossings (seeded, $Z$: 0.50, 0.63, 0.70) are below its predictions (0.60, 0.71, 0.78) (verified). That is exactly why the
question is worth asking. If the per-shot crossings move when $r$ changes from $d$ to $2d$, the toy model's "only the factor $r$ matters" picture is wrong for this circuit (for example because the first and last
rounds differ, Chapter 22 §D.4). If the per-round crossings move, the per-round convention (22.3) is not neutral.

**Design.**

| Item | Choice |
|---|---|
| Arms | $r = d$: E9.3's seeded points (reused, no sampling); $r = 2d$: new, same seeding scheme |
| Distances | 3, 5, 7, 9 (pairs (3,5), (5,7), (7,9)); 11 dropped for cost |
| Bases | $Z$ and $X$, analysed separately (D9.9) |
| Noise, decoder, estimator | E9.3's: circuit level, all four settings $= p$; plain MWPM; `threshold.pair_crossing`, quadratic in log-log, 2,000 bootstrap redraws |
| Windows | **new pilot** for $r = 2d$ (the crossings may move), by Phase 9's written rule (Chapter 22 §D.8) |
| Grid, shots | every multiple of 0.0002 inside the new windows; $10^6$ shots per point |
| Rule | D.4's (6 comparisons per basis; the bases reported separately) |
| Budget (assumed cost ∝ $r$) | $2\times(0.8 + 6.2 + 22.7 + 59.1) = 177.6$ core-s per $p$ and basis per million shots. On 44 values of $p$ and 2 bases: **4.3 core-hours**, about 26 minutes on 10 cores, plus a pilot of a few minutes (verified arithmetic) |
| Optional third arm | fixed $r$ (e.g. $r = 9$ for all $d$): a direct test of the toy model's second prediction |

**What each outcome would mean** (written before running):

| Result | Reading |
|---|---|
| Neither metric's crossings move (no pair passes the rule) | no dependence on $r$ detected at the 2% level; the toy picture survives this test |
| Per-shot crossings move, per-round do not | the per-round convention absorbs the rounds; per-shot numbers in papers must state $r$ |
| Per-round crossings move | the per-round conversion (22.3) is not neutral for this circuit; first/last-round effects matter |
| Both move | $r = d$ is a real choice with real consequences for every Phase 9 number |

**Known limits before starting:**
- one noise model; $d \le 9$;
- the pilot's windows are only as good as its noise;
- a "no dependence detected" result says nothing about shifts below $1.4\times10^{-4}$.

### D.6 Worked design B: $R$ beyond $d = 11$, or a literature check

**Design B1: measure $R$ at $d = 13$.** At $p = 0.003$, E10.3 measured $R = 4.09$ ($Z$) and 4.89 ($X$) at $d = 11$, from 491 and 572 correlated failures.

**Planning estimate** (every input below is an extrapolation, HYPOTHESIS; verified arithmetic):
- the plain rate falls by the last observed factor, so $7.3\times10^{-5}$ per shot at $d = 13$ ($Z$);
- $R$ grows by the fitted factor 1.444 (Chapter 25 Exercise 25.6), so the correlated rate is about $1.2\times10^{-5}$;
- 1,000 correlated failures then need about $8\times10^7$ shots;
- with sampling and both decoders scaled from 117.1 core-s per million at $d = 11$ by $d^{3.9}$ (about 224 core-s per million), that is **about 5 core-hours per (basis, $p$)**.

With about 1,000 correlated and 5,900 plain failures, the 95% interval of $R$ would be about ±6% (se of $\log R$ 0.031; (24.5)).

*Rule sketch:* "$R$ keeps growing" is supported if the interval of $R$ at $d = 13$ lies above that at $d = 11$. "The growth slows" if $R_{13}/R_{11}$ is below the previous step ratio with non-overlapping intervals.
Nothing beyond $d = 13$ may be extrapolated from it.

**Design B2: the literature check (open question A5), which comes first.** Before any sentence like "this growth has not been reported", someone must look. A plan for that is also a plan:
1. **Question:** Is the size of the gain of correlated (X/Z-aware) matching over plain MWPM under circuit-level noise, and its growth with $d$, published?
2. **Where to look:** PyMatching's documentation and the paper it cites (arXiv:1310.0863, A4); papers on correlated or belief-matching decoders for the surface code; Stim/Sinter benchmark papers (search terms
   written down before searching).
3. **What would count as "known":** any published comparison under a comparable noise model with numbers for $R$ or for logical error rates of both decoders.
4. **What to record:** every source read, with its noise model and convention (Chapter 20 §D.2). A source with another convention is not a contradiction.
5. **Outcome words fixed in advance:** "consistent with [source]", "not found in the sources checked (list)". **Never "new"** on the basis of an incomplete search.

(The companion has not done this search. Whether such results are published is UNVERIFIED.)

## E. Worked examples

### Example 27.1 (introductory): a budget by (27.1)

$10^6$ shots at each of 20 values of $p$ for $d = 7$ only, plain decoding: $20\times22.7 = 454$ core-seconds, about 50 seconds on 10 cores with the 10% margin (by hand).

### Example 27.2 (introductory): words that a rule allows

A rounds experiment finds all six crossing differences below $1.4\times10^{-4}$. Allowed: "no dependence on $r$ was detected at the level of $1.4\times10^{-4}$". Not allowed: "the crossings do not depend on $r$" (D.4).

### Example 27.3 (project-related): the toy model's surprise

In the toy model, doubling the rounds for every distance leaves the per-shot crossings unchanged, because the factor $r = c\,d$ appears on both sides of (22.2) and cancels (verified numerically to 1%). A measured shift
would therefore be informative: it would show an effect the simple picture leaves out.

### Example 27.4 (project-related): one more distance for Phase 9

Adding $d = 13$ to Phase 9's grid (44 points, two bases, one sampler, $10^6$ shots): about $134.2\times(13/11)^{4.09}\times88/3600 \approx 6.5$ core-hours (HYPOTHESIS; verified arithmetic; Chapter 23 §D.5).

## F. Visual summary

```
  PLAN ANATOMY   question - known/ours (no novelty claim) - models - variables - metric - hypotheses + rules - experiments
                 (pilot, shots, budget with ordered cuts, checks) - report-whatever-happens - limits - order - amendments
  VARIABLES      change one thing; hold the rest; reuse baselines (E9.3: 440 seeded points, r = d)
  CONTROL        change exactly one ingredient (TWIN; no-H-noise for B1; a DEPOLARIZE2 twin for R12 does not exist yet)
  BUDGET         core-s = sum(shots/1e6 x cost);  cost ~ d^3.9 (plain);  correlated x2.2-3.3;  assume ~ r     (27.1)
  PASS RULE      statistic + comparison + Bonferroni level + power + words fixed in advance
                 crossings: sd 2.5e-5 at 1e6 shots -> detectable shift 1.4e-4 (alpha 0.01/6, power 0.8)
  DESIGN A (B4)  r = 2d vs r = d (reused);  toy: per-shot crossing unchanged for r = c d, = per-round for fixed r
                 ~4.3 core-h + pilot;  outcome table written first
  DESIGN B       R at d = 13: ~8e7 shots, ~5 core-h per (basis, p) (extrapolated), R to +-6%
                 literature check (A5) FIRST: written search plan; never "new" from an incomplete search
```

## G. Connection to the repository

| Concept | Where | Notes |
|---|---|---|
| Model plan | `docs/experiment_plan.md` | D.1 |
| Pilots and window rules | `scripts/phase9_pilot.py`, `scripts/phase10_pilot.py`; `results/phase9_pilot.json`, `results/phase10_pilot.json` | D.3, D.5 |
| Cost guide | `project-state.md` §7; the pilots' cost tables | D.3 |
| Seeded sweeps (reusable baselines) | `threshold.seeded_sweep`, `threshold.paired_sweep`; `results/phase9_threshold.csv` | D.2, D.5 |
| Estimators and rules | `threshold.pair_crossing`, `threshold.bootstrap_estimates`, `experiment.compare_counts`, `experiment.summarise_comparisons`, `stats.paired_ratio_interval` | D.4–D.6 |
| Open questions behind the designs | B1, B4, B5, R1, R3, R12, R14, A5 | `docs/learning_companion/05_reference_material/open_questions.md`; the consolidated document |

**Annotated excerpt** (`docs/experiment_plan.md`, §8, E10.2 rule 2):

```text
- Rule 2 (budget): estimated time of the main run = shots × measured cost, on 10
  workers, plus 10%. If it is above 120 minutes, apply these cuts in this order until
  it is not: (1) part C without distance 11; (2) part C without the X basis; ...
```

Purpose: the budget decides *what is dropped*, in an order written before any result was seen, so cost can never become a reason to drop an inconvenient part.

## H. Common misconceptions

1. **"First run it, then decide how to analyse it."** Then every analysis choice can follow the data (D.1, D.4).
2. **"More variables at once is more efficient."** If two things change, the result cannot be attributed to either (D.2).
3. **"The budget can be worked out afterwards."** A pilot and a pre-written cut order keep cost from steering the result (D.3).
4. **"No significant difference means no difference."** It means no difference larger than the detectable shift (D.4).
5. **"A toy model's prediction is a result."** It is a hypothesis that tells you what would be surprising (D.5).
6. **"Nobody seems to have done this, so it is new."** Only a written, completed literature check can support even "not found in the sources checked" (D.6).

## I. Exercises

Solutions: [solutions/ch27_solutions.md](solutions/ch27_solutions.md). Hints are at the end of this section.

### Beginner (conceptual)

**27.1** Turn open question B1 ("Why does the $X$ basis fail more often?") into one answerable question with a number as its answer.

**27.2** In design A, why is reusing E9.3's seeded points as the $r = d$ arm acceptable, and what must the new arm do to keep the comparison fair?

**27.3** Write the allowed wording for each outcome of a test of "R keeps growing at $d = 13$".

### Mathematical and computational

**27.4** Estimate the cost of adding $d = 13$ to Phase 9's grid (44 points, 2 bases, one sampler, $10^6$ shots), using the local exponent 4.09.

**27.5** How many shots per point would halve design A's detectable shift? What would that cost?

**27.6** ⭑ Derive the toy model's two predictions of D.5 (for $r = c\,d$ and for fixed $r$), and show that with fixed $r$ the per-shot crossing equals the per-round crossing for every pair.

**27.7** For design B1, how many correlated failures would make the 95% interval of $R$ about ±10%? (Use (24.5) with the plain/correlated ratio held at about 6.)

### Project-related

**27.8** Write the "known limits before starting" section (D.1, item 10) for design A in five bullet points.

**27.9** Using `results/phase10_pilot.json`, recompute the correlated/plain cost ratios and say which design would be most sensitive to them.

### Substantial independent exercise

**27.10** *Your own complete plan.* Choose one open item: B1, B4, R1, R3 or R14. Write a plan in the style of `docs/experiment_plan.md`. *Acceptance criteria:*
- (a) all 12 sections of D.1, including what would be new to the repository and an explicit "not claimed new to the field";
- (b) a control that changes exactly one ingredient, with an argument (or a proof) that it does;
- (c) a budget by (27.1) from the measured costs, with every assumption stated, and an ordered cut list;
- (d) a pass rule with its false-alarm rate, its power against a stated effect, and the words for each outcome;
- (e) the plan committed (with your permission) **before** any code for it is written. Nothing run.

### Hints

- 27.1: think of the size of the $X$/$Z$ gap at $d = 3$ before and after removing H-gate noise.
- 27.2: same circuits, same estimator; what about batch sizes and versions?
- 27.3: "supported", "growth slows", "undecided", and what may *not* be said.
- 27.4: $134.2\times(13/11)^{4.09}\times88$ core-seconds.
- 27.5: precision $\propto 1/\sqrt{\text{shots}}$.
- 27.6: (22.2) with an extra factor.
- 27.7: se of $\log R \approx \sqrt{(b+c)/((a+b)(a+c))}$ with $a + c$ the correlated failures.
- 27.8: Chapter 25 §D.7 as a model.
- 27.9: `settings_for_main_run.correlated_over_plain_decoding_time`.
- 27.10: start from the consolidated document's entry for your item.

## J. Chapter summary

**Main concepts.**
- A plan has twelve parts. The ones that make a result trustworthy are the hypotheses with rules, the fixed wording, the budget with ordered cuts, the limits written in advance, and additions-only amendments.
- Change one thing; reuse reproducible baselines; design controls that a method blind to the ingredient cannot tell apart.
- Budgets come from measured costs (plain $\sim d^{3.9}$, correlated 2.2–3.3× plain) scaled by stated assumptions.
- A pass rule needs a corrected level, a power against a stated effect, and words fixed in advance; "no difference detected" is not "no difference".
- Design A (rounds) costs about 4.3 core-hours plus a pilot. The toy model predicts no per-shot shift for $r = 2d$, which makes a shift informative.
- Design B ($R$ at $d = 13$) costs about 5 core-hours per (basis, $p$) by extrapolation. A literature check comes before any novelty claim.

**Key conclusion.** The work that decides whether a follow-up means anything happens before it runs, and it can be done with the tools of Chapters 20–26.

**Readiness checklist.**
- [ ] I can write all twelve sections of a plan for an open question.
- [ ] I can design a control that changes one thing.
- [ ] I can estimate a budget from the cost guide and state its assumptions.
- [ ] I can write a pass rule with its false-alarm rate, power and wording.
- [ ] I can explain design A's toy predictions and outcome table.
- [ ] I can say why a literature check comes before a novelty claim.

**Next:** the Volume III completion review (`docs/learning_companion/03_volume_experiments/VOLUME_III_COMPLETION_REPORT.md`), then, when you choose, your first contribution.

## K. References

- Repository: `docs/experiment_plan.md`, `scripts/phase9_pilot.py`, `scripts/phase10_pilot.py`, `project-state.md` §7, `logs/decisions.md` (D9.5, D9.16, D10.11, D10.13).
- Chapter 21 (21.6) and Chapter 24 (24.5) for the precision formulas; Chapter 22 (22.2)–(22.3) for the toy model and the conversion.
- No external source is cited for the design principles, which are standard (recalled). The literature search of D.6 is a plan, not done (A5).

---

### Verification record

All checks in `docs/learning_companion/verification/verify_ch27.py` (19 checks, all PASS on 2026-11-26; deterministic, a few seconds; output saved next to the script). The script was written before the text.
Predictions that held:
- the plan's 12 sections; the reusable baseline (440 seeded points with unique seeds); the cost guide and correlated cost ratios;
- design A's budget (177.6 core-s per $p$ and basis; 4.3 core-hours); the Bonferroni false-alarm rate and the power above 0.99;
- the toy model's two predictions with the exact conversion; the toy's mismatch with E9.3's ratios;
- design B's planning estimates (within the predicted ranges).

Wrong at first and corrected:
1. the cost exponent (predicted 3.9–4.2; the fit gives 3.88);
2. the range of the crossing sds (2.1–2.8$\times10^{-5}$, wider than predicted; the mean 2.5$\times10^{-5}$ held);
3. the detectable shift (predicted about $1.3\times10^{-4}$; it is $1.41\times10^{-4}$, because $z_{1-0.01/12} = 3.14$);
4. the half-width of $R$'s interval with 1,000 correlated failures (I wrote ±14% from a slip in mental arithmetic; it is ±6.3%);
5. Exercise 27.5 (follows from item 3).

| Item | How checked | Result |
|---|---|---|
| D.1 plan anatomy | plan headings | PASS |
| D.2 reusable baseline | CSV | PASS |
| D.3 costs; exponent; design A budget; crossing sds | pilot JSONs, E9.3 JSON | PASS |
| D.4 detectable shift; false alarm; power | SciPy, arithmetic | PASS |
| D.5 toy predictions (exact conversion); toy vs E9.3 ratios | `threshold.per_shot_rate`, JSON | PASS |
| D.6 design B estimates (HYPOTHESIS inputs); precision of $R$ | CSV, arithmetic | PASS |
| Exercises 27.4, 27.5, 27.7 | arithmetic | PASS |
| (27.1); the toy predictions | by hand | DERIVED |
