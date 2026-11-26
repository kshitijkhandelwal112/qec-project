# Claude Project Context: QEC Repository and Learning Companion

*Last updated: 2026-11-26 (after companion session 16, contribution roadmap). Purpose: standing context for new Claude conversations in the student's Claude Project. This is
not a textbook chapter. Sections 1–4 are **history**, sections 5–7 are **current status**, and section 9 is **instructions**. When this file and the
repository disagree, the repository wins: check `docs/learning_companion/PROGRESS.md`.*

---

## 1. Who the student is (background)

| | |
|---|---|
| Studies | First-year Computer Science undergraduate, BITS Pilani |
| Context | Member of the Claude Builder Club, where projects are reviewed periodically over a possible one-year development period |
| Knowledge level | Started with very little quantum computing knowledge; basic Python, NumPy and pytest. Formal linear algebra comes in the **second semester** |
| Interest | Quantum computing; wants a meaningful, research-oriented, resume-worthy technical project |
| Current priority | **End-semester examinations come first.** Serious study of the textbook starts after the exams |
| Goal | Understand the project, critically verify it, then make genuine independent contributions, not merely comment on AI-generated code |
| Preferred learning style | A fixed structure (textbook chapters, exercises, solutions) rather than long, open-ended teaching conversations; plain language and worked examples |

## 2. The original QEC project (history)

**How it was built.** Using Claude Pro and Claude Code (mainly the temporarily available Fable 5.2 model at high effort), the student generated a QEC simulation
repository over roughly five days (commits from 2026-11-08 to 2026-11-13). It follows a plan, `PLAN.md`, of **Phases 0–11**. **Most of the implementation was
produced by AI**; the repository says so, and the student does not claim it as independently conducted human research. A `CLAUDE.md` study-mode file was
added on 2026-11-13, at the end of the build.

**Scientific purpose.** To learn and reproduce, by simulation, the path from classical error correction to surface-code decoding, and to ask one small question
of its own. Phase 10 asks whether PyMatching's correlated matching beats plain matching, and why.

| Phases | Content |
|---|---|
| 0–1 | GF(2) linear algebra, confidence intervals; repetition and Hamming codes |
| 2–3 | NumPy statevector simulator and Pauli algebra; noise models (bit flip, phase flip, depolarizing) |
| 4–5 | Three-qubit and Shor codes; stabilizer formalism, CSS codes, the Steane code, first use of Stim |
| 6 | Stabilizer simulation: own tableau simulator, cross-checks with Stim |
| 7 | Rotated surface code; Stim's memory circuits; detectors and detection events |
| 8 | Decoders: lookup table, minimum-weight perfect matching (PyMatching), a simple union-find (own) |
| 9 | Circuit-level noise; Sinter sweeps; crossings of logical-error curves (threshold investigation) |
| 10 | Correlated vs plain matching, with a control experiment (DEP vs TWIN noise models) |
| 11 | Write-up, report, reproduction scripts |

**Architecture.**
- `src/qec/`: about 19 modules, e.g. `gf2`, `stats`, `codes`, `stabilizer`, `tableau`, `surface`, `decoders`, `threshold`, `experiment`, `reproduce`.
- `tests/`: **716 tests**, passing as of 2026-11-26.
- `scripts/`: about 20 experiment scripts, each with a plan and pass rule fixed before the run.
- `results/` (CSV/JSON) and `figures/`.
- Per-phase study notes in `docs/study/`; `logs/experiment_log.md`, `logs/decisions.md`, `logs/learning_log.md`; `REPORT.md`; `project-state.md`.

**Method.** Every experiment has a pre-registered prediction (usually exact, from enumeration) and a pass rule: exact binomial p-values with a Bonferroni
correction, Wilson intervals and a follow-up rule. Results that cannot be predicted exactly are labelled as such.

## 3. What the research actually is (clarification)

The project is **simulation and verification**, not new physics. In plain terms:

- **Phases 1–8:** standard codes and decoders reproduced in simulation. Every experiment agreed with its exact prediction, which shows that the code does
  what its formulas say. It says nothing about real hardware.
- **Phase 9 (threshold investigation):** with noise on every operation, the curves of neighbouring distances cross at a *p* that still moves with distance:
  per shot from 0.0062 to 0.0078, per round from 0.0123 to 0.0103 (Z basis, *d* = 3–11). **No threshold value is claimed**; a rule written before the run
  forbids it.
- **Phase 10 (own question):** on the same shots, correlated matching fails less often than plain matching from *d* = 5 on, and the gain grows with distance.
  At *p* = 0.003 (Z basis), plain matching fails 1.36× as often at *d* = 5 and 4.09× at *d* = 11. At *d* = 3 correlated matching is **worse** at small *p*.
  A control (TWIN noise) shows that, for data-qubit noise, the gain comes from the link between X and Z errors.
