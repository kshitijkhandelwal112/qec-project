# Volume II Completion Report

*Quality-control review of Volume II, "Stabilizer Codes, Surface Codes and Decoding" (Chapters 11–19), carried out at the end of companion session 6
(2026-11-26) by Claude (Opus 5.5), the same author who wrote the chapters. **Nothing in this volume has had independent expert review.** Nothing has been
committed.*

## 1. Verdict

All nine chapters and their solution files are complete as drafts:
- every chapter has sections A–K and a verification record;
- all 114 exercises have solution entries (the substantial independent exercises get acceptance criteria and guidance instead of model solutions, decision L12);
- every number stated in the chapters is recomputed by a script, and all those scripts pass;
- every repository path, function and test name the volume mentions exists;
- every experiment the volume discusses (E5.1, E6.1, E6.2, E7.1, E8.1, E8.2) was re-derived from the raw `results/` files rather than copied from the log;
- every forward promise from Volume I, and from earlier Volume II chapters, to Chapters 11–19 is delivered.

The volume is ready for you to study. The main remaining risks:
- **(a)** prose and reasoning errors that a script cannot catch. No expert has read the text, and the reviewer is the author.
- **(b)** literature claims that are still only recalled (§6).
- **(c)** the ASCII diagrams, which are checked against the scripts' data in Chapters 16–19 but not re-read line by line for Chapters 11–15 in this review.
- **(d)** typesetting: no Volume II PDF has been built (§7).

## 2. Completeness

| Ch | Title (short) | Repository phase | Exercises / solutions | Verification script | Checks |
|---|---|---|---|---|---|
| 11 | Stabilizer formalism | 5 | 14 / 14 | `verify_ch11.py` | 80 PASS |
| 12 | Check matrices, symplectic product | 5 | 14 / 14 | `verify_ch12.py` | 65 PASS |
| 13 | CSS codes, Steane, E5.1 | 5 | 13 / 13 | `verify_ch13.py` (+ `investigate_d8_steane_decoders.py`, 19) | 64 PASS |
| 14 | Clifford circuits, tableaux, Stim; E6.1, E6.2 | 6 | 12 / 12 | `verify_ch14.py` | 50 PASS |
| 15 | Stim's language, detectors, DEM | 6–7 | 12 / 12 | `verify_ch15.py` | 49 PASS |
| 16 | Rotated surface code | 7 | 13 / 13 | `verify_ch16.py` (+ `investigate_a10_cnot_order.py`, 82) | 65 PASS |
| 17 | Detection events, E7.1 | 7 | 12 / 12 | `verify_ch17.py` | 68 PASS |
| 18 | Decoding I: problem, lookup, graphs | 8 | 12 / 12 | `verify_ch18.py` | 53 PASS |
| 19 | Decoding II: MWPM, union-find; E8.1, E8.2 | 8 | 12 / 12 | `verify_ch19.py` | 52 PASS |
| | **Volume II** | 5–8 | **114 / 114** | 9 chapter scripts + 2 investigations | **546 + 101 = 647 PASS** |

(Exercise counts as printed by `docs/learning_companion/verification/qc_volume2.py`.)

Mechanical QC (`qc_volume2.py`, end of session 6): structure A–K in every chapter, exercise ↔ solution pairing, 213 repository names and all paths resolve,
cross-references and 128 equation tags across Volumes I–II resolve: **no hard problems, 0 soft notes**. Path test (`pytest -q tests/test_report.py`): 43 passed.

## 3. What was verified, and how

