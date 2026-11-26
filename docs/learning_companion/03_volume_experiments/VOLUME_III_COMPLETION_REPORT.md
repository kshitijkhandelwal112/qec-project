# Volume III Completion Report

*Quality-control review of Volume III, "Noise, Thresholds, Computational Experiments and Research Interpretation" (Chapters 20–27), carried out at the end of companion session 12
(2026-11-26) by Claude (Opus 5.5), the same author who wrote the chapters. **Nothing in this volume has had independent expert review.** Nothing from session 12 has been committed.
Stopped, as asked, before PDF generation and final cross-volume integration.*

## 1. Verdict

All eight chapters and their solution files are complete as drafts:
- every chapter has sections A–K and a verification record;
- all 89 exercises have solution entries (the substantial independent exercises get acceptance criteria and guidance instead of model solutions, decision L12);
- every number stated in the chapters is recomputed by a script, and all those scripts pass;
- every repository path, function and test name the volume mentions exists;
- every experiment the volume discusses (E3.2, E9.1–E9.4, E10.1–E10.5) was re-derived from the raw `results/` files rather than copied from the log (L24);
- all 56 forward references from Volumes I–II (and the project explanation) to Chapters 20–27 are delivered (§4).

The volume's central aim was to interpret Phases 9 and 10 without overstating them. It meets that aim:
- no threshold is claimed (Chapters 22–23);
- no novelty is claimed (Chapter 25);
- every hypothesis, extrapolation and planning estimate is labelled as such (Chapters 25, 27).

## 2. Completeness

| Ch | Title (short) | Repository phase | Exercises / solutions | Verification script | Checks |
|---|---|---|---|---|---|
| 20 | Noise models revisited; DEP and TWIN | 3, 7, 10 | 12 / 12 | `verify_ch20.py` | 28 PASS |
| 21 | Monte Carlo statistics; E3.2; E9.1 | 3, 9 | 12 / 12 | `verify_ch21.py` | 32 PASS |
| 22 | Thresholds: crossings, metrics, fits, bootstrap | 9 | 12 / 12 | `verify_ch22.py` | 33 PASS |
| 23 | Phase 9 read critically (E9.3) | 9 | 11 / 11 | `verify_ch23.py` | 33 PASS |
| 24 | Correlated matching; paired comparisons | 10 | 11 / 11 | `verify_ch24.py` | 29 PASS |
| 25 | Phase 10 read critically (E10.1–E10.5) | 10 | 11 / 11 | `verify_ch25.py` | 44 PASS |
| 26 | Reproducibility, testing, evidence | 11 | 10 / 10 | `verify_ch26.py` (+ real runs, see below) | 25 PASS |
| 27 | Designing follow-up investigations | (all) | 10 / 10 | `verify_ch27.py` | 19 PASS |
| | **Volume III** | 3, 7, 9–11 | **89 / 89** | 8 chapter scripts | **243 PASS** |

(Exercise counts as printed by `docs/learning_companion/verification/qc_volume3.py`.)

**Real runs of repository commands** (Chapter 26; outside the repository; record in `docs/learning_companion/verification/run_mutation_and_reproduction.output.txt`):
- `scripts/mutation_check.py`: **140 of 140 planted bugs caught**;
- `scripts/reproduce_all.py` on four steps: **all OK**, three seeded CSVs identical.

**Mechanical QC** (`qc_volume3.py`, end of session 12):
- structure A–K in every chapter; exercise ↔ solution pairing;
- 102 repository names and all paths resolve;
- cross-references and 147 equation tags across Volumes I–III resolve;
- **no hard problems, 0 soft notes**. Pandoc: 0 unparsed `$` in all Volume III files. Path test (`pytest -q tests/test_report.py`): 43 passed.

## 3. What was verified, and how

| Kind of claim | How it was checked | Where |
|---|---|---|
| Every number in the text, examples and solutions | a script per chapter, written *before* the text (L11); 243 checks | `verify_ch20.py` … `verify_ch27.py` |
| Repository behaviour | the repository's own functions compared with independent code: own Poisson-binomial recursion, own crossing fit, own bootstrap, own pilot-rule interpolation, own enumeration of linked mechanisms and single faults, SciPy for every test and interval, simulated coverage | Ch 21, 22, 24 |
| Experiments | every quoted cell of E3.2, E9.1–E9.4, E10.1–E10.5 re-derived from `results/*.csv`/`.json`, plus 440 Fisher tests (E9.3), 422 ratio rows (E10.3), 34 cross-check rows (E10.5), all 32 crossing estimates and the headline fits | Ch 21–25 |
| Written decision rules | the verdicts of E3.2, E9.1, E9.3 (headline rule D9.16), H0–H5 re-applied to the stored counts by their written rules | Ch 21, 23, 25 |
| Process claims | read-only `git` commands: plan before code, additions-only amendments, commit order and time gaps, recorded commits of all 23 results files in the history | Ch 25 §D.1, Ch 26 §D.2 |
| Theorems and derivations | by hand (DERIVED), then checked numerically: Theorem 20.1, (20.1)–(20.3), (21.3)–(21.6), (22.1)–(22.4), (24.1)–(24.5), the toy predictions of Ch 27 | Ch 20–27 |
| Testing infrastructure | the planted-bug check and a reproduction actually run; the report rebuilt and compared with `REPORT.md` | Ch 26 |
| Citations | records checked by web search (Fisher 1922, Bonferroni 1936, Efron 1979, McNemar 1947, Aharonov–Ben-Or arXiv records, Wang–Harrington–Preskill arXiv record); **content not checked** unless stated | bibliography (S10, S11) |
| Reproducibility of the companion | all companion scripts re-run at the end of session 12 under random hash seeds, outputs byte-identical (PROGRESS.md §3) | `verification/README.md` |

