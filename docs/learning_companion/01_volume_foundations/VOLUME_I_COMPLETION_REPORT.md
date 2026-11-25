# Volume I Completion Report

*Quality-control review of Volume I, "Foundations of Quantum Error Correction", carried out at the end of
companion session 3 (2026-11-25) by Claude (Opus 5.5). Nothing here has had human expert review. Nothing has been
committed.*

## 1. Verdict

All ten chapters and their solution files are complete as drafts. Every chapter has sections A–K and a verification
record. Every exercise has a solution entry. Every number stated in the chapters is recomputed by a script, and all
of those scripts pass. Every repository path, function and test name the volume mentions exists. The chapters form
one dependency chain, and every forward promise from Chapters 1–7 is delivered by Chapters 8–10.

The volume is ready for you to study. The main remaining risks are (a) prose errors that a script cannot catch,
because no human expert has read the text, and (b) a handful of literature claims that are still only recalled
(section 6).

## 2. Completeness

| Ch | Title (short) | Exercises / solutions | Verification script | Checks |
|---|---|---|---|---|
| 1 | Probability and failure rates | 13 / 13 | `verify_session1.py`, `verify_ch01_ch02_solutions.py` | PASS |
| 2 | Repetition code | 11 / 11 | same | PASS |
| 3 | GF(2) | 11 / 11 | `verify_ch03_ch04.py`, `verify_session1.py` | PASS |
| 4 | Linear codes, Hamming | 11 / 11 | same | PASS |
| 5 | Qubits for QEC | 9 / 9 | `verify_ch05.py` | 19 PASS |
| 6 | Gates and Paulis | 17 / 17 | `verify_ch06.py` | 78 PASS |
| 7 | Quantum noise, E3.1 | 15 / 15 | `verify_ch07.py` | 53 PASS |
| 8 | Three-qubit code, E4.1 arms A/B/E | 14 / 14 | `verify_ch08.py` | 76 PASS |
| 9 | Shor code, discretisation | 15 / 15 | `verify_ch09.py` | 87 PASS |
| 10 | Measuring $P_L$, E4.1, E4.2 | 14 / 14 | `verify_ch10.py` | 57 PASS |

Total: 130 exercises, each with a solution or, for the substantial independent exercises, acceptance criteria. There
are 451 chapter checks plus 82 for the CNOT-order investigation. The session-1 scripts cover Chapters 1–4 and the
project explanation (59 + 9 + 13). The structure and pairing counts come from
`docs/learning_companion/verification/qc_volume1.py`.

## 3. What was verified, and how

