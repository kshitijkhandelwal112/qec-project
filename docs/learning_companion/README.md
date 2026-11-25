# QEC Learning Companion

*Quantum Error Correction: From Fundamental Concepts to Understanding My Research Prototype.*
Started 2026-11-25. Written by Claude (Opus 5.5) from the master prompt in
`prompts/learning_companion_master.md`, for independent study by a first-year CS student.

## Start here

1. **[LEARNING_ROADMAP.md](LEARNING_ROADMAP.md)**: where to begin, the week-by-week plan, how the
   Qiskit Fall Fest notes fit in, and the minimum path for the next project review.
2. **[00_project_explained/02_understanding_my_qec_project.md](00_project_explained/02_understanding_my_qec_project.md)**:
   what the repository actually investigated and found, at three levels of detail, with
   presentation-ready summaries.
3. **[01_volume_foundations/](01_volume_foundations/)**: the textbook, Volume I.

## Contents

| Folder / file | What it is | Status |
|---|---|---|
| [LEARNING_ROADMAP.md](LEARNING_ROADMAP.md) | Integrated study plan (book + QFF notes + repository) | v1 |
| [SYLLABUS.md](SYLLABUS.md) | Table of contents of all three volumes, dependencies, difficulty, gap analysis | v1 |
| [PROGRESS.md](PROGRESS.md) | What is done, verified, open; the exact next action | live |
| `00_project_explained/` | Repository audit; the project explanation | v1 |
| `01_volume_foundations/` | Volume I: probability, classical codes, qubits, Paulis, noise, 3-qubit and Shor codes, measuring logical error rates | complete draft (10 chapters), QC-reviewed; see its completion report |
| `02_volume_advanced_qec/` | Volume II: stabilizers, CSS, simulation, surface code, decoders | not started |
| `03_volume_experiments/` | Volume III: noise models, statistics, thresholds, Phases 9–10, follow-ups | not started |
| `04_contribution_roadmap/` | Independent contribution roadmap (Stage 7) | not started |
| `05_reference_material/` | QFF mapping, glossary, bibliography, open questions | started |
| `verification/` | Scripts that recompute every number the companion states, with their output | live |
| `build/` | Generated PDFs (git-ignored) | none yet |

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
