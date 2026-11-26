# PROGRESS — QEC Learning Companion

*Progress manifest for multi-session work. A fresh Claude session should read, in this order: the repository's
`CLAUDE.md`; `prompts/learning_companion_master.md` (the task specification); this file; then only the files
named under "Exact next action". Last updated: 2026-11-26 (session 16).*

## 1. Stage status (master prompt §18)

| Stage | Deliverable | Status | File(s) |
|---|---|---|---|
| 1 | Repository audit and research-question map | **Done (v1)** | `00_project_explained/01_repository_audit.md` |
| 2 | Project explanation ("Understanding My QEC Research Project") | **Done (v1)** | `00_project_explained/02_understanding_my_qec_project.md` |
| 3 | Three-volume syllabus, dependencies, gap analysis | **Done (v1)** | `SYLLABUS.md` |
| — | QFF ↔ textbook mapping (user's additional instruction) | **Done (v1)** | `05_reference_material/qff_textbook_mapping.md` |
| — | Integrated learning roadmap, minimum path for the next review | **Done (v1)** | `LEARNING_ROADMAP.md` |
| 4 | Volume I (10 chapters) | **Complete draft (session 3): 10 of 10 chapters drafted and verified; QC review done** (`01_volume_foundations/VOLUME_I_COMPLETION_REPORT.md`) | `01_volume_foundations/` |
| 5 | Volume II (Ch 11–19) | **Complete draft (session 6): 9 of 9 chapters drafted and verified; QC review done** (`02_volume_advanced_qec/VOLUME_II_COMPLETION_REPORT.md`). Groups: Ch 11–13 (session 4), 14–15 (4b), 16–17 (5), 18–19 (6) | `02_volume_advanced_qec/` |
| 6 | Volume III (Ch 20–27) | **Complete draft (session 12): 8 of 8 chapters drafted and verified; QC review done** (`03_volume_experiments/VOLUME_III_COMPLETION_REPORT.md`). Groups: Ch 20–21 (session 10), 22–24 (11), 25–27 (12) | `03_volume_experiments/` |
| 7 | Independent contribution roadmap | **Done and approved (v1.1, session 16; Stage 3 closed):** `04_contribution_roadmap/INDEPENDENT_CONTRIBUTION_ROADMAP.md` (three levels of commitment: C7 as the minimum viable contribution, a three-month checkpoint with core and extended versions, an optional long-term trajectory; no weekly pace assumed; every open item given a disposition; 11 full entries in three tiers; C7 and C12 evaluated; recommendations P1 → C7, B8, B1 with hints and acceptance criteria; evidence ladder; milestone table). Built on `04_contribution_roadmap/CONSOLIDATED_OPPORTUNITIES.md` (v1.6; its §3 ranking superseded) | `04_contribution_roadmap/` |
| 8 | Final integration, PDFs, navigation guide | Volume I PDF built and checked (2026-11-25); Volume II PDF (session 7); **Volume III PDF built and checked (session 13, 2026-11-26: 143 pages, no HARD problems)**. **Cross-volume integration and navigation guide done (session 14):** `MASTER_NAVIGATION_GUIDE.md`, `CROSS_VOLUME_INTEGRATION_REPORT.md`, `05_reference_material/QFF_STUDY_GUIDE.md`, `05_reference_material/UNRESOLVED_ISSUES_INDEX.md`. **Session 15: the student's decisions applied; Volume I build fixed (D10); all three PDFs rebuilt and checked (204, 192, 143 pages, no HARD problems). D13 and D17 approved and applied; PDFs rebuilt again. **Stage 8 complete** | `build/`, top level, `05_reference_material/` |

## 2. Chapter status

| Ch | Title | Text | Solutions | Verification script | Checks |
|---|---|---|---|---|---|
| 1 | Probability and failure rates | drafted | done | `verify_session1.py`, `verify_ch01_ch02_solutions.py` | all PASS |
| 2 | Repetition code | drafted (+ Figure 2.1); §D.5 corrected in session 2 | done | same | all PASS |
| 3 | GF(2) | drafted | done | `verify_ch03_ch04.py`, `verify_session1.py` | all PASS |
| 4 | Linear codes, Hamming | drafted | done | `verify_ch03_ch04.py`, `verify_session1.py` | all PASS |
| 5 | Qubits for QEC | drafted; §D.6 and §F corrected in session 2 | done | `verify_ch05.py` | all PASS |
| 6 | Gates and Pauli operators | drafted | done | `verify_ch06.py` | all PASS (78) |
| 7 | Quantum noise | drafted | done | `verify_ch07.py` | all PASS (53) |
| 8 | Three-qubit code | drafted (session 3); trace paragraph added (session 15) | done | `verify_ch08.py` | all PASS (81) |
| 9 | Shor code | drafted (session 3) | done | `verify_ch09.py` | all PASS (87) |
| 10 | Measuring a logical error rate (E4.1) | drafted (session 3) | done | `verify_ch10.py` | all PASS (57) |
| 11 | Stabilizer formalism | drafted (session 4) | done | `verify_ch11.py` | all PASS (80) |
| 12 | Check matrices, symplectic product | drafted (session 4) | done | `verify_ch12.py` | all PASS (65) |
| 13 | CSS codes, Steane, E5.1 | drafted (session 4) | done | `verify_ch13.py` | all PASS (64) |
| 14 | Clifford circuits, tableaux, Stim; E6.1, E6.2 | drafted (session 4b) | done | `verify_ch14.py` | all PASS (50) |
| 15 | Stim's language: detectors, observables, DEM | drafted (session 4b) | done | `verify_ch15.py` | all PASS (49) |
| 16 | Rotated surface code: layout, checks, logicals, distance, CNOT order | drafted (session 5) | done | `verify_ch16.py` | all PASS (65) |
| 17 | Repeated syndrome extraction, detection events, E7.1 | drafted (session 5) | done | `verify_ch17.py` | all PASS (68) |
| 18 | Decoding I: problem, degeneracy, lookup tables, decoding graphs | drafted (session 6) | done | `verify_ch18.py` | all PASS (53) |
| 19 | Decoding II: MWPM, weights, union-find; E8.1, E8.2 | drafted (session 6) | done | `verify_ch19.py` | all PASS (52) |
| 20 | Noise models revisited: three levels, Stim's four settings, single faults, mechanisms, DEP/TWIN | drafted (session 10) | done | `verify_ch20.py` | all PASS (28) |
| 21 | Monte Carlo statistics for rare failures: intervals, tests, multiple comparisons, E3.2, E9.1 exact bounds | drafted (session 10) | done | `verify_ch21.py` | all PASS (32) |
| 22 | Thresholds: theory, crossings, per shot vs per round, fits, bootstrap, pilot windows | drafted (session 11) | done | `verify_ch22.py` | all PASS (33) |
| 23 | The Phase 9 investigation, read critically (E9.3) | drafted (session 11) | done | `verify_ch23.py` | all PASS (33) |
| 24 | Correlated errors, correlated matching, paired comparisons (McNemar, $R$, TWIN) | drafted (session 11) | done | `verify_ch24.py` | all PASS (29) |
| 25 | The Phase 10 investigation, read critically (E10.1–E10.5) | drafted (session 12) | done | `verify_ch25.py` | all PASS (44) |
| 26 | Reproducibility, testing and what evidence means (real planted-bug run and reproduction) | drafted (session 12) | done | `verify_ch26.py` | all PASS (25) |
| 27 | Designing follow-up investigations (designs for B4 and R at d = 13) | drafted (session 12) | done | `verify_ch27.py` | all PASS (19) |

"Drafted" = all sections A–K present, every number recomputed by script, repository references checked against
the source code on 2026-11-25. No chapter has had human expert review.

Per-chapter checks done (master prompt §14): definitions; derivations re-done by hand and numerically;
worked examples recomputed; notation consistent with the repository (qubit order, syndrome bit = 1 for
eigenvalue −1, depolarizing $p/3$); file and function names checked by `grep`/reading; prerequisites linked to
QFF sections; exercise answers computed by script; citations labelled (recalled ones UNVERIFIED).

## 3. Verification status

**Session 16 (2026-11-26): Stage 7 (the student's "Stage 3"), the independent contribution roadmap.**
- New: `04_contribution_roadmap/INDEPENDENT_CONTRIBUTION_ROADMAP.md`. Updated pointers only: the folder README, consolidated document
  v1.6 (header, a "superseded" note on §3, §7 row), unresolved-issues index §6, navigation guide §A/§D/§G, companion README, learning
  roadmap v1.2, project context (§7, §10, §12; two stale lines), integration report §10. No chapter, solution, verification script or
  build file changed, so no chapter script, QC script or PDF was re-run.
- Re-checked read-only today (scratchpad code, real output in the roadmap §12): C7's effect on E6.2 (293 → 287 random points; 14.65 →
  14.35 expected misses; tail 0.607 → 0.576; six near-1 values); C12 on the $d = 3$ surface code (256 of 512 fail; rate(0.5) = 0.5;
  default raises; `high=0.4` gives the pinned 0.07528).
- New details recorded in the roadmap (not proposals to change code):
  - (a) the repetition code's break-even is ½ itself, so `high=0.4` also raises there. My first check wrongly expected it to work;
  - (b) the reproduction judge compares CSV cells and the JSON verdict only (`src/qec/reproduce.py`), so after a C7 fix a regenerated
    E6.2 summary would differ from the stored JSON without being flagged;
  - (c) `decoders.fault_set_terms` builds its decoder from the circuit given, so B1's control changes the decoder's weights too (a
    design decision left to the student).
- Revision v1.1 (same session; the student approved v1's priorities and asked for it). §1 now has three levels: Level 1 = C7 (+ C6),
  the minimum viable independent contribution, gated by Checkpoint B plus Chapter 10 §D.1–D.4; Level 2 = a three-month Builder Club
  checkpoint (core about 20–30 h, extended about 45–70 h: understanding, exercises, verification from raw data, P1 if reached);
  Level 3 = the optional long-term trajectory. No weekly pace is assumed; §10 lost its cumulative weeks. Pacing sentences in the
  navigation guide (§D, §E) and the learning roadmap (v1.2 note) are marked as illustrations. Found and fixed (demonstrable,
  L52): the learning roadmap's minimum path claimed 32–48 h although its items 1–3 alone total 41–47 h.
- End-of-session checks: see the learning log. Committed with the student's permission (Stage 3 documentation and learning log only).

**Session 15 (2026-11-26): finishing Stage 8 with the student's six decisions.**
- Applied (approved): Volume I build transformation 8 (D10: 41 lists, not 12; front matter now viii); Chapter 14 prerequisite note
  for Theorem 14.1 (D16); project explanation §7.4–§7.5 separate the exact $d = 3$ count from the HYPOTHESIS about PyMatching (N14);
  notation kept and explained where it occurs (D4: Chapter 1, Chapter 2 §D.7, solution 5.2). Repository proposals carried forward to
  Stage 3, not implemented.
- Inspected, not written: Appendices A and B (D13). Everything planned is taught in chapters or QFF Required sections except the
  **trace** (new D17: used from Chapter 8 (8.2), defined only in Chapter 11 §D.5; Chapter 11 §B cites a QFF section that does not
  mention it). Proposals in `CROSS_VOLUME_INTEGRATION_REPORT.md` §11 wait for approval. One wording of my own proposal corrected
  before it was recorded (the projector/trace fact needs basis independence).
- Before building, the old and new Volume I `transform` were compared on every Volume I source (non-blank lines identical; 41
  insertions, each looked at). PDFs rebuilt: Volume I 204 pages, Volume II 192, Volume III 143; every checker **no HARD problems**;
  five pages looked at (`build/README.md`, last section).
- Later in the session (approved): D13 (mapping table replaces the planned appendices) and D17 (trace defined in Chapter 8 §D.1 with a
  worked mini-example; five checks added to `verify_ch08.py` first, now 81; Chapter 11 §B corrected; glossary v2.2). All three PDFs
  rebuilt again (206, 192, 143 pages; no HARD problems; Volume I page 108 looked at).
- Re-run, outputs byte-identical to the saved ones: `verify_session1.py`, `verify_ch01_ch02_solutions.py`, `verify_ch05.py`,
  `verify_ch14.py`, `qc_volume1/2/3.py`. End-of-session checks: see the learning log. Nothing committed.

**Session 14 (2026-11-26): cross-volume integration and navigation (master prompt Stage 8; the student's "Stage 2").**
- New: `MASTER_NAVIGATION_GUIDE.md` (overview, 27-row navigation table with prerequisites extracted from every chapter's section B,
  learning order, minimum path, complete path, postponable sections, checkpoints A–I); `CROSS_VOLUME_INTEGRATION_REPORT.md`;
  `05_reference_material/QFF_STUDY_GUIDE.md`; `05_reference_material/UNRESOLVED_ISSUES_INDEX.md`; `verification/qc_integration.py`
  (read-only checker over all companion Markdown files) and its saved output.
- Fixed (documentation/navigation only; report §3, N1–N8): QFF mapping v1.1 (a wrong Chapter 1 reference, twice; two false "the book
  cites it" statements; Homework 2 described as a contrast, not a threshold analogue, after reading it in full); roadmap v1.1 (minimum
  path now includes the four sections Chapter 8 uses; Checkpoint B 0-based; stale pointer; McNemar's chapter); project explanation
  (0-based three-qubit checks; "~1%" labelled UNVERIFIED; "every code of size 5 or bigger" limited to the simulated 5–11); syllabus
  correction note (statistics track, Chapter 14 at L1, missing edges; appendix statuses); glossary v2.1 (duplicate merged); stale
  status in README, project context, consolidated document (v1.4: T2 resolved, T5), open questions (D2, D4, D5 notes; D11–D16 added).
- Found by my own checks before they reached the text: the guide's first "lighter" list contradicted later chapters' citations
  (Chapter 9 §D.8, 14 §D.7, 21 §D.9; Chapter 20 §D.6 is cited by 25 §D.7); Chapter 10 §D.1/§D.5 need Chapter 9; a role misassignment
  of three QFF sections; an unsupported "complete" for the bibliography. All corrected.
- Verification (real output, report §8): `qc_integration.py` 0 HARD, 0 SOFT (79 files, 1,372 references, 235 links, 388 QFF
  references, 180 repository names), output deterministic; `qc_volume1/2/3.py` byte-identical to saved outputs; `pytest -q`
  716 passed (65.09 s); path test 43 passed; `build_report.py --check` up to date; `git diff` over all protected paths empty. Chapter
  verification scripts not re-run (no chapter changed); PDFs not rebuilt. Nothing committed.
- Waiting for the student: D10 + D11 (Volume I build change, then rebuild all PDFs), D13 (Appendices A/B), D16 (one sentence in
  Chapter 14), N14 (pitch wording), D4 (notation), repository proposals.

**Session 13 (2026-11-26): the Volume III PDF.**
- New `build/volume3/build_volume3.py` and `check_volume3_pdf.py` (copy-and-adapt of Volume II's; Volume I and II build files unchanged, L36, L48). Output
  `docs/learning_companion/build/QEC_Volume_III_Noise_Thresholds_Experiments.pdf` (git-ignored): **143 pages**, 253 bookmarks; Chapters 20–27 printed pp. 1–95; Appendices A–C from PDF page 105.
- **Build problems found and fixed (build only; no source changed):**
  - the title page's `\\[2mm]` was read as display maths ("Missing $ inserted");
  - a missing superscript glyph ⁸ (Example 24.3), mapped in the preamble copy;
  - **20 doubled "(Vol. I) (Vol. I)" markers** and one marker split inside a section range, because Volume III's sources write the marker themselves (the XREF pattern now takes a range and an existing marker; a marker wrapped onto the next line is joined first; a new HARD check guards it).
- `check_volume3_pdf.py` on the final build: **no HARD problems**.
  - Coverage: 2,367 source items found; 19 equation tags; exercises/solutions 89/89.
  - Links and markers: 403 links, 0 dangling; 72/72 in-volume links; 28/28 "(Vol. I)" and 32/32 "(Vol. II)" markers; 0 doubled.
  - Typesetting: 0 missing glyphs; 1 overfull box (4.9 pt, a table header, no visible overlap). SOFT: 5, all looked at (two ASCII-summary lines confirmed by eye on PDF pp. 77 and 88, L49).
- **Visual inspection** of 14 rendered pages: cover, contents, front matter, equation pages ((20.2)–(20.3), (21.5), (24.3)–(24.4)), the widest tables (Chapters 23, 25, 27), two ASCII summaries, the three appendices.
- Remaining cosmetic issues: 6 of 17 code blocks at 5.5–6 pt (the long-line visual summaries); a gap at the end of the first bibliography page; slightly wide spaces at code breaks; a few nested parentheses.
- No scientific claim, source file, code or data changed. Nothing committed.

**Session 12 (2026-11-26): Volume III, Chapters 25–27, and the Volume III completion review.**
- Wrote `verification/verify_ch25.py` (44), `verify_ch26.py` (25), `verify_ch27.py` (19) *before* the texts, then `ch25_phase10_critical.md`, `ch26_reproducibility_evidence.md`,
  `ch27_designing_followups.md` and their solutions. Re-derived from raw files (L24): all H0–H5 verdicts by their written rules, E10.1's exact ranges, E10.4–E10.5, the crossings table, the
  provenance of all 23 results files. Read-only `git` checks of the Phase 10 plan's history (L45).
- Real runs (L46): `scripts/mutation_check.py` → **140 of 140 planted bugs caught** (8 min 59 s); `scripts/reproduce_all.py --only` four steps → all OK, three CSVs identical. Both wrote only outside the
  repository; record in `verification/run_mutation_and_reproduction.output.txt`.
- Wrong hand predictions, recorded in the chapters: $\Pr(\ge 5 \text{ of } 34)$ (0.093 → 0.026); the full tier's size (22, not more); template holes (88, not 48); Ch 27's cost exponent, crossing-sd range, detectable shift
  (1.41e-4), $R$'s half-width (±6%, not ±14%). Script bugs fixed: a meaningless slice, a vacuous assert, missing synthetic fields.
- Computed, not predicted: the dirty flag's scope (`src/`, `scripts/`, `pyproject.toml`); H4 also holds with $d = 5$ and $d = 7$ baselines; the log-linear growth factors 1.45/1.51.
- **Volume III completion review:** `03_volume_experiments/VOLUME_III_COMPLETION_REPORT.md`. Results:
  - `qc_volume3.py`: 8 chapters, 89 exercises, 102 names, 147 tags, no hard problems, 0 soft notes;
  - all 56 forward references from Volumes I–II resolved by topic;
  - no overclaiming language;
  - one path-test false positive fixed (a phrase joining the words scripts and plots with a slash read as a missing path; reworded).
- New open question A17; no new documentation errors found in the repository (two observations recorded in the chapters). Glossary v2.0; opportunities v1.3.
- End of session: all 28 companion scripts re-run under random hash seeds, every output byte-identical to the saved one: **1,341 checks, all PASS** (1,253 + 88).
  `pytest -q`: first run 715 passed, 1 failed (the path test caught my own PROGRESS.md note quoting a slash-joined phrase); after rewording, **716 passed** (64.14 s).
  `build_report.py --check`: up to date. `git diff HEAD` over all protected paths: **empty** (this session changed nothing outside the companion folder). Nothing committed.

**Session 11 (2026-11-26): C13–C14 notes; Volume III, Chapters 22–24.**
- C13–C14 applied at the student's request: dated correction notes appended below the plan in the docstring of `scripts/phase3_calibration.py` and below E3.2's plan table in
  `logs/experiment_log.md`. The original wording is kept, and both notes say they were written after the experiment. The script's code is identical apart from the docstring (checked by
  comparing the parsed code); `--help` works.
- Wrote `verification/verify_ch22.py` (33), `verify_ch23.py` (33), `verify_ch24.py` (29) *before* the texts, then `ch22_thresholds.md`, `ch23_phase9_critical.md`,
  `ch24_correlated_matching_paired.md` and their solutions. Re-derived from raw files (L24):
  - all 32 pair crossings, the headline scaling fit, E9.4's table, the 8 pilot windows;
  - all 440 Sinter-vs-seeded Fisher tests;
  - all 422 E10.3 ratio rows and the E10.1 paired counts.
- Wrong hand predictions, recorded in the chapters:
  - `per_round_sigma` slope (0.2591 → 0.2545); χ² limit (1.36 → 1.37);
  - the unit test's tail (0.032 → 0.0028); Ex 22.4 (0.0345 → 0.0352);
  - $X$ fails more at 246 → 249 of 250 points; "drift 30 times the width" (16 full widths);
  - my reading of the scaling-fit panel (corrected from the residuals, L44);
  - E10.1's `probability_1` (it is the probability of exactly that fault and no other);
  - Ex 24.4 (0.0080 → 0.0079); Ex 24.5 (1.30 → 1.29).
- New findings (computed, not predicted), filed as proposals:
  - **C16**: only 1 of the 6 single faults that fool correlated matching flips the observable; 5 are false alarms.
  - **A16**: recalled claims in Chapters 22–24.
  - Also observed: the $X$-basis local slope at $d = 7$ is 2.5 se above $(d+1)/2$; a $1/d$ extrapolation of the per-round crossings is unstable (0.0089 vs 0.0082).
- Citations verified (S11): Efron (1979), McNemar (1947), Aharonov–Ben-Or arXiv records; Wang–Harrington–Preskill arXiv re-checked (journal not confirmed).
- `qc_volume3.py`: no hard problems, no soft notes (5 chapters, 81 names). Pandoc: one unparsed `$` fixed (L22). Path test: 43 passed.
- End of session: all 25 companion scripts re-run under random hash seeds, every output byte-identical to the saved one: **1,253 checks, all PASS** (1,158 + 95).
  `pytest -q`: 716 passed (66.49 s). `build_report.py --check`: up to date. `git diff` over protected paths: only the two intended C13–C14 notes (`scripts/phase3_calibration.py`
  docstring +16 lines, `logs/experiment_log.md` +13 lines, no deletions). Nothing committed.

**Session 10 (2026-11-26): Volume III, Chapters 20–21.**
- Wrote `verification/verify_ch20.py` (28 checks) and `verification/verify_ch21.py` (32 checks) *before* the chapter texts (L11), then
  `03_volume_experiments/ch20_noise_models.md`, `ch21_monte_carlo_statistics.md` and both solutions files. Re-derived from raw files (L24):
  E10.3 part A (`results/phase10_compare.csv`), E3.2 (`results/phase3_calibration.csv`, all 6,000 counts), E9.1 (`results/phase9_low_p_check.csv`/`.json`,
  including one pair of bounds recomputed from all 1.7 million fault triples).
- Wrong hand predictions, recorded in the chapters: $q_2$ rounding; family-wise error 0.00996 (is 0.00995); follow-up tails (0.038/0.0084; are 0.0118 for 7
  and 0.0032 for 8 misses); Poisson tail within 2% (is 8.7% too large). Script bugs fixed: one vacuous check (dict vs list), one too-tight tolerance.
- New findings, filed as proposals only: **C13** (E3.2's false-alarm rate is about 1.1%, not "about 2%"), **C14** (the power remark's "8 standard deviations
  above the limit" is 5.4σ above the limit), **C15** (optional mechanism-level explanation for `docs/noise_models.md`), **R14** (calibration never repeated at
  small rates), **A15** (recalled content claims in Ch 20–21). Verdicts and conclusions of E3.2, E9.1, E10.3 unchanged.
- Citations: Fisher (1922) and Bonferroni (1936) verified by web search (S10; citations only; A12 partly closed).
- `verification/qc_volume3.py` (new copy-and-adapt): no hard problems, no soft notes; 35 names resolved. Cross-references hand-checked against the headings of
  Chapters 1, 6, 7, 10, 14–19 (one wording corrected: the "garden of forking paths" is in Chapter 10's references, not its §D.4). Pandoc: no unparsed `$`.
- End of session: all 22 companion scripts re-run under random hash seeds, every output byte-identical to the saved one: **1,158 checks, all PASS**
  (1,098 + 60). `pytest -q`: 716 passed (36.51 s). `build_report.py --check`: up to date. `git diff` over all protected paths: empty. Nothing committed.

**Session 8 (2026-11-26): consolidated opportunities.**
- Wrote `04_contribution_roadmap/CONSOLIDATED_OPPORTUNITIES.md`: every proposal and open question from the open questions (A1–A14, B1–B9, C1–C12, D1–D10), the
  audit's stale statements (AUD-1–8), `REPORT.md` §6, `project-state.md` §7–8 and `logs/decisions.md`, classified into seven categories. New identifiers only for items
  without one: R1–R13 (recorded by the repository about itself) and T1–T5 (textbook-only). Each open item has description, files, evidence, status, usefulness,
  prerequisites and difficulty, independence, verification and novelty. Ranked shortlist (3 + 3 + 3); recommended first contribution: **C7**.
- Re-checked today rather than copied: AUD-1–4 and AUD-7 still present; the `experiment.summarise` condition (C7) unchanged; `break_even` signature and its call
  sites (C12). One proposal strengthened: AUD-7's qualifier can say "derived for odd *d*, tested at *d* = 3, 5" (repository test plan C; Chapters 18–19).
- Checks: all 71 identifiers present (script in the session); every detailed entry has all nine fields; `pytest -q tests/test_report.py` passes (it first caught a
  table cell whose text contained "docs" followed by a slash, read as a path); Pandoc: 0 unparsed `$`. Nothing applied to code, tests, study notes or data; nothing committed.

**Session 7 (2026-11-26): the Volume II PDF.**
- Start: working tree clean at commit `42c27c3` (Chapters 18–19 committed by the student).
- New build `build/volume2/build_volume2.py` and checker `build/volume2/check_volume2_pdf.py`, copy-and-adapt of Volume I's (L36); Volume I's
  scripts, preamble and PDF untouched. Output `docs/learning_companion/build/QEC_Volume_II_Stabilizer_Surface_Decoding.pdf` (git-ignored), 186 pages,
  282 bookmarks, chapters numbered 11–19, front matter in roman numerals, solutions/glossary/bibliography as appendices A–C.
- Cross-volume references: 85 in-volume references are links; all 92 Volume I references carry "(Vol. I)" (front matter explains it).
- Overflow investigation: the 482 overfull warnings reported in session 6 came from a smoke test without the pipeline; the first real build had 38.
  Build-level fixes (no source text changed): content-based table column widths (the E5.1 table's columns overlapped), smaller font only for tables
  whose minimum widths do not fit, ragged break points and no hyphenation in inline code, a break after "arXiv:". Result: **1 overfull box (4.6 pt)**.
- Readability defects found by looking at pages and fixed in the build: 59 lists written directly under a line of text were merged into
  paragraphs (pandoc needs a blank line); the front matter was numbered 1 like Chapter 11. Two of my own first fixes were wrong and replaced: plain
  stretch in inline code opened gaps inside identifiers; a DOI break rule printed raw LaTeX inside pandoc's `\url{}`; and a regex replacement read
  `\a` as a bell character. All three were caught by the checker or by looking at the page.
- `check_volume2_pdf.py`: **no HARD problems** (H1–H13: outline order, 2,738 source items, 51 tags, exercise = solution counts, no raw LaTeX, nothing
  clipped, no missing glyph or undefined reference, chapter numbers, no dangling links, cross-reference links, Volume I markers, contents). 9 SOFT notes,
  each looked at on its page. Checker refinements, each recorded in its code: combining marks stripped (fused $\bar X$), code spans paired, H6
  exemption for tokens that occur in source code blocks, S6/S7 fallbacks reported for a human look.
- Visual inspection of 18 representative pages, 12 of them on the final build and 6 on an earlier build of the session (list in `build/README.md`). Remaining cosmetic issue: 9 of 38 code blocks at 6 pt or smaller.
- Found in the **Volume I PDF** (not fixed): the same merged-list defect (12 places) and front-matter page 1 (D10, proposal).
- Only companion documentation changed besides the build: the Volume II README's "all checks passing on" date (2026-11-25 → 2026-11-26), build README,
  open questions D7/D9/D10, the completion report's PDF item, this file. `pytest -q`, `build_report.py --check`, protected-path diff: see the end-of-session
  line in the learning log. Nothing committed.

**Session 6 (2026-11-26): Volume II, chapter group 4 (Chapters 18–19, repository Phase 8), and the Volume II QC review.**
- Start: working tree clean at commit `6241271` (Chapters 16–17 committed by the student) apart from `verification/verify_ch18.py`, written just before a usage-limit
  interruption and not yet run. Resumed from it; nothing repeated.
- Chapter 18 (the decoding problem; Theorem 18.1, every decoder fails on half the patterns; complement symmetry; minimum weight vs most likely class; lookup tables and their
  cost; decoding graphs; separate X/Z decoding: 18, 144, 132) and Chapter 19 (Theorem 19.1, matching = lightest correction, checked with my own matcher; weights
  $\log\frac{1-P}{P}$ and the $p = 0.342$ crossing; boundaries; PyMatching and ⭑ blossom; union-find traced by hand; E8.1/E8.2 re-derived; trade-offs), each with solutions and a
  script written first: **53 + 52 checks, all PASS**.
- Wrong at first and fixed after re-deriving (recorded in the chapters): Exercise 18.8's crossing (0.0263 → 0.0264); detection events per $d = 11$ shot (20 → 22.5); Example
  18.3's "two in three" (61.5%). Bugs in my own checks: `break_even`'s default upper bound, a reused variable, a three-value return unpacked as two.
- **Companion findings (elementary; proposals only):** (1) maximum-likelihood decoding equals minimum weight for $d = 3$ on a grid of $p$, and for $d = 5$ first differs at
  $p = 0.0264$ (one weight-5 pattern against 40 of weight 6); C11, B9. (2) The repository's union-find fails on exactly 3 extra weight-2 patterns at $d = 3$, all with syndrome
  $A, C, D$; the hand trace points at the peeling root; B8. (3) `decoders.break_even`'s default `high=0.5` always raises for one-letter code-capacity rates (rate(0.5) = 0.5
  exactly); C12.
- E8.1/E8.2 re-derived from `results/` (L24): every prediction, total, miss, p-value, Wilson interval and log-table cell matches; no discrepancy.
- Citations verified (records only): Edmonds 1965; Delfosse–Nickerson (*Quantum* 5, 595); Sparse Blossom (*Quantum* 9, 1600; closes the session-4 note); Bravyi–Suchara–Vargo
  (PRA 90, 032326). Content claims listed as A14.
- **Volume II QC review** (`02_volume_advanced_qec/VOLUME_II_COMPLETION_REPORT.md`): 9 chapters, 114 exercises, all paired; `qc_volume2.py` no hard problems (213 names, 128
  equation tags); all cross-references from Chapters 18–19 hand-checked (0 wrong); every forward promise into Chapters 11–19 delivered; 33 references to Volume III
  topic-consistent; census of recalled/UNVERIFIED claims (report §6); whole-volume compile: one missing glyph (ℓ in a code block) fixed, 482 overfull warnings (D9).
- End of session: all 20 scripts re-run: **1,098 checks, all PASS**, every output byte-identical (new scripts also under two random hash seeds). `pytest -q`: 716 passed
  (65.66 s). `build_report.py --check`: up to date. `git diff` over protected paths (including `docs/study/` and `logs/` before the learning-log entry): empty.
  Nothing committed.

**Session 5 (2026-11-25): Volume II, chapter group 3 (Chapters 16–17, repository Phase 7).**
- Start: working tree clean at commit `c948f9a` (branch `study`); resume files read (CLAUDE.md order, master prompt, this file).
- Chapter 16 (layout in the repository's coordinates, commutation proof and the $2(d-1)^2$ overlapping pairs, why each side has one type, counts and $k = 1$, logical
  operators, a proof of distance $d$ for every odd $d$ by the column argument, the 8 weight-3 $Z$ logicals of $d = 3$, the syndrome circuit, two CNOT-order rules derived and
  demonstrated (an inconsistent order makes noiseless detectors random), hook shapes, the first round as encoder) and Chapter 17 (why rounds repeat, detector XORs checked
  against Stim's own conversion, history ⇄ events, 19 single faults in space-time, the phenomenological decoding graphs 40 + 18 (+18 mixed) derived by hand, the E7.1 formulas
  derived, every E7.1 number re-derived from the CSV/JSON), each with solutions and a script written first: **65 + 68 checks, all PASS**.
- Wrong at first and fixed after re-deriving (recorded in the chapters): the backward image of $Z_a$ for an $X$-type check ($Z_aX_{\text{supp}}$, not $X_aX_{\text{supp}}$); the
  Example 17.3 shot count (20,817, not 20,816); the number of reset-noise locations per measure qubit (4, not 3; printed only). Two bugs in my own checks (Stim merges
  consecutive `CX` lines without `TICK`; an exact float comparison).
- **Companion finding (elementary; proposal C8, not applied):** the "unexplained ~0.001" of the $X$/$Z$ firing gap in `docs/study/phase7.md` is a position effect. In first-order
  enumeration with the repository's own functions, the $H$ term is exactly $8p/3$; own-CNOT terms are equal for both types; neighbouring-CNOT terms are equal for checks in equivalent
  positions ($d = 3$ pair; interior of $d = 7$) but 88 vs 72 $p/15$ for the note's $d = 5$ pair. Found in a scratchpad exploration first, then pinned in `verify_ch17.py`. C9: the note
  could cite Chapter 16's distance proof for $d \ge 7$.
- E7.1 re-derived from `results/` (L24): every cell of the log's table matches the CSV; all 240 predictions equal Stim's error model ($4\times10^{-13}$); 232 p-values (SciPy) and
  Wilson intervals reproduced; no discrepancy found.
- Citations verified (records only): Dennis et al. (J. Math. Phys. 43, 4452), Fowler et al. (PRA 86, 032324), Kitaev (Ann. Phys. 303, 2), Bravyi–Kitaev (arXiv), Bombín–Martin-Delgado
  (PRA 76, 012305), Tomita–Svore (PRA 90, 062320). Content claims listed as A13.
- `qc_volume2.py`: no hard problems; 90 exercises in Chapters 11–17, all paired. Every "Chapter N §D.k" reference from the new files hand-checked against its heading (29, all
  right). Pandoc: 0 unparsed `$`; scratchpad Tectonic compile of Chapters 16–17 + solutions: 0 missing glyphs (152 overfull warnings, D9).
- End of session: all 18 scripts re-run: **993 checks, all PASS**, every output byte-identical to the saved one (new scripts also under two random hash seeds). `pytest -q`: 716 passed
  (64.77 s). `build_report.py --check`: up to date. `git diff` over protected paths (including `docs/study/` and `logs/` before the learning-log entry): empty. Nothing committed.

**Session 4b (2026-11-25): Volume II, chapter group 2 (Chapters 14–15), and open question D8.**
- Start: working tree clean at commit `3e4b944` (Chapters 11–13 committed by the student).
- Chapter 14 (Clifford circuits, Gottesman–Knill, the repository's tableau rules derived and checked against matrices, ⭑ measurement
  theorem, Pauli frames, E6.1/E6.2) and Chapter 15 (Stim instructions, measurement record, detectors and observables on a hand-written
  repetition-code circuit, exact detector probabilities, the detector error model, merging, `decompose_errors`, the generated
  surface-code circuit and its counts), each with solutions and a script written first: **50 + 49 checks, all PASS**.
- Wrong at first and fixed after re-deriving (recorded in the chapters): two decimal evaluations of (15.1); three expectations about
  Stim's output format (`SHIFT_COORDS` in `flattened()`, DEM entry count after decomposition, where a $Y$ error fires four detectors);
  two bugs in my own checks (Stim state length and single precision); one fact copied from the log (next item).
- **Repository finding (minor, proposal only):** E6.2's log says 7 circuits have a single possible record; the CSV has 13. In 6, the
  stored probability is $0.99999999999999xx$ (rounding), and `experiment.summarise` (`0.0 < expected < 1.0`, no tolerance) counted them as
  random: 293 instead of 287 points; chance of $\ge 14$ misses 0.607 instead of 0.576. Verdict unchanged. Open questions C6–C7.
- **D8 closed** (`investigate_d8_steane_decoders.py`, 19 checks): the joint and separate Steane decoders disagree on 3,584 errors but tie
  syndrome by syndrome (equal coset weight enumerators), so their counts by weight agree; both are most-likely-class decoders at the five
  tested $p$; under a biased channel the tie breaks. Elementary, not a discovery. The figure "11,638" in the request matches no quantity in
  the data (reported to the student). Chapter 13 §D.5 updated accordingly.
- Citations verified (records only): Aaronson–Gottesman (PRA 70, 052328); Higgott PyMatching (arXiv:2105.13082; no journal version found).
- `qc_volume2.py`: no hard problems after replacing four glob patterns written as paths; 65 exercises in Chapters 11–15, all paired. Every
  cross-reference from Chapters 14–15 hand-checked. Render smoke test (scratchpad) of Chapters 13–15: compiles, 0 missing glyphs, 0 unparsed
  `$`.
- End of session: all 16 scripts re-run: **860 checks, all PASS**, every output byte-identical to the saved one (new scripts also under random
  hash seeds). `pytest -q`: 716 passed (64.47 s). `build_report.py --check`: up to date. `git diff` over protected paths (including
  `docs/study/`): empty. Proposals C4–C5 for `docs/study/phase5.md` recorded, **not applied**. Nothing committed.

**Session 4 (2026-11-25): Volume II, chapter group 1 (Chapters 11–13).**
- Start: working tree clean at commit `aee5f60` (branch `study`); resume files read in the order of `CLAUDE.md`.
- Wrote Chapters 11 (stabilizer formalism), 12 (check matrices, symplectic product) and 13 (CSS codes, Steane, E5.1),
  each with solutions and a verification script written before the text: 80 + 65 + 64 = **209 checks, all PASS**.
  Caught before reaching the text or fixed in it: one wrong hand prediction ($\bar X g_1$ of the five-qubit code); two
  badly specified checks in the Ch 13 script (one could not fail); two wrong exercise drafts (11.11(b) asked for a
  weight-2 $\bar Y_1$ that does not exist; 13.13 used a self-dual code with $k = 0$). All recorded in the chapters'
  verification records.
- New observation (Ch 13 §D.5; open question D8): for the Steane code, joint and separate decoding give the same failing
  counts at every weight (enumeration, two implementations); not derived.
- Six citations verified against publisher/arXiv records (Calderbank–Shor; Steane 1996 Proc. R. Soc.; Laflamme et al.;
  Bennett et al.; Calderbank–Rains–Shor–Sloane; Vardy). Citations only, not content.
- `qc_volume2.py` (new; cross-references across Volumes I–II): no hard problems; 41 exercises, all paired with solutions.
  Every "Chapter N §D.k" reference from Chapters 11–13 was also checked by hand against the heading it names.
- Render smoke test (scratchpad only; the Volume I pipeline is untouched): Chapters 11–13 + solutions compile with Pandoc
  3.13 + Tectonic using the Volume I preamble and fonts. It found (and the sources were fixed for) 25 inline-maths spans with
  a space before the closing `$` (my first automatic fix damaged 8 lines across line breaks; repaired by hand and
  re-checked), and `\setminus`, whose glyph the maths font lacks (now `\smallsetminus`; 0 missing glyphs).
- End of session: all 12 `verify_*` scripts plus the A10 script re-run: **742 checks, all PASS**; Volume I outputs
  byte-identical to the saved ones; Chapter 11's output made order-stable (a printed Python set) and confirmed identical under
  random hash seeds. `pytest -q`: 716 passed (65.04 s). `build_report.py --check`: up to date. `git diff` over all
  protected paths: empty. Nothing committed.

**Session 3 (2026-11-25):**
- Start: working tree clean at commit `6349e27`; resume files read in the order of `CLAUDE.md`.
- Wrote Chapters 8, 9, 10 with solutions; each verification script written *before* the text (L11). First runs caught
  22 wrong hand predictions (all re-derived by hand, listed in the chapters' verification records); two were
  findings about the repository (tie-break of `StabilizerCode`, open question B7; the 108/54 row of the Shor table).
- Open question A10 closed with `verification/investigate_a10_cnot_order.py` (82 checks): Stim's rotated circuits have
  fault distance $d$ ($d$ = 3, 5, 7, both bases); a hook-aligned CNOT order gives $(d+1)/2$.
- Bibliography: 12 citations verified against publisher/arXiv/library records (A6, A8 closed; A9 partly); one
  discrepancy recorded (A11, Knill–Laflamme).
- Volume I QC: `verification/qc_volume1.py` (structure, exercise/solution pairing, 138 names and all paths resolve,
  cross-references, equation tags): no hard problems. Hand review of cross-references corrected 15 of them.
- End of session: all nine `verify_*` scripts plus the A10 script re-run; every output byte-identical to the saved
  one: **451 + 82 checks, all PASS**. `pytest -q`: 716 passed (65.61 s). `build_report.py --check`: up to date.
  `git diff` over all protected paths: empty. Nothing committed.

**Session 2 (2026-11-25, after the Claude Code upgrade):**
- Protected files: `git diff --stat b7c7b25 HEAD` over `src/ tests/ scripts/ results/ figures/ notebooks/ REPORT.md
  README.md project-state.md` is empty; commit `ec6d5db` touched only the companion and appended to
  `logs/learning_log.md`. Working tree was clean at the start of the session.
- All five companion scripts re-run in the project `.venv` (system `python3` lacks `qec`; always
  `source .venv/bin/activate` first): the four session-1 outputs are byte-identical to the saved ones (100 PASS);
  `verify_ch06.py` 78 PASS; `verify_ch07.py` 53 PASS. Total **231 checks, all PASS**. (Session-2 scripts end with
  "All checks passed." like session 1's; an earlier "ALL PASS" ending had inflated a `grep -c PASS` count by one.)
- `pytest -q tests/test_report.py` (the path-mention test): 43 passed after every edit. End of session: full
  `pytest -q` -> 716 passed in 35.19 s; `build_report.py --check` -> up to date; `git status` shows changes only in
  `docs/learning_companion/` and 28 lines appended to `logs/learning_log.md`. Nothing committed.
- Review of Chapters 1–5 (targeted: every tagged formula in Ch 1, 3, 4; Ch 2 §D.3–D.5, §D.7; all of Ch 5): no
  mathematical errors found beyond the two external-review items, which were fixed (open question D6).

**Session 1:**

- Repository health (2026-11-25): `pytest -q` → **716 passed** (first run 69.66 s before the companion existed;
  final run 64.64 s with the finished companion in place); `build_report.py --check` → up to date. Not run:
  mutation check, reproduction script.
- Protected files (2026-11-25, end of session): `git status` shows only `logs/learning_log.md` modified (24 lines
  appended, 0 removed) and `docs/learning_companion/` new. No change to `src/`, `tests/`, `scripts/`, `results/`,
  `figures/`, `notebooks/`, `REPORT.md`, `README.md`, `PLAN.md`, `project-state.md`, `CLAUDE.md`, or the other
  `docs/` and `logs/` files.
- Companion verification scripts: 4 scripts, **100 checks, all PASS** (59 + 9 + 13 + 19), outputs saved in
  `verification/*.output.txt`. See `verification/README.md`.
- Figure 2.1 palette validated with the dataviz validator (all checks pass; contrast warning handled with
  direct labels and markers).

## 4. Design decisions (all sessions)

| # | Decision | Reason | Alternative considered |
|---|---|---|---|
| L1 | Companion lives in `docs/learning_companion/`, Markdown + LaTeX maths, mermaid for flowcharts | Master prompt §15–16; renders in Obsidian/GitHub | HTML artifacts: rejected (user asked for editable files) |
| L2 | Educational order, not phase order (probability and repetition code before GF(2)) | Master prompt §8; motivation before abstraction | Phase order 0→11 |
| L3 | Quantum basics as recap + new QEC-specific material only; QFF sections mapped as Required/Supplementary/Optional/Skip | User's instruction not to finish QFF first; avoid repetition | Full quantum computing course: rejected |
| L4 | Solutions in separate files; hints in chapters | `CLAUDE.md` "hints before solutions" + master prompt §9.I | Inline solutions |
| L5 | Every non-copied number recomputed by a script in `verification/`, outputs saved | `CLAUDE.md` honesty rules; master prompt §13–14 | Hand-checked only |
| L6 | `CLAUDE.md` (interactive study mode) vs master prompt (authoring mode): master prompt governs authoring, `CLAUDE.md`'s spirit kept inside chapters | Both are the user's; master prompt §17 anticipates this | Stop and ask: rejected, since the user explicitly asked to proceed through stages |
| L7 | Proposed fixes to stale repository docs listed, not applied | Master prompt §17 | Apply directly |
| L8 | Chapters 1–5 written this session; stop at a clean checkpoint before Chapter 6 rather than start a chapter that cannot be finished | Master prompt §19 ("do not declare incomplete chapters finished") | Draft Ch 6 partially |
| L9 | From Chapter 6 on, qubit subscripts start at 0 as in the repository ($Z_0Z_1$ = `ZZI`); syllabus outlines updated | Avoid an off-by-one between book and code | Keep textbook 1-based numbering |
| L10 | External-review corrections made as targeted additions (Ch 2 §D.5 caveat with four conditions; Ch 5 §D.6 case analysis and §F footnote), plus a one-sentence matching caveat in the project explanation §4.1 | User asked for targeted fixes; the project explanation made the same claim | Rewrite the sections |
| L11 | Verification script written *before* each chapter's text; wrong hand predictions are fixed in the script only after recomputing by hand, and recorded in the chapter's verification record | `CLAUDE.md` "tests first"; Ch 6's script caught three sign errors in the draft | Write the text first |
| L12 | Substantial independent exercises (e.g. 6.17) get acceptance criteria in the solutions, not code | `CLAUDE.md` "full solution only when I ask"; preserves intellectual ownership | Give a model implementation |
| L13 | Chapters 8–10 number their theory sections D.k = syllabus k, so earlier forward references resolve | Closes D5 for the new chapters | Renumber all chapters now |
| L14 | Repository findings (tie-break, Shor-table wording, phase7 note) recorded as proposals in open questions, not applied | Master prompt §17 | Edit `docs/study/` |
| L15 | A10 settled by Stim's own fault-distance searches on re-ordered copies of the repository's circuits, built in the companion folder | Decisive, cheap (8 s), touches nothing protected | Literature only; long Monte Carlo |
| L17 | Volume II proceeds in chapter groups (11–13 = Phase 5; next 14–15 = simulation and Stim; then 16–17 surface code; then 18–19 decoding), with a PROGRESS checkpoint after each chapter | User asked for manageable groups; each group closes a repository phase or a coherent topic | One long pass |
| L18 | Chapters 11–13 use D.k = syllabus k, like Chapters 8–10 | Keeps "§11.6"-style references resolvable | — |
| L19 | The five-qubit and $[[4,2,2]]$ codes are used as teaching examples although the repository only has them as test constants | They show what CSS cannot do and what $k = 2$ breaks in `StabilizerCode`; both are fully verified in the scripts | Only the repository's three codes |
| L20 | `qc_volume2.py` is a new adapted copy, `qc_volume1.py` is left unchanged | Do not alter a script whose saved output documents Volume I | Parameterise the old script |
| L21 | Volume II PDF postponed (open question D7); only a scratchpad render smoke test now, sources fixed where it found problems | A Volume II build needs cross-volume links; better done once more chapters exist. The smoke test catches maths that will not typeset early | Build a partial PDF now |
| L22 | Inline maths is written without spaces just inside the `$` delimiters | Pandoc does not treat `$x = $` as maths | Rely on the build script's workaround |
| L23 | Chapter 15 teaches the Stim language on a hand-written two-round repetition-code circuit before the generated surface-code circuit | Every detector, DEM line and probability can be derived by hand there; the surface-code circuit then only adds size | Start from the generated circuit |
| L24 | Facts copied from the repository's logs are re-derived from the raw `results/` files, not trusted | Session 4b found the E6.2 "7 circuits" statement contradicted by its own CSV | Copy the log |
| L25 | Findings about repository files (log wording, a tolerance in `experiment.summarise`) are recorded as proposals; results files are never edited | Master prompt §17; a results file is a record of what was run | Fix them |
| L26 | A number in a request that cannot be found in the data is reported as such, not reinterpreted | `CLAUDE.md` "ask before assuming"; the work (D8) did not depend on it | Guess the intended number |
| L27 | Chapter 16 proves the distance for every odd $d$ (column argument) and uses brute force only as a check ($d = 3$ all Paulis, $d = 5$ one letter) | The repository's study note stops at $d = 5$; a proof covers $d = 7$–11 used in Phase 9 | Brute force only |
| L28 | CNOT order taught as two derived rules (collision-free layers; consistent interleaving via identity (16.4)), each demonstrated on circuits rebuilt inside the verification script | Explains *why* Stim's schedule works, not only that it does (A10) | Quote A10 only |
| L29 | Decoding graphs in Chapter 17 drawn for the repository's `twin` model | Its error model splits into two graphs with no hyperedges, so a hand count is possible; `dep` then shows what $Y$ adds | Circuit-level graph (too large to count by hand) |
| L30 | A pattern found while exploring (the $X$/$Z$ gap's position effect) is labelled an observation, pinned by a check afterwards, and filed as a proposal | Keeps "prediction before run" honest (L11) | Present it as predicted |
| L31 | Rounds are 0-indexed in formulas ($s_t$, slice $t$) and 1-indexed in words, as in `docs/study/phase7.md` | Matches both Stim's time coordinates and the study note | One convention throughout |
| L32 | Chapter 18 quantifies minimum weight vs maximum likelihood with the repository's `class_weights`, outside the decoders, and labels it "computed, not predicted" | The study note states the distinction without numbers; the scratchpad exploration came before the check (L30) | Mention the distinction only |
| L33 | Theorem 19.1 is checked with an independent matcher (BFS + subset DP) written in the verification script, not only against PyMatching | A check of PyMatching by PyMatching would prove little | Trust PyMatching |
| L34 | Union-find is taught on the repository's simplified version, traced by hand, with the published algorithm's differences stated and the cause of the gap left open (B8) | The student must be able to read E8.1; the published algorithm was not run here | Describe only the published algorithm |
| L35 | The Volume II review is a self-review; the completion report says so in its first paragraph and lists what no script can check | Honesty about the main missing safeguard | Present the QC as independent |
| L36 | The Volume II PDF build is a copy-and-adapt of Volume I's, which is left unchanged; it reads Volume I's preamble and imports its helpers | A volume-specific build that already produced a checked PDF should not change under it; reuse keeps the design identical | Generalise `build_volume1.py` into one parameterised script |
| L37 | Cross-volume references get a visible "(Vol. I)" marker, not a cross-PDF link | Remote PDF links behave differently in different readers; chapter numbers already run through both volumes | GoToR links into the Volume I PDF |
| L38 | PDF readability problems are fixed in the build (list blank lines, table widths, code breaks, page numbering), never by editing the chapters | User's instruction; the Markdown stays the source of truth for Obsidian and GitHub | Edit the sources |
| L39 | Volume III chapters number their theory sections D.k = syllabus k, like Volume II; `qc_volume3.py` is a new adapted copy of `qc_volume2.py` (L20) | Keeps references resolvable; saved QC outputs of earlier volumes stay valid | Parameterise one QC script |
| L40 | Chapter 20 explains the TWIN control by a mechanism-level theorem (20.1) and checks it three ways (matching graphs, predictions, E10.3 counts). The Fisher comparison of plain DEP vs plain TWIN is labelled "computed for this chapter, not pre-registered" | The repository states the equality as DERIVED and tested; the companion adds *why*, without presenting its own extra test as part of the repository's plan | Quote the noise document only |
| L41 | Statements inside a pre-registered plan (E3.2's "about 2%" false-alarm rate and "about 8 standard deviations" power remark) are checked by derivation and simulation; discrepancies filed as proposals C13–C14, with the advice to add a dated note rather than rewrite the plan | A plan is a historical record; the verdict is unaffected | Edit the docstring and log |
| L42 | C13–C14 corrections were applied, at the student's explicit request, as dated notes *appended* below the original plan in both places that hold it (script docstring and experiment log); the plan text and all code are unchanged (parsed code compared) | A pre-registered plan is a historical record; the student asked for notes, not a rewrite | Rewrite the plan; or annotate only the log |
| L43 | Chapters 22 and 24 teach the methods of Phases 9 and 10; Chapters 23 and 25 read the results critically. Chapter 24 uses E10.1/E10.3 only as illustrations, leaving H0–H5 and the growth of $R$ to Chapter 25 | Follows the syllabus split; avoids judging results before the methods are known | One chapter per phase |
| L44 | A reading of a figure is checked against the numbers behind it before it is written (Ch 23: the scaling-fit residuals corrected a wrong reading) | A figure can be misread; the CSV cannot | Describe the figure by eye |
| L45 | Chapter 25 checks process claims ("plan before code") with read-only `git` commands and reports what git cannot show (writing order, outside timestamps) | A critical reading must test the evidence for pre-registration too | Take the plan's word for it |
| L46 | Chapter 26 runs two repository commands for real (planted-bug check; a four-step reproduction), writing only outside the repository, with `git status` compared before and after and the full output saved as a record | "140 of 140" should be shown, not quoted | Quote `project-state.md` |
| L47 | Chapter 27's designs are plans only: costs are measured costs times stated assumptions, predictions come from a stated toy model or are labelled HYPOTHESIS, and nothing was run | The student decides which follow-up to do; a plan must not look like a result | Run a pilot to make the design concrete |
| L48 | The Volume III PDF build is a copy-and-adapt of Volume II's (L36); Volume I and II build files unchanged. Volume III's own rules: "(Vol. II)" markers; a marker already in the source (or wrapped onto the next line) is not repeated; a section range takes one marker; missing superscript digits mapped in the preamble copy | Volume III's sources write markers themselves, which Volume II's sources never did | Edit the sources to remove their markers (rejected: L38, sources are the truth) |
| L49 | Text-extraction artefacts are accepted only after the page is rendered and looked at, and are listed in the checker's CONFIRMED_BY_EYE with the reason (two ASCII-summary lines) | A HARD check may be waived only with evidence | Loosen the matcher |
| L50 | Navigation prerequisites are taken from the chapters' own section B tables (extracted by script), not from the syllabus graph; where the two disagree, the syllabus gets a dated correction note and its v1 text is kept | The tables are what each chapter actually uses; the syllabus is a historical plan | Redraw the syllabus graph |
| L51 | At integration, only demonstrable navigation/documentation errors are fixed; anything that edits a chapter source (D4, D16), a build script (D10) or the wording of a scientific claim beyond aligning it with its own evidence label (N14) is proposed | The student's instruction; chapter sources back verified scripts and PDFs | Fix everything found |
| L52 | A claim that overstates the tested range (N5(c)) or omits a label the same document gives elsewhere (N5(b)) counts as demonstrable and is fixed | It aligns the text with its own evidence; no conclusion changes | Propose it |
| L53 | The Volume I build was changed (D10) only after comparing the old and new `transform` on every source (non-blank lines identical) and after checking that the Volume II/III builds import nothing from the changed functions | L36 kept the Volume I build fixed; the student approved the change; the comparison shows it is presentation-only | Rebuild and compare PDFs only |
| L54 | Appendices A and B are not written when the inspection shows their topics already taught; the single real gap (the trace) is closed where it is first used, by proposal | The student's instruction; avoids redundant material | Write the appendices as planned |
| L55 | The roadmap supersedes the consolidated document's §3 ranking but leaves its evidence entries unchanged; every open item gets one disposition | One place for decisions, one for evidence; no history rewritten | Rewrite the consolidated document |
| L56 | An independent reproduction (P1) precedes C7 | C7 was found by Claude; the student's first work should be wholly theirs; P1 is already the minimum path's item 5 | C7 first, as in session 8 |
| L57 | B1 is recommended over B4 after Volume III | One causal question with one control; exact leading-order answer at $d = 3$; design not written in advance by the AI (B4's is in Chapter 27); builds on C8 | B4 (ranked first in session 8; fully designed in Chapter 27) |
| L58 | The roadmap states facts about C7/C12 only after re-running them read-only today, and records its own wrong prediction (C12 edge case) | `CLAUDE.md` honesty rules; L24 | Copy the session-4b/6 records |
| L59 | The roadmap's commitments are stated as levels reached by checkpoints, not as dates or weekly hours; hour figures stay, labelled approximate study hours | The student's instruction: no assumed pace, no promised results by a deadline | Keep the 4 h/week calendar |
| L16 | Bibliography checks via web search of publisher/arXiv/library records; a contradiction between two records is reported, not resolved by choice | Master prompt §13 | Choose the more common citation silently |

## 4a. Gotcha for every future session

`tests/test_report.py::test_no_document_of_the_repository_points_to_a_missing_file` scans **every `.md` under
`docs/`** (so the whole companion) and fails if a backticked or plain mention that starts with a repository folder
name (`figures/`, `results/`, `src/`, `scripts/`, `docs/`, `logs/`, …) does not exist **relative to the repository
root**. Session 1 broke it once by naming the companion's figure script by its path relative to the companion folder (the `figures` folder, file `make_figures.py`) instead of from the repository root. Rules: write
companion files either as relative links starting with `../` or `./`, or as full paths from the repository root
(`docs/learning_companion/...`); never mention a file before it exists (write "planned" instead of a path). After
writing, run `pytest -q tests/test_report.py`.

## 5. Unresolved questions

See `05_reference_material/open_questions.md` (A: items you must verify, e.g. the "around 1%" threshold;
B: open scientific questions about Phases 9–10; C: stale repository docs; D: companion issues such as PDFs).

## 6. Exact next action (for the next session)

**Stage 7 (the student's "Stage 3") is closed** (session 16): `docs/learning_companion/04_contribution_roadmap/INDEPENDENT_CONTRIBUTION_ROADMAP.md`
v1.1, approved by the student and committed. The companion's planned stages are all done. **Nothing is to be started by Claude:** no
contribution (C7, C12 or any investigation) is to be implemented by Claude. When the student starts one, Claude's role is the one in
the roadmap's §2.2 (hints in order, review after the student writes, real output only).

The student's first study action after the exams: `docs/learning_companion/MASTER_NAVIGATION_GUIDE.md` §C, Step 0 (project
explanation §1, §2, §7.1–7.3; `pytest -q`; two sentences on what the project is, in the learning log). That is milestone M0 of the
roadmap, the start of Level 2's core.

After editing any companion Markdown file: `python docs/learning_companion/verification/qc_integration.py` (project `.venv`) and
`pytest -q tests/test_report.py`. After editing a chapter: its `verify_*` script and the volume's QC script, then rebuild that
volume's PDF with its build script and checker (folders `docs/learning_companion/build/volume1/`, `docs/learning_companion/build/volume2/`,
`docs/learning_companion/build/volume3/`).