| Kind of claim | How it was checked | Where |
|---|---|---|
| Every number in the text, examples and solutions | a script per chapter, written *before* the text (decision L11); 546 checks | `verification/verify_ch11.py` … `verify_ch19.py` |
| Repository behaviour (functions, decoders, circuits) | the scripts call the repository's own functions and compare with independent code (own GF(2) rank, own symplectic brute force, own minimum-weight decoder, own matcher, own detector XORs, Stim's error model as a second route, SciPy for p-values) | Chapters 12, 13, 16, 17, 18, 19 |
| Experiments | every table cell of E5.1, E6.1, E6.2, E7.1, E8.1, E8.2 re-derived from `results/*.csv`/`.json` (decision L24); predictions recomputed independently | Chapters 13, 14, 17, 19 |
| Theorems | proved by hand in the text (DERIVED), then checked numerically on all small cases | e.g. Theorems 11.1–11.4, 12.1, 14.1, 16.1–16.2, 18.1, 19.1 |
| Open questions settled by computation | A10 (CNOT order and fault distance), D8 (Steane joint vs separate decoding) | `investigate_a10_cnot_order.py`, `investigate_d8_steane_decoders.py` |
| Cross-references | mechanical (`qc_volume2.py`) and **by hand**: every "Chapter N §D.k" reference from Chapters 11–19 was compared with the heading it names (sessions 4, 4b, 5, 6; the last two sessions found 0 wrong) | — |
| Citations | records (authors, title, journal, volume, pages, year, identifiers) checked by web search; **content not checked** unless stated | `05_reference_material/bibliography.md` (S4–S6) |
| Typesetting | Pandoc parse (0 unparsed `$` in all Volume II files); scratchpad compile of the whole volume with the Volume I preamble: compiles, 0 missing glyphs after one fix (§5) | open question D9 |
| Reproducibility | all 20 companion scripts re-run at the end of session 6: **1,098 checks, all PASS**, every output byte-identical to the saved one; the newest scripts also under two random hash seeds | `verification/README.md` |
| Repository health | `pytest -q`: 716 passed; `python scripts/build_report.py --check`: up to date; `git diff` over `src/`, `tests/`, `scripts/`, `results/`, `figures/`, `notebooks/`, `docs/study/`, `REPORT.md`, `README.md`, `PLAN.md`, `project-state.md`, `CLAUDE.md`: empty | PROGRESS.md §3 |

