# Consolidated Opportunities: Proposals, Open Questions and Possible Contributions

*Version 1.6 (2026-11-26, session 16: the full roadmap now exists, [INDEPENDENT_CONTRIBUTION_ROADMAP.md](INDEPENDENT_CONTRIBUTION_ROADMAP.md); it **supersedes the ranking of §3** and uses this document as its evidence catalogue. Two details re-checked today and recorded there: C12's repetition-code edge case and C7's effect on the reproduction judge. No entry below was changed). Version 1.5 (2026-11-26, session 15: D10 done at the student's request; C1–C12, C15, C16, AUD-1–4 and AUD-7 carried forward unchanged to the contribution roadmap). Version 1.4 (2026-11-26, integration session 14: T2 marked resolved, T5 updated to three volumes, §7 updated; every item is also listed by category in `docs/learning_companion/05_reference_material/UNRESOLVED_ISSUES_INDEX.md`, with the new companion items D11–D16). Version 1.3 (2026-11-26, companion session 12: Volume III complete; A17 and EX 25.11, 26.10, 27.10 added; worked designs for B4 and R3/B3 in Chapter 27). Version 1.2 (session 11: C13–C14 applied as dated notes at the student's request; C16, A16 and EX 22.12, 23.11, 24.11 added from Chapters 22–24). Version 1.1: session 10. Version 1: session 8. A planning resource, **not permission to implement anything**. Compiled by Claude (Opus 5.5) from the
companion's records and the repository's own reports. Nothing listed here has been applied to the scientific code, tests, study notes or experiment
data. Every scientific conclusion and experimental result of the repository stays as it is.*

**Why this document exists.** Over eight sessions, building the learning companion turned up corrections, small bugs, verification gaps and open
questions. They are scattered across `../05_reference_material/open_questions.md`, the two volume completion reports, the repository audit, `REPORT.md`
§6, `project-state.md` §7–8, `logs/decisions.md` and the chapters' verification records. This document collects all of them in one place. It
classifies them, says how strong the evidence is, and asks one question of each: *is this something you, a first-year CS student, could do yourself,
so that the result is genuinely your contribution to an AI-generated repository?*

The full independent-contribution roadmap (Stage 7 of the master prompt) now exists: [INDEPENDENT_CONTRIBUTION_ROADMAP.md](INDEPENDENT_CONTRIBUTION_ROADMAP.md) (session 16). Section 7 lists what it revisited.

---

## Contents