**What these checks do not establish.** A passing check confirms a number or a computed property, not the sentence around it. Where the companion checks the repository against itself (for example Sinter
against the seeded sampler, which share the circuit, the error model and the decoder), a shared mistake would not be caught. The chapters say so (Chapter 23 §D.3, Chapter 26 §D.5).

## 4. Coherence of the learning sequence

**Dependency chain.**
- *Foundations:* 20 (noise) and 21 (statistics).
- *Thresholds:* 22 (methods) → 23 (Phase 9 read critically).
- *Decoder comparison:* 24 (methods) → 25 (Phase 10 read critically).
- *Evidence and next steps:* 26 (what evidence means) → 27 (designing what comes next).

Each methods chapter precedes the chapter that judges a result with those methods, as the syllabus intended (decision L43). Prerequisite tables name exact sections in Volumes I–II and in earlier Volume III
chapters.

**Numbers that recur agree across chapters:**
- 219/221 faults and 3,483/3,870 failing pairs (Ch 21 → 23 → 24 → 25);
- 18 linked mechanisms (= 76 − 58) in DEP (Ch 20 → 24);
- the 6 single faults that fool correlated matching (Ch 24 → 25 → 26);
- E9.3's crossings, steps and $\chi^2/\text{dof}$ 86.4 (Ch 22 → 23 → 27);
- $R = 4.09$ (3.75–4.47) at $d = 11$ (Ch 25 → 26);
- the cost guide 0.8–134.2 core-s per million (Ch 21 → 23 → 27).

**Forward promises delivered.** All 56 references from Volumes I–II and the project explanation to Chapters 20–27 were listed by script and read in context. Every one names a topic its target chapter treats:
- Ch 2's crossing near 0.006–0.008 → Ch 22 §D.3;
- Ch 6's hook errors → Ch 20 §D.3;
- Ch 9/18's $Y$-aware decoding → Ch 24;
- Ch 14's mutation testing and what Pauli models omit → Ch 26 §D.3, Ch 20 §D.6;
- Ch 19's paired comparisons → Ch 24 §D.3;
- the Volume I report's "add references for the threshold theorem" → Ch 22 §K;
- the audit's reproduce/check distinction → Ch 26 §D.1;
- the rest are general topic pointers.

None names a section, so none can point to a wrong heading. Internal Volume III references are resolved mechanically by `qc_volume3.py` and were hand-checked when each chapter was written.

**Difficulty.** Theory, then worked examples at two levels. Optional material is marked ⭑: the parity-test derivation of (20.3), several derivation exercises. Estimated study time: about 35–50 hours (sum of the chapters'
estimates), as in the syllabus.

## 5. Problems found and fixed

*In this review (session 12).*
- The QC script flagged one path that did not exist yet: this report, linked from Chapter 27. Resolved by writing it.
- No other hard problem; no unparsed maths.