**What these checks do not establish.** A passing check confirms a *number* or a *computed property*, not the prose around it. A sentence can be wrong while every
number in it is right. Where a check compares the repository with itself (e.g. E8.1's predictions come from the decoders that were run), a shared mistake would not be
caught; the chapters say so where it applies (Chapter 19 §D.6, Chapter 17 §D.6).

## 4. Coherence of the learning sequence

**Dependency chain.** The volume follows the repository's phases. 11 → 12 → 13 is Phase 5: stabilizers, check matrices, CSS. 14 → 15 is Phase 6: simulation and Stim's
language. 16 → 17 is Phase 7: the surface code and detection events. 18 → 19 is Phase 8: decoding. Each chapter's prerequisite table names the exact sections it uses, in
Volume I (Chapters 1, 3, 4, 6–10) and in earlier Volume II chapters. Numbers that recur across chapters agree:
- the 8 weight-3 logicals of the $d = 3$ surface code (Ch 16 → Ch 18 → Ch 19);
- 144 and 132 failing weight-2 Pauli errors (Ch 13 → Ch 18);
- 286 decomposed error-model entries for $d = 3$, $r = 3$ (Ch 15 → Ch 19);
- the detector counts $r(d^2-1)$ (Ch 15 → Ch 17 → Ch 18).

**Forward promises delivered** (checked by reading each promise and the section that answers it):

| Promise made in | What was promised | Delivered in |
|---|---|---|
| Ch 2 §D.5 | references for the CNOT-order/fault-distance idea | Ch 16 §K (Fowler et al., Tomita–Svore; content recalled) and §D.6 (own derivation + A10) |
| Ch 3 | the decoders' problem matrices | Ch 18 §D.1, §G |
| Ch 4 §D.7 | why larger codes need cleverer decoders than tables | Ch 18 §D.3, Ch 19 |
| Ch 6 §D.7, Example 6.3; Ch 8 §D.4 | hook errors (§16.6); measuring checks prepares the code state | Ch 16 §D.6 |
| Ch 8 | ancilla faults and repeated rounds | Ch 17 §D.1–D.4 |
| Ch 9 §D.5 | degeneracy in surface-code decoding | Ch 18 §D.1–D.2 |
| Ch 13 §D.4–D.5 | joint vs separate decoding for the surface code (132 vs 144) | Ch 18 §D.5 |
| Ch 14 §J | Pauli frames explain detection events | Ch 17 §D.4 |
| Ch 15 §D.5–D.7, Example 15.3 | the CNOT order; the space-time picture; matching "made systematic"; `stim_matching` | Ch 16 §D.6; Ch 17 §D.4; Ch 19 §D.2, §D.4 |
| Ch 16 §D.5 | why the number of minimum-weight logicals matters for decoding | Ch 18 §D.5 |
| Ch 17 §D.4, §J | decoding on the space-time graphs | Ch 18 §D.4, Ch 19 §D.4 |

**Promises to Volume III (pending).** Volume II makes 33 forward references to Chapters 20–26: noise models (20), exact bounds (21), thresholds and Phase 9
(22–23), correlated matching and Phase 10 (24–25), testing (26). Each was compared with the syllabus title of its target chapter, and all are topic-consistent. They
resolve once Volume III is written.

**Difficulty.** Theory is followed by worked examples at two levels in every chapter. Optional material is marked ⭑: Chapter 14 §D.5; Exercise 16.10; the blossom
paragraph of Chapter 19 §D.4. Estimated study time for the volume: about 45–65 hours, as in the syllabus.

## 5. Problems found and fixed

*In this review (session 6).*
1. **Missing glyph.** The character ℓ inside a code block of Chapter 18 §F has no glyph in the monospace font; replaced by "l (= logical vector)". A whole-volume compile
   now has 0 missing glyphs.
2. **Unexplained notation.** Chapter 18 named the $X$-type checks $a, b, c, e$ without saying why $d$ is skipped (it is the distance); one clause added.

*During authoring of Chapters 18–19 (recorded in their verification records).* Two wrong hand predictions:
- Exercise 18.8's crossing (0.0263 guessed; 0.0264);
- the expected number of detection events per $d = 11$ shot (20 guessed; 22.5).

One overstatement corrected before it reached a check: "wrong two times in three" in Example 18.3 is 61.5%. Two misdrawn or misleading diagrams fixed (Chapter 18's
decoding graph). Four bugs in my own scripts:
- `break_even`'s default upper bound;
- a reused variable name;
- a three-value return unpacked as two;
- (session 5) Stim's merging of `CX` lines.

*Earlier Volume II sessions* (details in their verification records and PROGRESS.md):
- session 4: 25 inline-maths spans and one unsupported maths glyph;
- session 4b: four glob-like paths, and a fact copied from the log that its CSV contradicts (E6.2);
- session 5: one wrong hand prediction about an $X$-type check's backward image; a glossary re-sort that moved rows, undone.

Every wrong prediction was re-derived by hand before the check was changed.

## 6. Unsupported or only partly supported scientific claims

All of these are labelled in the text. None carries a number the chapters depend on.

| Theme | Where | Status |
|---|---|---|
| Content of verified citations: Gottesman's thesis sections, Nielsen–Chuang section numbers, Calderbank–Rains–Shor–Sloane's formulation | Ch 11–14 §K | recalled; A7, A9, A12 |
| Stim fails with an error when decomposition is impossible | Ch 15 §D.6 | recalled from documentation, never triggered |
| Freedman–Meyer's parallel planar-code work; Tomita–Svore's discussion of CNOT order; that Bombín–Martin-Delgado's optimal layout is the rotated one; Dennis et al. containing the space-time picture in the form used | Ch 16, 17 §K | recalled; A13 |
| Blossom running time; Sparse Blossom's speed; Delfosse–Nickerson's complexity and weighted growth; efficient exact maximum-likelihood decoding; PyMatching's fault ids; "~1 µs per round" for real-time decoding | Ch 18 §D.2; Ch 19 §D.3–D.5, §D.7 | recalled or abstract-level; A14 |
| Decoder costs in Ch 19 §D.7 | Ch 19 §D.7 | from the literature (recalled); **not measured** by the companion |
| Maximum likelihood equals minimum weight for $d = 3$ for *every* $p$ | Ch 18 §D.2 | checked on a grid of 99 values only; B9 |
| Which simplification makes the repository's union-find worse | Ch 19 §D.5 | open; the trace *suggests* the peeling root; B8 |
| "Diagonal neighbours" as the reason for the $X$/$Z$ firing gap's position part | Ch 17 §D.6 | the numbers are enumerated; the reading is not decomposed fault by fault; C8, Exercise 17.12 |
| That fewer than $d$ faults of *any* kind never cause an undetected logical error | Ch 16 §D.6 | rests on Stim's searches (graph-like for $d \le 7$, with hyperedges for $d \le 5$), not on a proof |

Statements labelled ESTABLISHED in Volume II are standard textbook results: stabilizer formalism, CSS construction, Gottesman–Knill, Knill–Laflamme, the quantum Hamming
bound, matching as a surface-code decoder. They are cited to verified references, but their content was recalled, not re-read.

## 7. Remaining unresolved items

- **Proposals waiting for your decision** (`05_reference_material/open_questions.md`, section C; none applied):
  - C4–C5: wording in `docs/study/phase5.md`;
  - C6: E6.2 log wording (13, not 7);
  - C7: a tolerance in `experiment.summarise` (a code change, needs a test first);
  - C8–C9: `docs/study/phase7.md` (the position effect; the distance proof);
  - C10–C11: `docs/study/phase8.md` (journal citations; quantified minimum weight vs maximum likelihood);
  - C12: `decoders.break_even`'s default bound (a code change, needs a test first).
- **Open questions:** B8, B9 (above); A13, A14 (content of citations).
- **D7, the Volume II PDF:** built and checked in session 7 (`docs/learning_companion/build/volume2/`; `QEC_Volume_II_Stabilizer_Surface_Decoding.pdf`, 186 pages): no HARD problems, 1 overfull box (4.6 pt); the 482 warnings reported above came from a smoke test without the pipeline. Remaining cosmetic issue: 9 of 38 code blocks at 6 pt or smaller (D9, closed). Two defects of the Volume I PDF found on the way are recorded as D10 (proposal).
- No human has studied Volume II yet. Nothing in the learning log records your answers to its exercises.

## 8. Limits of this review

- **Self-review.** The chapters, the scripts and this review were written by the same AI. Its blind spots are shared: an error in understanding that appears in both the text
  and the check would pass. Independent review by a person who knows QEC is the main missing safeguard.
- **Prose.** No sentence-by-sentence proofreading for correctness was done in this review; it re-checked numbers, references, labels, structure and typesetting.
- **Diagrams.** The ASCII figures of Chapters 16–19 were drawn from the scripts' data and checked in their sessions. Those of Chapters 11–15 were not re-read in this review.
  Volume II has no image figures of its own; the repository figures it names exist (path test).
- **Scope.** Everything verified is about the repository's models: code capacity and Stim's four noise settings, with $d \le 11$. Nothing here is a hardware result.

## 9. Recommended next steps

1. **For you (study):** work through Volume II in order. A minimum path for the Phase 7–8 material is Chapters 15 → 16 → 17 → 18 → 19, doing at least the
   "before reading" tasks listed in PROGRESS.md and one substantial exercise (16.13, 17.12, 18.12 or 19.12).
2. **Decide** on the proposals C4–C12. Each is small; C7 and C12 touch `src/` and need a test written first.
3. **Before Volume III**, decide on D10 (fixing two presentation defects of the Volume I PDF with the Volume II build rules). The Volume II PDF was built in session 7.
4. **Volume III** (Chapters 20–27: noise models, statistics, thresholds, Phases 9–10, reproducibility, follow-up work) starts only when you ask.
