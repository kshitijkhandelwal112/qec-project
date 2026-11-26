# Independent Contribution Roadmap for My QEC Project

*Version 1.1, 2026-11-26 (companion session 16; the student's "Stage 3", master prompt Stage 7). Written by Claude (Opus 5.5).
Version 1 was approved by the student on 2026-11-26 (priorities, C7 first, C12 later); version 1.1, at their request, separates three
levels of commitment (§1) and assumes no weekly pace.
A plan only: nothing in it has been implemented, run or applied to the repository. No code, test, script, result, figure, study
note, plan or conclusion was changed to write it.*

**What this document is.** It turns the evidence catalogue
[CONSOLIDATED_OPPORTUNITIES.md](CONSOLIDATED_OPPORTUNITIES.md) (v1.5, "CO" below) into a decision: which contributions to
attempt, in which order, after which chapters, and with what evidence before you may describe them in a particular way. CO keeps
the full evidence for every item. This roadmap **supersedes CO's ranked shortlist (§3)**. Where the two disagree, §11 says why.

**Who it is for.** You, a first-year CS student who has not yet studied the companion, starting after your end-semester exams, with study time that will vary from week to week.
Every recommendation is meant to be something you can **understand, do yourself, verify without trusting an AI, and defend line by
line** in a review or interview.

**Evidence labels** as everywhere in the companion: ESTABLISHED, DERIVED, SIMULATED, HYPOTHESIS, UNVERIFIED. All effort figures
are **estimates (HYPOTHESIS, about ±50%)**, not measurements.

---

## Contents

1. [The plan: three levels of commitment](#1-the-plan-three-levels-of-commitment)
2. [Ground rules: how a contribution stays yours](#2-ground-rules-how-a-contribution-stays-yours)
3. [Consolidation: every open item and what happens to it](#3-consolidation-every-open-item-and-what-happens-to-it)
4. [C7 and C12 evaluated](#4-c7-and-c12-evaluated)
5. [Tier 1: beginner (after Volume I)](#5-tier-1-beginner-after-volume-i)
6. [Tier 2: intermediate (after Volume II)](#6-tier-2-intermediate-after-volume-ii)
7. [Tier 3: advanced (after Volume III)](#7-tier-3-advanced-after-volume-iii)
8. [The three recommendations, with hints and acceptance criteria](#8-the-three-recommendations-with-hints-and-acceptance-criteria)
9. [Before you call anything novel, research-worthy or resume-worthy](#9-before-you-call-anything-novel-research-worthy-or-resume-worthy)
10. [Milestone roadmap (integrated with the navigation guide)](#10-milestone-roadmap-integrated-with-the-navigation-guide)
11. [What changed from the consolidated document's ranking, and why](#11-what-changed-from-the-consolidated-documents-ranking-and-why)
12. [How this roadmap was checked, and what was not checked](#12-how-this-roadmap-was-checked-and-what-was-not-checked)

---

## 1. The plan: three levels of commitment

This roadmap is a **menu, not a schedule**. It has three levels. Level 1 is the goal for after Volume I. Level 2 describes what an honest first
review can show. Level 3 is optional. **Stopping after any completed level, or after any completed item inside Level 3, is a valid
outcome.** Progress is measured by checkpoints passed and results you verified yourself, not by hours or dates.

### 1.1 Summary

| Level | What | Reached when (by study progress, not by date) | Study hours (approximate) |
|---|---|---|---|
| **1. Minimum viable independent contribution** | **C7** (+ C6): a justified tolerance in `experiment.summarise`, test-first, with an audit of every experiment it summarises | After the Volume I minimum path (Checkpoint B) plus Chapter 10 §D.1–D.4 | roughly 50–75 in total: about 40–60 of study, then about 8–14 for C7 |
| **2. Three-month Builder Club checkpoint** | Evidence of understanding, completed exercises, one independent verification from raw data, and an implementation (P1) if you get that far | About three months after serious study begins, at whatever pace that turns out to be | core roughly 20–30; extended roughly 45–70 on the minimum-path sections (more if Chapters 1–8 are read in full) |
| **3. Long-term research trajectory (optional)** | Volumes II–III and the larger items: C12, B8, A5, B1 (alternatives B4, B7, C8, R7, R14) | Open-ended, item by item, each after its checkpoint | roughly 170–270 more, and more with optional items |

**Levels and tiers are different things.** Levels (this section) say how much you commit to. Tiers (§5–§7) sort the items by
difficulty and by the volume they need. So C12 is a Tier 1 (beginner) task, but it belongs to Level 3, because its proof needs
Chapter 18.

Levels 1 and 2 overlap: Level 2's extended version is most of the study that Level 1 needs. A typical order is Level 2 (core, then
extended, including P1), then Level 1, then, if you wish, Level 3.

### 1.2 Level 1: the minimum viable independent contribution (after Volume I)

**What.** C7 + C6 (Entry 2; hints and acceptance criteria in §8.1).

**Why it qualifies as "viable".** It meets the four conditions this roadmap uses:
- the important decisions are yours (the tolerance, its argument, the tests);
- it can be verified without trusting an AI (saved data, a failing test, the full suite);
- it improves the repository (correct summaries for every future run, and a documented audit);
- it is small enough to explain line by line.

**Minimum gate.** The navigation guide's minimum path (§D) through Checkpoint B, plus Chapter 10 §D.1–D.4 (already on the minimum path,
§D.1 for its three-qubit rows) and Chapter 14 §D.7 read for context only (L1). Checkpoint C (all of Volume I) is recommended, not required:
C7 does not use Chapter 9.

**Done when** every box of §8.1's acceptance criteria is ticked, and you have committed the change yourself.

**What you can then say:** §9.4's C7 line, and nothing stronger.

**If even this is too much at that point:** P1 alone (Entry 1) is a complete, honest smaller piece. It is a reproduction, not a
change to the repository, and you should describe it as such.

### 1.3 Level 2: a realistic three-month Builder Club checkpoint

"Three months" means about three months **after serious study begins** (after your exams), not three months from today. How far you
get depends on the hours you actually have. Both versions below are genuine, presentable progress. Aim for the core; treat the
extended version as a bonus.

| Evidence | Core (aim for this) | Extended (if time allowed; this is the learning roadmap's "minimum path for the next Builder Club review") |
|---|---|---|
| **Understanding** | Navigation guide §C Step 0 done, and your two sentences about the project rewritten after Chapter 2. At a whiteboard, without notes: derive $P_L = 3p^2 - 2p^3$ and the break-even point; explain why the Wald interval fails at zero failures. The 30-second explanation (project explanation §7.2) in your own words | Also Checkpoint B at a whiteboard in about 10 minutes (the three-qubit code: encoder, why measuring the checks does not collapse the state, syndrome table, why it fails under phase flips). The 2-minute explanation (§7.3) |
| **Completed exercises** | Checkpoint A of `../LEARNING_ROADMAP.md`; the core exercises of Chapters 1–2 attempted *before* opening the solutions, marked against them, mistakes written down | Also Exercises 8.6 (by hand) and 8.12; core exercises of Chapters 5–7 |
| **Independent verification** | Exercise 2.9 or 4.9: recompute stored E1.1 rows from `results/phase1_classical_mc.csv` yourself and check them against the exact formula | Also Exercise 8.12: recompute E4.1 arm A from `results/phase4_logical_error.csv` |
| **Implementation** | None required. Starting Exercise 2.11 (your own repetition-code experiment) is a bonus | **P1** (Entry 1) finished, with its pass rule fixed in advance |
| **Approximate study hours** | about 20–30 | about 45–70 in total on the minimum-path sections; up to about 80 if Chapters 1–8 are read in full (§10, M0–M2) |

**Not expected at this checkpoint:** C7 (it needs Chapter 10), anything from Volumes II–III, and any research result.

**What to bring:**
- your dated learning-log entries;
- your exercise attempts with your own marking;
- any script you wrote, with its real output;
- your list of things you found confusing or think are wrong (T5: the only human review the companion gets).

**What you can honestly say:**
- *Core:* "The prototype was AI-built. Since then I have studied the probability and classical coding foundations at the level of
  derivations, and I have independently re-checked stored results of one of its experiments against the exact formula. I can explain
  the later phases only at a conceptual level so far."
- *Extended:* the statement at the end of the learning roadmap's minimum path (study through the three-qubit code; one experiment
  independently re-implemented and verified).

**If the review comes before you reach the core,** present exactly what you have done, with the same honesty rules. Do not promise
results by a date.

### 1.4 Level 3: the optional long-term research trajectory

| After | Recommended item | Type | Why this one |
|---|---|---|---|
| Chapter 18 | **C12**: the `break_even` default, with a proof of why it fails | Bug fix (usability) with a short proof | Its justification is Theorem 18.1 (§4.4) |
| Volume II (Checkpoint F) | **B8**: find out, by exact enumeration, which simplification of the repository's union-find decoder causes its extra failures | Investigation of this implementation | An open question nobody has answered; it needs no statistics (the counts are exact) and uses a data structure you already know from competitive programming |
| Checkpoint H | **A5**: a documented literature check | Verification (literature) | A gate before any sentence that sounds like "new" (Entry 9) |
| Volume III (Checkpoint I) | **B1**: test the recorded HYPOTHESIS that the extra H gates cause the X-basis excess of logical failures, with a control that removes only that noise | Pre-registered investigation (extension); not expected to be new to the field | One causal question, one control, and a leading-order answer that can be computed exactly at $d = 3$ with the repository's own fault-set tools. It is cheap, and it builds on Tier 2 work (C8) |

Alternatives and optional items: B4, B7, C8, R7, R14, and the small items of §5.4 and §6.5 (§3 lists every disposition). **No
deadline applies to any of them**, and no research result is promised. Each item ends in its own stopping point, with something
verifiable to show.

### 1.5 Pace, estimates and gates

- **No weekly pace is assumed.** Weeks with no QEC study (exams, coursework, contests) are normal; resume where the learning log says
  you stopped.
- **Every hour figure is approximate** (the author's estimate, at least ±50%, never measured on a real reader). They are study hours,
  not calendar time. The whole roadmap, every level and every optional item included, is roughly 250–450 hours; nobody is expected to
  do all of it.
- **Gates.** No contribution before its checkpoint (navigation guide §G). One contribution at a time. Never skip a checkpoint to keep
  up a pace.

---

## 2. Ground rules: how a contribution stays yours

### 2.1 The same seven steps for every contribution

1. **Gate.** You have passed the checkpoint named in the entry, without the solutions file.
2. **Predict and plan, in writing, first.** Write what you expect and how you will judge it in `logs/learning_log.md` *before*
   computing anything. For Tier 3, a full plan goes in its own file (Chapter 27 §D.1), committed before any code.
3. **Tests first.** A test that fails on the current code (or a check that your reproduction would fail if wrong) before the
   change.
4. **Work on a branch**, in your own folder for experiments, never in `results/`.
5. **Verify independently** by the entry's method, and show real output.
6. **Record** what you got right and wrong (learning log), and fill in a claims sheet (§9.3).
7. **Commit it yourself.** An AI session commits nothing without your explicit permission (`CLAUDE.md`).

### 2.2 What Claude may and may not do

| Claude may | Claude may not (unless you explicitly ask for it, and then it is no longer fully yours) |
|---|---|
| explain a concept or point to the chapter that teaches it | write your fix, test, plan or analysis script |
| give the entry's hints in order, one at a time, when you ask | choose your tolerance, your rule, your prediction or your control |
| review code or a plan *after* you have written it, saying what is wrong and why | interpret your results before you have written your own interpretation |
| check your arithmetic; run a command you name and show its real output | run your experiment for you |
| play referee: try to break your argument | commit, push, or edit `src/`, `tests/` or `results/` |

### 2.3 Provenance, stated plainly

Several items were **found by Claude** while writing the companion: C7 (session 4b), C12 (session 6), C8's numbers (session 5),
B8's counts and trace (session 6), C16 (session 11). Your contribution to those is the *verification, design, fix, tests and audit*,
not the discovery. Never write "found" or "discovered" for them. P1, your own planted bugs, your plans and your experiments' results
are yours from the start.

### 2.4 Protected things

`results/` and `figures/` are records of what was run and are never edited. A correction to a result is a **dated note** in a
log, with the original text left visible (how C13–C14 were done, decision L42). A pre-registered plan is history: add dated
amendments, never rewrite it.

---

## 3. Consolidation: every open item and what happens to it

Each item keeps its identifier from CO and the open questions file. "Entry n" = a full entry in §5–§7. "Small" = a compact row in
§5–§7. "Later" = deliberately not recommended yet, with the reason. Evidence and file locations for every row are in CO §4–§6.

### 3.1 Confirmed code defects and limitations

| ID | One line | Status (evidence) | Disposition | Tier |
|---|---|---|---|---|
| C7 | `experiment.summarise`: no tolerance in `0.0 < expected < 1.0` | Confirmed; effect on E6.2 re-checked today (§12) | **Entry 2, recommended first** | 1 |
| C12 | `decoders.break_even`: default `high=0.5` always raises for one-letter code-capacity rates | Confirmed today (§12); no reported number depends on it | Entry 3 | 1 |
| B7 | `StabilizerCode` lookup tie-break ignores the noise model | Confirmed limitation; no reported result affected | Entry 4 | 2 |

### 3.2 Documentation corrections (repository)

| ID | One line | Chapter you need | Disposition |
|---|---|---|---|
| C6 | E6.2 log: 13 single-record circuits, not 7 | Ch 10, Ch 14 §D.7 | Done together with C7 (Entry 2) |
| AUD-1–4 | Four stale lines in `project-state.md` | none (check with `git`, `grep`) | Small (§5.4) |
| AUD-7 | `README.md`: "lookup ≡ MWPM" without its scope | Ch 18–19 | Small (§5.4), after Checkpoint F |
| C1, C3 | Shor-code notes in `docs/study/phase4.md` | Ch 9 | Small (§5.4) |
| C4, C5 | Steane notes in `docs/study/phase5.md` | Ch 13 | Small (§5.4) |
| C2, C9 | CNOT order and distance proof in `docs/study/phase7.md` | Ch 16 | Small (§5.4) |
| C8 | X/Z detector-firing gap: a position effect | Ch 15–17 | **Entry 5** (the decomposition is real work) |
| C10, C11 | Phase 8 note: citations; minimum weight vs most likely class | Ch 18 | Small (C10 any time; C11 with B9, §6.5) |
| C15, C16 | Optional sentences in `docs/noise_models.md`, `docs/study/phase10.md` | Ch 20, Ch 24 | Small (§5.4) |

### 3.3 Testing and reproducibility gaps

| ID | One line | Disposition | Tier |
|---|---|---|---|
| R7 | Detection probabilities checked only against another part of Stim | **Entry 7** | 2 |
| R6 | Single-error tests cover the Z basis only | Small (§6.5) | 2 |
| R4 | Phase 9 helpers not written tests-first | Small (§7.5) | 3 |
| R5 | Plotting code untested | Small (§6.5) | 2 |
| R8 | E6.1 shares the repository's lookup table | Small (§6.5) | 2 |
| R13 | Demo notebooks have no generator in the repository | Small (§6.5) | 2 |
| R14 | Sampler calibration never repeated at small rates | **Entry 8** | 3 |
| B6 | Full reproduction tier never run end to end | Small (§7.5); a recommended side task after Chapter 26 | 3 |
| B5 | No independent pipeline check at $d \ge 5$ under circuit noise | Later (§7.5): difficulty 4, no realistic first route | 3 |
| R10 | Sinter half of E9.3 not regenerable | Later (§7.5): documentation only | 3 |
| R2 | Bootstrap calibration not repeated for the correlated decoder | Later (§7.5) | 3 |

### 3.4 Scientific questions and experimental extensions

| ID | Question | Disposition | Tier |
|---|---|---|---|
| B8 | Which union-find simplification costs accuracy? | **Entry 6, recommended intermediate** | 2 |
| B9 | Is maximum likelihood = minimum weight for $d = 3$ for every $p$? | Small (§6.5), a mathematical alternative | 2 |
| B1 | Why does the X basis fail more often than the Z basis? | **Entry 10, recommended research investigation** | 3 |
| B4 | Do Phase 9 crossings depend on the number of rounds? | **Entry 11**, the main alternative | 3 |
| R1 | Crossings of the correlated decoder | Later (§7.5); Exercise 25.11 is its plan | 3 |
| B2 | Why 6 single faults fool correlated matching at $d = 3$ | Later (§7.5): needs PyMatching's internals | 3 |
| B3, R3 | Growth of $R$ beyond $d = 11$; replication of Phase 10 | Later (§7.5): only after A5; about 5 core-hours per (basis, $p$) at $d = 13$ (Chapter 27 §D.6, extrapolated) | 3+ |
| R9 | A threshold estimate | Not now: difficulty 5, large compute | — |
| R12 | A twin control for gate noise | Not now: designing the twin is itself a research question | — |

### 3.5 Literature checks

| ID | What | Disposition |
|---|---|---|
| A5 | Are Phase 10's effects published? | **Entry 9** (a gate before any novelty-sounding claim) |
| A1–A4 (A2 = AUD-8) | "Around 1%"; recalled thresholds; scaling-fit form; Fowler 2013 | Inside Entry 9, done one at a time after the chapter that needs them |
| A7, A9, A11–A17, T3 | Citation details and content claims in the companion | Textbook only (§3.6) |

### 3.6 Textbook-only items (improve the companion, not the project)

T1 (small fonts), T3 (a citation for Chapter 9's threshold sentence), T4 (an orthogonality box in Chapter 9 §D.6), A7, A9, A11–A17,
and **T5: no human expert has reviewed anything.** T5 is the one you can always contribute to: every place where you were confused or
think the book is wrong, recorded in `docs/learning_companion/05_reference_material/open_questions.md`, is the only human review the
companion gets. These are useful, but they are **not** contributions to the scientific project. Do not list them as such.

### 3.7 The chapters' substantial exercises

All 27 are listed in CO §6. Those that feed an entry here: 2.11 / 8.14 → P1; 17.12 → Entry 5; 14.12 → Entry 7; 18.12 → B9; 19.12 →
Entry 6; 21.12 → Entry 8; 26.10 → any tier (a planted bug of your own); 27.10 → Entries 10–11.

---

## 4. C7 and C12 evaluated

### 4.1 What each defect is (re-checked today, 2026-11-26; real output in §12)

**C7.** `src/qec/experiment.py`, `summarise`, line 115: `random_rows = [row for row in rows if 0.0 < row["expected"] < 1.0]`.
A point whose predicted probability is mathematically 1 but is stored as `0.9999999999999989` counts as "random". Such a point
cannot miss its Wilson interval by chance, but it still adds 0.05 to the expected number of misses. In E6.2
(`results/phase6_random_clifford.csv`) six such values exist. The stored summary says 293 random points, 14.65 expected misses and
a 0.607 chance of at least 14 misses. With the six excluded it is 287, 14.35 and 0.576 (SIMULATED: recomputed today from the saved
CSV, read only). **The verdict (PASS) and the decision not to follow up are unchanged.**

**C12.** `src/qec/decoders.py`, `break_even(rate, low=1e-6, high=0.5)`, raises unless `rate(high) > high`. For any decoder of a
one-letter (bit-flip-only) code-capacity problem, $\text{rate}(\tfrac12) = \tfrac12$ exactly. At $p = \tfrac12$ every error
pattern is equally likely, and every decoder fails on exactly half of the patterns (Chapter 18 §D.1, Theorem 18.1, DERIVED). So the
default call always raises for such rates. Today: the $d = 3$ surface code under bit flips fails on 256 of 512 patterns, its
rate(0.5) is exactly 0.5 in floating point, and the default call raises. With `high=0.4` it returns 0.07528, the value pinned by
`tests/test_decoders.py::test_break_even_points_are_pinned`. Two facts the earlier records did not spell out:
- The default **does** work for depolarizing rates, where rate(½) is not ½. The repository's own test calls it that way.
- For the 3-bit repetition code the break-even is ½ itself. Majority vote beats a bare bit for every $p < \tfrac12$, so no
  bracket below ½ works either: `high=0.4` also raises. The repository's test uses `high=0.9` there. My first check today
  wrongly expected `high=0.4` to work (§12).

### 4.2 Side by side

| Criterion | C7 | C12 |
|---|---|---|
| Is it real? | Yes: it changed a committed summary | Yes, but it changes no stored number; it is a usability trap |
| What it teaches | Pass rules and the follow-up rule (Chapter 10 §D.4); what "certain" means in floating point; how one shared function feeds a dozen experiments | Break-even (Chapter 2 §D.4); a counting theorem (Chapter 18 §D.1); bracketing a root |
| When it can be done properly | After Volume I. Chapter 14 §D.7 is needed only as context for E6.2, at L1 | The numbers after Volume I; the *reason* (Theorem 18.1) only after Chapter 18 |
| Size | One condition plus tests, plus an audit of about a dozen call sites (`scripts/phase1_classical_mc.py` … `scripts/phase10_exact.py`) | One function, one docstring, one or two tests |
| How it is verified | Re-summarise every saved CSV in memory, old rule against new; full test suite; no file under `results/` changes | Old trap reproduced by a test; pinned break-even values unchanged |
| Design decisions left to you | The tolerance and its justification; absolute or shot-dependent; exactly 0 and 1; the tests; how the stored E6.2 JSON relates to the fixed code | Docstring only, a different default, or different bracketing logic; what to do when the crossing sits *at* ½ (repetition code); whether to trust a floating-point equality at ½ |
| Risk of side effects | Medium: `summarise` is shared. A regenerated E6.2 summary will differ from the stored one, and the reproduction judge will **not** notice (§4.3) | Low, if the pinned values stay the same |
| What you can honestly claim | "Verified, fixed and audited" (not "found") | "Diagnosed and removed a usability defect, with a short proof of why it occurs" |

### 4.3 A consequence of C7 that the earlier records missed (DERIVED from reading the code)

`src/qec/reproduce.py` judges a reproduced step by comparing **CSV cells** (`compare_csv`) and the JSON **verdict** only
(`verdict_of`). E6.2's CSV does not contain the summary counts, and the verdict stays PASS. So after a C7 fix,
`scripts/reproduce_all.py` would regenerate an E6.2 summary with 287 random points while `results/` keeps 293, and report OK. That
is not wrong, but it must be written down: your C6 note should say that the stored JSON was produced by the rule before the fix.
Whether the judge should also compare summary fields is a separate question. You could raise it as a proposal; do not fold it into
C7.

### 4.4 Verdict: why C7 first, and where C12 goes

**C7 is the recommended first repository contribution.** The case made in CO §3 holds. It is real, small, test-first and verifiable
without editing data. Today's re-check confirms every number. Two things make it better than C12 as a *first* contribution:
1. It has a **consequence you must measure**, the audit of every experiment the function summarises, which no one has done. That
   audit is investigation work that is genuinely yours, inside a bug fix.
2. Its concepts are exactly the ones Volume I ends with (Chapter 10's rules). C12's justification needs Volume II.

C7's weaknesses, stated honestly: its scientific content is modest (no verdict changes), and it was found by Claude, not by you.
That is why **P1 comes before it**: your first piece of work should be one where every idea is yours.

**C12 is a good second small contribution, best done right after Chapter 18.** Proving Theorem 18.1's consequence yourself is the
valuable part. Its repetition-code edge case and its floating-point equality at ½ echo C7's lesson, which makes it a natural
follow-on.

---

## 5. Tier 1: beginner (after Volume I)

**Common prerequisites.**
- *Mathematics:* probability, the binomial distribution, Wilson intervals, the exact binomial test, Bonferroni (Chapters 1, 2, 10).
- *Programming:* Python functions and lists, NumPy arrays and random generators with seeds, reading CSV/JSON, `pytest`, `git`
  branches.

### Entry 1. P1: independent reproduction of the three-qubit code (Exercise 8.14; alternative Exercise 2.11)

| Field | Content |
|---|---|
| Type | Reproduction (no repository file changes) |
| Exact question | Does a simulation you write from scratch, without reading the repository's implementation, give logical error rates consistent with $P_L = 3p^2 - 2p^3$ and with E4.1's saved three-qubit rows (arm A, statevector route; arm B, small $p$), judged by a rule you fix in advance? |
| Repository files | `results/phase4_logical_error.csv` (read only); `codes.three_qubit_code` in `src/qec/codes.py`, and `scripts/phase4_logical_error.py`, to be read **only after** your version works. Alternative: `results/phase1_classical_mc.csv` (E1.1) |
| Prerequisite chapters | The minimum path of the navigation guide (§D): Chapters 1–2, 4 §D.3/§D.7, 5–7 sections listed there, Chapter 8; **Checkpoint B**. Chapter 10 §D.4 for the pass rule if you do it after Checkpoint C |
| Knowledge | Binomial counting, Wilson interval, exact binomial test; NumPy sampling with a seeded generator |
| Difficulty / effort | 2 / 6–10 h |
| Approach | (1) Derive $P_L$ by hand. (2) Fix the $p$ grid, shots, seed and pass rule in the learning log. (3) Write the sampler (Exercise 8.14's specification). (4) Judge your points against the formula. (5) Only then compare with the saved E4.1 rows. (6) Record |
| Your decisions | Grid, shots per point (Chapter 10 §D.3), the rule, how to report a miss |
| Verification | The rule fixed beforehand decides. Both your estimates and the saved ones are judged against the *same exact formula*, so you never compare an AI number with an AI number. Re-run with a second seed |
| Value | Shows you can build and judge a simulation. It is the foundation for everything else and the minimum path's item 5 for a Builder Club review |
| Risks | Low. Main traps: peeking at the repository's code (it loses independence; note honestly if you did); qubit order; too few shots at small $p$ |
| Honest claim if done | "I independently implemented the three-qubit bit-flip code and reproduced the analytic logical error rate and the repository's E4.1 results." Reproduction of a textbook result; nothing new |

### Entry 2. C7 (+ C6): a justified tolerance in `experiment.summarise` (recommended first contribution)

| Field | Content |
|---|---|
| Type | Bug fix, with an impact audit |
| Exact problem | Points whose outcome is certain but whose stored prediction differs from 0 or 1 by rounding are counted as random. Make the classification correct, and find out which stored summaries the change affects |
| Repository files | `src/qec/experiment.py` (`summarise`); `tests/test_experiment.py` (existing `summarise` tests show the row format); `results/phase6_random_clifford.csv` and `.json` (read only); `logs/experiment_log.md` (E6.2, for the C6 note); every script that calls `summarise` (find them with `grep`); `src/qec/reproduce.py` (§4.3) |
| Prerequisite chapters | Chapter 1 §D.5–D.7; Chapter 10 §D.1–D.4; Chapter 14 §D.7 at L1 (what E6.2 compared). Minimum gate: **Checkpoint B** plus these sections (§1.2); Checkpoint C recommended |
| Knowledge | The follow-up rule and its binomial tail; floating-point doubles (spacing near 1 is about $10^{-16}$); `pytest` |
| Difficulty / effort | 1–2 / 8–14 h, most of it the audit |
| Approach | §8.1 (hints, not the solution) |
| Your decisions | The tolerance and its argument; whether it is a parameter; exactly 0 and 1; the test cases; the wording of the C6 note |
| Verification | §8.1 acceptance criteria: failing test before, passing after; full suite; old-against-new table for every caller; `git diff` on `results/` empty; `python scripts/build_report.py --check` passes |
| Value | Correct summaries for every future run; a documented audit of a shared function. Engineering value, small scientific value |
| Risks | Changing a shared function; a tolerance that is too large would hide a real near-certain point; the reproduction-judge consequence (§4.3); discovering a second affected experiment (then report it, and change no verdict by hand) |
| Honest claim if done | "Fixed a floating-point classification defect in the experiment-summary code of an AI-generated QEC simulation repository, test-first, and audited its effect on every stored experiment summary (no verdict changed)." Not "found" |

### Entry 3. C12: the `break_even` default

| Field | Content |
|---|---|
| Type | Bug fix (usability) with a short proof |
| Exact problem | Make the function's behaviour for one-letter code-capacity rates either correct or clearly documented, without changing any pinned value, and justify the behaviour by proving rate(½) = ½ |
| Repository files | `src/qec/decoders.py` (`break_even`); `tests/test_decoders.py` (`test_rate_from_counts_and_break_even`, `test_break_even_points_are_pinned`) |
| Prerequisite chapters | Chapter 2 §D.4; Chapter 18 §D.1 (Theorem 18.1) for the proof; **Checkpoint F** for the full version (numbers only: Checkpoint C) |
| Knowledge | Bisection; a counting argument about cosets; floating-point equality |
| Difficulty / effort | 1 / 3–6 h |
| Approach | (1) Reproduce the trap and the repetition-code edge case yourself. (2) Prove rate(½) = ½ for the $d = 3$ code in your own words. (3) Choose a design and write down why the other designs are worse. (4) Test first |
| Your decisions | Docstring vs behaviour change; the edge case at ½; error message |
| Verification | A test shows the old trap (or its new message); all pinned values unchanged; full suite passes |
| Value | Removes a trap the repository's own tests work around |
| Risks | Over-engineering; a fix that depends on `rate(0.5) == 0.5` holding exactly in floating point |
| Honest claim if done | "Diagnosed and fixed a usability defect in a break-even search, with a proof of why it occurred." Not "found" |

### 5.4 Small documentation corrections (any time after the chapter named in §3.2)

Rules: re-derive the fact yourself first (each CO entry says how); write the correction as a dated note where the file is a record
(logs, plans), or as an edit with a one-line change note elsewhere; run `pytest -q tests/test_report.py` (it scans documents for
paths). Value: real but small. Count them together as one line ("corrected N documentation statements, each re-derived"), never as
separate contributions.

---

## 6. Tier 2: intermediate (after Volume II)

**Common prerequisites.**
- *Mathematics:* GF(2) linear algebra (rank, null space), stabilizers and syndromes, decoding graphs, matching (Chapters 3, 11–13,
  18–19).
- *Programming:* classes, graph traversal, disjoint-set union, exhaustive enumeration over $2^m$ syndromes, parsing a text format
  (for R7).

### Entry 4. B7: a noise-aware tie-break for `StabilizerCode`

| Field | Content |
|---|---|
| Type | Software improvement (an option; default unchanged) |
| Exact problem | Ties between minimum-weight errors are broken by listing order. Design an optional, noise-aware rule so that, for example, the phase-flip code under a Z-biased channel corrects every single phase flip (today it fails on every phase flip, $P_L = 0.271$ at $p = 0.1$, computed by the companion, `verify_ch09.py`) |
| Repository files | `src/qec/codes.py` (`StabilizerCode`); its tests; `scripts/reproduce_all.py` (quick tier, to show nothing stored changes) |
| Prerequisite chapters | Chapters 8–9 (Chapter 9 §D.1 box; Exercises 8.13, 9.13, 10.14); Chapter 18 §D.2 (most likely error vs most likely class); **Checkpoint F** recommended, D at minimum |
| Knowledge | Pauli channels; "most likely error"; interface design |
| Difficulty / effort | 2–3 / 10–20 h |
| Approach | Write the failing biased-channel tests first; design the argument; keep the default; compare old and new on every existing code |
| Verification | New tests pass; all existing tests pass unchanged; quick reproduction tier agrees |
| Value | A reusable class that is correct for biased channels |
| Risks | Scope creep into full maximum-likelihood decoding; an interface others dislike (keep it minimal) |
| Honest claim if done | "Added an optional noise-aware tie-breaking rule to a stabilizer-code lookup decoder, with tests; stored results unchanged." |

### Entry 5. C8 (Exercise 17.12): decompose the X/Z detector-firing gap fault by fault

| Field | Content |
|---|---|
| Type | Verification / explanation of this repository's circuits (prepares Entry 10) |
| Exact question | At $p = 0.001$, gate noise only, $d = 5$: which single faults make X-type detector $X(4,2)$ fire more often than Z-type $Z(2,2)$? Does the "more diagonal neighbours of the same type" reading hold fault by fault? Is the whole first-order gap the H term for checks in equivalent positions ($d = 3$; interior of $d = 7$)? |
| Repository files | `docs/study/phase7.md`; `src/qec/surface.py` (`memory_circuit`, `noise_locations`, `detection_probabilities`); `results/phase7_detection_rates.csv` |
| Prerequisite chapters | Chapters 15–17 (Chapter 17 §D.6); Chapter 16 §D.6 (CNOT order); **Checkpoint E** |
| Knowledge | First-order expansion of a firing probability; how a fault spreads through CNOTs (Chapter 6 §D.7); circuit indices |
| Difficulty / effort | 3 / 10–20 h |
| Approach | Classify every first-order fault by kind (H, own CNOT, neighbouring CNOT, measurement, reset). First reproduce the companion's totals (40/64/88 against 0/64/72 in units of $p/15$, `verify_ch17.py`), then do the geometric classification, which the companion did **not** do |
| Verification | Totals reproduce; your classification sums to them exactly; the equivalent-position cases agree |
| Value | Turns a HYPOTHESIS in the repository's study note into evidence, and gives Entry 10 its starting point |
| Risks | The totals are already known to you (the independent part is the breakdown); second-order terms; Stim's merging of equivalent mechanisms |
| Honest claim if done | "Decomposed the X/Z detector-rate gap of the repository's surface-code circuits fault by fault, confirming (or refuting) the position-effect explanation." |

### Entry 6. B8 (Exercise 19.12): which union-find simplification costs accuracy? (recommended intermediate)

| Field | Content |
|---|---|
| Type | Investigation of this implementation, with exact counts; possibly a later improvement proposal |
| Exact question | The repository's union-find fails on 21 weight-2 X errors at $d = 3$ (minimum weight: 18) and 473 weight-3 errors at $d = 5$ (292) (exact counts, `verify_ch19.py`). Of its two simplifications (all odd clusters grow at once; each cluster is peeled from the first boundary edge in qubit order; Chapter 19 §D.5, `project-state.md` §8), which accounts for the extra failures, or do both? |
| Repository files | `src/qec/decoders.py` (`UnionFindDecoder`, `failing_counts`, `surface_problems`, `LookupDecoder`); `tests/test_decoders.py`; `results/phase8_decoders.csv` (E8.1); `logs/decisions.md` (D8.4: an earlier peeling rule gave different numbers) |
| Prerequisite chapters | Chapter 18 §D.1–D.5; Chapter 19 §D.1–D.6; **Checkpoint F** |
| Knowledge | Disjoint-set union, spanning trees, peeling; exhaustive enumeration (16 syndromes at $d = 3$, 4,096 at $d = 5$). No new mathematics |
| Difficulty / effort | 3 / 20–40 h |
| Approach | §8.2 (hints) |
| Your decisions | Which variants; the rule that decides "accounts for"; whether to propose a change to `src/` afterwards |
| Verification | §8.2 acceptance criteria: every variant valid on every syndrome; exact counts in one table; conclusion by a rule fixed before counting |
| Value | Explains a measured loss in E8.1 (1.17× at $d = 3$ to 1.56× at $d = 5$) and could improve the repository's decoder |
| Risks | Neither change alone may explain the gap (interactions); the published union-find is not minimum weight either, so "reaching 18 / 292" is **not** the success criterion; attribution is |
| Honest claim if done | "Determined by exact enumeration which simplification of the repository's union-find decoder causes its extra failures at d = 3 and 5." Union-find decoding is published; this concerns one implementation |

### Entry 7. R7 (Exercise 14.12 first): Stim-independent detection probabilities

| Field | Content |
|---|---|
| Type | Independent verification |
| Exact question | Does your own Pauli-frame propagation through the generated circuits, using no Stim simulation routine, reproduce `surface.detection_probabilities` for every detector of E7.1's 20 circuits to $10^{-12}$? |
| Repository files | `src/qec/surface.py` (`detection_probabilities`, `with_fault`, `run_once`); `tests/test_surface.py` (part F); `results/phase7_detection_rates.csv`; `logs/experiment_log.md` (E7.1, caveat 2) |
| Prerequisite chapters | Chapter 14 §D.2, §D.6; Chapter 15; Chapter 17; **Checkpoint E** (F recommended) |
| Knowledge | How H, CX, measurement and reset act on Pauli frames; Stim's text format and measurement record; the parity formula for independent faults |
| Difficulty / effort | 3 / 25–45 h |
| Approach | Exercise 14.12 first (frame sampler on a small circuit). Then a parser for the flattened circuit text (reading text is allowed), single-fault propagation, detectors as XORs, exact probabilities |
| Verification | Agreement to $10^{-12}$ on every detector; a grep shows no Stim simulator call; deliberately break one gate rule and confirm your check fails |
| Value | Removes the only non-independent link in E7.1's predictions |
| Risks | Many details of instruction semantics (two-qubit depolarizing has 15 Paulis; measurement-record offsets); time |
| Honest claim if done | "Wrote an independent Pauli-frame propagator that reproduces the repository's detector predictions without using Stim's simulator." |

### 6.5 Smaller Tier 2 items

| ID | What you would do | Note |
|---|---|---|
| B9 + C11 (Exercise 18.12) | Build the most-likely-class decoder from `decoders.class_weights`; reproduce the first difference at $p = 0.0264$ for $d = 5$; try to prove equality for $d = 3$ (two polynomials in $p/(1-p)$ per syndrome) | A mathematical alternative to B8. The proof may not come out; a counterexample is also an answer. No novelty expected |
| R6 | X-basis single-error tests, each pattern predicted by hand before running | Good test-writing practice after Chapter 17 |
| R5 | Tests that build each figure from its saved CSV in a temporary folder and check the plotted data, not the pixels | Engineering; any time after Chapter 10 |
| R8 | One clear sentence saying E6.1 tests the sampler, not the decoder | Documentation |
| R13 | A generator script (or a plain-text format) for the two demo notebooks; `tests/test_notebook.py` still passes | Engineering |

---

## 7. Tier 3: advanced (after Volume III)

**Common prerequisites.**
- *Mathematics:* Monte Carlo statistics for rare events, Fisher and McNemar tests, multiple comparisons, power, crossings and
  per-round rates, fault-set bounds (Chapters 20–24, 27).
- *Programming:* editing Stim circuits; seeded sweeps; batch costs; writing a plan before code.

### Entry 8. R14 (Exercise 21.12 first): sampler calibration at small rates (first pre-registered experiment)

| Field | Content |
|---|---|
| Type | Verification extension, pre-registered |
| Exact question | Do the samplers calibrated in E3.2 remain calibrated at rates near $10^{-4}$ with $10^6$–$10^7$ shots per repeat, the regime of E1.1, under a rule whose false-alarm rate and power you computed beforehand? |
| Repository files | `scripts/phase3_calibration.py` (a model; read only, it holds a pre-registered plan); `results/phase3_calibration.csv`; `logs/experiment_log.md` (E3.2 and its dated notes); `src/qec/stats.py` |
| Prerequisite chapters | Chapter 21 §D.1–D.7, §D.9; **Checkpoint G** |
| Knowledge | The z² statistic of E3.2; union bound; false alarm by simulation; power |
| Difficulty / effort | 2–3 / 20–35 h; compute small (HYPOTHESIS: minutes for the NumPy samplers; measure in a pilot) |
| Approach | Design the rule; derive its false-alarm rate by hand and by simulation; state power against a named miscalibration; commit the plan; run; report |
| Verification | The plan's commit precedes the code's; two false-alarm estimates agree; the verdict follows the plan |
| Value | Tests the binomial assumption where the project's later experiments operate; teaches pre-registration on a cheap problem |
| Risks | The expected answer is "calibrated" (NumPy's samplers are well tested), so the value is methodological; a FAIL is most likely a bug in your own rule or code first |
| Honest claim if done | "Designed, pre-registered and ran a calibration test extending the repository's sampler checks to small error rates." |

### Entry 9. A5 (+ A1–A4): the literature check that gates every claim

| Field | Content |
|---|---|
| Type | Verification (literature) |
| Exact question | Is the size of correlated matching's gain over plain MWPM under circuit-level noise, and its growth with $d$, published (A5)? Then, one at a time: the "around 1%" threshold (A1), the recalled thresholds in `docs/noise_models.md` (A2), the scaling-fit form (A3), what Fowler 2013 describes and whether `enable_correlations` implements it (A4) |
| Repository files | `REPORT.md`; `docs/noise_models.md`; `docs/study/phase10.md`; `docs/learning_companion/05_reference_material/bibliography.md` |
| Prerequisite chapters | Chapter 20 §D.2 (conventions); Chapter 22 §D.4 (per shot vs per round); Chapters 24–25; Chapter 27 §D.6 (design B2 is the plan); **Checkpoint H** |
| Knowledge | Reading a paper for its noise model, convention, decoder and $d$ range; arXiv and Google Scholar searches |
| Difficulty / effort | 2–3 / 10–20 h for A5; 3–6 h each for A1–A4 |
| Approach | Write the search plan first (questions, search terms, where), then record every source read with its conditions; outcome words fixed in advance (Chapter 27 §D.6) |
| Verification | Another person can repeat your search from your log; every claim you record cites a page or section |
| Value | Guards the whole project against unearned novelty claims; may correct the repository's recalled numbers |
| Risks | Papers beyond your level (record "not understood" honestly); conventions differ (a different convention is not a contradiction); a missed paper. A search can support "not found in the sources checked", never "new" |
| Honest claim if done | "Carried out a documented literature check of the repository's recalled claims, recording each source with its conditions." |

### Entry 10. B1: do the H-gate faults explain the X-basis excess? (recommended research investigation)

| Field | Content |
|---|---|
| Type | Pre-registered investigation, an extension of this repository's work. **Not expected to be new to the field** (likely studied; check first). Potentially original only for this repository |
| Exact question | Under Phase 9's circuit-level noise (all four Stim settings $= p$, rounds $= d$, plain MWPM), the X-basis memory experiment fails more often than the Z-basis one: 13% more failures at $d = 3$, E9.1 (`project-state.md` §8). If the depolarizing noise after the H gates on the X-type measure qubits is removed, in both bases and nothing else, how much of the X/Z failure ratio disappears, at leading order in $p$ at $d = 3$ (exact) and, optionally, by Monte Carlo at $d = 5$? |
| Repository files | `src/qec/surface.py` (`memory_circuit`, `noise_locations`); `src/qec/decoders.py` (`fault_list`, `fault_set_terms`, `failure_bounds`, `stim_matching`); `scripts/phase9_low_p_check.py` and `results/phase9_low_p_check.csv` (E9.1, the model for exact bounds); `results/phase9_threshold.csv`; `docs/study/phase7.md` |
| Prerequisite chapters | Chapter 16 §D.6; Chapter 17 §D.6; Chapter 20 §D.1–D.4; Chapter 21 §D.4, §D.8; Chapter 23 §D.6; Chapter 24 §D.6; Chapter 27 §D.1–D.4; **Checkpoint I**; Entry 5 (C8) strongly recommended |
| Knowledge | Leading-order expansion $P_L \approx \sum_{\text{failing pairs}} p_ip_j$ when no single fault fails; ratio of leading coefficients; Fisher's test for the optional Monte Carlo; editing a Stim circuit |
| Difficulty / effort | 4 / 40–70 h (plan 10–15, exact analysis 10–20, optional Monte Carlo 10–20, write-up 10). Compute: HYPOTHESIS, small; E9.1 enumerated about 1.7 million fault triples at $d = 3$, and pairs are far fewer. Measure it in a pilot |
| Approach | §8.3 (hints) |
| Your decisions | The exact control (which locations, in both bases); **matched or fixed decoder**: `fault_set_terms` builds its decoder from the circuit it is given, so removing noise also changes the decoder's weights. Either accept that and say so, or design a fixed-decoder variant. This is the "one ingredient" question of Chapter 24 §D.6, and it is yours to argue; the prediction; the outcome words |
| Verification | §8.3 acceptance criteria: unmodified counts reproduce the repository's records first; the modified circuit differs in exactly the intended locations (checked by counting); results judged against an outcome table written before computing |
| Value | An exact, falsifiable test of a HYPOTHESIS recorded about the repository's main experiment, at low cost |
| Risks | Likely known in the literature; higher orders may matter at Phase 9's $p$; other X/Z asymmetries (boundary orientation, CNOT schedule, data-qubit preparation and readout in the X basis) may carry part of the gap, so "H noise explains only part" is a legitimate, reportable outcome; the control is a diagnostic, not a physical noise model |
| Honest claim if done | "Tested a recorded hypothesis about the X/Z asymmetry of an AI-generated surface-code study with a pre-registered control experiment and exact fault-set enumeration; found [result]." With the literature note's wording ("consistent with …" / "not found in the sources checked") |

### Entry 11. B4: rounds dependence of the crossings (the main alternative)

| Field | Content |
|---|---|
| Type | Pre-registered experimental extension; not expected to be new to the field |
| Exact question | Do the per-shot and per-round pair crossings of E9.3 for (3,5), (5,7), (7,9) move by more than the detectable shift when $r = 2d$ instead of $r = d$ (Chapter 27 §D.5)? |
| Repository files | `src/qec/threshold.py` (`seeded_sweep`, `pair_crossing`, `bootstrap_estimates`, `per_round_rate`); `scripts/phase9_threshold.py`, `scripts/phase9_pilot.py`; `results/phase9_threshold.csv`, `results/phase9_pilot.json` |
| Prerequisite chapters | Chapters 21–23, 27; **Checkpoint I** |
| Knowledge | Crossings, the bootstrap, windows from pilots, Bonferroni and power for six comparisons |
| Difficulty / effort | 4 / 40–70 h, plus about 4.3 core-hours and a pilot (Chapter 27's estimate, which assumes cost ∝ $r$, a HYPOTHESIS) |
| Approach | Write **your own** plan (Exercise 27.10) *before* re-reading design A, then compare the two and record the differences. Reuse E9.3's seeded points as the $r = d$ arm |
| Verification | Plan committed first; pilot by Phase 9's written window rule; verdicts by the pre-written outcome table |
| Value | A basic, unmeasured property of the repository's main experiment; the toy model predicts no per-shot shift, so a shift would be informative |
| Risks | **The design already exists, written by an AI**: following it closely makes it less yours. The bootstrap calibration (E9.4) was done at $r = d$ only; that it transfers to $r = 2d$ is a HYPOTHESIS. More steps and more ways to fail than B1. $d \le 9$ |
| Honest claim if done | "Ran a pre-registered rounds-dependence study of surface-code crossing points; result reported against a rule fixed in advance." |

**Why B1 over B4 as the recommendation.**
- B1 asks one causal question with one control; B4 measures a dependence.
- B1's main answer is exact at $d = 3$; B4 rests on pilots, windows, bootstrap and six corrected comparisons.
- B1's design is not yet written, so the plan is genuinely yours.
- B1 builds directly on Tier 2 work (Entry 5).
- B4 remains a good second investigation.

### 7.5 Deferred Tier 3 items, and why

| ID | Why not now | When it would make sense |
|---|---|---|
| B6 | Not deferred for difficulty: it is a 3–3.5 h unattended run plus interpretation | Any time after Chapter 26; record machine, versions and full output; explain every "UNEXPECTED DIFFERENCE" |
| R4 | Needs Chapter 22 to read `threshold.py`; write tests from the docstrings only | After Checkpoint G, as a testing exercise |
| R1 | Difficulty 4; Exercise 25.11 is its plan | After B1 or B4 |
| B2 | Needs PyMatching's internals; the six faults are already enumerated (C16) | Only with mentor guidance |
| B3, R3 | Expensive (about 5 core-hours per basis and $p$ at $d = 13$, extrapolated); **A5 first** | After Entry 9, and only with the literature check's result in hand |
| R2, R10, B5 | Guided or documentation-only; no clear first-year route | Later |
| R9, R12 | Research-level; R12 (a twin for two-qubit noise) is the item closest to an original question, which is exactly why it is not a first project | Not in this roadmap |

---

## 8. The three recommendations, with hints and acceptance criteria

Use the hints **one at a time**, only when stuck for a while. The solutions are deliberately not given (decision L12).

### 8.1 After Volume I: C7 (+ C6)

**Problem statement.** `summarise` must count as "random" only those points that can miss their interval by chance. Make it so,
test-first, and measure what changes across the repository's stored experiments without editing them.

**Required theory.** Chapter 10 §D.4 (the follow-up rule: misses among random points against a binomial tail); Chapter 1 §D.7
(Wilson); floating-point doubles.

**Progressive hints.**
1. Load E6.2's CSV. List the rows the current rule counts as random although `possible_records` is 1. Print their `expected`
   values. Why are they not exactly 1.0?
2. What should "certain" mean? Compare a fixed absolute tolerance with one that depends on the number of shots (could the minority
   outcome plausibly appear in that many shots?). Write the argument for your choice and the case where the other choice breaks.
3. Write the test first. Synthetic rows in the shape the existing `summarise` tests use: one with expected $1 - 10^{-15}$, one
   exactly 0, one 0.5. Assert the random-point count. Run it and see it fail before touching `src/`.
4. The audit: for every script that calls `summarise`, find its saved results and re-summarise them in memory with the old and new
   rules. Tabulate every field that changes. E6.2 should change; any other change must be explained before you continue.

**Acceptance criteria.**
- [ ] Your new test fails on the current code and passes after the change (both outputs saved).
- [ ] `pytest -q` passes: 716 plus your tests.
- [ ] The audit table covers every caller, and states for each whether any summary field or verdict changes.
- [ ] `git diff` over `results/` is empty; `python scripts/build_report.py --check` passes.
- [ ] A dated C6 note under E6.2 in `logs/experiment_log.md` (original text kept), mentioning that the stored JSON predates the fix
      (§4.3).
- [ ] Learning-log entry and a claims sheet (§9.3).

### 8.2 After Volume II: B8

**Problem statement.** Attribute the repository's union-find excess failures at $d = 3$ and $d = 5$ to its simplifications, by exact
counts.

**Required theory.** Chapter 18 §D.1–D.5; Chapter 19 §D.5 (the hand trace).

**Progressive hints.**
1. Reproduce the exact counts with `decoders.failing_counts` for the lookup and union-find decoders, both letters, $d = 3$ and 5.
2. At $d = 3$, list the three extra failing weight-2 patterns (they share one syndrome). Trace a copy of the decoder by hand on one
   of them and mark where its correction leaves the minimum-weight one.
3. Write your prediction (which simplification is responsible) in the learning log *before* building variants.
4. Build variants that each change **exactly one** thing. First check that every variant returns a correction with the right
   syndrome on every syndrome; only then count failures.

**Acceptance criteria.**
- [ ] Every variant valid on all 16 ($d = 3$) and 4,096 ($d = 5$) syndromes.
- [ ] One table: exact failing counts by weight for the original, each variant and the lookup decoder; both letters; $d = 3$ and 5.
- [ ] A conclusion worded by a rule written before counting, e.g. what "accounts for the gap" means numerically.
- [ ] Your prediction recorded beforehand and marked right or wrong.
- [ ] Work in your own folder; any change to `src/` only as a separate proposal with tests.

### 8.3 After Volume III: B1

**Problem statement.** Test, with a control that removes only the H-gate noise on X-type measure qubits, whether that noise accounts
for the X-basis excess of logical failures.

**Required theory.** Chapter 21 §D.8 (exact bounds from fault sets); Chapter 24 §D.6 (controls); Chapter 27 §D.1–D.4 (plans, rules,
budgets); Chapter 17 §D.6 and your Entry 5 results.

**Progressive hints.**
1. Reproduce first. For the unmodified $d = 3$ circuits in both bases, recompute the single-fault and fault-pair failure counts the
   repository and companion record (Chapter 21 §D.8; Chapter 25 §D.3 for the single faults), and the X/Z ratio.
2. Find the noise locations that belong to H gates on X-type measure qubits (`surface.noise_locations`; Chapter 27 §D.2 counts 24 at
   $d = r = 3$). Build a copy of the circuit without exactly those, and prove by counting that nothing else changed.
3. Decide matched vs fixed decoder, and write the argument (read the docstring of `decoders.fault_set_terms`).
4. Predict, then compute, the leading-order coefficient for the four circuits {X, Z} × {with, without}. Consider Monte Carlo at
   $d = 5$ only after that, with a Fisher rule and a budget written first.

**Acceptance criteria.**
- [ ] A plan meeting Exercise 27.10's criteria (all 12 sections, a control that changes one ingredient, budget, rule with false-alarm
      rate and power, outcome words, "not claimed new to the field"), committed **before** any code for it.
- [ ] The unmodified counts reproduce the recorded values.
- [ ] The modified circuit differs in exactly the intended locations.
- [ ] Results reported against the pre-written outcome table, including "partly" or "no".
- [ ] A literature note (Entry 9's method) on X/Z memory asymmetry, with fixed outcome words.

---

## 9. Before you call anything novel, research-worthy or resume-worthy

### 9.1 The evidence ladder

Each step needs everything below it.

| You want to say | Minimum evidence you must have |
|---|---|
| "I understand X" | The checkpoint passed without the solutions; an explanation in your own words that keeps the qualifications; your mistakes recorded. (Not a resume line on its own) |
| "I reproduced X" | Your own code, written without copying; the *same* quantity under the *same* conditions (noise model, $d$, rounds, decoder, $p$, shots); agreement judged by a rule fixed beforehand; code and output kept |
| "I fixed / verified X" | A test that failed before and passes after; the full suite; an impact audit; your own commit; ideally a second person's review |
| "I investigated X for this repository" | A plan committed before the code (`git log` shows the order); outcome words fixed in advance; the result reported whatever it is, including negative or "undecided"; reproducible from stored seeds |
| "This is research-worthy" | All of the above, **plus** a question someone outside this repository would want answered; a documented literature check (Entry 9's method) showing what is known; a replication (a second seed or an independent method); and review by a person with QEC expertise (for example a faculty member at your college) |
| "This is novel" | All of the above, **plus** a systematic literature search that an expert has reviewed and agrees finds nothing equivalent; robustness beyond one noise model and one parameter range; ideally feedback from a preprint or peer review. **No item in this roadmap is expected to reach this step. Never write "novel" or "first" on the strength of your own search alone** |

### 9.2 What disqualifies a claim

- Claiming an AI-found defect as "found" or "discovered" by you (§2.3).
- Presenting results Claude produced, even under your direction, as your experiments.
- Numbers without their conditions ("a 4× improvement" without $d$, $p$, noise model, decoder).
- Any threshold value: the repository claims none (D9.16), and so may you not, without a new pre-registered estimate.
- Confusing a verified citation *record* with a read paper.

### 9.3 A claims sheet for every finished contribution

Fill this in before you present or list anything:
1. **What I did myself** (decisions, code, derivations), and **what Claude did** (hints, reviews, commands it ran for me).
2. **What was already known**, and from where.
3. **Evidence type** of each statement: DERIVED, SIMULATED (with experiment ID and conditions), reproduction, literature.
4. **What it does not show.**
5. **The one-sentence claim**, with conditions.
6. **The interview test:** can I explain every line, re-derive every number, and say what would have made me wrong?

### 9.4 Resume wording (only if completed as planned; adapt to the actual result)

Always name the repository honestly, e.g. "an AI-generated quantum error-correction simulation repository I directed and then
studied". Then, for example:
- *C7:* "Fixed, test-first, a floating-point defect in the shared experiment-summary code and audited its effect on every stored
  experiment (no verdict changed)."
- *B8:* "Determined by exact enumeration which simplification of a union-find decoder causes its excess failures at code distances 3
  and 5."
- *B1:* "Designed and pre-registered a control experiment testing a recorded hypothesis about an X/Z-basis asymmetry in
  surface-code memory simulations; reported [outcome] with exact fault-set enumeration."

Do not use "novel", "discovered", "first", "outperforms the state of the art" or "threshold of …%".

---

## 10. Milestone roadmap (integrated with the navigation guide)

Reading paths, checkpoints and effort per chapter come from
[../MASTER_NAVIGATION_GUIDE.md](../MASTER_NAVIGATION_GUIDE.md) (§C–§G); Volume I's units come from
[../LEARNING_ROADMAP.md](../LEARNING_ROADMAP.md). Hours are approximate study hours (at least ±50%), **not calendar time**, and no
weekly pace is assumed (§1.5). "Level" refers to §1.

| M | Level | Study (navigation guide) | Checkpoint (§G) | Contribution work | Gate to continue | Hours (approx.) |
|---|---|---|---|---|---|---|
| M0 | 2 core | §C Step 0: project explanation §1, §2, §7.1–7.3; `pytest -q` | — | Write two sentences on what the project is | 716 passed on your machine | 2 |
| M1 | 2 core | Chapters 1–4 (with QFF as in the study guide) | A | Exercise 2.9 or 4.9 (verification); Exercise 2.11 may start | Checkpoint A | 20–28 |
| M2 | 2 extended | Chapters 5–8 + QFF Required (the minimum-path sections at least) | B | **P1** (Entry 1) | Checkpoint B; P1's rule applied | 25–50 |
| M3 | 1 | Chapter 10 §D.1–D.4 at minimum (all of Chapters 9–10 recommended); Chapter 14 §D.7 at L1 | B + those sections (C recommended) | **C7 + C6** (Entry 2) | §8.1 criteria met; commit by you | 3–16 of study, then 8–14 for C7 |
| M4 | 3 | Chapters 11–13 | D | (optional) B7 design notes | Checkpoint D | 15–21 |
| M5 | 3 | Chapters 14–17 | E | (optional) **C8** (Entry 5) | Checkpoint E | 20–28 (+10–20) |
| M6 | 3 | Chapters 18–19 | F | **C12** (Entry 3), then **B8** (Entry 6); small docs (§5.4) | Checkpoint F; §8.2 criteria met | 33–60 |
| M7 | 3 | Chapters 20–23 | G | (optional) **R14** (Entry 8); A1–A3 one at a time | Checkpoint G | 19–27 (+20–35) |
| M8 | 3 | Chapters 24–25 | H | **A5** (Entry 9) | Checkpoint H; search log complete | 19–33 |
| M9 | 3 | Chapters 26–27 | I | **B1** (Entry 10): plan → commit → run → report; (side task) B6 | Checkpoint I; §8.3 criteria met | 47–80 |
| M10 | 3 | — | — | External review: ask a faculty member or senior to read one contribution and its claims sheet | Their comments recorded | 5–10 |

**Reviews.** At any Builder Club review, present the checkpoint you have reached and the items you have verified, as §1.3 describes.
No milestone is tied to a date, and no review needs a research result.

**The shortest honest line** is M0–M2 (Level 2), then M3 (Level 1). Everything after M3 is Level 3 and optional. Inside Level 3, a
committed plan (for example B1's, Exercise 27.10) is a legitimate stopping point; running it can wait.

**Skip without loss:** B7, C8, R14 and the §5.4/§6.5 items. Only P1, C7, B8, A5 and B1 are on the recommended line.

---

## 11. What changed from the consolidated document's ranking, and why

| Change | Reason |
|---|---|
| P1 (Exercise 8.14 / 2.11) placed **before** C7 | Your first work should be entirely yours; C7 was found by Claude. P1 is also the minimum path's item 5 |
| C7 kept as the first *repository* contribution | Re-checked today: all numbers reproduce. New: the reproduction-judge consequence (§4.3) added to its risks and to the C6 note |
| C12 moved from "after Volume I, rank 2" to "right after Chapter 18" | Its justification is Theorem 18.1. New detail: the repetition-code edge case (break-even exactly ½) and that the default works for depolarizing rates |
| B7 moved from Tier 1 to Tier 2 | It is an interface-design task that benefits from Chapter 18 §D.2 |
| B8 kept as the intermediate recommendation | Unchanged rank; acceptance criteria now say attribution, not reaching 18 / 292, is success |
| **B1 recommended over B4** after Volume III | §7, end of Entry 11: one causal question, exact leading-order answer, design not pre-written by an AI, builds on C8 |
| R14 placed as the first pre-registered experiment (optional) | Cheap; teaches pre-registration before B1 |
| A5 promoted to its own entry and a gate | Every novelty-sounding sentence depends on it |
| B6 named a side task after Chapter 26 | Low difficulty, real credibility value |

CO's evidence entries stay as they are; only its §3 ranking is superseded.

**Version 1.1 (same day, at the student's request).**
- §1 now separates Level 1 (C7 as the minimum viable contribution), Level 2 (a three-month checkpoint with a core and an extended
  version) and Level 3 (the optional long-term trajectory).
- No weekly pace is assumed. §10 lost its cumulative-weeks column and its review-by-review targets, and all hours are approximate
  study hours.
- C7's minimum gate is stated as Checkpoint B plus Chapter 10 §D.1–D.4 (Checkpoint C recommended), since C7 does not use Chapter 9.
- No priority changed.

---

## 12. How this roadmap was checked, and what was not checked

**Re-checked today (2026-11-26), read only, project `.venv`, from the saved files:**
- C7: E6.2's CSV has 300 points, 293 counted random by the current rule and 287 with a $10^{-9}$ tolerance. The six near-1 values
  are $0.9999999999999989$ to $0.9999999999999998$. Misses among the 287: 14, expected 14.35, tail 0.576. Stored JSON: 293, 14.65,
  0.607, PASS (SIMULATED: recomputed).
- C12: majority vote rate(0.5) = 0.5; the default `break_even` raises. The $d = 3$ surface code under bit flips: 256 of 512 patterns
  fail, rate(0.5) = 0.5, the default raises, `high=0.4` gives 0.07528 (= the pinned test value).
- **My own error, corrected:** my first check expected `break_even(majority, high=0.4)` to return 0.5. It raises, because the
  repetition code's break-even is ½ itself. That is why §4.1 now states the edge case.
- `src/qec/reproduce.py`: `judge` uses `compare_csv` (CSV cells) and `verdict_of` (JSON verdict) only (read; §4.3).
- `summarise` callers listed by `grep` over `scripts/` (about a dozen calls across Phases 1–10).
- Every repository path named in this document exists; chapter-section references and links: see the end-of-session check in
  `docs/learning_companion/PROGRESS.md`.

**Not checked (and labelled where used):**
- all effort and calendar estimates (HYPOTHESIS);
- whether a C7 fix changes any summary other than E6.2's (deliberately left to you: it is the audit);
- that B1's exact enumeration is as cheap as stated (HYPOTHESIS; measure it);
- that the H-noise locations number 24 at $d = r = 3$ (taken from Chapter 27 §D.2, not re-counted today);
- whether B1 or B4 are published (UNVERIFIED; Entry 9);
- whether the effects in Tier 2 items are as described beyond the companion's own scripts (no human has reviewed them: T5).