*During authoring (all recorded in the chapters' verification records).* **22 wrong hand predictions** across Chapters 20–27 (1, 3, 4, 3, 3, 1, 2, 5 by chapter, counting the misread figure), each re-derived before its check was changed:
- statistical tails: the follow-up example, the 51-of-60 tail, $\Pr(\ge 5 \text{ of } 34)$;
- planning estimates in Ch 27: the cost exponent, the crossing sd range, the detectable shift, a ±14% that is ±6%;
- figure readings: the scaling-fit residual pattern in Ch 23, corrected from the numbers (L44);
- the meaning of a stored field: E10.1's `probability_1` is "exactly this fault and no other";
- step counts and template holes in Ch 26.

Script bugs fixed: vacuous checks (a dict compared as a list; an `assert`-then-`True` check), a too-tight tolerance, a meaningless slice, missing fields in synthetic rows. One unparsed `$` (L22).

*Repository documents.* At the student's request, the C13–C14 corrections were applied in session 11 as **dated notes appended** to the E3.2 plan (script docstring and experiment log). The original wording was kept and
the code was unchanged (L42). Nothing else in the repository was changed.

## 6. Unsupported or only partly supported scientific claims

All are labelled in the text. None carries a number the chapters depend on.

| Theme | Where | Status |
|---|---|---|
| What the noise models omit (leakage, coherent errors, crosstalk, drift) | Ch 20 §D.6 | recalled, no source; A15 |
| Brown–Cai–DasGupta on oscillating coverage; Fisher's paper containing the exact test; who first used Bonferroni for multiple testing | Ch 21 §D.2, §K | recalled; A12, A15 |
| The scaling form (22.4) and its attribution to Wang–Harrington–Preskill; that paper's journal version | Ch 22 §D.6, §K | UNVERIFIED; A3, A16 |
| Other original threshold proofs (Knill–Laflamme–Zurek, Kitaev) | Ch 22 §K | recalled; A16 |
| Finite-size scaling analyses usually add correction terms | Ch 23 §D.5 | recalled; A16 |
| PyMatching's `enable_correlations` performs the two-pass procedure; Fowler (2013) is its algorithm | Ch 24 §D.2 | from the study note and documentation, not the source; A4, A16 |
| Why one fault fools correlated matching; why its choices switch with $p$ | Ch 24 §D.2, Ch 25 §D.6 | HYPOTHESIS (repository's own label, D10.12) |
| The growth of $R$ with $d$, and the companion's $R \propto c^{d/2}$ | Ch 25 §D.4 | observed for $d \le 11$; mechanism HYPOTHESIS (B3) |
| Whether Phase 10's numbers are published | Ch 25, Ch 27 §D.6 | not searched; no novelty claimed; A5 |
| The toy model of drifting crossings and its rounds predictions | Ch 22 §D.3, Ch 27 §D.5 | DERIVED from an assumption that the data show is not quantitative |
| Planning costs (∝ $r$; extrapolations to $d = 13$) | Ch 23 §D.5, Ch 27 §D.3, §D.6 | measured costs × stated assumptions; HYPOTHESIS |
| Reproduce/replicate/confirm terminology; mutation testing; design principles as "standard" | Ch 26, 27 | recalled; A17 |

## 7. Remaining unresolved items

- **Proposals waiting for your decision** (`05_reference_material/open_questions.md`, section C): C1–C12, C15 (optional `docs/noise_models.md` sentence), C16 (optional `docs/study/phase10.md` wording). C13–C14 are done
  (dated notes, session 11).
- **Open questions:** A3–A5, A12–A17 (literature and recalled content); B1, B3, B4, B5 (now with worked designs in Chapter 27 for B4 and an outline for $R$ at $d = 13$); B8, B9.
- **Volume III PDF: built and checked in session 13** (addendum, 2026-11-26): 143 pages, no HARD problems, 0 missing glyphs, 1 overfull box (4.9 pt); details in `docs/learning_companion/build/README.md`. The build found 20 doubled "(Vol. I)" markers (a build issue, fixed in the build; no source changed).
- **Not done, by instruction:** final cross-volume integration (navigation guide, Stage 8); the full independent-contribution roadmap (Stage 7). The consolidated opportunities document is up to date
  as a planning resource.
- **No human has studied Volume III yet.** Nothing in the learning log records your answers to its exercises.

## 8. Limits of this review

- **Self-review.** The chapters, the scripts and this review were written by the same AI (decision L35). An error of understanding that appears in both a chapter and its check would pass. Independent review by
  someone who knows QEC and statistics is the main missing safeguard. It matters most for Chapters 22–25, where interpretation, not arithmetic, carries the weight.
- **Prose.** No sentence-by-sentence proofreading for correctness in this review. Numbers, references, labels, structure, typesetting and the absence of overclaiming language were checked (a search for "novel",
  "discover", "for the first time" and similar found none used as a claim).
- **Figures.** Volume III has no image figures of its own. It reads the repository's `figures/phase9_threshold.png` (Chapter 23 §D.2), and the reading was checked against the data behind the figure.
- **Scope.** Everything is about the repository's simulated models (Stim's circuits, its noise conventions, PyMatching 2.4.0, $d \le 11$). Nothing is a hardware result. The real runs of Chapter 26 were on one machine.

## 9. Recommended next steps

1. **For you (study):** work through Volume III in order. A minimum path for interpreting the project is 21 → 22 → 23 → 24 → 25. Do the "before reading" tasks in PROGRESS.md and at least one substantial exercise:
   21.12, 23.11 or 25.11 are the most useful for a first contribution.
2. **Decide** on the open proposals (C1–C12, C15, C16). C7 (`experiment.summarise`) remains the recommended first contribution: Chapter 26 §D.5 shows it passing all 716 tests.
3. **When you ask:** the Volume III PDF (copy-and-adapt of the Volume II build, L36), then the final cross-volume integration and navigation guide (Stage 8), and the full contribution roadmap (Stage 7). That roadmap can
   now draw on Chapter 27's two worked designs.
4. **Before any public claim about Phase 10:** the literature check of Chapter 27 §D.6 (A5).
