# QEC Learning Companion

*Quantum Error Correction: From Fundamental Concepts to Understanding My Research Prototype.*
Started 2026-11-25. Written by Claude (Opus 5.5) from the master prompt in
`prompts/learning_companion_master.md`, for independent study by a first-year CS student.

## Start here

1. **[MASTER_NAVIGATION_GUIDE.md](MASTER_NAVIGATION_GUIDE.md)**: what each volume and chapter contains, what it needs,
   the learning paths (minimum and complete), what can wait, and the checkpoints. Begin with its §C (learning order).
2. **[00_project_explained/02_understanding_my_qec_project.md](00_project_explained/02_understanding_my_qec_project.md)**:
   what the repository actually investigated and found, at three levels of detail, with presentation-ready
   summaries. Read §1, §2 and §7.1–7.3 first.
3. **[LEARNING_ROADMAP.md](LEARNING_ROADMAP.md)**: the week-by-week plan for Volume I, with Checkpoints A–C.
4. **[05_reference_material/QFF_STUDY_GUIDE.md](05_reference_material/QFF_STUDY_GUIDE.md)**: how your Qiskit Fall Fest
   notes and the book fit together.
5. **[04_contribution_roadmap/INDEPENDENT_CONTRIBUTION_ROADMAP.md](04_contribution_roadmap/INDEPENDENT_CONTRIBUTION_ROADMAP.md)**:
   when you reach Checkpoint B, which contribution to do first, and the evidence rules for what you may claim.

## Contents

*Status as of 2026-11-26 (integration session 14). "Draft" means written and checked by its author, an AI; no human
expert has reviewed any part.*

| Folder / file | What it is | Status |
|---|---|---|
| [MASTER_NAVIGATION_GUIDE.md](MASTER_NAVIGATION_GUIDE.md) | Chapter-by-chapter navigation, learning paths, checkpoints | v1 |
| [CROSS_VOLUME_INTEGRATION_REPORT.md](CROSS_VOLUME_INTEGRATION_REPORT.md) | Cross-volume consistency audit: what was checked, fixed, and what waits for a decision | v1 |
| [LEARNING_ROADMAP.md](LEARNING_ROADMAP.md) | Integrated study plan (book + QFF notes + repository), Volume I in weekly units | v1.1 |
| [SYLLABUS.md](SYLLABUS.md) | Table of contents of all three volumes, dependencies (with a dated correction), difficulty, gap analysis | v1 + correction note |
| [PROGRESS.md](PROGRESS.md) | What is done, verified, open; the exact next action | live |
| `00_project_explained/` | Repository audit; the project explanation | v1 (+ integration note) |
| `01_volume_foundations/` | Volume I, Chapters 1–10: probability, classical codes, qubits, Paulis, noise, three-qubit and Shor codes, measuring logical error rates | complete draft, QC-reviewed, PDF built |
| `02_volume_advanced_qec/` | Volume II, Chapters 11–19: stabilizers, check matrices, CSS, simulation and Stim, surface code, detection events, decoders | complete draft, QC-reviewed, PDF built |
| `03_volume_experiments/` | Volume III, Chapters 20–27: noise models, statistics, thresholds, Phases 9–10 read critically, reproducibility, follow-ups | complete draft, QC-reviewed, PDF built |
| `04_contribution_roadmap/` | [The independent contribution roadmap](04_contribution_roadmap/INDEPENDENT_CONTRIBUTION_ROADMAP.md) (what to do, when, how to verify it, what you may claim) and the consolidated opportunities catalogue (v1.6) | roadmap v1 (session 16) |
| `05_reference_material/` | Glossary, bibliography, open questions, unresolved-issues index, QFF mapping and study guide, project context | live |
| `verification/` | Scripts that recompute every number the companion states, with their output; QC scripts per volume and across volumes | live |
| `build/` | The three volume PDFs, tracked in git and on GitHub: [Volume I](build/QEC_Volume_I_Foundations.pdf), [Volume II](build/QEC_Volume_II_Stabilizer_Surface_Decoding.pdf), [Volume III](build/QEC_Volume_III_Noise_Thresholds_Experiments.pdf); their build and check scripts ([build/README.md](build/README.md)) | all three rebuilt from commit `2da40fa` (2026-11-30), no HARD problems; D11 closed in session 15 |

## Conventions used in every document

**Evidence labels** (same as the repository):

| Label | Meaning |
|---|---|
| **ESTABLISHED** | Standard result from textbooks or papers. Bibliographic details are UNVERIFIED unless a document says it checked them. |
| **DERIVED** | Worked out from stated assumptions; the steps are shown. |
| **SIMULATED** | Produced by running code in this repository (experiment ID or script given). |
| **HYPOTHESIS** | Plausible, not tested. |
| **UNVERIFIED** | Recalled or unchecked. Check before relying on it. |

**Other markers.** ⭑ = optional deeper section, safe to skip on first reading. **[Ch n]** = textbook
chapter. "P1 §2.7" = Qiskit Fall Fest notes, Part 1, section 2.7. Repository paths are relative to
the repository root, e.g. `src/qec/codes.py`.

**Maths rendering.** Mathematics is written in LaTeX between `$…$` and `$$…$$`. It renders in
Obsidian (which this repository is set up for), on GitHub, and in VS Code's Markdown preview. Diagrams
in ` ```mermaid ` blocks render in Obsidian and GitHub.

**Exercises and solutions.** Each chapter ends with exercises in three levels and a hints section.
Full solutions are in a separate `solutions/` file per chapter: try first, then check.

## Rules this companion follows

- It does not modify `src/`, `tests/`, `scripts/`, `results/` or `figures/`, and makes no commits
  unless you ask.
- Every number not copied from `REPORT.md` or `results/` is recomputed in `verification/`; the output
  is saved there.
- Where the repository's `CLAUDE.md` (interactive study mode) and the master prompt (authoring mode)
  differ, the resolution is recorded in `00_project_explained/01_repository_audit.md`, section 5, item 6.
