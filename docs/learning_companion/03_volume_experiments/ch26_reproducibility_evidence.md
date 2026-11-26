# Chapter 26. Reproducibility, Testing and What Evidence Means

*Volume III, Chapter 26. Version 1 (2026-11-26). Status: drafted and checked. Estimated study time: 3–4 hours.
Target level: L4 (judge what a body of checks establishes, and what it cannot).*

*Section numbering.* The syllabus outline numbers this chapter's topics 26.1–26.5; here they are D.1–D.5 in the same order. The chapter is about Phase 11 of the repository
(`qec.report`, `qec.reproduce`, `scripts/reproduce_all.py`, `scripts/mutation_check.py`) and, more broadly, about what all the repository's checks, and this companion's, add up to.

---

## A. Learning objectives

After this chapter you should be able to:

1. **Distinguish** reproduce, replicate and confirm, and say which of them the repository has done.
2. **Explain** how seeds, recorded commits and a "dirty" flag make a run traceable, and what each one does *not* guarantee.
3. **Explain** tests-first development and planted-bug (mutation) testing, and interpret "140 of 140 caught".
4. **Explain** why `REPORT.md` is generated from data, and what that does and does not protect against.
5. **Judge** what 716 passing tests show, using concrete defects that pass them.

## B. Prerequisite check

| Topic | Source | Used in |
|---|---|---|
| Seeds and pseudo-random numbers | Chapter 1 §D.9 (Vol. I) | D.1, D.2 |
| Pre-registered pass rules; Bonferroni; follow-up rules | Chapter 21 §D.5–D.6 | D.1, D.5 |
| Exact predictions vs sampled counts; the binomial model | Chapter 21 §D.1–D.3 | D.1, D.3 |
| The Phase 9 and 10 runs (E9.3, E10.3–E10.5) | Chapters 23 and 25 | D.1, D.2 |
| The C7 and C12 findings | Chapter 14 §D.7; Chapter 18 (break-even); consolidated document | D.5 |

Every number below was recomputed by `docs/learning_companion/verification/verify_ch26.py`. Two repository commands were also run for real in session 12, writing only outside the repository (output in
`docs/learning_companion/verification/run_mutation_and_reproduction.output.txt`):
- the planted-bug check `scripts/mutation_check.py`;
- a short reproduction `scripts/reproduce_all.py --only phase3_calibration phase9_bootstrap_calibration phase10_crosscheck report_is_up_to_date`.

## C. Motivation and intuition

Twenty-five chapters have quoted numbers from this repository, and the companion has re-derived them: 1,253 checks before this chapter. It is time to ask what all that checking *means*.

Imagine someone handing you `REPORT.md`. Three questions decide how much to trust it:
1. **Would the same code give the same numbers again?** (reproducibility)
2. **Would the numbers hold with fresh randomness, or with someone else's code?** (replication, confirmation)
3. **Does the code compute what it claims?** (testing)

The repository has unusually good answers to the first, partial answers to the second, and a strong but limited answer to the third. Each limit is worth knowing precisely.

## D. Formal theory

### D.1 Reproduce, replicate, confirm

| Word | What is done | What it shows | In this repository |
|---|---|---|---|
| **reproduce** | same code, same seed | same numbers: no hidden manual step, no luck of the day, no file that exists on one machine only | every seeded step of `scripts/reproduce_all.py`; E10.3 part C's plain counts equal E9.3's at **352 of 352** points (verified) |
| **replicate** | same code, new seed or fresh samples | numbers within each other's statistical noise | E1.1 re-run with another seed; Sinter against seeded in E9.1 and E9.3; E10.4 and E10.5 against earlier samples |
| **confirm** | other code, other people | the *idea*, not only the program, holds | partial cross-checks of components only (`tests/test_qiskit_crosscheck.py`, `tests/test_stim_crosscheck.py`); no outside confirmation of any result |