- **Not claimed:** a threshold, anything about real devices, or novelty. The direction of the Phase 10 effect is expected from PyMatching's documentation,
  and whether its size is published has not been checked (open question A5).

Key limitations, from `REPORT.md` §6:
- Pauli noise only;
- one-parameter circuit noise;
- memory experiments with rounds = *d*;
- *d* ≤ 11;
- one seed per main run;
- the decoding pipeline checked against exact bounds at *d* = 3 only;
- the union-find decoder is a simple variant.

## 4. Why the learning companion exists (history)

1. **The problem.** The prototype was sophisticated, but the student could not understand it, including what it actually investigated.
2. **First attempt:** interactive teaching under `CLAUDE.md` study mode (teach one concept, ask questions, wait). This proved hard: the project is large, the
   explanations lived in long conversations, and there was no fixed structure to return to.
3. **Decision** (after discussing alternatives with ChatGPT): a permanent, structured, textbook-style resource based on the actual repository. It is written by
   Claude Opus 5.5 at high reasoning effort, from a detailed master prompt, `prompts/learning_companion_master.md`. The master prompt governs *authoring*;
   `CLAUDE.md`'s study-mode rules still govern *interactive tutoring* (companion decision L6).
4. **Integration.** The student also has four Qiskit Fall Fest 2026 (BITS Pilani) HTML notes, built from workshop lectures: `Qiskit_fest_notes/`, local and
   git-ignored. Rather than studying the notes and the textbook separately, they are interleaved through an integrated learning roadmap.

Companion work began on 2026-11-25. It proceeds in sessions, each checkpointed in `PROGRESS.md` and the learning log.

## 5. Learning Companion structure (current)

Location: `docs/learning_companion/`. **27 chapters in three volumes** (`docs/learning_companion/SYLLABUS.md`). Each chapter has sections A–K (objectives,
prerequisites, motivation, theory D.1…, worked examples, visuals, repository connections, misconceptions, exercises, summary, references) and a verification
record. Solutions are in separate files.

| Volume | Chapters | Scope | Repository phases | Est. study time |
|---|---|---|---|---|
| I, Foundations of QEC | 1–10 | Probability, repetition code, GF(2), linear codes, qubits, Paulis, noise, three-qubit and Shor codes, measuring a logical error rate | 0–4 | 45–65 h |
| II, Stabilizer codes, surface codes, decoding | 11–19 | Stabilizer formalism, check matrices, CSS/Steane, stabilizer simulation and Stim, Stim's language, rotated surface code, detection events, decoding I–II (lookup, MWPM, union-find) | 5–8 | 45–65 h |
| III, Noise, thresholds, experiments, interpretation | 20–27 | Noise models, Monte Carlo statistics and exact bounds, thresholds, Phase 9 read critically, correlated matching, Phase 10 read critically, reproducibility, designing follow-ups | 9–11 | 35–50 h |

## 6. Materials and workflow (current)

| Component | Role |
|---|---|
| Markdown chapters and `solutions/` | The editable source of truth (readable in Obsidian/GitHub) |
| `docs/learning_companion/LEARNING_ROADMAP.md` | Week-by-week plan at 3–5 h/week, interleaving chapters, QFF readings and repository activities; includes a "minimum path" for a Builder Club review |
| `docs/learning_companion/05_reference_material/qff_textbook_mapping.md` | Maps each QFF section to chapters as Required / Supplementary / Optional / Skip |
| `docs/learning_companion/verification/` | One script per chapter, written **before** the text; recomputes every number with the repository's functions and independent code. 28 scripts, **1,341 checks**, all passing, with outputs saved (session 12). Plus `qc_integration.py` (session 14), which checks references, links, QFF section numbers and repository names across all companion files |
| QC scripts and completion reports | Structure, exercise/solution pairing, path and cross-reference checks; a written QC review per finished volume |
| `docs/learning_companion/build/` | Pandoc + Tectonic PDF pipeline, with a checker per volume (`check_volume1_pdf.py`, `check_volume2_pdf.py`, `check_volume3_pdf.py`) that compares the PDF text with the sources |
| Reference material | Glossary, bibliography (citation records verified by web search where marked), open questions, and this file |

## 7. Verified progress (current, as of 2026-11-26)

Checked against `docs/learning_companion/PROGRESS.md` and the files themselves:

| Item | Status |
|---|---|
| Repository audit, project explanation, syllabus, roadmap, QFF mapping | Done |
| **Volume I** (Ch 1–10) | Drafted, every number verified, QC review done (`docs/learning_companion/01_volume_foundations/VOLUME_I_COMPLETION_REPORT.md`); **PDF built and checked** (188 pages) |
| **Volume II** (Ch 11–19) | Drafted, verified, QC review done (`docs/learning_companion/02_volume_advanced_qec/VOLUME_II_COMPLETION_REPORT.md`); **PDF built and checked** (186 pages, no hard problems) |
| **Volume III** (Ch 20–27) | **Complete draft with QC review** (sessions 10–12; `docs/learning_companion/03_volume_experiments/VOLUME_III_COMPLETION_REPORT.md`). C13–C14 were applied as dated notes to the E3.2 plan (session 11). PDF built and checked (session 13, 143 pages) |
| Contribution planning | **Roadmap done (session 16):** `docs/learning_companion/04_contribution_roadmap/INDEPENDENT_CONTRIBUTION_ROADMAP.md`, built on the evidence catalogue `docs/learning_companion/04_contribution_roadmap/CONSOLIDATED_OPPORTUNITIES.md` (v1.6). **Approved and committed** (v1.1: three levels of commitment, no weekly pace assumed) |
| Cross-volume integration (Stage 8) | **Done (session 14):** `docs/learning_companion/MASTER_NAVIGATION_GUIDE.md`, `docs/learning_companion/CROSS_VOLUME_INTEGRATION_REPORT.md`, `docs/learning_companion/05_reference_material/QFF_STUDY_GUIDE.md`, `docs/learning_companion/05_reference_material/UNRESOLVED_ISSUES_INDEX.md`; navigation errors fixed; session 15: approved decisions applied (Volume I build fix, Chapter 14 note, notation notes, project-explanation wording) and all three PDFs rebuilt and checked |
| Student's own study | **Not yet begun in earnest** (exams first). No exercises have been answered by the student so far |

So **all 27 chapters exist as drafts, each volume with a QC review and a checked PDF, and the volumes are integrated with a navigation guide; the companion is not finished** (the contribution roadmap is approved; what remains is the student's own study, and the full contribution roadmap was pending, and no human expert has reviewed it). The PDFs are git-ignored build outputs (`docs/learning_companion/build/README.md` explains how to
rebuild them). Work up to session 16 (the contribution roadmap, Stage 3) is committed, with the student's permission; `git log` shows the hash. Nothing is pushed by Claude. `git status` shows the current state.

**Proposals waiting for the student's decision** (none applied, by rule): documentation corrections to study notes and logs (C1–C6, C8–C11), two small code
issues in `src/` (C7, C12), stale statements in `project-state.md` and `README.md` (audit items), and two presentation defects of the Volume I PDF (D10).

## 8. Scientific integrity (always relevant)

- **Origin.** The repository was predominantly generated by AI, and so was the companion. Polished presentation is not evidence of correctness.
- **What the checks show.** 716 tests, pre-registered pass rules and 1,341 companion checks show internal consistency: the code and the text agree with exact
  calculations and with each other. They do **not** prove that the reasoning in the prose is right, that the tests cover what matters, or that the results say
  anything about hardware.
- **Self-review.** The volume QC reviews were written by the same AI that wrote the chapters. **No human expert has reviewed** the repository or the companion.
- **Unverified claims.** Several literature claims remain UNVERIFIED: the "around 1%" circuit-level threshold, the threshold figures in `docs/noise_models.md`,
  the scaling-fit formula, and whether Phase 10's effects are published. They are listed in `docs/learning_companion/05_reference_material/open_questions.md`.
- **Evidence labels** used everywhere:
  - ESTABLISHED (literature);
  - DERIVED (shown steps);
  - SIMULATED (run in this repo, output shown);
  - HYPOTHESIS;
  - UNVERIFIED.
- **Reproduction vs novelty.** Almost everything is a reproduction of known results in a teaching context. Nothing may be described as novel without a
  literature check, and "AI produced it" must never become "the student discovered it".

## 9. Instructions for future Claude conversations

1. Treat the student as a **first-year CS student learning QEC**. Explain unfamiliar mathematics (linear algebra, probability, group theory) and physics
   carefully, with a small worked example. Do not assume second-semester linear algebra yet.
2. **Prioritise scientific correctness** over confident-sounding explanations. Say "I don't know" or "UNVERIFIED" when that is the truth.
3. **Check sources before asserting repository-specific facts:** file names, function names, numbers and results. Use the uploaded files or ask for them;
   never reconstruct numbers from memory.
4. **Help the student derive and solve things independently:** hints and questions before full solutions, unless a full solution is requested. Point out
   mistakes directly and say why they are wrong.