1. [How to read the entries](#1-how-to-read-the-entries)
2. [Overview table of all open items](#2-overview-table-of-all-open-items)
3. [Ranked shortlist and recommended first contribution](#3-ranked-shortlist-and-recommended-first-contribution)
4. [Detailed entries: items that would improve the repository](#4-detailed-entries-items-that-would-improve-the-repository)
5. [Detailed entries: items that improve only the textbook](#5-detailed-entries-items-that-improve-only-the-textbook)
6. [Independent implementation exercises already in the textbook](#6-independent-implementation-exercises-already-in-the-textbook)
7. [To revisit when the full roadmap is written after Volume III](#7-to-revisit-when-the-full-roadmap-is-written-after-volume-iii)
8. [Closed items (listed so that nothing is omitted)](#8-closed-items-listed-so-that-nothing-is-omitted)
9. [Sources and completeness check](#9-sources-and-completeness-check)

---

## 1. How to read the entries

**Identifiers.** Existing identifiers are kept exactly:
- **A1–A17:** things to verify in the literature;
- **B1–B9:** open questions about the repository;
- **C1–C16:** documentation and code proposals. C1–C3 are the session-3 proposals numbered 1–3 in section C of the open questions;
- **D1–D10:** companion-internal issues;
- **AUD-n:** row *n* of the repository audit's table of stale statements (`../00_project_explained/01_repository_audit.md` §5).

Items that the repository records about itself but that had no companion identifier get a **new** identifier **R1–R14**, introduced in this document (R14 in version 1.1).
Textbook-only items without an identifier get **T1–T5**, also new here. Section 6 refers to the textbook's own substantial exercises by number, e.g.
**EX 19.12**.

**Categories** (one primary category each; a second may be noted):

| Code | Category |
|---|---|
| DOC | Documentation or mathematical correction |
| VER | Scientific verification or reproducibility improvement |
| BUG | Possible software bug |
| ENG | Software engineering improvement |
| IMP | Independent implementation opportunity |
| EXP | Experimental extension |
| RES | Potential research question |

**What it improves:**
- **Repo-code:** `src/`, `tests/`, `scripts/`.
- **Repo-docs:** study notes, logs, `README.md`, `REPORT.md`, `project-state.md`.
- **Textbook:** only the learning companion.

`results/` and `figures/` are records of what was run, and are never edited: a correction to a result is always a *note* in a log, never a changed data file.

**Status:**
- **Confirmed:** checked by a script or by reading the file today (2026-11-26).
- **Suspected:** plausible, with partial evidence.
- **Unresolved:** an open question with no answer yet.

**Difficulty** (for a first-year CS student, after the volume named):
- **1:** an afternoon; a small, well-defined change with an obvious test.
- **2:** one or two days; needs one chapter's ideas and careful testing.
- **3:** about a week; needs design decisions and a written plan.
- **4:** several weeks; an experiment with a pre-registered plan, or a substantial implementation.
- **5:** open-ended; research-level, may not have an answer.

**Independent?**
- **Yes:** you can derive, design, implement and test it yourself, using the companion only for background.
- **Yes, with review:** you can do it, but a change to a repository file should be reviewed (by a mentor, or a later AI session asked only to *check*).
- **Guided:** do it with a mentor or a structured hint sequence.
- **Not now:** needs material not yet covered, or is too costly.

**Novelty.** Unless stated otherwise, **no scientific novelty is claimed** for any item. Most items correct, verify or document; the experimental items
are reproductions or extensions of well-studied questions, and a literature search (A5-style) must come before any claim.

**Your rights as owner.** The repository is yours. "Proposal only" means that *the AI* must not apply it without your decision. If you decide to make a change
yourself, the rules of `CLAUDE.md` and `PLAN.md` still apply: tests first, real output, honest labels. And never edit `results/`.

---

## 2. Overview table of all open items

Closed items are in section 8. "Tgt" = what the item improves.

| ID | Short title | Cat. | Tgt | Status | Diff. | Independent? | Entry |
|---|---|---|---|---|---|---|---|
| AUD-1 | `project-state.md` says no `CLAUDE.md` exists | DOC | Repo-docs | Confirmed | 1 | Yes | §4.1 |
| AUD-2 | `project-state.md` says nothing has been pushed | DOC | Repo-docs | Confirmed | 1 | Yes | §4.1 |
| AUD-3 | `project-state.md` says `PLAN.md` contains a first name | DOC | Repo-docs | Confirmed | 1 | Yes | §4.1 |
| AUD-4 | `project-state.md`: `enable_correlations` "seen in the signature only" | DOC | Repo-docs | Confirmed | 1 | Yes | §4.1 |
| AUD-7 | `README.md`: lookup ≡ MWPM stated without its scope | DOC | Repo-docs | Confirmed | 1 | Yes | §4.1 |
| C1 | Shor 108/54 row: reason is loose | DOC | Repo-docs | Confirmed | 1 | Yes | §4.1 |
| C2 | CNOT-order reasoning now supported (A10) | DOC | Repo-docs | Confirmed | 1 | Yes | §4.1 |
| C3 | "144 for separate X/Z decoding" can be marked checked | DOC | Repo-docs | Confirmed | 1 | Yes | §4.1 |
| C4 | Steane "147" side remark can be marked confirmed | DOC | Repo-docs | Confirmed | 1 | Yes | §4.1 |
| C5 | Steane "mixed" row: name the 42 triples | DOC | Repo-docs | Confirmed | 2 | Yes | §4.1 |
| C6 | E6.2 log: 13 single-record circuits, not 7 | DOC | Repo-docs | Confirmed | 1 | Yes | §4.1 |
| C8 | X/Z firing gap: the "unexplained" part is a position effect | DOC (+RES) | Repo-docs | Confirmed (numbers); reason suspected | 2–3 | Yes | §4.1 |
| C9 | Surface-code distance for every odd *d*: a proof exists | DOC | Repo-docs | Confirmed | 1 | Yes | §4.1 |
| C10 | Phase 8 note: journal versions of three citations | DOC | Repo-docs | Confirmed | 1 | Yes | §4.1 |
| C11 | Phase 8 note: quantify minimum weight vs most likely class | DOC (+IMP) | Repo-docs | Confirmed | 2 | Yes | §4.1 |
| C7 | `experiment.summarise` counts near-certain points as random | BUG | Repo-code | Confirmed | 1–2 | **Yes** | §4.2 |
| C15 | `docs/noise_models.md`: add the mechanism-level reason DEP and TWIN look alike to plain matching | DOC (optional) | Repo-docs | Confirmed (DERIVED + simulated) | 1 | Yes | §4.1 |
| C16 | Phase 10 study note: 5 of the 6 single faults that fool correlated matching are false alarms | DOC (optional) | Repo-docs | Confirmed (computed) | 1 | Yes | §4.1 |
| C12 | `decoders.break_even` default bound always fails for bit-flip rates | BUG (usability) | Repo-code | Confirmed | 1 | **Yes** | §4.2 |
| B7 | `StabilizerCode` tie-break ignores the noise model | ENG (+IMP) | Repo-code | Confirmed | 2–3 | Yes, with review | §4.3 |
| R4 | Phase 9 helpers not written tests-first | ENG | Repo-code | Confirmed (by the repo's own record) | 2 | Yes | §4.3 |
| R5 | Plotting code and `scripts/phase7_layout_figure.py` untested | ENG | Repo-code | Confirmed (by the repo's own record) | 2 | Yes | §4.3 |
| R6 | Single-error tests and E7.1 cover the Z basis only | VER | Repo-code | Confirmed | 2 | Yes | §4.4 |
| R7 | Detection probabilities checked only against another part of Stim | VER (+IMP) | Repo-code | Confirmed (by the repo's own record) | 3 | Yes | §4.4 |
| R8 | E6.1 shares the repository's lookup table | VER | Repo-docs | Confirmed (by the repo's own record) | 2 | Yes | §4.4 |
| R10 | Half of E9.3 (Sinter) cannot be regenerated shot for shot | VER | Repo-docs | Confirmed (by the repo's own record) | 2 | Guided | §4.4 |
| B5 | No independent check of the decoding pipeline at *d* ≥ 5 under circuit noise | VER | Repo-code | Unresolved | 4 | Guided | §4.4 |
| B6 | Full reproduction tier never run end to end | VER | Repo-docs | Unresolved | 2 (time: hours) | Yes | §4.4 |
| R14 | Sampler calibration (E3.2) never repeated at small rates and large shot counts | VER | Repo-code | Confirmed gap (by the repo's own record) | 2–3 | **Yes** | §4.4 |
| R2 | Bootstrap calibration (E9.4) not repeated for the correlated decoder | VER | Repo-code | Confirmed gap | 3 | Guided | §4.4 |
| B8 | Which union-find simplification costs accuracy | IMP (+RES) | Repo-code | Unresolved | 3 | **Yes** | §4.5 |
| R11 | Union-find speed never measured | IMP | Repo-code | Confirmed gap | 2–3 | Yes | §4.5 |
| B9 | Is ML = minimum weight for *d* = 3 for every *p*? | RES (math) | Repo-docs and Textbook | Unresolved | 3 | Yes | §4.5 |
| R1 | Crossings of the correlated decoder (D10.13) | EXP | Repo-code | Confirmed gap | 4 | Guided | §4.6 |
| R3 | Phase 10 replication and wider coverage | EXP | Repo-code | Confirmed gap | 4 | Guided | §4.6 |
| B4 | Do the Phase 9 crossings depend on the number of rounds? | EXP | Repo-code | Unresolved | 4 | Guided | §4.6 |
| R9 | A threshold estimate with a pre-registered method | EXP (+RES) | Repo-code | Unresolved | 5 | Not now | §4.6 |
| B1 | Why does the X basis fail more often than the Z basis? | RES | Repo-docs | Unresolved (HYPOTHESIS) | 4 | Guided | §4.7 |
| B2 | Why does correlated matching fail on 6 single faults at *d* = 3? | RES | Repo-docs | Unresolved (HYPOTHESIS) | 4 | Guided | §4.7 |
| B3 | How fast does the gain R grow with *d*? | RES | Repo-docs | Unresolved (HYPOTHESIS) | 5 | Not now | §4.7 |
| R12 | Phase 10's cause shown for data-qubit noise only | RES | Repo-docs | Confirmed gap | 5 | Not now | §4.7 |
| A1–A5 | Literature checks behind repository claims (thresholds, fit formula, Fowler 2013, novelty) | VER | Repo-docs | Unresolved | 2–3 each | Yes | §4.8 |
| AUD-8 | Threshold figures in `docs/noise_models.md` unverified | VER | Repo-docs | Unresolved | 2 | Yes | §4.8 (same as A2) |
| R13 | Demo notebooks were generated by a script that is not in the repository | ENG | Repo-code | Confirmed (by the repo's own record) | 2 | Yes | §4.3 |
| D10 | Volume I PDF: merged lists, front matter page 1 | ENG | Textbook | Confirmed | 1 | Yes | §5 |
| A7, A9, A11–A17 | Citation details and content claims in the textbook | VER | Textbook | Unresolved | 1–2 each | Yes | §5 |
| D2–D5 | Notation and numbering watch items | DOC | Textbook | Watch | 1 | Yes | §5 |
| T1–T5 | Other textbook-only items | DOC/ENG | Textbook | Confirmed | 1–2 | Yes | §5 |

(R numbers are identifiers only; they do not express importance or section order.)

---

## 3. Ranked shortlist and recommended first contribution

> **Superseded (session 16).** The ranking below is kept as the session-8 record. The current recommendations, with the reasons for each change, are in [INDEPENDENT_CONTRIBUTION_ROADMAP.md](INDEPENDENT_CONTRIBUTION_ROADMAP.md) §1 and §11 (P1 before C7; C12 after Chapter 18; B7 in Tier 2; B1 recommended over B4; A5 a gate).

The ranking favours tasks where **you** make the decisions: you predict the result, write the test first, implement, and can defend every line. Each item
also has to be small enough to finish and to verify without trusting an AI's word.

### After Volume I (beginner)

| Rank | Item | What you would do | Why it is a genuine contribution |
|---|---|---|---|
| 1 | **C7** `experiment.summarise` tolerance | Write a failing test with a point whose expected value is $1 - 10^{-16}$; add a tolerance; show that re-summarising the saved E6.2 CSV gives 287 random points, not 293. Do not touch `results/` | A real, confirmed defect in shared code, found by evidence, fixed test-first; small enough to explain line by line |
| 2 | **C12** `decoders.break_even` default | Prove (one line, Chapter 2 §D.4 plus a counting argument) why rate(½) = ½ for any one-letter code-capacity decoder; then add the docstring note or a safe default, with a test | You derive the reason yourself; it removes a trap that the repository's own tests work around |
| 3 | **B7** noise-aware tie-break in `StabilizerCode` | Design how ties should be broken under a given Pauli channel (Exercises 8.13, 9.13); write tests that fail now (phase-flip code: $P_L = 0.271$ at $p = 0.1$); implement as an *option* that leaves the default unchanged | A small design problem with a measurable outcome; you choose the interface |

*Alternative to rank 3, if B7 feels too large:* **EX 2.11** turned into a repository cross-check. This is an independent Monte Carlo of the repetition code,
compared with E1.1's saved numbers, as a separate script. It is the slot already reserved in `../LEARNING_ROADMAP.md`.

### After Volume II (intermediate)

| Rank | Item | What you would do | Why |
|---|---|---|---|
| 1 | **B8** (+ EX 19.12) union-find variants | Copy the decoder outside `src/`, change the peeling root and/or the growth rule, compute exact failing counts, decide which change matters, then write a proposal with tests | An open question about the repository that nobody has answered; exact counts make the answer checkable |
| 2 | **R7** (+ EX 14.12) Stim-independent detection probabilities | Write your own Pauli-frame propagation through the generated circuit and compare with `surface.detection_probabilities` for every detector of E7.1's circuits | Removes a recorded weakness ("compares two parts of Stim") with your own code |
| 3 | **B9 / C11** (+ EX 18.12) optimal decoding | Implement the maximum-likelihood class decoder from `decoders.class_weights`; reproduce the first difference at $p = 0.0264$ for *d* = 3 and 5; try to *prove* the *d* = 3 equality | Combines implementation with a small mathematical question that is still open here |

*Strong alternative:* **C8** (+ EX 17.12): decompose the X/Z firing gap fault by fault and confirm or refute the "diagonal neighbours" reading, before anyone edits
the Phase 7 study note.

### After Volume III (advanced)

| Rank | Item | What you would do |
|---|---|---|
| 1 | **B4** rounds dependence of the crossings | A pre-registered experiment: crossings for rounds = *d* and rounds = 2*d* (or *d*/2) at *d* = 3–7, with the repository's sweep tools and a written pass rule; cost from `project-state.md` §7 |
| 2 | **B1** X basis versus Z basis | A controlled experiment: remove the noise after the H gates of the X-type measure qubits (Stim lets you edit the circuit) and test whether the basis gap closes. Uses C8's finding that the H term is exactly 8p/3 per detector |
| 3 | **R1** crossings of the correlated decoder | A new pilot to choose windows, then a planned estimate (D10.13 explains why the old windows failed) |

*Added in session 12:* Chapter 27 now contains a worked design for **B4** (design A: $r = 2d$ against E9.3's reused $r = d$ arm; about 4.3 core-hours plus a pilot; outcome table and rule written; toy-model predictions) and a planning
estimate for **R3/B3** ($R$ at $d = 13$: about 5 core-hours per basis and $p$, extrapolated), with the literature check **A5** required first. These are plans, not results; nothing was run.

*Added in session 10 (after Chapters 20–21; not yet re-ranked):* **R14** (with EX 21.12) is a small, self-contained statistics contribution: design a calibration rule, compute its
false-alarm rate yourself, then extend E3.2 to small rates. (C13–C14 were applied as dated notes in session 11.) A good warm-up before B4.

### Recommended first independent contribution: C7

**C7 (the missing tolerance in `experiment.summarise`)** is the best first step:

1. **It is real and confirmed.** The defect already changed a committed summary: E6.2's JSON counts 293 random points instead of 287 (Chapter 14 §D.7,
   `verify_ch14.py`). It is not hypothetical.
2. **It is small.** One condition in one function (`src/qec/experiment.py`, the line `0.0 < row["expected"] < 1.0`), plus tests.
3. **It is naturally test-first.** You can write the failing test before changing anything, as `CLAUDE.md` asks.
4. **It is verifiable without trusting anyone.** Re-summarise the saved CSV in memory and compare with the stored JSON: 287 vs 293, 14.35 vs 14.65 expected
   misses, 0.576 vs 0.607. You never edit `results/`.
5. **It teaches the right thing.** It uses Chapter 10 (pass rules, which points count as random) and floating-point care, both central to the project.
6. **It changes no scientific verdict** for E6.2 (checked). Checking that the same holds for every other experiment is part of the task, and a good habit.
7. **It pairs with a documentation fix you can also do yourself:** C6, a dated note in the E6.2 log entry.

What you must decide yourself, so that the work is yours:
- the tolerance value and its justification;
- whether the tolerance is a parameter;
- how to treat points with expected exactly 0 or 1;
- what the test cases are.

---

## 4. Detailed entries: items that would improve the repository

Each entry: **What** · **Where** · **Evidence** · **Status** · **Why it helps** · **Prerequisites / difficulty** · **Independent?** · **How to verify** · **Novelty**.

### 4.1 Documentation and mathematical corrections

#### AUD-1 to AUD-4: stale statements in `project-state.md`

- **What.**
  - **AUD-1:** "No `CLAUDE.md` exists."
  - **AUD-2:** "48 ahead of `origin/main`. Nothing has been pushed."
  - **AUD-3:** "`PLAN.md` contains Kshitij's first name…"
  - **AUD-4:** PyMatching's `enable_correlations` "seen in the signature only; a candidate for Phase 10".
  - Related, in the same file's §8: "Why the CNOT order protects the distance is recalled", "X-type squares fire more often… only partly explained" and
    "Surface-code distance… for *d* = 7 only Stim's `shortest_graphlike_error`". These are superseded by C2, C8 and C9 below.
- **Where.** `project-state.md` §1 (Git line) and §8.
- **Evidence.** Re-read on 2026-11-26: all four statements are still present. `CLAUDE.md` exists. `origin/main` equals local `main` (`b7c7b25`). The audit
  found no name in `PLAN.md`. Phase 10 used `enable_correlations` throughout (`decoders.stim_matching`, `decoders.predict`).
- **Status.** Confirmed.
- **Why it helps.** `project-state.md` is the resume file for every fresh session (human or AI). Stale lines mislead the next reader.
- **Prerequisites / difficulty.** None beyond reading. Difficulty 1.
- **Independent?** Yes. Check each claim yourself (`git log`, `git status`, `grep`) before changing a line.
- **How to verify.** Each new statement is backed by a command whose output you can quote. `pytest -q tests/test_report.py` still passes (the file is
  scanned for paths).
- **Novelty.** None.

#### AUD-7: scope of the "lookup ≡ MWPM" statement in `README.md`

- **What.** `README.md` says "MWPM and an exact lookup table are the same decoder in effect at code capacity", without saying for which codes. The audit
  proposed "(tested at *d* = 3 and 5)". Since then the companion found a stronger and still honest wording. The equivalence is *derived* for the rotated
  surface code of any odd *d* with equal weights: any two lightest corrections differ by an even-weight operator without syndrome, and all logical operators
  have odd weight. This is the repository's own test plan C in `tests/test_decoders.py`, and Chapter 18 §D.5 / Chapter 19 §D.1. It is *tested* exhaustively
  at *d* = 3 and 5.
- **Where.** `README.md` ("What the project found"); possibly `REPORT.md` §4.2, which already says "they were judged identically on…".
- **Evidence.** `README.md` line "MWPM and an exact lookup table are the same decoder in effect at code capacity" (re-read 2026-11-26). The derivation and the
  exhaustive tests: `tests/test_decoders.py::test_mwpm_equals_the_lookup_on_every_syndrome`; `docs/learning_companion/verification/verify_ch19.py` (own
  matcher on all 8,224 syndromes of *d* = 3, 5).
- **Status.** Confirmed: the current wording is unqualified.
- **Why it helps.** A headline claim should state its scope and its evidence type (DERIVED vs tested).
- **Prerequisites / difficulty.** Chapters 18–19. Difficulty 1.
- **Independent?** Yes. Write the qualifier yourself and be able to explain the parity argument.
- **How to verify.** The new sentence names both evidence types and their range. `pytest -q tests/test_report.py` passes.
- **Novelty.** None.

#### C1: Shor weight-2 table, row "108, 54", in `docs/study/phase4.md`

- **What.** The count 54 is right; the stated reason, "two different errors share each syndrome", is loose. Precisely: the 108 errors form 18 groups of six
  sharing a syndrome, and each group is two stabilizer-equivalent triples differing by a logical operator.
- **Where.** `docs/study/phase4.md`, Shor weight-2 table.
- **Evidence.** Chapter 9 §D.7; `docs/learning_companion/verification/verify_ch09.py` (the 117 categories and their groups of six).
- **Status.** Confirmed.
- **Why it helps.** The study note becomes exactly right, not just numerically right.
- **Prerequisites / difficulty.** Chapter 9. Difficulty 1.
- **Independent?** Yes. Re-derive the groups of six by hand for one example first.
- **How to verify.** Your wording matches an enumeration you run yourself (repository functions allowed).
- **Novelty.** None.

#### C2: CNOT-order reasoning is now supported

- **What.** `docs/study/phase7.md` labels the hook-error reasoning "recalled from the literature, UNVERIFIED by us"; `project-state.md` §8 repeats it. The
  companion's A10 investigation now supports it with Stim's own searches. With Stim's order the fault distance is *d* (*d* = 3, 5, 7, both bases). With a
  hook-aligned order it is $(d+1)/2$. Chapter 16 §D.6 also derives why.
- **Where.** `docs/study/phase7.md` (CNOT-order paragraph); `project-state.md` §8.
- **Evidence.** `docs/learning_companion/verification/investigate_a10_cnot_order.py` (82 checks); Chapter 16 §D.6.
- **Status.** Confirmed.
- **Why it helps.** Replaces a recalled claim with a tested one in the repository's own documents.
- **Prerequisites / difficulty.** Chapter 16. Difficulty 1.
- **Independent?** Yes. Run the A10 script yourself first and read its output.
- **How to verify.** The note cites the check and keeps the scope (graph-like searches for *d* ≤ 7, hyperedges for *d* ≤ 5).
- **Novelty.** None (the idea is established; the check is a reproduction).

#### C3 and C4: side remarks that can be marked as checked

- **What.**
  - **C3:** `docs/study/phase4.md` says a separate X/Z decoder "would fail on 144" weight-2 errors of the Shor code.
  - **C4:** `docs/study/phase5.md` says such a decoder fails on 147 of the Steane code, labelled "DERIVED by hand only".
  - Both are now confirmed by enumeration. For the Steane code, the companion also found equal counts at *every* weight, explained by equal coset weight
    enumerators (D8, closed).
- **Where.** `docs/study/phase4.md`, `docs/study/phase5.md`.
- **Evidence.** `tests/test_decoders.py::test_separate_decoding_of_the_shor_and_steane_codes`; Chapter 9 §D.7 ⭑, Chapter 13 §D.5;
  `docs/learning_companion/verification/investigate_d8_steane_decoders.py`.
- **Status.** Confirmed.
- **Why it helps.** Labels in the study notes match the evidence that now exists.
- **Prerequisites / difficulty.** Chapters 9, 13. Difficulty 1.
- **Independent?** Yes.
- **How to verify.** Run the named test; quote its output in your change note.
- **Novelty.** None.

#### C5: Steane weight-2 "mixed" row

- **What.** The count of 126 and the reason in `docs/study/phase5.md` are right; this proposal only names the structure. The errors form 42 triples
  $X_iZ_j$, $Y_iZ_\ell$, $X_\ell Y_j$, with $\{i,j,\ell\}$ a weight-3 Hamming codeword, that share a syndrome and differ by logical operators.
- **Where.** `docs/study/phase5.md`, weight-2 table.
- **Evidence.** Chapter 13 §D.5; `docs/learning_companion/verification/verify_ch13.py`.
- **Status.** Confirmed.
- **Why it helps.** Makes the reason precise and teachable.
- **Prerequisites / difficulty.** Chapter 13. Difficulty 2 (you should re-derive the triple structure yourself).
- **Independent?** Yes.
- **How to verify.** Your own enumeration finds exactly 42 such triples.
- **Novelty.** None.

#### C6: E6.2 log wording (13, not 7)

- **What.** `logs/experiment_log.md`, entry E6.2, says "7 circuits have a single possible record"; the CSV has 13. In 6 of them the stored probability is
  $0.99999999999999xx$ (rounding). So the summary counted 293 random points instead of 287, 14.65 expected misses instead of 14.35, and a chance of ≥ 14
  misses of 0.607 instead of 0.576. The verdict and the follow-up decision are unchanged.
- **Where.** `logs/experiment_log.md` (E6.2). Cause: C7. Data: `results/phase6_random_clifford.csv` and `results/phase6_random_clifford.json`, **not to be
  edited**.
- **Evidence.** Chapter 14 §D.7; `docs/learning_companion/verification/verify_ch14.py`.
- **Status.** Confirmed.
- **Why it helps.** The log is the human-readable record; it should not contradict its own data.
- **Prerequisites / difficulty.** Chapters 10, 14. Difficulty 1.
- **Independent?** Yes. Recount the 13 rows from the CSV yourself.
- **How to verify.** A dated note under E6.2 ("correction found on …"), with the original text left visible; the counts reproduced by your own script.
- **Novelty.** None.

#### C8: the X/Z detector-firing gap

- **What.** `docs/study/phase7.md` attributes part of the gap between X-type and Z-type square detectors (gates only, *p* = 0.001, *d* = 5) to the two extra
  H gates, $4\times2p/3\approx0.0027$, and leaves about 0.001 unexplained. First-order enumeration with the repository's own functions shows two things:
  - the H term is exactly $8p/3$;
  - the compared detectors, $X(4,2)$ and $Z(2,2)$, sit in different positions: neighbouring-CNOT terms 88 vs 72 in units of $p/15$, a difference of
    0.00107.

  For checks in equivalent positions (the *d* = 3 pair; the interior of *d* = 7) the whole first-order gap is the H term.
- **Where.** `docs/study/phase7.md` (detector-rate table and HYPOTHESIS paragraph); `project-state.md` §8 ("only partly explained").
- **Evidence.** Chapter 17 §D.6; `docs/learning_companion/verification/verify_ch17.py` (6 checks on this).
- **Status.** The numbers are confirmed. The *reason* ("more diagonal neighbours of the same type") is **suspected**: the companion's reading, not yet
  decomposed fault by fault.
- **Why it helps.** Closes a HYPOTHESIS in the repository's documentation with evidence, or corrects it.
- **Prerequisites / difficulty.** Chapters 15–17. Difficulty 2 for the wording change, 3 for the fault-by-fault decomposition (EX 17.12).
- **Independent?** Yes. Ideally do EX 17.12 first, so that the wording rests on your own analysis.
- **How to verify.** Your own breakdown reproduces 40/64/88 vs 0/64/72 ($p/15$ units) at *d* = 5 and equal non-H terms in the interior of *d* = 7. The new
  wording states only what your breakdown shows.
- **Novelty.** None (an explanation of a property of this repository's circuits).

#### C9: distance for *d* ≥ 7

- **What.** `docs/study/phase7.md` says "for *d* = 7 our own search was not run". Chapter 16 §D.5 gives a short proof that the distance is *d* for every odd
  *d*: a Z-type logical must meet every column, because each column is equivalent to $\bar X$, an equivalence the repository's tests check.
- **Where.** `docs/study/phase7.md`; `project-state.md` §8 ("Surface-code distance").
- **Evidence.** Chapter 16 Theorem 16.2; `tests/test_surface.py::test_every_row_is_the_same_logical_z_and_every_column_the_same_logical_x`;
  `docs/learning_companion/verification/verify_ch16.py` (brute force for *d* = 3, 5).
- **Status.** Confirmed (DERIVED).
- **Why it helps.** Replaces "not searched" by a proof, labelled DERIVED.
- **Prerequisites / difficulty.** Chapter 16. Difficulty 1 (understanding the proof is the real work).
- **Independent?** Yes. Write the proof in your own words first.
- **How to verify.** A reader can follow your proof without the companion; the brute-force checks for *d* = 3, 5 agree.
- **Novelty.** None (standard argument).

#### C10 and C11: Phase 8 study note

- **What.**
  - **C10:** `docs/study/phase8.md` cites PyMatching, Sparse Blossom and Delfosse–Nickerson as "recalled and to be verified". The companion verified the
    records: Sparse Blossom is *Quantum* 9, 1600 (2025); Delfosse–Nickerson is *Quantum* 5, 595 (2021); no journal version of Higgott's PyMatching paper
    was found.
  - **C11:** the pitfall "Minimum weight is not most likely class… None of ours does that" can be quantified. For *d* = 3 the two decoders coincide for
    every *p* tested. For *d* = 5 they first differ at *p* = 0.0264, with ratios of 1.004 (*p* = 0.1) and 1.012 (*p* = 0.2).
- **Where.** `docs/study/phase8.md`.
- **Evidence.** `../05_reference_material/bibliography.md` (S4, S6); Chapter 18 §D.2; `docs/learning_companion/verification/verify_ch18.py`.
- **Status.** Confirmed.
- **Why it helps.** Correct citations, and a quantitative statement where there was only a qualitative one.
- **Prerequisites / difficulty.** Chapter 18. Difficulty 1 (C10), 2 (C11, if you reproduce the numbers yourself, as EX 18.12 asks).
- **Independent?** Yes.
- **How to verify.** C10: check each record yourself on the publisher's or arXiv's page. C11: your own maximum-likelihood decoder reproduces the numbers.
- **Novelty.** None.

#### C13 and C14: E3.2's stated false-alarm rate and power

- **What.**
  - **C13:** the docstring of `scripts/phase3_calibration.py` and the "False alarm" row of E3.2 in `logs/experiment_log.md` say a correct sampler fails one of the nine
    checks "about 2% of the time". Over the three samplers the rate is about **1.1%**: union bound 1.13% (per sampler $3.5\times10^{-4}$ + $1.6\times10^{-3}$ +
    $1.8\times10^{-3}$), and a simulation of 6,000 complete calibrations with exact binomial counts gives 67/6000 = 1.12% (95% interval 0.88%–1.42%).
  - **C14:** the same docstring and the "Power" row say that at mean z² = 1.27, "mean z² would be about 8 standard deviations above the limit". With
    $\sigma = \sqrt{2/2000} = 0.0316$, 1.27 is 8.5σ above **1.0** but 5.4σ above the **limit 1.1** (4.2σ with the larger spread of an over-dispersed sampler).
- **Where.** `scripts/phase3_calibration.py` (docstring lines on "False alarm" and "Power"); `logs/experiment_log.md`, E3.2 plan table.
- **Evidence.** Chapter 21 §D.7; `docs/learning_companion/verification/verify_ch21.py` (union bound, simulation, power arithmetic; output saved next to it).
- **Status.** Confirmed. Both statements err on the safe side or are only inexact; the verdict CALIBRATED and the conclusion "detection would be essentially certain"
  both stand. **No result or conclusion changes.**
- **Why it helps.** Correct numbers in a pre-registered plan; and C13 is a clean exercise in computing the error rate of a rule you did not design.
- **Prerequisites / difficulty.** Chapter 21 §D.5–D.7. Difficulty 1–2 (2 if you write your own simulation, as EX 21.12 asks).
- **Independent?** **Yes.** Derive the union bound by hand, write your own simulation, and only then compare with the companion's numbers. Note that the docstring
  is part of a pre-registered plan: the fix should *add* a dated correction note rather than rewrite the original wording (ask how the repository wants that done).
- **How to verify.** Your two estimates agree within their uncertainty; the stored counts of `results/phase3_calibration.csv` are untouched.
- **Novelty.** None.
- **Outcome (session 11, 2026-11-26).** At the student's request, dated correction notes were added below the plan in the docstring of `scripts/phase3_calibration.py` and below
  E3.2's plan table in `logs/experiment_log.md`. The original wording is kept, the notes say they were written after the experiment, and the script's code is unchanged (compared
  as parsed code). Done; listed in §8.

#### C15: why plain matching cannot tell DEP from TWIN (optional addition)

- **What.** `docs/noise_models.md` states, correctly, that the Z-type detection events and the logical outcome have the same probabilities in DEP and TWIN ("DERIVED and
  tested"). Chapter 20 Theorem 20.1 gives the mechanism-level reason: Stim represents `DEPOLARIZE1(p)` by three independent mechanisms with $3q_1(1-q_1) = p$, so
  DEP's X-part edges have probability exactly $2p/3$ and plain matching's Z-type graph is identical in both models.
- **Where.** `docs/noise_models.md`, the TWIN paragraph.
- **Evidence.** Chapter 20 §D.4–D.5; `verify_ch20.py` (40 equal Z-type edges; identical predictions on 20,000 shots; E10.3's plain DEP and plain TWIN counts agree,
  smallest Fisher p 0.021 of 18, computed for the companion, not pre-registered).
- **Status.** Confirmed. Nothing in the document is wrong; this is an optional explanation.
- **Why it helps.** Explains *why* the TWIN control is clean for plain matching, not only that it was tested.
- **Prerequisites / difficulty.** Chapter 20. Difficulty 1.
- **Independent?** Yes: write the derivation of (20.2) and the proof in your own words first.
- **How to verify.** A reader can follow the argument; the edge comparison reproduces with your own script.
- **Novelty.** None.

#### C16: the six single faults that fool correlated matching (optional wording)

- **What.** `docs/study/phase10.md`, worked example 3, describes one single fault that flips the observable and that correlated matching misses, then says "Six of the 219 single faults
  do this". Of the six, only that one flips the observable; on the other five correlated matching predicts a flip that did not happen. All six fire both $Z$-type and $X$-type detectors.
- **Where.** `docs/study/phase10.md` (worked example 3).
- **Evidence.** Chapter 24 §D.2 and Example 24.4; `docs/learning_companion/verification/verify_ch24.py` (shapes (1,2,True), (1,2,False), 4 × (2,2,False)).
- **Status.** Confirmed (computed, not predicted). The counts 6 and 4 are right; only "do this" is imprecise.
- **Why it helps.** Shows that the second pass errs in both directions, which matters for any explanation of B2.
- **Prerequisites / difficulty.** Chapter 24. Difficulty 1 (2 if you enumerate the faults yourself, Exercise 24.9).
- **Independent?** Yes: reproduce the six shapes with your own script first.
- **How to verify.** Your enumeration gives the same six faults and directions.
- **Novelty.** None.

### 4.2 Possible software bugs

#### C7: `experiment.summarise` has no tolerance

- **What.** Points are counted as "random" (and therefore checked for Wilson-interval misses) by `0.0 < row["expected"] < 1.0`, with no tolerance. A
  prediction that is mathematically 1 but stored as $0.99999999999999xx$ is counted as random. This produced the wrong summary numbers of E6.2 (C6).
- **Where.** `src/qec/experiment.py`, function `summarise` (the line `random_rows = [row for row in rows if 0.0 < row["expected"] < 1.0]`).
- **Evidence.** Re-read on 2026-11-26 (line unchanged). The effect on E6.2 was reproduced by `docs/learning_companion/verification/verify_ch14.py`: 293 vs
  287 random points. In E7.1 the zero predictions are exactly 0, so it does not arise there (Chapter 17 §D.6).
- **Status.** Confirmed defect, with a confirmed effect on one stored summary and no effect on any verdict found so far. Whether any other experiment's summary
  is affected has **not** been checked: that is part of the task.
- **Why it helps.** Future summaries count misses correctly; the follow-up rule is applied to the right number of points.
- **Prerequisites / difficulty.** Chapter 10 (pass rules, the follow-up rule); Python floats; pytest. Difficulty 1–2.
- **Independent?** **Yes.** This is the recommended first contribution (section 3).
- **How to verify.**
  1. A new test fails before the change and passes after it.
  2. The full `pytest -q` still passes (716 + your new tests).
  3. Re-summarising every saved results CSV in memory, with the old and the new rule, changes only E6.2's random-point count and the numbers derived from it,
     and no verdict.
  4. `python scripts/build_report.py --check` still passes (the report reads stored JSON, which you do not edit).
- **Novelty.** None.

#### C12: `decoders.break_even` default upper bound

- **What.** `break_even(rate, low=1e-6, high=0.5)` raises "no crossing" whenever rate(high) ≤ high. For any one-letter code-capacity decoder, rate(½) = ½
  exactly: every decoder fails on half the patterns (Chapter 18, Theorem 18.1), and at *p* = ½ all patterns are equally likely. So the default always fails
  for bit-flip rates. The repository's own tests pass `high=0.4` or `high=0.9`. The companion's first script fell into this trap.
- **Where.** `src/qec/decoders.py`, `break_even`; callers in `tests/test_decoders.py` (`test_rate_from_counts_and_break_even`,
  `test_break_even_points_are_pinned`).
- **Evidence.** The call sites were re-read on 2026-11-26. The failure was reproduced in session 6 (`docs/learning_companion/verification/verify_ch19.py`,
  comment at the break-even check).
- **Status.** Confirmed: a usability defect, not a wrong result (no reported number depends on it).
- **Why it helps.** Prevents a confusing error for the most common use.
- **Prerequisites / difficulty.** Chapter 2 §D.4 (break-even); the counting argument is in Chapter 18 but can be checked numerically after Volume I with the
  repetition code (whose rate at ½ is also ½). Difficulty 1.
- **Independent?** **Yes.** Two designs are possible: a docstring note only, or a default below ½ together with a clearer error message. Choose one and justify it.
- **How to verify.** A test showing the old trap (or the new message); the existing break-even tests unchanged and passing.
- **Novelty.** None.

### 4.3 Software engineering improvements

#### B7: noise-aware lookup table

- **What.** `StabilizerCode`'s lookup table keeps the first minimum-weight error in listing order ($I<X<Y<Z$, qubit 0 most significant), whatever the noise. This is
  harmless for the repository's codes under depolarizing noise. But a phase-flip code built with the class gets a table of Y corrections and fails on every
  phase flip ($P_L = 0.271$ at $p = 0.1$).
- **Where.** `src/qec/codes.py`, class `StabilizerCode` (lookup-table construction).
- **Evidence.** Chapter 9 §D.1 box; Exercises 8.13, 9.13; `docs/learning_companion/verification/verify_ch09.py`; Volume I completion report §6.
- **Status.** Confirmed limitation; not a bug in any reported result.
- **Why it helps.** Makes the class correct for biased channels and closes a trap for anyone who reuses it.
- **Prerequisites / difficulty.** Chapters 8–9 (Chapter 13 helps). Difficulty 2–3 (you design an interface: e.g. an optional Pauli-channel argument that changes
  the ordering to "most likely first").
- **Independent?** Yes, with review. Keep the default unchanged so that every stored result is reproducible.
- **How to verify.**
  - New tests: the phase-flip code with a Z-biased channel corrects every single phase flip.
  - Existing tests unchanged and passing.
  - `scripts/reproduce_all.py` (quick tier) still agrees.
- **Novelty.** None.

#### R4: Phase 9 helpers written without tests first

- **What.** `project-state.md` §8 records that `threshold.batch_size` and the checkpoint file of `seeded_sweep` were written together with their tests, not
  tests-first (D9.13).
- **Where.** `src/qec/threshold.py` (`batch_size`, `seeded_sweep`, `_sweep`); `tests/` (threshold tests).
- **Evidence.** `project-state.md` §8 ("Not tests-first in Phase 9").
- **Status.** Confirmed (by the repository's own record). Whether the existing tests are weak has **not** been checked.
- **Why it helps.** Independent tests written from the docstrings, without reading the implementation, can find assumptions the original tests share with the code.
- **Prerequisites / difficulty.** Python, pytest, reading docstrings; for checkpointing, file I/O. Difficulty 2.
- **Independent?** Yes. Write your tests from the docstrings alone, then run them.
- **How to verify.** Your tests pass, or you find a discrepancy and report it with a failing test. Optionally, `scripts/mutation_check.py` style: plant a bug and
  confirm that your tests catch it.
- **Novelty.** None.

#### R5: untested plotting code

- **What.** The plotting parts of the experiment scripts and `scripts/phase7_layout_figure.py` are untested (the figures were checked by eye); the experiment scripts
  were only smoke-tested by hand.
- **Where.** `scripts/` (plot functions), `src/qec/plotting.py`, `scripts/phase7_layout_figure.py`.
- **Evidence.** `project-state.md` §8 ("Untested code").
- **Status.** Confirmed (by the repository's own record).
- **Why it helps.** A figure that silently plots the wrong column would not be caught today.
- **Prerequisites / difficulty.** matplotlib basics; pytest with a temporary folder. Difficulty 2.
- **Independent?** Yes.
- **How to verify.** Tests that build each figure into a temporary folder from the saved CSV and check what was plotted (for example, the data of the plotted lines)
  against the CSV, without comparing images.
- **Novelty.** None.

#### R13: demo notebooks without their generator

- **What.** `notebooks/demo_mvp.ipynb` and `notebooks/demo_surface_code.ipynb` were generated once by a throwaway script that is not in the repository; they must be
  edited by hand. `tests/test_notebook.py` re-runs them.
- **Where.** `notebooks/`; `tests/test_notebook.py`.
- **Evidence.** `project-state.md` §8 ("Demo notebooks").
- **Status.** Confirmed (by the repository's own record).
- **Why it helps.** Reproducible artefacts should have reproducible sources (e.g. a script, or notebooks kept as plain text).
- **Prerequisites / difficulty.** Jupyter basics. Difficulty 2.
- **Independent?** Yes.
- **How to verify.** Regenerating the notebooks from your source gives the same cells; `tests/test_notebook.py` passes.
- **Novelty.** None.

### 4.4 Scientific verification and reproducibility

#### R6: X-basis single-error tests

- **What.** The single-error tests and E7.1 use the Z-basis circuit only. The X basis has counts, zero-event and error-analysis tests, but no single-error
  tests.
- **Where.** `tests/test_surface.py` (part E); `scripts/phase7_detection_rates.py`.
- **Evidence.** `project-state.md` §8 ("Single-error tests and E7.1 use the Z-basis circuit"); Chapter 17 §D.2 checked the X basis's detector formula against Stim
  (`verify_ch17.py`), but that check is not in the repository's tests.
- **Status.** Confirmed gap.
- **Why it helps.** The X basis is used throughout Phases 9–10 (and fails more often, B1).
- **Prerequisites / difficulty.** Chapters 15–17. Difficulty 2 (predict each X-basis single-error pattern by hand first).
- **Independent?** Yes.
- **How to verify.** New tests with hand-predicted detection events, written before running them, pass.
- **Novelty.** None.

#### R7: a Stim-independent check of detection probabilities

- **What.** `surface.detection_probabilities` uses Stim to propagate each single fault, and its check against Stim's own error analysis compares two parts of Stim.
  An independent propagation (your own Pauli-frame code, Chapter 14 §D.6) would make the E7.1 predictions for the gate and all-noise arms independent of Stim's
  circuit semantics.
- **Where.** `src/qec/surface.py` (`detection_probabilities`, `with_fault`, `run_once`); `tests/test_surface.py` part F; E7.1.
- **Evidence.** `project-state.md` §8 ("`surface.detection_probabilities` uses Stim…"); E7.1 caveat 2 in `logs/experiment_log.md`.
- **Status.** Confirmed gap.
- **Why it helps.** Removes the only non-independent link in E7.1's predictions.
- **Prerequisites / difficulty.** Chapters 14–15, 17; parsing a flattened Stim circuit. Difficulty 3.
- **Independent?** Yes (EX 14.12 is the warm-up).
- **How to verify.** Your probabilities equal `surface.detection_probabilities` to $10^{-12}$ for every detector of E7.1's 20 circuits, and your code imports no Stim
  simulation routine (reading the circuit text is allowed).
- **Novelty.** None.

#### R8: E6.1 is not independent of the decoder

- **What.** The Stim runs in Phase 6 use the repository's lookup table, so E6.1 tests the sampler, not the decoder.
- **Where.** `scripts/phase6_stim_codes.py`; `logs/experiment_log.md` (E6.1).
- **Evidence.** `project-state.md` §8 ("Stim runs in Phase 6 use our lookup table").
- **Status.** Confirmed (by the repository's own record).
- **Why it helps.** Mainly a documentation point: readers should not count E6.1 as a decoder check. An independent decoder for those codes would make it one.
- **Prerequisites / difficulty.** Chapters 13–14. Difficulty 2.
- **Independent?** Yes.
- **How to verify.** Either a clear sentence in the study note, or an independent decoder that gives identical verdicts on E6.1's shots.
- **Novelty.** None.

#### R10: Sinter half of E9.3 not regenerable

- **What.** Sinter's part of the Phase 9 sweep cannot be regenerated shot for shot (`sinter.collect` has no seed argument).
- **Where.** `scripts/phase9_threshold.py`; `results/phase9_threshold_sinter_raw.csv`.
- **Evidence.** `REPORT.md` §6; `project-state.md` §8.
- **Status.** Confirmed limitation; possibly unfixable with Sinter's interface.
- **Why it helps.** Knowing which results are exactly reproducible matters for any re-analysis.
- **Prerequisites / difficulty.** Volume III (Chapters 21–23). Difficulty 2 (documentation) to 3 (an alternative seeded path).
- **Independent?** Guided.
- **How to verify.** A documented statement of exactly which numbers are reproducible, checked by `scripts/reproduce_all.py`.
- **Novelty.** None.

#### B5: independent check of the pipeline at *d* ≥ 5

- **What.** Beyond *d* = 3 (exact bounds, E9.1), the decoding pipeline under circuit noise is checked only by two samplers with the same decoder.
- **Where.** `src/qec/decoders.py` (`stim_matching`, `count_stim_failures`, `failure_bounds`); `scripts/phase9_threshold.py`.
- **Evidence.** `REPORT.md` §6 ("checked against exact bounds at distance 3 only").
- **Status.** Unresolved.
- **Why it helps.** The Phase 9 crossings rest on this pipeline at *d* = 5–11.
- **Prerequisites / difficulty.** Volume III (Chapter 21). Difficulty 4 (exact bounds grow combinatorially; partial bounds or an independent decoder are the realistic routes).
- **Independent?** Guided.
- **How to verify.** Defined by the method chosen, e.g. sampled failures lying between partial exact bounds at *d* = 5 for low *p*.
- **Novelty.** None.

#### B6: full reproduction tier

- **What.** The full tier of `scripts/reproduce_all.py` (about 3–3.5 hours) has never been run end to end. The float tolerance of its judge (relative $10^{-6}$)
  was chosen after the first reproduction (D11.15).
- **Where.** `scripts/reproduce_all.py`, `src/qec/reproduce.py`.
- **Evidence.** `REPORT.md` §6; `project-state.md` §8; `logs/decisions.md` D11.15.
- **Status.** Unresolved.
- **Why it helps.** The first independent end-to-end reproduction would be a genuine contribution to the repository's credibility.
- **Prerequisites / difficulty.** Volume III for interpreting the output; running it needs only patience. Difficulty 2 (time: hours of machine time).
- **Independent?** Yes. Record the machine, versions and the full output honestly, and judge with the rules as written.
- **How to verify.** A learning-log entry with the real report, every "UNEXPECTED DIFFERENCE" investigated and explained.
- **Novelty.** None.

#### R14: sampler calibration at small rates and large counts

- **What.** E3.2 calibrated three samplers at moderate rates (0.028–0.2) and $2\times10^4$–$10^5$ shots. Its own log says it does not directly test the very small rates
  and $2\times10^7$-shot counts of E1.1. A calibration at, say, $q \approx 10^{-4}$ with $10^6$–$10^7$ shots per repeat would close that gap.
- **Where.** `scripts/phase3_calibration.py` (as a model); a new script outside the existing ones.
- **Evidence.** `logs/experiment_log.md` E3.2 (limits); Chapter 21 §D.7.
- **Status.** Confirmed gap (by the repository's own record).
- **Why it helps.** Tests the binomial assumption (Chapter 21 §D.1) where the project's later experiments actually operate.
- **Prerequisites / difficulty.** Chapter 21, especially §D.7 and §D.9. Difficulty 2–3 (the design and its false-alarm rate are the work; the compute is small for the
  NumPy samplers).
- **Independent?** **Yes.** Pre-register the rule with its false-alarm rate and power computed (EX 21.12) before running.
- **How to verify.** Your plan is committed before the run; the verdict follows the plan; existing results are untouched.
- **Novelty.** None.

#### R2: bootstrap calibration for the correlated decoder

- **What.** The bootstrap calibration of the crossing estimator (E9.4) was done for plain matching and not repeated for correlated matching.
- **Where.** `scripts/phase9_bootstrap_calibration.py`; Phase 10 scripts.
- **Evidence.** `REPORT.md` §6; `project-state.md` §8.
- **Status.** Confirmed gap.
- **Why it helps.** Phase 10's crossing intervals would rest on a calibrated estimator.
- **Prerequisites / difficulty.** Volume III (Chapters 22, 24). Difficulty 3.
- **Independent?** Guided.
- **How to verify.** A pre-registered calibration run, with a coverage result and its interval.
- **Novelty.** None.

### 4.5 Independent implementation opportunities (with an open question attached)

#### B8 and R11: union-find variants and speed

- **What.**
  - **B8:** the repository's union-find fails on 21 weight-2 X errors at *d* = 3 (against 18 for minimum weight) and on 473 weight-3 errors at *d* = 5 (against
    292). It has two simplifications: all odd clusters grow at once, and each cluster is peeled from the first boundary edge in qubit order. Which one costs the
    accuracy? The hand trace of Chapter 19 §D.5 points at the peeling root. The three extra *d* = 3 failures are exactly the weight-2 patterns with syndrome *A, C, D*.
  - **R11:** the decoder's speed was never measured (it is plain Python and caches by syndrome).
- **Where.** `src/qec/decoders.py`, class `UnionFindDecoder` (`_decode_one`); `logs/decisions.md` D8.4 (a first version with another peeling rule gave different
  numbers).
- **Evidence.** `docs/learning_companion/verification/verify_ch19.py`; Chapter 19 §D.5 and Exercise 19.12; `project-state.md` §8.
- **Status.** B8 unresolved; R11 a confirmed gap.
- **Why it helps.** Explains a measured 1.17× (*d* = 3) to 1.56× (*d* = 5) loss in E8.1, and could lead to a better union-find in the repository.
- **Prerequisites / difficulty.** Chapters 18–19. Difficulty 3 (B8), 2–3 (R11; timing must be done carefully and reported with its machine).
- **Independent?** **Yes.** Work on a copy outside `src/` first; propose a change only with tests and exact failing counts.
- **How to verify.** For each variant: valid corrections on all 16 / 4,096 syndromes; exact `decoders.failing_counts` for both letters at *d* = 3, 5; a clear statement of
  which change moves the counts towards 18 / 292. For R11: timings with the method, machine and repeat count stated.
- **Novelty.** None (union-find decoding is published; this is about this implementation).

#### B9: ML versus minimum weight at *d* = 3

- **What.** For the *d* = 3 surface code under bit flips, is the maximum-likelihood (most likely class) decoder exactly the minimum-weight decoder for *every*
  $p<\frac12$? It was checked on a grid of 99 values only. (At *d* = 5 they first differ at *p* = 0.0264.)
- **Where.** `src/qec/decoders.py` (`class_weights`, `LookupDecoder`); Chapter 18 §D.2.
- **Evidence.** `docs/learning_companion/verification/verify_ch18.py`.
- **Status.** Unresolved.
- **Why it helps.** A small, self-contained mathematical result about the repository's reference decoder.
- **Prerequisites / difficulty.** Chapter 18. Difficulty 3: compare, syndrome by syndrome, two polynomials in $x = p/(1-p)$ on $(0,1)$.
- **Independent?** Yes.
- **How to verify.** A written proof that a reader can check, consistent with the enumerated class weights for all 16 syndromes; or a counterexample at some *p*.
- **Novelty.** None expected (elementary property of one small code).

### 4.6 Experimental extensions (Volume III material)

#### R1: crossings of the correlated decoder

- **What.** With correlated matching, the per-shot curves cross above Phase 9's windows at 5 of 6 pairs, so the pre-set rule gave "no estimate" (D10.13). A proper
  estimate needs its own pilot and pre-registered windows.
- **Where.** `scripts/phase10_pilot.py`, `scripts/phase10_compare.py`; `src/qec/threshold.py` (`pair_crossing`).
- **Evidence.** `logs/decisions.md` D10.13; `REPORT.md` §4.4 and §6.
- **Status.** Confirmed gap.
- **Why it helps.** Completes Phase 10's comparison at the level of crossings.
- **Prerequisites / difficulty.** Volume III (Chapters 22–25). Difficulty 4 (planning plus compute; costs in `project-state.md` §7).
- **Independent?** Guided.
- **How to verify.** A plan committed before the run; results judged by it; intervals reported with the estimator's limitations.
- **Novelty.** None claimed: correlated matching's advantage is expected (PyMatching's documentation), and A5 must be checked first.

#### R3: replicating and extending Phase 10

- **What.** Phase 10's main run used one seed with no replication. DEP and TWIN were run only in the Z basis and up to *d* = 7.
- **Where.** Phase 10 scripts; `docs/experiment_plan.md`.
- **Evidence.** `project-state.md` §8 ("Phase 10: one run with one seed…").
- **Status.** Confirmed gap.
- **Why it helps.** Replication is the cheapest strengthening of a result.
- **Prerequisites / difficulty.** Volume III. Difficulty 4.
- **Independent?** Guided.
- **How to verify.** A pre-registered replication whose agreement rule is written before the run.
- **Novelty.** None.

#### B4: rounds dependence of the crossings

- **What.** The Phase 9 crossings were measured only with rounds = *d*. Do they move with the number of rounds?
- **Where.** `src/qec/threshold.py`, `scripts/phase9_threshold.py`.
- **Evidence.** `project-state.md` §7 ("How the crossings depend on the number of rounds"); `REPORT.md` §6.
- **Status.** Unresolved.
- **Why it helps.** Per-shot and per-round rates differ (Phase 9); the dependence on rounds is a basic property of the experiment.
- **Prerequisites / difficulty.** Volume III (Chapters 20–23). Difficulty 4.
- **Independent?** Guided (pre-registration review recommended).
- **How to verify.** A plan with fixed windows and pass rules written before the run; results reported against it.
- **Novelty.** None.

#### R9: a threshold estimate

- **What.** Phase 9 claims no threshold value. Distances up to 11 do not settle the crossing (per shot and per round still differ by 0.0025), and the scaling fit does
  not fit (D9.16).
- **Where.** `src/qec/threshold.py`; `scripts/phase9_threshold.py`.
- **Evidence.** `REPORT.md` §4.3 and §6; `logs/decisions.md` D9.16.
- **Status.** Unresolved.
- **Why it helps.** It is the open headline question of Phase 9.
- **Prerequisites / difficulty.** Volume III, plus considerable compute. Difficulty 5.
- **Independent?** Not now.
- **How to verify.** Only with an estimator chosen *before* seeing new data (D9.16 explains why).
- **Novelty.** None (thresholds of this model are studied in the literature; see A1).

### 4.7 Potential research questions

#### B1: X basis versus Z basis

- **What.** The X-basis experiment fails more often (13% more failures at *d* = 3, E9.1) and crosses at lower *p* than the Z basis. The repository's HYPOTHESIS is the
  extra H gates. The companion found (C8) that each X-type detector gets exactly $8p/3$ from them at first order, which makes a controlled test possible: remove only
  that noise and see whether the gap closes.
- **Where.** Phase 9 results; `src/qec/surface.py` (circuits).
- **Evidence.** `project-state.md` §8; Chapter 17 §D.6.
- **Status.** Unresolved (HYPOTHESIS).
- **Why it helps.** It is an unexplained asymmetry in the repository's main experiment.
- **Prerequisites / difficulty.** Volume III. Difficulty 4.
- **Independent?** Guided.
- **How to verify.** A pre-registered prediction ("removing the H-gate noise reduces the X/Z failure ratio at *d* = 3 to within …") that the experiment can falsify.
- **Novelty.** None claimed; likely known in the literature (check first).

#### B2: single faults that fool correlated matching

- **What.** Why does PyMatching's correlated decoder fail on 6 single faults at *d* = 3? The repository's explanation is a HYPOTHESIS (D10.12), read from the returned
  edges, not from PyMatching's source.
- **Where.** `decoders.stim_matching(correlated=True)`; Phase 10 E10.4.
- **Evidence.** `logs/decisions.md` D10.12; `REPORT.md` §4.4.
- **Status.** Unresolved (HYPOTHESIS).
- **Why it helps.** Explains a qualitative weakness of the decoder the project recommends.
- **Prerequisites / difficulty.** Volume III (Chapters 24–25); reading PyMatching's documentation and source. Difficulty 4.
- **Independent?** Guided.
- **How to verify.** An explanation that predicts *which* single faults fail, checked against the exact enumeration.
- **Novelty.** None claimed.

#### B3: growth of the correlated gain R

- **What.** How fast does the gain *R* grow with *d*, and is ln *R* roughly linear in *d*?
- **Where.** Phase 10 results.
- **Evidence.** Project explanation §4.2; `project-state.md` §7.
- **Status.** Unresolved (HYPOTHESIS).
- **Why it helps.** It is the natural next question after Phase 10.
- **Prerequisites / difficulty.** Volume III; large compute for *d* > 11. Difficulty 5.
- **Independent?** Not now.
- **How to verify.** A derivation or a pre-registered extrapolation test.
- **Novelty.** Must not be claimed before A5.

#### R12: a control for gate noise

- **What.** Phase 10 shows the *cause* of correlated matching's gain (the X/Z link) only for data-qubit noise, through the TWIN control. No twin model exists for gate noise.
- **Where.** `surface.uncorrelated_twin` (refuses `DEPOLARIZE2`); `docs/experiment_plan.md`.
- **Evidence.** `REPORT.md` §6; `project-state.md` §8.
- **Status.** Confirmed gap.
- **Why it helps.** It would extend the causal claim to the full noise model.
- **Prerequisites / difficulty.** Volume III plus Chapter 7 §D.6 (two-qubit channels). Difficulty 5 (designing a fair twin for two-qubit noise is itself a research
  question).
- **Independent?** Not now.
- **How to verify.** A twin construction that provably keeps the single-qubit marginals, followed by a pre-registered comparison.
- **Novelty.** Not claimed.

### 4.8 Literature checks behind repository claims

#### A1–A5: literature behind repository claims

- **What.**
  - **A1:** "circuit-level thresholds around 1%".
  - **A2 / AUD-8:** recalled thresholds of about 10%, 3% and 0.5–1% in `docs/noise_models.md`.
  - **A3:** the scaling-fit form attributed to Wang, Harrington and Preskill.
  - **A4:** what Fowler 2013 describes, and whether PyMatching's `enable_correlations` implements it.
  - **A5:** whether Phase 10's effects are published.
- **Where.** `PLAN.md`, `REPORT.md` §4.3, §8; `docs/noise_models.md`; Phase 9–10 study notes.
- **Evidence.** `../05_reference_material/open_questions.md` §A; `project-state.md` §8 ("UNVERIFIED numbers").
- **Status.** Unresolved.
- **Why it helps.** These are the repository's remaining recalled scientific claims; A5 guards against unearned novelty claims.
- **Prerequisites / difficulty.** Volume III for A1–A3 and A5; Chapter 24 for A4. Difficulty 2–3 each (reading primary sources carefully, noting the noise model and
  decoder each number assumes).
- **Independent?** Yes.
- **How to verify.** For each claim: the exact source, page or section, and the conditions under which the number holds, recorded in the bibliography and, with your
  permission, in the repository document.
- **Novelty.** None.

---

## 5. Detailed entries: items that improve only the textbook

These change the learning companion, not the repository. They are useful, but they are **not** contributions to the scientific project.

#### D10: Volume I PDF defects

- **What.** In the Volume I PDF, lists written directly under a line of text are merged into the paragraph (12 places), and "How to use this volume" is numbered 1, like Chapter 1.
- **Where.** `docs/learning_companion/build/volume1/build_volume1.py`.
- **Evidence.** Found while building Volume II; `docs/learning_companion/build/README.md` (section "Found in Volume I's PDF").
- **Status.** **Done (session 15)**: ported to the Volume I build, PDF rebuilt and checked (41 lists, not 12).
- **Why it helps.** Readability of the printed Volume I.
- **Prerequisites / difficulty.** Python; the Volume II build shows the fix. Difficulty 1.
- **Independent?** Yes (a good warm-up in reading someone else's build script).
- **How to verify.** Rebuild; `check_volume1_pdf.py` passes; the 12 lists show as lists; the front matter shows roman numerals.
- **Novelty.** None.

#### A7, A9, A11–A17: citation details and content claims

- **What.**
  - **A7, A9:** Nielsen & Chuang subsection numbers.
  - **A11:** the Knill–Laflamme journal-reference discrepancy.
  - **A17** (session 12): Chapters 26–27's recalled claims (reproduce/replicate terminology across fields; mutation testing and plan design as standard practice).
  - **A16** (session 11): Chapters 22–24's recalled claims (finite-size correction terms, PyMatching's two-pass procedure, other threshold proofs, the journal version of Wang–Harrington–Preskill).
  - **A15** (session 10): Chapter 20 §D.6's recalled list of unmodelled noise; Brown–Cai–DasGupta on coverage; Fowler et al. and Dennis et al. on noise models.
  - **A12–A14:** content claims behind verified citations (Peres 1985, the Bonferroni attribution, Dennis et al., Tomita–Svore, Bombín–Martin-Delgado,
    Freedman–Meyer, the blossom running time, Sparse Blossom's speed, Delfosse–Nickerson's complexity, Bravyi–Suchara–Vargo).
- **Where.** Chapter §K sections; `../05_reference_material/bibliography.md`.
- **Evidence.** `../05_reference_material/open_questions.md` §A.
- **Status.** Unresolved.
- **Why it helps.** Accuracy of the textbook's references; good practice in reading primary sources.
- **Prerequisites / difficulty.** The relevant chapter. Difficulty 1–2 each.
- **Independent?** Yes.
- **How to verify.** The page or section of the source, quoted in the bibliography entry.
- **Novelty.** None.

#### D2–D5: notation and numbering

- **What.**
  - **D2:** chapter references in the audit and project explanation depend on the syllabus.
  - **D3:** the QFF mapping was judged from headings.
  - **D4:** $p_L$ vs $P_L$; 1-based classical bits in Chapter 2.
  - **D5:** syllabus numbering vs D.k labels.
- **Where.** Companion files named in `../05_reference_material/open_questions.md` §D.
- **Evidence.** Same.
- **Status.** Watch items.
- **Why it helps.** Consistency at final integration.
- **Prerequisites / difficulty.** None. Difficulty 1.
- **Independent?** Yes.
- **How to verify.** `docs/learning_companion/verification/qc_volume1.py` and `qc_volume2.py` still report no hard problems.
- **Novelty.** None.

#### T1–T5: other textbook-only items

Every field of the other entries is given here in table form (Status = evidence type; "—" = not applicable).

| ID | What | Where | Evidence | Status | Why it helps | Prerequisites / difficulty | Independent? | How to verify | Novelty |
|---|---|---|---|---|---|---|---|---|---|
| T1 | 9 of 38 Volume II code blocks print at ≤ 6 pt (long lines in "Visual summary" blocks and the decoding-graph diagram); the sources could be reflowed | Chapters 11–19, section F; Chapter 18 §D.4 | `docs/learning_companion/build/README.md` (Volume II result) | Confirmed | Legibility in print | Markdown; 1 | Yes | Rebuild; the block sizes chosen by the build rise above 6 pt; `check_volume2_pdf.py` passes | None |
| T2 | 33 forward references from Volume II to Chapters 20–26 are pending | Volume II chapters | Volume II completion report §4 | **Resolved** (session 12: Volume III delivers all 56 forward references from Volumes I–II; Volume III report §4) | The references resolve only when Volume III exists | Volume III; — | — (authoring task) | A Volume III QC script resolves them all | None |
| T3 | "Concatenation gives a threshold" is labelled ESTABLISHED without a citation | Volume I, Chapter 9 | Volume I completion report §7 | Confirmed | An ESTABLISHED label should name a verified source | Chapter 22 (Volume III); 1 | Yes | A verified reference added, with its record checked | None |
| T4 | Two linear-algebra facts used without proof (trace of a projector = dimension; orthogonality of syndrome "rooms") could become ⭑ boxes | Chapter 8, (8.2); Chapter 9 §D.6 | Volume I completion report §7 | Partly addressed (session 15: the trace and its projector fact explained in Chapter 8 §D.1; the orthogonality fact remains) | Closes the only prerequisite gaps found in Volume I | First-year linear algebra; 2 | Yes | The proof in the box, checked numerically in a verify script | None |
| T5 | No human expert has reviewed any of the three volumes; all three reviews are self-reviews | The three completion reports | Volume I report §8; Volume II report §8; Volume III report §8 | Confirmed | Independent review is the main missing safeguard against reasoning errors | QEC background (reviewer); — | — (needs another person) | A review report; or your own list of anything unclear while studying | None |

---

## 6. Independent implementation exercises already in the textbook

Every chapter ends with a "substantial independent exercise" with acceptance criteria fixed in advance (decision L12: no model solution is given). They train
exactly the skills that the contributions above need. Most improve only your own understanding (**Textbook/learning**). Those marked **→ Repo** can become
repository contributions once done well, because they provide an *independent* check of something the repository currently checks only against itself.

| EX | Task | Links to | Value |
|---|---|---|---|
| 1.13 | Your own interval checker | `src/qec/stats.py` | Learning (→ Repo: an independent test of `stats.wilson_interval`) |
| 2.11 | Your own repetition-code experiment | E1.1, `scripts/phase1_classical_mc.py` | **→ Repo** (independent cross-check of E1.1; the reserved first-contribution slot) |
| 3.11 | Your own GF(2) toolkit | `src/qec/gf2.py` | Learning |
| 4.11 | Hamming(15,11) | `src/qec/classical.py` | Learning |
| 5.9 | A three-qubit measurement experiment | `src/qec/statevector.py` | Learning |
| 6.17 | Your own Pauli algebra, tested against the repository | `src/qec/pauli.py` | Learning (→ Repo: property tests) |
| 7.15 | DEP versus TWIN on one qubit | `surface.uncorrelated_twin`, Phase 10 | Learning; prepares R12 |
| 8.14 | Your own three-qubit code | `codes.StabilizerCode` | Learning; prepares B7 |
| 9.15 | The separate decoder, yourself | Chapter 9 §D.7; C3 | Learning (supports C3) |
| 10.14 | Your own pre-registered mini-experiment (biased Shor code) | Chapter 10; B7 | Learning; prepares B7 and Volume III |
| 11.14 | Your own stabilizer toolkit in letters | `src/qec/stabilizer.py` | Learning |
| 12.14 | Your own logical-operator finder | `stabilizer.logical_operators` | Learning (→ Repo: independent test) |
| 13.13 | The [[15,7,3]] quantum Hamming code | `stabilizer.css_*` | Learning |
| 14.12 | Your own frame sampler | Stim; R7 | **→ Repo** via R7 |
| 15.12 | Your own detector circuit (repetition code) | Stim; Chapter 17 | Learning |
| 16.13 | Your own bad CNOT schedule | A10, C2 | Learning (supports C2) |
| 17.12 | The X/Z gap, independently | C8 | **→ Repo** via C8 |
| 18.12 | How much does optimal decoding buy? | C11, B9 | **→ Repo** via C11 |
| 19.12 | Which part of union-find costs accuracy? | B8 | **→ Repo** via B8 |
| 20.12 | DEP vs TWIN for plain matching, pre-registered | Theorem 20.1, C15 | Learning (supports C15) |
| 21.12 | Your own false-alarm and power calculation | E3.2; C13, C14, R14 | **→ Repo** via R14 (C13–C14 applied) |
| 22.12 | A crossing estimator of your own, calibrated | `threshold.pair_crossing`, E9.4 | Learning (→ Repo: an independent estimator for B4 or R1) |
| 23.11 | A referee report on E9.3 | E9.3; B1, B4, B5 | Learning; prepares B4 |
| 24.11 | A paired comparison of your own (with a TWIN arm) | `decoders.count_paired_failures`; B8 | Learning (→ Repo with B8: union-find vs MWPM on the same shots) |
| 25.11 | A plan for R1 (correlated crossings with a new pilot) | R1, D10.13 | **→ Repo** via R1 (a plan first, committed before code) |
| 26.10 | A planted bug of your own | `scripts/mutation_check.py`; C7 | Learning (→ Repo: a new planted bug plus the test that catches it) |
| 27.10 | Your own complete plan for B1, B4, R1, R3 or R14 | Chapter 27 §D.1–D.6 | **→ Repo** via the chosen item |

---

## 7. To revisit when the full roadmap is written after Volume III

| Item(s) | What to revisit | Why after Volume III |
|---|---|---|
| A1–A5, AUD-8 | Do the literature checks and rewrite the threshold statements | Chapters 20–25 cover thresholds, fits and correlated matching |
| B1, B2, B3, B4, B5, B6 | Re-rank, write pre-registered plans for at most one or two | Needs Monte Carlo statistics and threshold methodology (Chapters 21–23) |
| R1, R2, R3, R9, R10, R12 | Decide which experimental extension is feasible with available compute | Costs and estimators are Volume III material; `project-state.md` §7 gives costs |
| R4–R8, R13 | Re-check against the Phase 9–11 code you will then have read | Chapter 26 (reproducibility, testing) |
| C7, C12, B7, B8 | Record outcomes if you have done them; promote finished ones to "done" | Your own progress |
| Shortlist (section 3) | Re-rank the advanced list with Volume III knowledge; add Volume III's own substantial exercises (listed in §6 since session 12) | **Done (session 16):** [INDEPENDENT_CONTRIBUTION_ROADMAP.md](INDEPENDENT_CONTRIBUTION_ROADMAP.md) |
| T2, T3 | T2 resolved (session 12). T3: add the missing threshold citation | Chapter 22 §K now holds the threshold-theorem references; Chapter 9's sentence still cites none |

---

## 8. Closed items (listed so that nothing is omitted)

| ID | Item | How it was closed |
|---|---|---|
| A6 | Journal references for Wilson, Clopper–Pearson, Brown–Cai–DasGupta, Hamming, Shannon | Verified against publisher/library records (session 3) |
| A8 | Stim authorship remark | Verified; remark rewritten (session 3) |
| A10 | CNOT order and fault distance | `investigate_a10_cnot_order.py`, 82 checks (session 3); repository-documentation follow-up is C2 |
| D1 | No LaTeX engine | Tectonic installed with permission; Volume I PDF built (2026-11-25) |
| D6 | External-review corrections to Chapters 2 and 5 | Applied (session 2) |
| D7 | Volume II PDF | Built and checked (session 7) |
| D8 | Steane joint vs separate decoding | Explained by equal coset weight enumerators (`investigate_d8_steane_decoders.py`, session 4b); follow-up in C4 |
| D9 | 482 overfull warnings | Smoke-test artefact; 1 remains after build fixes (session 7); residual cosmetic item is T1 |
| AUD-5 | Test timing differences | Not an issue ("none needed" in the audit) |
| AUD-6 | `CLAUDE.md` study mode vs the master prompt's authoring mode | Resolved by decision L6 (both are the student's; the master prompt governs authoring) |
| C13, C14 | E3.2's stated false-alarm rate and power remark | Dated correction notes added after the experiment, at the student's request (session 11); original plan wording kept |

---

## 9. Sources and completeness check

**Sources read for this document (2026-11-26):**
- `../05_reference_material/open_questions.md` (all of A, B, C, D);
- `../00_project_explained/01_repository_audit.md` §5;
- `../01_volume_foundations/VOLUME_I_COMPLETION_REPORT.md` §6–§7;
- `../02_volume_advanced_qec/VOLUME_II_COMPLETION_REPORT.md` §6–§7;
- `../PROGRESS.md`;
- `../build/README.md`;
- `REPORT.md` §6;
- `project-state.md` §7–§8;
- `logs/decisions.md` (D8.4, D9.13, D9.16, D10.12, D10.13, D11.15);
- the learning log's companion entries;
- the substantial exercises of Chapters 1–19.

**Re-checked today** rather than copied:
- the four stale lines of `project-state.md` (AUD-1 to AUD-4) and the `README.md` sentence (AUD-7);
- the condition in `experiment.summarise` (C7);
- the signature of `decoders.break_even` and its call sites in the tests (C12).

**Completeness check.**

| Source list | Identifiers | Where in this document |
|---|---|---|
| Open questions §A | A1–A17 | A1–A5 §4.8; A6, A8, A10 §8; A7, A9, A11–A17 §5 |
| Open questions §B | B1–B9 | §4.4 (B5, B6), §4.3 (B7), §4.5 (B8, B9), §4.6 (B4), §4.7 (B1–B3) |
| Open questions §C | C1–C16 | §4.1 (C1–C6, C8–C11, C13–C16; C13–C14 done, also §8), §4.2 (C7, C12) |
| Open questions §D | D1–D10 | D1, D6–D9 §8; D2–D5, D10 §5 |
| Audit §5 | rows 1–8 | AUD-1–4, AUD-7 §4.1; AUD-8 §4.8; AUD-5, AUD-6 §8 |
| `REPORT.md` §6, `project-state.md` §7–8, decisions, experiment log | (no identifiers) | R1–R14 (new): §4.3–§4.7; items already covered by B or C identifiers are referenced there, not duplicated |
| Volume I report §7 extras | (no identifiers) | T3, T4 (new), §5 |
| Volume II report / build | (no identifiers) | T1, T2, T5 (new), §5 |

**Mapping of repository-recorded items to identifiers.**

| Record | Identifier |
|---|---|
| "X basis fails more often" | B1 |
| "rounds dependence" | B4 |
| "R beyond *d* = 11" | B3 |
| "full tier not run", D11.15 tolerance | B6 |
| "decoder pipeline at *d* = 3 only" | B5 |
| "correlated crossings" (D10.13) | R1 |
| "bootstrap not repeated" | R2 |
| "one seed; DEP/TWIN coverage" | R3 |
| "not tests-first" (D9.13) | R4 |
| "untested plotting" | R5 |
| "Z basis only" | R6 |
| "two parts of Stim" | R7 |
| "E6.1 uses our lookup table" | R8 |
| "no threshold value" | R9 |
| "Sinter half not regenerable" | R10 |
| "union-find speed not measured" | R11 |
| "cause shown for data noise only" | R12 |
| "notebook generator not in the repo" | R13 |
| "CNOT order recalled" | C2 |
| "X-type squares partly explained" | C8 |
| "*d* = 7 distance by Stim only" | C9 |
| "full Pauli lookup tie-breaks by listing order" | B7 (same mechanism) and Chapter 18 §D.5 |
| "union-find simple version" | B8 |
| Recorded weaknesses with no action possible or needed: "Phases 0–6 and 8 are code capacity", "intervals are statistical only", "the report's prose is not tested", "`scratch/` contents" | scope statements, not opportunities; listed here so they are not lost |

*Numbering:* R1–R13 are all used; R13 (demo notebooks) sits in §4.3 with the other engineering items, so the R numbers are not in section order.
