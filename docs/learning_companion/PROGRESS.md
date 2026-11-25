# PROGRESS — QEC Learning Companion

*Progress manifest for multi-session work. A fresh Claude session should read, in this order: the repository's
`CLAUDE.md`; `prompts/learning_companion_master.md` (the task specification); this file; then only the files
named under "Exact next action". Last updated: 2026-11-25 (session 1).*

## 1. Stage status (master prompt §18)

| Stage | Deliverable | Status | File(s) |
|---|---|---|---|
| 1 | Repository audit and research-question map | **Done (v1)** | `00_project_explained/01_repository_audit.md` |
| 2 | Project explanation ("Understanding My QEC Research Project") | **Done (v1)** | `00_project_explained/02_understanding_my_qec_project.md` |
| 3 | Three-volume syllabus, dependencies, gap analysis | **Done (v1)** | `SYLLABUS.md` |
| — | QFF ↔ textbook mapping (user's additional instruction) | **Done (v1)** | `05_reference_material/qff_textbook_mapping.md` |
| — | Integrated learning roadmap, minimum path for the next review | **Done (v1)** | `LEARNING_ROADMAP.md` |
| 4 | Volume I (10 chapters) | **In progress: 5 of 10 chapters drafted and verified** | `01_volume_foundations/` |
| 5 | Volume II (Ch 11–19) | Not started | `02_volume_advanced_qec/` |
| 6 | Volume III (Ch 20–27) | Not started | `03_volume_experiments/` |
| 7 | Independent contribution roadmap | Not started (two slots reserved in the learning roadmap) | `04_contribution_roadmap/` |
| 8 | Final integration, PDFs, navigation guide | Not started; PDFs blocked (no LaTeX engine, see open question D1) | `build/` |

## 2. Chapter status

| Ch | Title | Text | Solutions | Verification script | Checks |
|---|---|---|---|---|---|
| 1 | Probability and failure rates | drafted | done | `verify_session1.py`, `verify_ch01_ch02_solutions.py` | all PASS |
| 2 | Repetition code | drafted (+ Figure 2.1) | done | same | all PASS |
| 3 | GF(2) | drafted | done | `verify_ch03_ch04.py`, `verify_session1.py` | all PASS |
| 4 | Linear codes, Hamming | drafted | done | `verify_ch03_ch04.py`, `verify_session1.py` | all PASS |
| 5 | Qubits for QEC | drafted | done | `verify_ch05.py` | all PASS |
| 6 | Gates and Pauli operators | — | — | — | — |
| 7 | Quantum noise | — | — | — | — |
| 8 | Three-qubit code | — | — | — | — |
| 9 | Shor code | — | — | — | — |
| 10 | Measuring a logical error rate (E4.1) | — | — | — | — |
| 11–27 | Volumes II–III | — | — | — | — |

"Drafted" = all sections A–K present, every number recomputed by script, repository references checked against
the source code on 2026-11-25. No chapter has had human expert review.

Per-chapter checks done (master prompt §14): definitions; derivations re-done by hand and numerically;
worked examples recomputed; notation consistent with the repository (qubit order, syndrome bit = 1 for
eigenvalue −1, depolarizing $p/3$); file and function names checked by `grep`/reading; prerequisites linked to
QFF sections; exercise answers computed by script; citations labelled (recalled ones UNVERIFIED).

## 3. Verification status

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

## 4. Design decisions (this session)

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

**Write Volume I, Chapter 6, "Gates and Pauli operators: the algebra of quantum errors"**, following the outline
in `SYLLABUS.md` (§6.1–6.8) and the A–K structure used in `01_volume_foundations/ch05_qubits_for_qec.md`.
Before writing:
1. Read `SYLLABUS.md` (Chapter 6 outline only) and `ch05_qubits_for_qec.md` §G (for style and conventions).
2. Read `src/qec/pauli.py` (whole file, 155 lines) and `tests/test_gates.py` (CNOT propagation test).
3. Create `verification/verify_ch06.py` first (products $XY = iZ$ etc. against matrices, commutation by
   clash-counting vs matrices for random strings, $(I \pm P)/2$ projectors, `measure_pauli` on
   $\alpha|000\rangle+\beta|111\rangle$ for `ZZI`, CNOT conjugation rules $X_c \to X_cX_t$, $Z_t \to Z_cZ_t$), run it,
   then write the chapter and `solutions/ch06_solutions.md`.
Then continue with Chapters 7–10, updating this file after each chapter.

For the student, the next action is in `LEARNING_ROADMAP.md`, "Where to start (today)".
