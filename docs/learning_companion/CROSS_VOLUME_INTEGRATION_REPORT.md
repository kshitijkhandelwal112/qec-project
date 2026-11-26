# Cross-Volume Integration Report

*Integration sessions 14–15, 2026-11-26 (session 15 applied the student's decisions; see §11). Carried out by Claude (Opus 5.5), the same author who wrote the three volumes, so
this is a **self-review** (decision L35), with the same blind spots as the earlier ones. Nothing in the repository's
scientific implementation, tests, scripts, results, figures, study notes or logs was changed. Nothing was committed.*

## 1. Scope and method

**Asked for** (the student's Stage 2 request, which is Stage 8 of the master prompt): check the three volumes together
for consistency of notation, prerequisites, cross-references, terminology, and agreement with the repository and its
results; review how the project's scientific claims are described; fix only clearly demonstrable documentation or
navigation errors; propose everything else.

**How it was done.**
1. **Mechanically, over every companion file.** A new read-only script,
   `docs/learning_companion/verification/qc_integration.py`, scans all 79 Markdown files of the companion (the
   per-volume QC scripts scan only chapters and solutions). It checks every chapter-section reference, every local link
   and anchor, every Qiskit Fall Fest section number (against the HTML notes' own headings), and every repository name
   and path in the navigation documents (by importing the library).
2. **By extraction and comparison.** The prerequisite table (section B) of every chapter was extracted by script and
   compared with the syllabus's dependency graph; key numbers (crossings, fits, $R$, shot counts, fault counts) were
   searched across all companion files, `REPORT.md`, `README.md` and `project-state.md`; notation and terminology variants
   were counted across all files.
3. **By targeted reading** of the places where the scans pointed: the prerequisite tables of Chapters 2–4, 8, 10, 11,
   14, 20, 21, 26; Chapter 14 §D.5; Chapter 17's round convention; the project explanation §4–§7; the glossary entries for
   the cross-volume terms; the roadmap; the QFF mapping; the QFF notes' sections named in §6 below.
4. **Scientific-claims scan** for overclaiming language over all companion files (not only Volume III, as before).

**What this review did not do.** No sentence-by-sentence proofreading of the 27 chapters (about 15,000 lines); no
re-derivation of chapter mathematics (the chapters' verification scripts did that when each chapter was written, and no
chapter source changed this session, so their saved outputs still apply); no PDF rebuild; no literature reading. A
consistent text can still be consistently wrong: the main missing safeguard remains a human expert reader (T5).

## 2. Summary

| Area | Result |
|---|---|
| Cross-references (all files) | All chapter-section references and local links resolve after the fixes; one wrong reference found (twice) |
| QFF section numbers | All resolve against the notes' headings |
| Repository names in navigation documents | All resolve |
| Prerequisite chains | No chapter relies on a later chapter except two that say so explicitly; the syllabus's graph and two of its shortcuts were too strong (fixed with a dated note) |
| Notation and terminology | Consistent across volumes, with three known exceptions (D4), all explained in the glossary and the navigation guide |
| Textbook vs repository vs results | Every headline number agrees wherever it appears; noise-argument names and model labels match the code; the per-round formula matches `threshold.per_round_rate` |
| Scientific claims | No threshold, novelty, hardware result or discovery is claimed anywhere; one range overstatement and one missing UNVERIFIED label in the project explanation, both fixed; one wording proposal |
| Navigation documents | Several stale or wrong statements in the README, roadmap, project context and QFF mapping; all fixed |

**Corrected in session 14:** N1–N8 (§3). **Session 15:** N9, N10, N12, N13 (kept and explained), N14 applied; N11 inspected; one new item N16; open: N11's proposal, N15, N16 (§4, §11).

## 3. Issues found and corrected

All are documentation or navigation errors that can be shown from the files themselves. No number, derivation or
scientific conclusion changed. Each edited file carries a dated note saying what changed.

| # | File and location | Problem | Fix |
|---|---|---|---|
| N1 | `05_reference_material/qff_textbook_mapping.md`, Part 2 table, row P2 §5.1 (two cells) | Chapter 1's "at least one error" formula cited by its syllabus number, 1.5; Chapter 1 numbers its sections differently, and the formula is in **§D.3** (equation (1.5)) | Both cells now say §D.3 |
| N2 | Same file, rows P1 §1.1–1.5 and P3 §2 | "Ch 5 §5.2 cites it" (Stern–Gerlach) and "Ch 8 §8.3 mentions it" (teleportation): neither chapter mentions either topic (searched) | Reworded as "background for" / "analogy for", stating that the book does not cite them |
| N3 | Same file, row P4 §8.7 | Homework 2 called "a classical analogue of a threshold". Read in full this session: the parity routine keeps working up to about 30%; what fails at about 11% is the key's secrecy, a different kind of limit | Row rewritten as a *contrast*; explanation in `05_reference_material/QFF_STUDY_GUIDE.md` §6; mapping v1.1 |
| N4 | `LEARNING_ROADMAP.md` | (a) The minimum path skipped Chapter 3 §D.1–D.4, Chapter 4 §D.3/§D.7, Chapter 6 §D.7 and Chapter 7 §D.4, which Chapter 8's prerequisite table uses. (b) Checkpoint B wrote the checks 1-based ($Z_1Z_2$, $Z_2Z_3$), unlike the book from Chapter 6 on (L9). (c) Unit 14 pointed to a non-existent "roadmap item A1/B1". (d) The Chapter 21 unit asked for "McNemar by hand"; McNemar is taught in Chapter 24 (Chapter 21 only points ahead). (e) The Volume II–III schedule said "refined when those volumes are written" | (a)–(d) corrected; (e) points to the navigation guide; v1.1 note |
| N5 | `00_project_explained/02_understanding_my_qec_project.md` | (a) Three-qubit checks written 1-based in §1.3 and §7.4 ("qubits 1 and 2", $Z_1Z_2$, $Z_2Z_3$), unlike the repository (`ZZI`, `IZZ`) and Chapters 6–8. (b) §5 listed "a crossing region near the recalled ~1%" as a reproduced established result without the UNVERIFIED label that its own §4.3 gives the ~1% (A1). (c) §4.2 Level 1 said correlated matching made fewer mistakes "for every code of size 5 or bigger"; only $d \le 11$ was simulated | (a) renumbered from 0; (b) label added; (c) limited to the simulated sizes 5–11; integration note in the header |
| N6 | `SYLLABUS.md`, dependency section and appendix table | (a) "Chapters 1, 21 and 26 form a statistics track that can be read in parallel": Chapter 26 needs Chapters 21, 23 and 25, and Chapter 21 §D.8 needs Chapters 15, 19, 20. (b) "Chapter 14 can be read at L1 only": Chapters 15–17 use the result of its ⭑ §D.5 (Theorem 14.1). (c) The graph omits edges the chapters use (10 → 13, 14, 17, 18, 19; 14, 15 → 16; 20 → 21, 24; 23, 25 → 26). (d) Appendices A and B listed as "planned"; glossary and bibliography as "started" | (a)–(c): dated correction note under the graph (v1 text kept); (d): statuses corrected, naming clash with the PDFs' appendices noted (D13) |
| N7 | `05_reference_material/glossary.md` | Two entries for the same term ("Per shot / per round" and "Per-shot / per-round rate") | Merged; v2.1 |
| N8 | `README.md`; `05_reference_material/CLAUDE_PROJECT_CONTEXT.md`; `04_contribution_roadmap/CONSOLIDATED_OPPORTUNITIES.md`; `05_reference_material/open_questions.md` | The companion README said Volumes II–III "not started" and "no PDFs yet", and its "Start here" named Volume I only. The project context's header said "after session 8", its chapter count was "19 of 27", and it said recent work "may not yet be committed". The consolidated document listed T2 as pending (Volume III resolved it) and T5 spoke of "either volume" | All updated; consolidated document v1.4; open questions D2, D4, D5 given session-14 status notes; D11–D16 added |

## 4. Issues open, waiting for a decision

> **Status after session 15.** N9 (D11) and N10 (D10): done, all three PDFs rebuilt and checked. N12 (D16): done. N13
> (D4): kept, as decided, and explained where it occurs. N14: applied. N11 (D13): inspected, proposal in §11. N15 (T3,
> T4): open. New: N16 (D17, the trace), proposal in §11. The table below is the session-14 record.

| # | Issue | Why not fixed now | Proposed action |
|---|---|---|---|
| N9 (D11) | All three PDFs are older than the current glossary and bibliography (their Appendices B and C). No chapter source changed after its PDF was built | Rebuilding is cheap, but it is best done once, after you decide D10 (which changes the Volume I build) | Decide D10, then rebuild and check all three PDFs with their scripts |
| N10 (D10) | Volume I PDF: lists merged into paragraphs in 12 places; front matter numbered 1 | Changes `docs/learning_companion/build/volume1/build_volume1.py`, which was left unchanged on purpose (L36) | Port the Volume II list and `\mainmatter` rules to the Volume I build |
| N11 (D13) | Planned Appendices A (mathematics refresher) and B (Python for this repository) do not exist | Writing them is new content; dropping them changes the plan | Your decision: write them, or remove them from the syllabus. Meanwhile QFF P1 §2–3 and §6.4 serve as the refresher |
| N12 (D16) | Chapter 14 §D.5 is marked optional, but Chapters 15–17 use its Theorem 14.1 | The navigation is fixed; a pointer *inside* Chapter 14 would edit a verified chapter source | Add one sentence under the §D.5 heading; rebuild the Volume II PDF |
| N13 (D4) | Notation: $p_L$ in Chapter 1 vs $P_L$ elsewhere; Chapter 2 numbers classical bits 1–3; solution 5.2 says "qubits 1 and 2" | Explained in the glossary and the navigation guide §H; harmonising edits chapter sources and their PDFs | Optional: harmonise in a later editing pass |
| N14 | Project explanation §7.4 item 7 ("$d = 3$ exception with its exact cause") and §7.5 ("explained exactly by 6 of 219 single faults that defeat it") | It is a matter of wording in a scientific claim, so you should decide. The *count* is exact (DERIVED, E10.1); *why* PyMatching is fooled is a HYPOTHESIS (B2), and 5 of the 6 faults are false alarms (C16). §4.2 Level 3 already says so | Proposed wording: "accounted for exactly by 6 of 219 single faults (why they fool the decoder is a HYPOTHESIS)" |
| N15 (T3, T4) | Chapter 9's "concatenation gives a threshold" is labelled ESTABLISHED without a citation; two linear-algebra facts in Chapters 8–9 are used without proof | Adding a citation needs a verified source; adding proofs is new content | T3: cite a verified source (Chapter 22 §K lists the threshold-theorem references); T4: optional ⭑ boxes |

**Not issues.** The completion reports of Volumes II and III keep statements that later sessions superseded (e.g.
Volume II's "no Volume II PDF has been built"). Each now carries an addendum, and they are historical records, so they
were left as written. The glossary's "Crossing" entry points to Chapter 18 §D.5. That looked wrong, but that section
does contain a crossing of two code-capacity curves, so the pointer is right.

**Repository proposals.** Unchanged by this session and still waiting for your decision: C1–C12, C15, C16, AUD-1–4,
AUD-7. All are listed by category in `docs/learning_companion/05_reference_material/UNRESOLVED_ISSUES_INDEX.md`.

## 5. Consistency audit, topic by topic

How each topic was checked: **M** = mechanically over all files; **E** = extraction plus comparison; **R** = targeted
reading; **—** = not checked this session.

| Topic | Checked | Result |
|---|---|---|
| Chapter numbering and cross-references | M | All references resolve. Chapters 5–27 use §D.k = syllabus k (no gaps in their D numbering); Chapters 1–4 do not (D5). The only syllabus-style references into Chapters 1–4 outside historical records were N1 |
| Links and anchors | M | All resolve after the new documents were written |
| Prerequisite dependencies | E, R | No chapter uses a later chapter except Chapter 11 (points forward to Chapter 12 for the proper treatment) and Chapter 20 (one use of Chapter 21 §D.4, labelled "next chapter"). The syllabus graph understated dependencies (N6). The verified chains are in the navigation guide §B |
| Concepts used before they are introduced | E, R | None found beyond N6(b): an optional section whose result is used later |
| Qubit numbering | M, R | Chapters 6–27 and the repository: from 0, qubit 0 leftmost. Exceptions: Chapter 2's classical bits (1–3), solution 5.2 (D4), and the project explanation and roadmap (fixed, N4–N5) |
| Logical error rate symbol | M | $P_L$ everywhere except Chapter 1 ($p_L$, 7 uses; the glossary says it is the same quantity) |
| Depolarizing convention | M | $p/3$ per Pauli and $p/15$ per two-qubit Pauli wherever stated (Chapters 7, 15, 17, 20, glossary); $\lambda = 4p/3$ appears only as the other books' convention |
| Noise-model terminology | M | Stim's four argument names are identical in the companion and in `src/qec/`; the models are always named CIRCUIT, DEP, TWIN; "code capacity", "phenomenological" and "circuit level" are used in the sense of Chapter 7 §D.7 and Chapter 20 §D.1 |
| Code distance vs fault distance | M, R | Distance = smallest weight of a logical operator (Chapters 4, 8, 11, 16); fault distance = smallest number of circuit faults causing an undetected logical error (Chapters 2, 16; glossary). Not conflated anywhere the scan found |
| Per shot vs per round | M, R | $s = \frac12(1-(1-2e)^d)$ in the syllabus, the project explanation, the glossary and Chapter 22, and the same formula with $r$ rounds in `threshold.per_round_rate` (rounds $= d$ in every experiment) |
| Decoder names | M | "plain matching" / "plain MWPM", "correlated matching", "union-find", "lookup table": no variant names in use |
| Statistical quantities | M, R | Wilson and Clopper–Pearson used as Chapter 1 and Chapter 21 define them; $R$ = plain ÷ correlated everywhere it is defined (glossary, Chapter 24, project explanation); McNemar only in Chapter 24 and later (roadmap fixed, N4) |
| Repeated explanations | R | The threshold (Chapters 2, 9, 22; glossary), the per-round formula and the $(d+1)/2$ exponent (Chapter 2 §D.5, Chapter 22 §D.2, project explanation) are explained compatibly. Chapter 2's caveat (the exponent depends on noise model, fault distance and decoder) is repeated in the project explanation |
| Textbook ↔ repository ↔ results | E | Every headline number checked agrees in every file that states it (§7) |
| Exercise ↔ solution pairing | M (existing QC) | `qc_volume1/2/3.py` re-run: no hard problems, outputs byte-identical to the saved ones |
| Chapter mathematics | — | Not re-checked this session (sources unchanged; verified when written) |

## 6. Scientific claims and research interpretation

**Overclaiming scan.** Every companion file was searched for "novel", "discover", "for the first time", "breakthrough",
"new result", "we prove/show/found", "threshold is/of/at 0.…", "hardware result", "outperform". Every hit is a denial
("no novelty is claimed", "not a discovery", "nothing here is a hardware result"), an exercise ("Prove that …") or a
statistics term ("false discoveries"). No document claims a threshold value, a novel algorithm, a hardware result or an
original discovery.

**The six kinds of statement.**

| Kind | Examples | Where | Label used |
|---|---|---|---|
| 1. Established QEC theory | stabilizer formalism, CSS construction, Gottesman–Knill, Knill–Laflamme, the threshold theorem (informal), matching as a surface-code decoder | Volumes I–II; Chapter 22 §D.1 | ESTABLISHED; citations' *records* verified where the bibliography says so, contents recalled (A7–A17) |
| 2. Known algorithms implemented by the repository | GF(2) algebra, statevector and tableau simulation, lookup decoding, a *simplified* union-find; MWPM and correlated matching are PyMatching's, used as black boxes | Chapters 3, 12, 14, 18, 19 | implementations by AI; the union-find is labelled simplified (B8) |
| 3. Results reproduced or verified internally | all Phase 1–8 experiments agreeing with exact predictions; E9.1 exact bounds at $d = 3$; 140 of 140 planted bugs caught | Chapters 2, 7–10, 13–14, 17, 19, 21, 26 | SIMULATED (with the experiment ID) or DERIVED; Chapter 26 §D.5 says what this does not show |
| 4. Interpretations of the repository's data | crossings drift with $d$, so no threshold estimate (Phase 9); correlated matching better for $5 \le d \le 11$, worse at $d = 3$ for small $p$ because single faults fool it; the gain comes from the X–Z link (shown for data-qubit noise only) | Chapters 23, 25; project explanation §4 | SIMULATED + DERIVED; the "link" attribution is shown for DEP/TWIN and only suggested for CIRCUIT |
| 5. Hypotheses and unverified claims | extra H gates cause the X-basis gap (B1); why PyMatching is fooled (B2); how fast $R$ grows (B3); a common limit between 0.0078 and 0.0103 (Z basis); "around 1%" (A1); the scaling form (A3) | Chapters 22–25; project explanation §4.3 | HYPOTHESIS or UNVERIFIED everywhere they appear (after N5(b)) |
| 6. Possible future investigations | rounds dependence (B4, design A), $R$ beyond $d = 11$ (B3/R3, design B, after A5), correlated crossings (R1), X vs Z (B1), calibration at small rates (R14) | Chapter 27; consolidated document §3 | plans only; Chapter 27 runs nothing |

**Phase 9 (threshold investigation).** Every description (project explanation §2.2, §4.1, §7; project context §3;
Chapters 22–23; glossary "Threshold", "Crossing") says that crossings were measured, that they drift (per shot
0.00624 → 0.00777 rising, per round 0.01228 → 0.01029 falling, Z basis), that the single scaling fit is rejected
($\chi^2/\text{dof}$ 86.4 per shot, 91.7 per round) and that **no threshold is claimed** under the pre-registered rule D9.16.
The fitted $p_{\text{th}}$ values 0.00717 and 0.01121 appear only with the statement that they come from a rejected model.
The "common limit between about 0.0078 and 0.0103" is labelled HYPOTHESIS wherever it appears.

**Phase 10 (correlated vs plain matching).** Every description gives the conditions (circuit-level noise with all four
Stim settings equal to $p$, rounds $= d$, $d \le 11$, PyMatching 2.4.0, paired shots), the $d = 3$ exception with its
exact fault count, and the DEP/TWIN control with its scope (data-qubit noise). The direction of the effect is described
as expected from PyMatching's documentation (Chapter 25; `docs/study/phase10.md`); its size is not claimed to be new
(A5 not done). One overstatement of range (N5(c)) was fixed, and one wording is proposed (N14).

**Unresolved literature checks** (a verified *record* is not a read paper): A1–A5, A7, A9, A11–A17 and T3, listed with
what each affects in `docs/learning_companion/05_reference_material/UNRESOLVED_ISSUES_INDEX.md` §5. **A5 (whether Phase 10's
effects are published) must come before any claim of novelty.**

## 7. Agreement between textbook, repository and results

| Quantity | Companion files stating it | Agrees with | Result |
|---|---|---|---|
| Per-shot crossings 0.00624 … 0.00777, per-round 0.01228 … 0.01029 (Z) | project explanation, Chapters 22–23, solutions, glossary | `REPORT.md`, `project-state.md` | identical |
| $\chi^2/\text{dof}$ 86.4 / 91.7; fitted 0.00717 / 0.01121 | project explanation, Chapters 22–23 | `REPORT.md` (0.01121) | identical |
| $R = 4.09$ [3.75, 4.47] at $d = 11$, $p = 0.003$ (Z); $R$ range 1.25–4.89 for $d \ge 5$ | project explanation, Chapters 25–27, solutions, project context | `REPORT.md`, `project-state.md` | identical |
| $R \approx 0.285$ at $p = 0.0002$ ($d = 3$) | project explanation, Chapter 25 | `REPORT.md`, `project-state.md` | identical |
| 219 / 221 single faults; 3,483 failing pairs of 23,871 | project explanation, Chapters 20–25 | `project-state.md` | identical |
| E9.1: 12,624 (Sinter) and 12,617 (seeded) failures in $4\times10^8$ shots, bounds $3.1470$–$3.1521\times10^{-5}$ | project explanation, Chapter 21 | `logs/experiment_log.md`, `docs/study/phase9.md` | identical |
| Shot totals 1.28×10⁹ (Phase 9), 9.54×10⁸ (Phase 10, "950 million") | project explanation, audit | `REPORT.md`, `project-state.md` | identical |
| Stim's four noise arguments | Chapters 15, 17, 20, glossary | `src/qec/` | identical names |
| Per-round conversion | syllabus, project explanation, glossary, Chapter 22 | `threshold.per_round_rate` | same formula |
| Three-qubit checks `ZZI`, `IZZ` | Chapter 8, project explanation (after N5) | `codes.three_qubit_code` | identical |

The chapters' own numbers were re-derived from the raw `results/` files when each chapter was written (decision L24),
by scripts whose saved outputs are in `docs/learning_companion/verification/`. They were not re-run this session,
because no chapter changed.

## 8. Verification performed this session

*(Real output; commands run from the repository root in the project `.venv`.)*

- `python docs/learning_companion/verification/qc_integration.py` (final run, output saved as
  `docs/learning_companion/verification/qc_integration.output.txt`; a second run gave byte-identical output):
  79 Markdown files; 1,372 chapter-section references; 235 local links (with anchors); 388 QFF section references
  against the notes' headings; 180 repository names and paths in 9 navigation documents. **0 HARD, 0 SOFT** (exit 0).
  Earlier runs this session found the N1 references, the links to deliverables not yet written, and two quotations of
  the broken reference in my own notes, which I reworded.
- `python docs/learning_companion/verification/qc_volume1.py`, `qc_volume2.py`, `qc_volume3.py`: exit 0, no hard problems,
  0 soft notes; each output **byte-identical** to its saved `.output.txt` (no chapter changed).
- `pytest -q tests/test_report.py` (the path-mention test over every document under `docs/`): 43 passed. One run before
  the report existed failed, correctly, because the project context already named it.
- `pytest -q` (full suite): **716 passed in 65.09 s**.
- `python scripts/build_report.py --check`: `REPORT.md is up to date`.
- `git diff --stat HEAD` over `src/`, `tests/`, `scripts/`, `results/`, `figures/`, `notebooks/`, `docs/study/`,
  `docs/noise_models.md`, `docs/experiment_plan.md`, `logs/`, `REPORT.md`, `README.md`, `PLAN.md`, `project-state.md`,
  `CLAUDE.md`, `prompts/` and `Qiskit_fest_notes/`: **empty** (before the learning-log entry, which is appended at the end
  of the session as `CLAUDE.md` asks). Changed: 11 companion files; new: 6 companion files. Nothing committed.
- Not run: the 28 chapter verification scripts (no chapter source changed), the PDF builds (N9), any experiment.

## 9. Decisions waiting for you

None for Stage 8. Session 14's six decisions and session 15's two proposals (D13, D17) were all decided by the student and
applied (§11, §12). Carried forward to Stage 3: see §12.

## 10. Next steps for Stage 3 (the independent-contribution roadmap)

The student calls it Stage 3; it is Stage 7 of the master prompt. **Done in session 16** (2026-11-26):
`docs/learning_companion/04_contribution_roadmap/INDEPENDENT_CONTRIBUTION_ROADMAP.md` follows items 1–6 below; the session-14 text is
kept as the record.

1. Start from `docs/learning_companion/04_contribution_roadmap/CONSOLIDATED_OPPORTUNITIES.md` v1.4 (§3 shortlist, §6
   exercises, §7 items to revisit) and the index's §6.
2. Re-rank the "after Volume III" list using Chapter 27's two worked designs (B4 design A; $R$ beyond $d = 11$ after A5)
   and the new ordering of the navigation guide (§D minimum path, §E stages E1–E9). Each roadmap item should state which
   checkpoint of the guide (§G) it follows.
3. For each of the 6–10 selected items, write the master prompt's fourteen fields (§11 of
   `prompts/learning_companion_master.md`), with problem statement, required theory, acceptance tests, progressive hints
   and what Claude may and may not do.
4. Recommend one contribution after Volume I (currently C7, or the independent re-implementation of Exercise 2.11/8.14)
   and one after Volumes II–III, as the master prompt asks.
5. Decide what to do with the repository proposals (§9 item 6) inside the roadmap rather than separately.
6. Carry forward unchanged, as the student decided in session 15: C1–C12, C15, C16, AUD-1–4, AUD-7, to be evaluated and
   prioritised there, not implemented before.

## 11. Session 15: the student's decisions applied

| Decision | What was done | Verified |
|---|---|---|
| 1. PDFs | Volume I build: transformation 8 (lists under a paragraph line; pandoc's early `\mainmatter` removed). Comparing old and new `transform` on every Volume I source: 41 blank lines inserted, every non-blank line identical; all 41 are real lists. All three PDFs rebuilt | Checkers: **no HARD problems** in all three (204, 192, 143 pages); front matter of Volume I now roman (viii); five pages looked at (`docs/learning_companion/build/README.md`, last section) |
| 2. Appendices A and B | Inspected, not written (below) | — |
| 3. Chapter 14 | Prerequisite note under §D.5's heading: the statement of Theorem 14.1 is needed for Chapters 15–17, the proof is not; one clause in the chapter's header | `verify_ch14.py` and `qc_volume2.py` outputs byte-identical to the saved ones; page looked at in the PDF |
| 4. Project explanation | §7.4 item 7 and §7.5 now separate the exact $d = 3$ failure count (6 of 219 single faults, DERIVED by enumeration, E10.1; only one flips the observable, C16) from the HYPOTHESIS about why PyMatching is fooled (B2) | Wording only; numbers unchanged |
| 5. Notation | Conventions kept. Explained where they occur: Chapter 1 (later chapters write $P_L$); Chapter 2 §D.7 (bits 1–3, NumPy column 0 is bit 1, 0-based from Chapter 6); solution 5.2 made numbering-neutral. Already explained: Chapter 6's notation paragraph, glossary, navigation guide §H | `verify_session1.py`, `verify_ch01_ch02_solutions.py`, `verify_ch05.py`, `qc_volume1.py`: outputs byte-identical |
| 6. Repository proposals | Not implemented; carried forward to Stage 3 (§9, §10) | `git diff` over protected paths empty |

### Appendices A and B: are they needed?

Each planned topic was searched for in the 27 chapters and in the QFF notes' text.

| Planned topic | Already taught in | Verdict |
|---|---|---|
| A: complex numbers, phase | QFF P1 §2.1 (Required); Chapter 5 §D.1, §D.4 | covered |
| A: vectors, kets, inner products | QFF P1 §2.2–2.4 (Required); Chapter 5 §D.1–D.2 | covered |
| A: matrices, matrix–vector products | QFF P1 §3.1 (Required); Chapter 3 §D.4 (mod 2); Chapter 6 §D.1 | covered |
| A: eigenvalues and eigenvectors | QFF P1 §3.5–3.6 (Required); Chapter 6 §D.3 | covered |
| A: tensor products | QFF P1 §5.2 (Required); Chapter 5 §D.5 | covered |
| A: projectors, unitary vs Hermitian | Chapter 6 §D.1, §D.3, §D.6; QFF P1 §3.7 | covered |
| A: rank, null space, linear independence | Chapter 3 §D.6–D.8; Chapter 12 §D.5–D.6 | covered (over GF(2), as the project needs) |
| A: **trace** | used in Chapter 8 (8.2) and Chapter 11 §D.5 (and in ⭑ sections of Chapters 6–7); **defined only in Chapter 11 §D.5**; Chapter 11's prerequisite table names "QFF Part 1 linear-algebra recap", but no QFF part mentions the trace | **gap** (D17) |
| B: NumPy arrays and dtypes | used in code throughout; the student's stated background includes basic Python, NumPy and pytest | covered by background |
| B: `uint8` pitfalls | Chapter 3 §G ("A NumPy pitfall the repository met") | covered |
| B: random generators and seeds | Chapter 1 §D.9, Example 1.4; Chapter 26 §D.2 | covered |
| B: reading the tests | every chapter's §G; Chapter 26 §D.3 | covered |
| B: running the code (`.venv`, `pytest`) | the roadmap's Unit 0; navigation guide §C Step 0 | covered |

**Proposal (waiting for approval).** Do not write Appendices A and B; they would repeat the material above. Replace their
two rows in `docs/learning_companion/SYLLABUS.md` by one row "Refresher material: see the table in the integration report
§11 (no separate appendix)", and close the one real gap where it first appears:

- *Chapter 8 §D.1, after equation (8.2)*, proposed text: "The **trace** of a square matrix, $\operatorname{tr} M$, is the
  sum of its diagonal entries. Here $\Pi_{\text{code}}$ is diagonal in the basis $\lvert000\rangle, \dots, \lvert111\rangle$,
  with 1 at $\lvert000\rangle$ and $\lvert111\rangle$ and 0 elsewhere, so $\operatorname{tr}\Pi_{\text{code}} = 2$, the
  dimension of the code space. In general the trace of a projector equals the dimension of the space it projects onto,
  because the trace does not depend on the basis (a fact your linear algebra course proves) and in a suitable basis the
  projector is diagonal with 1s on that space and 0s elsewhere."
- *Chapter 11 §B*, the trace row: source "Chapter 8 §D.1 (definition)" instead of "QFF Part 1 linear-algebra recap;
  Chapter 8 §D.1".

Both edit chapter sources, so they need your approval; afterwards the Volume I and II PDFs would be rebuilt again.

### Final checks (end of session 15, real output)

- `qc_integration.py`: **0 HARD, 0 SOFT** (79 files; 1,415 chapter-section references; 235 links; 393 QFF references; 183
  repository names and paths).
- `pytest -q`: **716 passed** (65.13 s); `pytest -q tests/test_report.py`: 43 passed (it first caught a shorthand path,
  `volume{1,2,3}`, in my PROGRESS note; written out in full).
- `python scripts/build_report.py --check`: `REPORT.md is up to date`.
- `git diff` over `src/`, `tests/`, `scripts/`, `results/`, `figures/`, `notebooks/`, `docs/study/`, `docs/noise_models.md`,
  `docs/experiment_plan.md`, `REPORT.md`, `README.md`, `PLAN.md`, `project-state.md`, `CLAUDE.md`, `prompts/`: **empty**. Under
  `logs/`, only the learning-log entries of sessions 14–15 are appended. Nothing committed.

## 12. Stage 8 completion (end of session 15)

**Last changes (approved).** D13: Appendices A and B not written; `docs/learning_companion/SYLLABUS.md` now maps every planned
topic, the trace included, to the chapter or QFF section that teaches it. D17: Chapter 8 §D.1 defines the trace after (8.2),
explains why a projector's trace is the dimension of its space (basis independence stated as a fact the linear algebra
course proves; checked numerically), with a worked mini-example on one qubit including the non-diagonal projector onto
$\lvert+\rangle$; five checks were added to `verify_ch08.py` *before* the text (81 checks, all PASS; the 76 earlier lines
unchanged); Chapter 11's prerequisite source corrected; glossary entry "Trace" (v2.2).

**Checks (real output).** `verify_ch08.py`, `verify_ch11.py`, `qc_volume1/2/3.py`: outputs identical to the saved ones
(`verify_ch08`'s saved output updated with the five new lines); `qc_integration.py`: 0 HARD, 0 SOFT; all three PDFs rebuilt,
every checker no HARD problems (206, 192, 143 pages), the trace page looked at; `pytest -q` and the protected-path diff: see
PROGRESS.md and the learning log for the end-of-session run.

**Consistency of the three volumes.** Cross-references, links, QFF section numbers and repository names resolve across all
companion files; exercise/solution pairing and equation tags resolve within and across volumes (per-volume QC); the PDFs
carry all in-volume links and all cross-volume markers; notation differences are kept and explained where they occur.

**Carried forward to Stage 3 (not implemented):**
- repository proposals C1–C12, C15, C16, AUD-1–4, AUD-7 (C7 and C12 are confirmed code defects; C7 is the recommended first
  contribution);
- unresolved scientific questions B1 (X vs Z basis), B2 (why single faults fool correlated matching), B3 (growth of $R$),
  B4 (rounds dependence), B8 (union-find), B9 (ML vs minimum weight), and the evidence gaps R1–R14, B5, B6;
- literature checks A1–A5 (A5 before any novelty claim), A7, A9, A11–A17; companion items T1 (small fonts), T3 (a citation
  for Chapter 9's threshold sentence), T4's remaining half (orthogonality in Chapter 9 §D.6), T5 (no human expert review).