| Kind of check | Method | Result |
|---|---|---|
| Every number in every chapter and solution | Recomputed by the chapter's script, usually two ways (formula and enumeration, or formula and repository function) | 451 checks PASS; all outputs byte-identical on re-run at the end of session 3 |
| Experimental numbers (E1.1, E3.1, E3.2, E4.1, E4.2) | Read directly from `results/` CSV/JSON files; intervals, p-values, $z$-scores recomputed with `stats` and independently | PASS |
| Repository references | `qc_volume1.py`: every backticked path exists; 138 `module.name`, `Class.method` and test names resolve by import / search | no problems |
| Cross-references | Every "Chapter N §D.k" resolves to a real heading; references were then checked *by hand* for pointing at the *right* heading | 15 references corrected (section 5) |
| Exercise ↔ solution pairing | `qc_volume1.py` | complete |
| Repository health | `pytest -q`: 716 passed; `build_report.py --check`: up to date | PASS |
| Protected files | `git diff` over `src/`, `tests/`, `scripts/`, `results/`, `figures/`, `notebooks/`, `REPORT.md`, `README.md`, `project-state.md`, `PLAN.md`, `CLAUDE.md`, `docs/study/`, `docs/noise_models.md`, `docs/experiment_plan.md`, `logs/` | empty (only the learning-log entry is appended at the end of the session) |
| Bibliography | Web check against publisher, arXiv and library records | 12 citations verified; 1 discrepancy recorded (A11) |
| Open question A10 (Stim's CNOT order) | New script using Stim's own fault-distance searches | **Closed**: fault distance $d$ for Stim's order; $(d+1)/2$ for a hook-aligned order |

**What the checks do not establish.** They show that the numbers and the code agree, and that references point at
real things. They do not prove that every sentence of explanation is correct, and they do not replace a human
reader.

## 4. Coherence of the learning sequence

The order is probability (1) → repetition code (2) → GF(2) (3) → linear codes (4) → qubits (5) → Paulis (6) → noise
(7) → three-qubit code (8) → Shor code (9) → measuring logical error rates (10). Each chapter's prerequisite table
names the earlier sections it needs. In Chapters 8–10, every such reference was checked against the heading it names.

The thread that runs through the volume, and that the milestone asks for, is:
- the repetition code's $3p^2 - 2p^3$ (Ch 2);
- the syndrome as $s = He$ (Ch 4);
- the clash rule and Theorem 6.3 (Ch 6);
- the $p/3$ convention and $(p/3)^w(1-p)^{n-w}$ (Ch 7);
- the same formula, the failure rule (8.5) and "worse than no code" (Ch 8);
- distance 3 and $13p^2$ (Ch 9);
- the exact formula versus Monte Carlo, judged by rules fixed in advance (Ch 10).

The forward promises made in Chapters 1–7 ("Chapter 8 §8.7", "Chapter 9 §9.6", "Chapter 10 §10.4", and so on) all
resolve to the matching D-sections, because Chapters 8–10 use D.k = syllabus k.

**Milestone check.** The syllabus milestone ("derive the three-qubit code's logical error rate, explain why it fails
under depolarizing noise, walk someone through `figures/phase4_logical_error.png`") is covered by Chapter 8 §D.6–D.7
and Chapter 10 §D.5, with exercises 8.6, 8.7, 8.12 and 10.11 as self-tests.

## 5. Problems found and fixed in this review

| # | Problem | Where | Fix |
|---|---|---|---|
| 1 | Cross-reference used the syllabus number "Chapter 4 §4.4" where the chapter's heading is §D.3 | Ch 6 §B | Corrected |
| 2–11 | Ten back-references in the new chapters pointed at a neighbouring section (e.g. Ch 1's binomial is §D.2, not §D.3; Monte Carlo §D.5; intervals §D.7; Ch 4's syndromes §D.3 and distance §D.4; Ch 3's rank §D.6) | Ch 8 §B (2); Ch 9 §B, §D.4 (2); Ch 10 §B, §D.2, §D.4 (6) | Corrected |
| 12–15 | Four forward references to the wrong later chapter (ancilla faults / repeated rounds → Ch 17, not 16; degeneracy in surface-code decoding → Ch 18–19, not 17) | Ch 8 §D.4, §J; Ch 9 §D.5, §J | Corrected |
| 16 | Shor-code blocks numbered 1–3 while qubits are 0–8, never stated | Ch 9 §D.2 | Convention stated explicitly |
| 17 | Historical claim "the first quantum error-correcting code" unlabelled | Ch 9 §C | Labelled ESTABLISHED, with the verified citation |
| 18 | "Google's Stim" remark unverified (A8) | Project explanation §7.3 | Rewritten from the Stim paper's author line |
| 19 | Chapter 2 §D.5 said Stim's gate order preserving distance was UNVERIFIED | Ch 2 §D.5 | Now cites the A10 investigation (SIMULATED with Stim's searches) |

**Mathematical errors.** None was found in the text of Chapters 1–7 in this review; session 2 had already reviewed
Chapters 1–5. Note the limitation in section 7: this review did not re-derive every formula in Chapters 1–7 by
hand; it relied on their verification scripts and records.

While Chapters 8–10 were drafted, the scripts caught 22 wrong hand predictions (5 in Chapter 8, 9 in Chapter 9, 8 in Chapter 10). Two of them
turned out to be findings about the repository (section 6). Each was re-derived by hand before the check was changed,
and each is listed in its chapter's verification record. None reached the text.

## 6. Findings about the repository (proposals only; nothing changed)

1. **The lookup-table tie-break ignores the noise model** (open question B7). `StabilizerCode` keeps the first
   minimum-weight error in listing order ($X$ before $Y$ before $Z$). This is harmless for the repository's codes
   under depolarizing noise, but a phase-flip code built with the class fails on every phase flip
   ($P_L = 0.271$ at $p = 0.1$). This is a limitation, not a bug in any reported result, and a good first
   contribution (Exercise 9.13).
2. **`docs/study/phase4.md`, Shor 108/54 row.** The count is right. The stated reason ("two different errors share
   each syndrome") is loose: the errors share a syndrome in groups of six, as two triples.
3. **`docs/study/phase4.md` side remark (144 failures for separate X/Z decoding).** Confirmed by two independent
   implementations; it could be marked as checked.
4. **`docs/study/phase7.md`, CNOT-order reasoning "UNVERIFIED by us".** Now supported by the A10 investigation.

All four are listed in `../05_reference_material/open_questions.md` (B7, and the session-3 proposals in section C).

## 7. Remaining unresolved items

| Item | Status | What would close it |
|---|---|---|
| Prose has had no human expert review | Open | A reader with QEC background; or you, reporting anything confusing |
| A1–A5: threshold values, the scaling-fit form, Fowler 2013 and PyMatching's correlations, novelty of Phase 10 | Open (Volume III material) | Reading the primary sources |
| A7, A9 (part): Nielsen & Chuang subsection and theorem numbers | Partly supported (§10.1–10.5 range) | Checking the book |
| A11: Knill–Laflamme journal reference (arXiv field vs APS record) | Open | Compare the arXiv text with PRA 55, 900; look up PRL 84, 2525 |
| A12: content claims behind verified citations (Peres 1985; Bonferroni attribution; Gelman–Loken) | Open | Reading the sources |
| Unreferenced ESTABLISHED context: "concatenation gives a threshold (late-1990s threshold theorems)" | Labelled ESTABLISHED, no citation yet | Add references in Chapter 22 |
| D1: no PDF build (no LaTeX engine) | Open | Decide on `tectonic` or pandoc + KaTeX (Stage 8) |
| D4: notation. $p_L$ (Ch 1) vs $P_L$ (Ch 2 onwards); 1-based classical bits in Ch 2; solution 5.2's "qubits 1 and 2" | Documented in the glossary and open questions | Harmonise at Stage 8 |
| Minor prerequisite gaps (linear algebra facts used without proof): trace of a projector = dimension of its space (Ch 8 (8.2)); vectors in different syndrome "rooms" are orthogonal (Ch 9 §D.6) | Stated, not proved | Your linear algebra course; could become ⭑ boxes |
| Formal hypothesis testing | Used from Ch 7 on, defined in Ch 10 §D.4, treated properly only in Ch 21 | By design |
| B1–B6: open scientific questions about Phases 9–10 | Open | Volumes II–III |

## 8. Limits of this review

- Chapters 1–7 were **not** re-read line by line in session 3. The review of those chapters was mechanical (all
  scripts, structure, references) plus a targeted reading of the sections that Chapters 8–10 depend on.
- Checks of the type "does the cited heading exist" catch broken links. Hand-checking was needed to catch wrong
  links, and was done only for references *from* Chapters 8–10 and *into* them.
- The bibliography check confirms citations (authors, journal, volume, pages, year), not the content of the
  papers.

## 9. Recommended next step

For you: study Chapters 8–10 in order. Before reading the D.7 derivation, attempt Exercise 8.6 (the 18 and 24
failing patterns, by hand). Then work through Exercise 10.11 with the real CSV. Once both feel easy, the
Volume I milestone is reached, and the immediate contribution candidate recorded in the roadmap can start. A good
first candidate is a noise-aware lookup table for `StabilizerCode` (Exercise 9.13, open question B7), designed and
tested by you.

For the next authoring session: Volume II, but only after you have inspected Volume I and confirmed you want it.