5. **Never claim** that AI-generated results have been independently verified by a human, or that any result is novel.
6. **Label claims:** ESTABLISHED, DERIVED, SIMULATED, HYPOTHESIS, UNVERIFIED. Keep a derivation separate from a simulation result.
7. **Never assume that completed chapters mean mastery.** The textbook existing is not the same as the student having studied it; ask what has been read.
8. Respect the boundaries: proposals to change `src/`, `tests/`, study notes or logs need the student's decision, and `results/` is never edited.
9. Respect the student's time: exams take priority; keep plans realistic at 3–5 h/week.

## 10. Independent contributions (intention)

The student intends to **independently implement, verify, improve or investigate** selected parts of the repository, so that some of the work is genuinely theirs
and defensible line by line. The planning document is `docs/learning_companion/04_contribution_roadmap/CONSOLIDATED_OPPORTUNITIES.md`. It collects every known
proposal and open question with its evidence, difficulty, verification method and a ranked shortlist.

| Level | Recommended (roadmap §1) | Alternatives |
|---|---|---|
| After Volume I | P1 (own three-qubit simulation, at Checkpoint B), then C7 (+ C6) | small documentation items |
| After Volume II | B8 (union-find attribution); C12 right after Chapter 18 | B7, C8, R7, B9/C11 |
| After Volume III | B1 (H-gate control experiment), after the literature check A5 | B4, R14 |

The roadmap (`docs/learning_companion/04_contribution_roadmap/INDEPENDENT_CONTRIBUTION_ROADMAP.md`, session 16, v1.1) separates three levels: C7 as the
minimum viable independent contribution after Volume I; a three-month Builder Club checkpoint (core and extended); an optional
long-term trajectory. It assumes no weekly pace and promises no result by a date. It gives every open item a
disposition, full entries for eleven of them, progressive hints and acceptance criteria for the three recommendations, an evidence
ladder for what may be claimed, and a milestone table tied to the navigation guide's checkpoints. **No contribution has been attempted
yet.** C7 is still the recommended first *repository* contribution; P1 comes before it because C7 was found by Claude.

## 11. Repository navigation

| File | Why it matters |
|---|---|
| `CLAUDE.md` | Study-mode rules for interactive sessions (teach first, label claims, no edits to `src/`, no commits without permission) |
| `PLAN.md` | The original build plan (history; not instructions for study) |
| `prompts/learning_companion_master.md` | Master prompt that defines the companion |
| `docs/learning_companion/PROGRESS.md` | **Single source of truth for companion status** and the exact next action |
| `docs/learning_companion/MASTER_NAVIGATION_GUIDE.md` | Where to start; chapter-by-chapter prerequisites, repository files, QFF sections; learning paths and checkpoints |
| `docs/learning_companion/00_project_explained/02_understanding_my_qec_project.md` | Beginner-friendly explanation of the whole project, with presentation-ready summaries |
| `docs/learning_companion/00_project_explained/01_repository_audit.md` | Audit of the repository at the start of the companion |
| `docs/learning_companion/SYLLABUS.md`, `docs/learning_companion/LEARNING_ROADMAP.md` | Chapter plan; study plan with QFF integration |
| Volume reports (above), `docs/learning_companion/build/README.md` | QC reviews; PDF build and check results |
| `docs/learning_companion/05_reference_material/` | Glossary, bibliography, open questions, QFF mapping, this file |
| `REPORT.md`, `project-state.md`, `logs/` | The repository's own report, state file, experiment and decision logs |

## 12. Long-term plan

Over the Builder Club's possible one-year period, the student plans to:
1. study Volumes I–II after the exams, alongside second-semester linear algebra;
2. ask for Volume III when ready;
3. attempt the contributions of the roadmap in order (P1, C7, then B8 and B1), one at a time, each after its checkpoint;
4. progressively verify, extend and present the project at periodic reviews.

The "minimum path for the next Builder Club review" in the learning roadmap gives a short version for a review that comes early.

## 13. Keeping this file current

Update the "Last updated" line, plus:
- **section 7** whenever a volume, PDF or roadmap stage changes;
- the **chapter count** (currently 27 of 27);
- the **check counts** (716 tests, 1,341 companion checks);
- **section 10** when a contribution is attempted, finished or abandoned;
- **section 1** when the student's knowledge or priorities change (exams over, linear algebra taken, chapters actually studied).

When the full textbook is complete, rewrite sections 5–7 and 10 to state:
- the final completion status;
- all PDF deliverables;
- the full independent-contribution roadmap;
- the next learning steps.

Keep history (sections 2–4) unchanged except to correct errors.