*(Terminology varies between fields; this table follows `docs/study/phase11.md`. Some fields use "reproduce" and "replicate" the other way round. Recalled; check before relying on it.)*

**The reproduction plan** (`qec.reproduce.STEPS`; verified):
- 27 steps in all. The quick and full tiers have 22 each.
- The full tier swaps four steps (two figure redraws, two pilot reports) for four that sample the long sweeps and pilots again (E9.3, E10.3, E9.2, E10.2).
- A planted-bug step can be added.
- In the quick tier, 14 steps are seeded and judged cell by cell against the saved CSV. Steps that use Sinter (no seed) are judged by their own pass rule instead.

**A real reproduction** (run for this chapter; SIMULATED): four steps on commit `249540b`, all OK. The three seeded CSVs (E3.2, E9.4, E10.5) came back **identical**, and `REPORT.md` was up to date.
About 26 s on 10 cores.

**Why Sinter steps can only be replicated.** Sinter draws its seeds from the operating system, so a new run samples different shots. It is judged against an exact prediction (e.g. E9.1's bounds). That
shows the new run is consistent with the mathematics, not with the old run. Two runs of a decoder that is wrong in the same small way would both pass if the prediction were not tight enough to see
it.

### D.2 Seeds, provenance, clean commits

**What is recorded.** Every one of the 23 results JSON files records (verified):
- the git commit;
- a `git_dirty` flag, which is False in all 23;
- the seed;
- library versions (e.g. E9.3: Stim 1.16.0, PyMatching 2.4.0, Sinter 1.16.0, NumPy 2.5.4, SciPy 1.18.1).

All 18 distinct recorded commits exist in the history and are ancestors of today's `HEAD`.

**What "clean" means here** (computed, not predicted). `provenance.git_is_dirty` looks only at `src/`, `scripts/` and `pyproject.toml`. Uncommitted edits to `tests/`, `docs/` or `results/` do not make a run
"dirty". That is a sensible scope, since only code paths change what a run computes, but it is a scope. "clean tree" in a results file means "the code that ran is the committed code", nothing more.
(The reproduction above reported "clean tree" while this companion's new, uncommitted files existed, for exactly this reason.)

**Rules that protect the record** (decisions D9.12, D11.7, D11.15):
- The commit and dirty flag are read **before** sampling starts, and no code is edited while a run is in progress.
- A reproduction writes only into its own folder and **refuses** `results/`, `figures/`, `src/`, `tests/`, `scripts/`, `docs/`, `logs/`, `notebooks/` (verified for four of them).
- The judge's tolerance: integer and text cells must be identical; float cells may differ in their last digits (relative $10^{-6}$). Phase 1's real case (`0.00029799999999990945` vs `0.0002980000000000002`) "agrees to
  rounding". A count that differs by one, or a rate that differs in the fourth digit, "differs" (verified with synthetic files).

**The tolerance was chosen after the first reproduction**, and D11.15 says so. The cause of the Phase 1 difference was found *first*: Phase 3 had replaced the binomial-tail function with a more accurate one after
Phase 1's results were saved. Only then was the judge relaxed. That is the right order: understand a discrepancy, then decide what counts as agreement.

**What provenance cannot do.** It tells you *which* code ran. It does not tell you the code is right, and commit timestamps come from the author's machine (Chapter 25 §D.1).

### D.3 Tests first, and planted bugs

**Tests first** (`CLAUDE.md`, `PLAN.md`): write a test that fails, then the code that makes it pass. The test then encodes a prediction made before the implementation existed. Chapter 25 §D.1 showed that git
alone cannot always prove the order, but the repository records violations openly (D9.13: two helpers not written tests-first).

**The suite** (verified): 716 tests in 23 files. The largest are `test_surface.py` (120), `test_decoders.py` (111), `test_threshold.py` (60) and `test_reproduce.py` (49).

**Planted bugs (mutation testing).** A passing suite might pass because it tests nothing. `scripts/mutation_check.py` answers this directly:
1. copy the library to a temporary folder;
2. change **one** line (a planted bug);
3. run the tests;
4. count the bug **CAUGHT** if at least one test fails.

Facts about the list (verified):
- 140 planted bugs in 17 library files (most in `decoders.py`: 24).
- 109 at the end of Phase 10 (D10.19), plus 31 for Phase 11's `report.py` and `reproduce.py`.
- Every bug's target text still occurs in today's library, so the list is not stale.

**The real run, session 12** (SIMULATED; the repository's own script, writing only into a temporary copy): **140 of 140 planted bugs were caught** (8 min 59 s on this machine; the complete output is in the record file). The repository recorded "140 of 140" at Phase 11 (`project-state.md`).

**What "all caught" means.** Each of 140 hand-picked, one-line mistakes makes at least one test fail. It does **not** mean:
- that every possible mistake would be caught (the bugs were chosen by the same author as the tests; the script's docstring calls it "a spot check");
- that a caught bug is caught for the right reason;
- that untested modules (the plotting code, the scripts, R5) are covered.

### D.4 Generated reports

**Why.** Numbers copied by hand into prose drift. The repository has its own examples: a log once said "58 of 60" where the real figure was 51; a "17% more often" (an exact ratio, 1.166) could be confused with a sampled
ratio (1.146) (`docs/study/phase11.md`).

**How** (`qec.report`; D11.1–D11.3):
1. `docs/report_template.md` holds the prose, with **88 named holes** on 48 lines (verified).
2. `report.build_context` reads `results/` and the learning log and fills each hole.
3. `report.render` refuses a hole it has no text for (verified).
4. A test rebuilds the report and compares it with `REPORT.md` character by character. Rebuilt here, the two are **identical** (verified).
5. Two tables are cross-checked against tables produced earlier by other code (the ratio table against the experiment log; the crossing table against the Phase 9 note).

**What it protects, and what not.** It rules out a *typed number* that disagrees with the data. It does **not** check:
- that a sentence around the number is true ("4.09 times as often" could be attached to the wrong claim);
- that the data are right;
- that the template's interpretation is justified.

The prose is still the author's (D11.12).

### D.5 What 716 passing tests do and do not show

**They show:** for 716 specific behaviours, the code does what its author expected. The behaviours include:
- exact values (Shor-code counts, binomial tails);
- cross-checks (Stim against the NumPy simulator; Qiskit);
- statistical calibrations (with explicit pass rules);
- regression guards (Phase 9's counts unchanged by Phase 10's options).

Together with 140 caught planted bugs, the suite is strong evidence that the *implemented* behaviour is the *intended* behaviour, where intentions were written down as tests.

**They do not show** (each with a concrete case found by this companion; verified where marked):

1. **Code can pass every test and still be wrong.** `experiment.summarise` counts a point with expected value $1 - 10^{-16}$ as "random". With 20 genuine points and one such point it reports 21 (verified). In E6.2's real data
   6 such rows inflate the count from 287 to 293 (verified). Proposal C7: the recommended first contribution.
2. **A test can encode a work-around rather than a fix.** `decoders.break_even` has a default upper bound that always fails for one-letter bit-flip rates. The repository's own test passes `high=0.4` (verified),
   so the suite is green while the default is a trap (C12).
3. **Documentation is not tested.** The companion found many statements in study notes and logs that no test could catch. Examples:
   - E6.2's "7 circuits" (13 in the CSV; C6);
   - E3.2's "about 2%" false-alarm rate (1.1%; C13, now noted);
   - "6 single faults do this" (five of them are false alarms; C16).
   None changes a result. All were found by re-deriving numbers from raw data (L24).
4. **Tests share the author's assumptions.** If the author misunderstands the physics, the test and the code agree on the misunderstanding. Only independent code or people can catch that (D.1: confirmation).
5. **Tests do not cover what is not run.** The experiment scripts are tested by running them (reproductions), not by unit tests. Plotting code is untested (R5).
6. **Passing tests are not a scientific conclusion.** E9.3's suite was green, and its result is still "no threshold estimate". Tests check the instrument, not the answer.

**The companion is in the same position.** Its 1,253 checks are a second, independent re-derivation of numbers, which is exactly what found the defects above. But they were written by one AI author,
reviewed by itself (decision L35), and share the repository's libraries (Stim, PyMatching). They raise confidence that the numbers are what the code produces, and that the documents describe them correctly. They are not
expert review, and not confirmation by other code.

## E. Worked examples

### Example 26.1 (introductory): reproduce or replicate?

E10.3 part C re-sampled E9.3's 352 seeded points with the same seeds and got identical plain counts. That is **reproduction**: it shows the shots and the plain decoder are the same as in Phase 9. It is not a second,
independent sample, so it cannot count as replication (E10.3 says so itself).

### Example 26.2 (introductory): "agrees to rounding"

Saved `0.00029799999999990945`, new `0.0002980000000000002`: relative difference about $3\times10^{-13} < 10^{-6}$, so they "agree to rounding". A count of 120 against 121 is an integer difference, so they "differ" (verified with
`reproduce.compare_csv`).

### Example 26.3 (project-related): one number from report to raw data

The report's "4.09" (Z, $p = 0.003$, $d = 11$) is the hole `{{r_z003_d11}}`. It is filled from the row of `results/phase10_compare.csv` with 2,009 plain and 491 correlated failures: $2009/491 = 4.09$ (verified).
The row's ten pieces are in `results/phase10_compare_raw.jsonl` with their Stim seeds. The same table appears in `logs/experiment_log.md`, made by another program.

### Example 26.4 (project-related): a green suite and a real bug

Run `experiment.summarise` on 20 rows with expected 0.5 and one with expected $1 - 10^{-16}$: "points with random outcome" = 21. All 716 tests pass. The bug is in an edge case no test exercised (verified).

## F. Visual summary

```
  REPRODUCE   same code + seed -> same numbers      (14 seeded quick-tier steps; part C = E9.3 at 352/352; this session: 3 CSVs identical)
  REPLICATE   new seed / fresh samples -> within noise   (Sinter vs seeded; E10.4, E10.5)
  CONFIRM     other code / people                      (component cross-checks only; no outside confirmation)
  PROVENANCE  23 results files: commit + dirty=False + seed + versions; dirty = src/, scripts/, pyproject.toml only
  JUDGE       ints/text exact; floats rel 1e-6 (chosen after the first reproduction, D11.15); refuses committed folders
  TESTS       716 in 23 files;  planted bugs: 140 in 17 files -> 140 of 140 caught (session 12)
  REPORT      template with 88 holes -> rebuilt = REPORT.md exactly; protects numbers, not sentences
  LIMITS      passing tests miss: C7 (summarise), C12 (break_even default), untested docs (C6, C13, C16), shared assumptions,
              untested scripts and plots; green tests are not a scientific conclusion
```

## G. Connection to the repository

| Concept | Where | Notes |
|---|---|---|
| Provenance | `provenance.git_commit`, `provenance.git_is_dirty`, `provenance.run_metadata`, `provenance.CODE_PATHS` | D.2 |
| Reproduction | `qec.reproduce` (`STEPS`, `select`, `compare_csv`, `check_output_dir`, `judge`), `scripts/reproduce_all.py` | D.1–D.2 |
| Planted bugs | `scripts/mutation_check.py` | D.3 |
| Report | `qec.report` (`placeholders`, `render`, `build_context`, `build`), `scripts/build_report.py`, `docs/report_template.md`, `REPORT.md` | D.4 |
| Tests | `tests/test_report.py`, `tests/test_reproduce.py`, `tests/test_provenance.py` and the other 20 files | D.3, D.5 |
| Decisions, study note | `logs/decisions.md` D11.1–D11.16; `docs/study/phase11.md`; `project-state.md` §6 | |

**Annotated excerpt** (`qec.reproduce._same_number`):

```python
if not all("." in text or "e" in text.lower() for text in (a, b)):
    return False                       # integers and text must be identical: a count may never "round"
return math.isclose(float(a), float(b), rel_tol=REL_TOL, abs_tol=0.0)   # floats may differ in their last digits
```

Algorithmic purpose: tell a changed number from a re-rounded one. Scientific purpose: a reproduction can pass only if every count is identical.

## H. Common misconceptions

1. **"Reproducible means correct."** Same code, same seed, same numbers, including the same mistakes (D.1).
2. **"A clean tree means nothing was uncommitted."** It means `src/`, `scripts/` and `pyproject.toml` were committed (D.2).
3. **"140 of 140 planted bugs caught means the tests catch all bugs."** It is a spot check with bugs chosen by the tests' author (D.3).
4. **"A generated report cannot be wrong."** Its numbers match the data; its sentences can still be wrong (D.4).
5. **"716 passing tests mean the code is right."** C7 and C12 pass them (D.5).
6. **"The companion's 1,253 checks are an independent review."** They are an independent re-derivation by one AI author, not expert review or other code (D.5).

## I. Exercises

Solutions: [solutions/ch26_solutions.md](solutions/ch26_solutions.md). Hints are at the end of this section.

### Beginner (conceptual)

**26.1** Classify each as reproduce, replicate or confirm: (a) E10.3 part C against E9.3; (b) E9.3's Sinter sample against its seeded sample; (c) a student re-implementing the exact bounds of E9.1 in their own code and getting
the same numbers.

**26.2** Why does the reproduction refuse to write into `docs/`? Give one way an over-eager reproduction could damage the record otherwise.

**26.3** What would you do first if a seeded step came back "UNEXPECTED DIFFERENCE" in a rate column only?

### Mathematical and computational

**26.4** Two float cells differ by a relative $5\times10^{-7}$; two others by $2\times10^{-6}$. Which "agree to rounding" under the repository's rule?

**26.5** If each of 140 independent planted bugs were caught with probability 0.97, how likely is "140 of 140"? What does that say about how informative a perfect score is?

**26.6** ⭑ A test suite runs 716 tests, each of which (by bad luck) could fail spuriously with probability $10^{-6}$ per run. What is the chance of at least one spurious failure in a run? Why do the repository's random tests fix their seeds?

### Project-related

**26.7** Run `python scripts/reproduce_all.py --list` and `--dry-run --only phase3_calibration` and explain the command it would run.

**26.8** Write a failing test (outside `tests/`, in your own folder) that exposes C7. Do not change `src/`.

**26.9** Find one hole of `docs/report_template.md` and trace it to its source file and column, as in Example 26.3.

### Substantial independent exercise

**26.10** *A planted bug of your own.* Choose one function of the library that the companion has studied. *Acceptance criteria:*
- (a) predict, before running anything, which test should catch a specific one-line bug;
- (b) apply the bug to a *copy* of the library (as `mutation_check.py` does), never to `src/`;
- (c) run the tests and report CAUGHT or MISSED with the real output;
- (d) if MISSED, write the test that would catch it, and explain why the existing suite could not.

### Hints

- 26.1: same seed? same code?
- 26.2: think of `results/` being overwritten by a run with a different library version.
- 26.3: Chapter 26 §D.2 and `docs/study/phase11.md` worked example 2.
- 26.4: compare with $10^{-6}$.
- 26.5: $0.97^{140}$.
- 26.6: $1 - (1 - 10^{-6})^{716}$.
- 26.7: `--dry-run` prints commands.
- 26.8: as in Example 26.4; assert 20.
- 26.9: `report.build_context` in `src/qec/report.py`.
- 26.10: `scripts/mutation_check.py` shows how to copy and run.

## J. Chapter summary

**Main concepts.**
- Reproduce (same code, same seed), replicate (new randomness) and confirm (other code, other people) are different. The repository reproduces thoroughly, replicates partly, and has no outside confirmation.
- Provenance records which code ran. "Clean" refers to code paths only; timestamps are local.
- 716 tests and 140 planted bugs, all 140 caught again in this session, show the code does what its author wrote down. They are spot checks.
- The report is generated: its numbers cannot drift from the data; its sentences can still be wrong.
- Passing tests miss real defects (C7, C12) and all documentation errors. The companion's checks are a re-derivation, not a review.

**Key conclusion.** The repository's evidence is strong exactly where it is mechanical (counts, seeds, rebuilt reports) and limited where it needs independent minds (the physics, the interpretation, the prose).

**Readiness checklist.**
- [ ] I can classify a check as reproduce, replicate or confirm.
- [ ] I can say what a results file's provenance guarantees.
- [ ] I can explain planted-bug testing and what a perfect score means.
- [ ] I can say what a generated report protects against.
- [ ] I can name two defects that pass all 716 tests.

**Next:** Chapter 27, designing follow-up investigations.

## K. References

- Repository: `docs/study/phase11.md`, `src/qec/provenance.py`, `src/qec/reproduce.py`, `src/qec/report.py`, `scripts/reproduce_all.py`, `scripts/mutation_check.py`, `logs/decisions.md` (D11.x), `project-state.md`.
- The reproduce/replicate/confirm terminology follows the repository's study note; usage differs between fields (recalled; open question A17).
- Mutation testing as a technique is standard in software engineering (recalled; no specific source checked, A17).

---

### Verification record

All checks in `docs/learning_companion/verification/verify_ch26.py` (25 checks, all PASS on 2026-11-26; deterministic, about 15 s; output saved next to the script). The script was written before the text.
Predictions that held:
- the part-C reproduction (352/352); the replication file; the provenance of all 23 results files and their commits; the recorded versions;
- the judge's rule on the Phase 1 case and on synthetic differences; the refused folders;
- 140 planted bugs in 17 files (109 + 31), none stale; 716 tests in 23 files;
- the rebuilt report equal to `REPORT.md`; `render` refusing an unknown hole; the 4.09 trace;
- C7 in synthetic and in E6.2's data (6 rows); C12's `high=0.4`.

Wrong at first and corrected:
1. "the full tier has more steps than the quick tier" (both have 22; full swaps 4);
2. "48 holes" (48 lines contain holes; there are 88 distinct holes);
3. a missing field in my own synthetic rows (a script bug).

Computed, not predicted: the scope of the dirty flag (`src/`, `scripts/`, `pyproject.toml`).

Real runs of repository commands (session 12; output in `run_mutation_and_reproduction.output.txt`; nothing written inside the repository; `git status` compared before and after): the four-step reproduction (all OK, three CSVs
identical), and the planted-bug check (140 of 140 caught (session 12)).

| Item | How checked | Result |
|---|---|---|
| D.1 steps and tiers; part C; replication file; cross-check files | `qec.reproduce`, JSON, files | PASS |
| D.2 provenance of 23 files; commits in history; versions; dirty scope; judge; refused folders | JSON, `git`, `qec.provenance`, `qec.reproduce` | PASS |
| D.3 planted bugs (count, files, not stale); tests collected | `scripts/mutation_check.py` (imported), `pytest --collect-only` | PASS |
| D.4 holes; rebuilt report; render refusal; one traced number | `qec.report`, `REPORT.md` | PASS |
| D.5 C7 (synthetic, E6.2), C12 | `qec.experiment`, CSV, test file | PASS |
| Real runs: reproduction (4 steps), planted-bug check | the repository's scripts; record parsed by the script | PASS (140 of 140; all 4 OK) |
| Exercises 26.5–26.6 | arithmetic | PASS |
