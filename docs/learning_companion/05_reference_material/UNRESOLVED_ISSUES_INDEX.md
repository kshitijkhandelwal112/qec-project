# Unresolved issues: one index

*Version 1, 2026-11-26 (integration session 14). Compiled by Claude (Opus 5.5) from
[open_questions.md](open_questions.md) and
[../04_contribution_roadmap/CONSOLIDATED_OPPORTUNITIES.md](../04_contribution_roadmap/CONSOLIDATED_OPPORTUNITIES.md)
(version 1.3), plus the integration findings D11–D17 (sessions 14–15). It is an **index**: every item keeps its existing
identifier, and the full description, evidence and verification method stay where they were. Nothing listed here has
been applied to `src/`, `tests/`, `scripts/`, `results/`, the study notes or the logs.*

**Identifier families** (unchanged): A = check in the literature; B = open question about the repository; C =
documentation or code proposal; D = companion-internal; AUD = row of the repository audit's stale-statement table; R =
recorded by the repository about itself; T = textbook-only; EX = a chapter's substantial independent exercise.

**Where the details are.**
[OQ §A](open_questions.md#a-items-you-the-student-should-verify-yourself) ·
[OQ §B](open_questions.md#b-questions-about-the-repository-that-the-companion-could-not-settle) ·
[OQ §C](open_questions.md#c-documentation-issues-found-proposed-fixes-not-applied) ·
[OQ §D](open_questions.md#d-companion-internal-issues) ·
[CO §3 shortlist](../04_contribution_roadmap/CONSOLIDATED_OPPORTUNITIES.md#3-ranked-shortlist-and-recommended-first-contribution) ·
[CO §4 repository items](../04_contribution_roadmap/CONSOLIDATED_OPPORTUNITIES.md#4-detailed-entries-items-that-would-improve-the-repository) ·
[CO §5 textbook items](../04_contribution_roadmap/CONSOLIDATED_OPPORTUNITIES.md#5-detailed-entries-items-that-improve-only-the-textbook) ·
[CO §6 exercises](../04_contribution_roadmap/CONSOLIDATED_OPPORTUNITIES.md#6-independent-implementation-exercises-already-in-the-textbook) ·
[CO §8 closed](../04_contribution_roadmap/CONSOLIDATED_OPPORTUNITIES.md#8-closed-items-listed-so-that-nothing-is-omitted)
(OQ = open questions, CO = consolidated opportunities).

**Status words.** *Open* = nobody has settled it. *Proposal* = a concrete change is written down and waits for your
decision. *Gap* = a known limit of the evidence, recorded by the repository or the companion. *Done* = applied, with
the date.

---

## 1. Scientific questions

Questions about what the repository's results mean. None has an answer yet; several have worked plans in Chapter 27.

| ID | Question | Evidence so far | Status | Details |
|---|---|---|---|---|
| B1 | Why does the X basis fail more often, and cross at lower $p$, than the Z basis? | Observed in E9.1 and E9.3 (SIMULATED); "extra H gates" is the repository's HYPOTHESIS; C8 shows the H term is exactly $8p/3$ per detector | Open | OQ §B; CO §4.7; Ch 23 §D.6 |
| B2 | Why do 6 of 219 single faults fool correlated matching at $d = 3$? | The six faults are enumerated (DERIVED/computed, E10.1); only 1 of them flips the observable (C16); the mechanism inside PyMatching is HYPOTHESIS | Open | OQ §B; CO §4.7; Ch 24 §D.2 |
| B3 | How fast does the gain $R$ grow with $d$; is $\ln R$ roughly linear in $d$? | $R$ grows with $d$ at 8 of 8 (basis, $p$) for $d \le 11$ (SIMULATED); the rate law is HYPOTHESIS | Open | OQ §B; CO §4.7; Ch 25 §D.4; Ch 27 §D.6 (outline for $d = 13$) |
| B4 | Do the Phase 9 crossings depend on the number of rounds? | Not studied (rounds $= d$ throughout) | Open; worked design A in Ch 27 §D.5 | OQ §B; CO §4.6 |
| B9 | Is maximum-likelihood decoding exactly minimum weight for the $d = 3$ code under bit flips, for every $p < \frac12$? | Equal on a grid of 99 values (computed); no proof | Open | OQ §B; CO §4.5; Ch 18 §D.2 |
| B8 | Which simplification of the repository's union-find causes its extra failures? | 21 vs 18 at $d = 3$, 473 vs 292 at $d = 5$ (exact counts); the trace points at the peeling root | Open | OQ §B; CO §4.5; Ch 19 §D.5 |
| R1 | Where do the correlated decoder's crossings lie? | Most fell outside the pre-set windows (D10.13) | Gap | CO §4.6; Ch 25 §D.5 |
| R3 | Does Phase 10 replicate with a new seed and wider coverage? | One seed per main run | Gap | CO §4.6 |
| R9 | A threshold estimate with a pre-registered method | No threshold claimed (D9.16) | Gap (not now) | CO §4.6; Ch 23 §D.4 |
| R12 | Is the X–Z link also the cause of the gain under gate noise? | Shown for data-qubit noise only (DEP/TWIN control) | Gap (not now) | CO §4.7; Ch 25 §D.7 |

## 2. Documentation inconsistencies

### 2a. In the repository's own documents (proposals; none applied without your decision)

| ID | Where | What | Status | Details |
|---|---|---|---|---|
| AUD-1 to AUD-4 | `project-state.md` | Four stale statements (CLAUDE.md "does not exist"; "nothing has been pushed"; the name in `PLAN.md`; `enable_correlations` "seen in the signature only") | Proposal | CO §4.1; audit §5 |
| AUD-7 | `README.md` | "lookup ≡ MWPM" stated without its scope (derived for odd $d$, tested at $d = 3, 5$) | Proposal | CO §4.1 |
| C1 | `docs/study/phase4.md` | Shor 108/54 row: the stated reason is loose | Proposal | OQ §C item 1 |
| C2 | `docs/study/phase7.md` | CNOT-order reasoning is now supported by the A10 check | Proposal | OQ §C item 2 |
| C3, C4 | `docs/study/phase4.md`, `docs/study/phase5.md` | Side remarks (144; 147) can be marked as checked | Proposal | OQ §C items 3–4 |
| C5 | `docs/study/phase5.md` | Steane "mixed" row: name the 42 triples | Proposal | OQ §C item 5 |
| C6 | `logs/experiment_log.md`, E6.2 | 13 single-record circuits, not 7 (a dated note, not an edit) | Proposal | OQ §C item 6 |
| C8 | `docs/study/phase7.md` | The "unexplained" part of the X/Z firing gap is a position effect (numbers confirmed; the reading is not yet decomposed fault by fault) | Proposal | OQ §C item 8 |
| C9 | `docs/study/phase7.md` | Distance $d$ for every odd $d$: Chapter 16's proof could be cited | Proposal | OQ §C item 9 |
| C10, C11 | `docs/study/phase8.md` | Journal versions of three citations; quantify minimum weight vs most likely class | Proposal | OQ §C items 10–11 |
| C15 | `docs/noise_models.md` | Optional sentence: why plain matching cannot tell DEP from TWIN (Theorem 20.1) | Proposal (optional) | OQ §C item 15 |
| C16 | `docs/study/phase10.md` | Optional wording: only 1 of the 6 single faults flips the observable | Proposal (optional) | OQ §C item 16 |
| C13, C14 | `scripts/phase3_calibration.py` docstring, E3.2 log entry | False-alarm rate about 1.1%, power remark | **Done** (session 11, dated notes) | OQ §C items 13–14 |

### 2b. In the companion

| ID | What | Status | Details |
|---|---|---|---|
| D2 | Chapter references in the audit and project explanation follow the syllabus | Watch (all resolve: `qc_integration.py`, session 14) | OQ §D |
| D3 | QFF Optional/Skip sections judged from headings, not read in full | Watch | OQ §D; [QFF_STUDY_GUIDE.md](QFF_STUDY_GUIDE.md) |
| D4 | Notation: $p_L$ (Chapter 1) vs $P_L$; 1-based bits in Chapter 2; solution 5.2 | **Kept, now explained where it occurs** (session 15, student's decision): notes in Chapter 1 and Chapter 2 §D.7; solution 5.2 numbering-neutral; also glossary and navigation guide §H | OQ §D |
| D5 | Syllabus numbering vs §D.k headings | Mostly resolved: Chapters 5–27 use D.k = syllabus k; all 1,372 chapter-section references in the companion resolve (session 14, final run) | OQ §D |
| D10 | Volume I PDF: merged lists (41, not 12); front matter numbered 1 | **Done** (session 15, approved): Volume I build transformation 8; PDF rebuilt and checked | OQ §D; `docs/learning_companion/build/README.md` |
| D11 | All three PDFs were older than the glossary and bibliography sources | **Done** (session 15): all three rebuilt; no HARD problems | OQ §D |
| D12 | Syllabus dependency graph and its "statistics track" / "Chapter 14 at L1" shortcuts were too strong | **Done** (session 14): correction note in `SYLLABUS.md`; verified chains in the navigation guide §B | OQ §D |
| D13 | Planned Appendices A (mathematics refresher) and B (Python for this repository) | **Done** (session 15, approved): not written; mapping table in `SYLLABUS.md` (trace included) | OQ §D; integration report §11 |
| D14 | QFF mapping: a wrong section reference (twice), two false "the book cites it" statements, Homework 2 misdescribed | **Done** (session 14, mapping v1.1) | OQ §D |
| D15 | Navigation documents: stale status (companion README, project context), roadmap minimum path missing four sections, 1-based checks in the roadmap and project explanation, a stale pointer, McNemar's chapter, a duplicate glossary entry, "~1%" without its label | **Done** (session 14) | OQ §D; integration report §3 |
| D16 | Chapters 15–17 use the result of Chapter 14's ⭑ (optional) §D.5, Theorem 14.1 | **Done** (session 15, approved): prerequisite note in Chapter 14; Volume II PDF rebuilt | OQ §D |
| D17 | The trace is used from Chapter 8 (8.2) but defined only in Chapter 11 §D.5; Chapter 11's prerequisite table cites a QFF section that does not mention it | **Done** (session 15, approved): definition and worked mini-example in Chapter 8 §D.1 (checked by `verify_ch08.py`); Chapter 11 §B corrected; glossary entry | OQ §D; integration report §11 |
| T1 | Small-font code blocks in the PDFs (9 of 38 in Volume II; 6 of 17 in Volume III) | Open, cosmetic | CO §5 |
| T2 | Volume II's 33 forward references to Volume III | **Resolved** (Volume III exists; all 56 forward references delivered, Volume III report §4) | CO §5 |
| T3 | Chapter 9's "concatenation gives a threshold" labelled ESTABLISHED without a citation | Open | CO §5 |
| T4 | Two linear-algebra facts used without proof (Chapter 8 (8.2); Chapter 9 §D.6) | Partly addressed (session 15): the trace fact of (8.2) is now explained (basis independence stated, not proved); Chapter 9 §D.6's orthogonality fact still open | CO §5 |

## 3. Potential software defects

| ID | Where | What | Status | Details |
|---|---|---|---|---|
| C7 | `src/qec/experiment.py`, `summarise` | `0.0 < expected < 1.0` without a tolerance; it already changed a stored summary (E6.2: 293 random points instead of 287); no verdict changed | Confirmed defect; proposal; the recommended first contribution | OQ §C item 7; CO §4.2 |
| C12 | `src/qec/decoders.py`, `break_even` | The default `high=0.5` always raises for one-letter code-capacity rates, because rate(½) = ½ exactly | Confirmed (usability); proposal | OQ §C item 12; CO §4.2 |
| B7 | `codes.StabilizerCode` | Lookup tie-break by listing order, not by the noise model; harmless for the repository's codes under depolarizing noise, fails a phase-flip code on every phase flip | Limitation, not a bug in any result; proposal | OQ §B; CO §4.3 |

## 4. Testing limitations

What the 716 tests, the 140 planted bugs and the companion's checks do **not** establish.

| ID | Limitation | Status | Details |
|---|---|---|---|
| B5 | No independent check of the decoding pipeline at $d \ge 5$ under circuit noise (only two samplers sharing the same decoder) | Gap | CO §4.4 |
| B6 | The full reproduction tier (about 3.5 h) has never been run end to end; a four-step reproduction was run in session 12 | Gap | CO §4.4; Ch 26 §D.2 |
| R2 | Bootstrap calibration (E9.4) not repeated for the correlated decoder | Gap | CO §4.4 |
| R4 | Phase 9 helpers were not written tests-first | Gap | CO §4.3 |
| R5 | Plotting code and `scripts/phase7_layout_figure.py` untested | Gap | CO §4.3 |
| R6 | Single-error tests and E7.1 cover the Z basis only | Gap | CO §4.4 |
| R7 | Detection probabilities checked only against another part of Stim | Gap | CO §4.4 |
| R8 | E6.1 shares the repository's own lookup table | Gap | CO §4.4 |
| R10 | The Sinter half of E9.3 cannot be regenerated shot for shot | Gap | CO §4.4 |
| R11 | Union-find speed never measured | Gap | CO §4.5 |
| R13 | Demo notebooks were generated by a script that is not in the repository | Gap | CO §4.3 |
| R14 | Sampler calibration never repeated at small rates and large counts | Gap | CO §4.4 |
| T5 | No human expert has reviewed the repository or any of the three volumes; every review is a self-review | Gap (the main missing safeguard) | CO §5 |

## 5. Unverified citations and recalled claims

A **verified citation** means its record (authors, journal, volume, pages, year, identifier) was checked against a
publisher, arXiv or library record. It does **not** mean the paper was read or that it says what the text attributes to
it. Status per entry: [bibliography.md](bibliography.md).

| ID | What must be checked | Matters for | Status |
|---|---|---|---|
| A1 | "Circuit-level surface-code thresholds are around 1%" | `REPORT.md`, project explanation; Phase 9's context | Open |
| A2 (= AUD-8) | Recalled thresholds in `docs/noise_models.md` (~10%, ~3%, 0.5–1%) | Noise-model context | Open |
| A3 | The scaling-fit form and its attribution to Wang–Harrington–Preskill | Phase 9's fit (Ch 22 §D.6) | Open |
| A4 | What Fowler 2013 (arXiv:1310.0863, ID-checked, not read) describes, and whether `enable_correlations` implements it | Phase 10 (Ch 24 §D.2) | Open |
| A5 | Whether Phase 10's effects are published | **Any novelty claim** (Ch 25, Ch 27 §D.6) | Open; must come first |
| A7, A9 | Nielsen & Chuang subsection and theorem numbers | Chapter references | Open (A9 partly closed) |
| A11 | Knill–Laflamme: APS record PRA 55, 900 vs the arXiv page's PRL 84, 2525 | Chapter 9 §K | Open |
| A12 | Content behind verified citations (Peres 1985; who first used Bonferroni for multiple testing; Fisher 1922 containing the exact test) | Chapters 8, 10, 21 | Open (citations verified) |
| A13 | Content claims of Chapters 16–17's citations | Chapters 16–17 §K | Open |
| A14 | Recalled algorithm facts in Chapters 18–19 (running times, speeds, fault-id tracking) | Chapters 18–19 | Open |
| A15 | What the noise models omit; Brown–Cai–DasGupta on coverage | Chapters 20–21 | Open |
| A16 | Finite-size correction terms; PyMatching's two-pass procedure; other threshold proofs; Wang–Harrington–Preskill's journal version | Chapters 22–24 | Open |
| A17 | Reproduce/replicate terminology; mutation testing and plan design as standard practice | Chapters 26–27 | Open |
| T3 | A citation for "concatenation gives a threshold" | Chapter 9 | Open |

## 6. Possible independent contributions

**Decided in session 16:** [../04_contribution_roadmap/INDEPENDENT_CONTRIBUTION_ROADMAP.md](../04_contribution_roadmap/INDEPENDENT_CONTRIBUTION_ROADMAP.md)
gives every item above a disposition (its §3) and replaces CO §3's ranking. The recommended line:

| Level | Recommended | Alternatives and optional items | Checkpoint (navigation guide §G) |
|---|---|---|---|
| After Volume I | **P1** (own three-qubit simulation; reproduction), then **C7** (+ C6) | small documentation items | B (P1); B + Chapter 10 §D.1–D.4, C recommended (C7) |
| After Volume II | **B8** (union-find attribution); C12 right after Chapter 18 | B7, C8, R7, B9/C11, R5, R6, R8, R13 | F (C8: E) |
| After Volume III | **B1** (H-gate control experiment), with **A5** first as a gate | B4, R14, A1–A4; B6 as a side task | I (R14: G; A5: H) |

Deferred, with reasons in the roadmap's §7.5: B2, B3, B5, R1, R2, R3, R4, R10; not in the roadmap: R9, R12.

---

## 7. Closed items (for completeness)

A6, A8, A10; D1, D6, D7, D8, D9; AUD-5, AUD-6; C13, C14 (CO §8). Closed in session 15: D10, D11, D13, D16, D17; D4 kept and explained. Closed in session 14: D12, D14, D15 (this index, §2b),
and T2.
