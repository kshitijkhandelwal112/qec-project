# Quantum Error Correction (qec-project)
A repository for simulating, testing, and evaluating quantum error correction codes and noise models.

> **Disclosure: this is an AI-built prototype.** Most of the code, tests and notes here
> were written by Claude Code (an AI coding assistant) under my direction, following
> [PLAN.md](PLAN.md). It exists so the project can be demoed and then studied properly
> by me. It is **not my claimed research**. Everything here is classical simulation;
> none of it is a hardware result. The Learning Companion textbook below was also
> written by AI.

## Learning Companion: a textbook for studying this project

A three-volume textbook (27 chapters, each with exercises and full solutions) that teaches what is needed to understand,
check and extend this repository, from probability and classical codes up to the Phase 9 and 10 experiments.
**It was written by Claude (an AI) for my own study, not by me**, and no human expert has reviewed it.

| Volume | Chapters | PDF |
|---|---|---|
| I. Foundations | 1–10: probability, classical codes, qubits, Pauli operators, noise, the three-qubit and Shor codes, measuring a logical error rate | [QEC_Volume_I_Foundations.pdf](docs/learning_companion/build/QEC_Volume_I_Foundations.pdf) (206 pages) |
| II. Stabilizer codes, surface codes and decoding | 11–19: stabilizers, check matrices, CSS codes, stabilizer simulation and Stim, the surface code, detection events, decoders | [QEC_Volume_II_Stabilizer_Surface_Decoding.pdf](docs/learning_companion/build/QEC_Volume_II_Stabilizer_Surface_Decoding.pdf) (192 pages) |
| III. Noise, thresholds and computational experiments | 20–27: noise models, Monte Carlo statistics, thresholds, a critical reading of Phases 9–10, reproducibility, designing follow-ups | [QEC_Volume_III_Noise_Thresholds_Experiments.pdf](docs/learning_companion/build/QEC_Volume_III_Noise_Thresholds_Experiments.pdf) (143 pages) |

- **[Master navigation guide](docs/learning_companion/MASTER_NAVIGATION_GUIDE.md)**: where to start, what each chapter needs, learning paths and checkpoints.
- **[Independent contribution roadmap](docs/learning_companion/04_contribution_roadmap/INDEPENDENT_CONTRIBUTION_ROADMAP.md)**: what I plan to contribute myself, in what order, and what evidence I need before claiming it.
- The Markdown sources are the source of truth; the PDFs are built from them. Overview: [`docs/learning_companion/`](docs/learning_companion/README.md).

### Who did what

| Part | Who did it | Status |
|---|---|---|
| **Prototype** (code, tests, experiments, figures, report, study notes; Phases 0–11) | Claude Code, under my direction, following [PLAN.md](PLAN.md) | Done |
| **Learning Companion** (chapters, exercises, solutions, PDFs) | Claude, from my brief in [`prompts/learning_companion_master.md`](prompts/learning_companion_master.md) | Complete draft of all 27 chapters; no expert review |
| **Automated verification** | Also written by the AI. Prototype: the pytest suite, a planted-bug check ([`scripts/mutation_check.py`](scripts/mutation_check.py)) and a reproduce-everything script. Companion: scripts that recompute the numbers the chapters state, each with its saved output ([`verification/`](docs/learning_companion/verification/README.md)), and checkers that compare each PDF with its sources | These checks catch inconsistencies and errors in calculation; they do not replace review by an expert |
| **My role so far** | Choosing the topic, directing both builds through the briefs above, and the approvals recorded in the logs (for example, the contribution roadmap) | Ongoing |
| **My own learning progress** | Recorded in [`logs/learning_log.md`](logs/learning_log.md) | **Not started yet:** no study session with my own answers has been recorded |
| **Independent contributions** | Mine, planned in the roadmap. The first items, after Volume I: a small reproduction experiment of my own (P1), then a test-first fix (C7) for an issue the AI found | **None yet:** the roadmap is a plan, and nothing in it has been implemented |

## Start here

- **[REPORT.md](REPORT.md)**: method, results and limitations in one document. Every number in it is built from the saved results (`python scripts/build_report.py`), and a test fails if it is out of date.
- **Demo notebooks**, each re-run end to end by the tests: [`notebooks/demo_mvp.ipynb`](notebooks/demo_mvp.ipynb) (Phases 0 to 4: bits, a classical code, qubits, noise, the first quantum codes) and [`notebooks/demo_surface_code.ipynb`](notebooks/demo_surface_code.ipynb) (Phases 5 to 10: stabilizer codes, Stim, the surface code, decoders, a small threshold sweep, correlated matching).
- **Study notes** for a beginner, one per phase: [`docs/study/`](docs/study/).
- **What was run and what it showed**: [`logs/experiment_log.md`](logs/experiment_log.md) (every run, with its plan fixed beforehand), [`logs/learning_log.md`](logs/learning_log.md) (what each phase learned, verified and left unclear), [`logs/decisions.md`](logs/decisions.md).

## Status

| Phase | Topic | Status |
|-------|-------|--------|
| 0 | Foundations: GF(2) linear algebra, confidence intervals | done |
| 1 | Classical error correction (repetition, Hamming) | done |
| 2 | Quantum basics in NumPy (statevector simulator, Pauli algebra) | done |
| 3 | Noise models (definitions in `docs/noise_models.md`) | done |
| 4 | First quantum codes (3-qubit, Shor), demo notebook | done |
| 5 | Stabilizer formalism, CSS codes, Steane code, first Stim cross-checks | done |
| 6 | Stabilizer simulation: Stim sampling, random Clifford circuits, own tableau simulator | done |
| 7 | Surface code: layout, Stim's memory circuits, detectors | done |
| 8 | Decoders: lookup table, MWPM (PyMatching), union-find | done |
| 9 | Thresholds: circuit-level noise, Sinter sweep, crossings with bootstrap intervals | done (no threshold estimate claimed) |
| 10 | One question of our own: correlated matching against plain MWPM on the same shots | done (the answer depends on the distance) |
| 11 | Write-up: report, reproduce-everything script, second demo notebook, limitations | done |

No milestone is marked INCOMPLETE; the limitations are listed in section 6 of the report.

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
pytest
pip install -r requirements-optional.txt   # optional: Qiskit cross-check test
```

Then open the notebooks (choose the `.venv` as the kernel), or read the report.

## What the project found

Details and every number are in [REPORT.md](REPORT.md). Claims are labelled (see the end of this file).

- **Phases 1 to 8:** every simulated result agrees with its exact prediction, by pass rules written before each run (report, section 3). MWPM and an exact lookup table are the same decoder in effect at code capacity; our simple union-find is worse.
- **Phase 9:** with noise on every operation, the curves of neighbouring code distances cross at a p that **still moves with the distance**, and one formula for all curves does not fit. By a rule written before the run, **this project does not claim a threshold value.**
- **Phase 10:** PyMatching's correlated matching fails less often than plain matching from distance 5 on, and the gain grows with the distance. At distance 3 it is *worse* at small p, because single faults can fool it. A control experiment shows that for noise on the data qubits the gain comes from the link between X and Z errors. Nothing is claimed as new to the field.

![Phase 9 result](figures/phase9_threshold.png)

![Phase 10 result](figures/phase10_compare.png)

All figures: `figures/` (one per experiment; the report and the study notes say which is which).

## Reproduce

```bash
python scripts/reproduce_all.py --list      # the steps, with rough times
python scripts/reproduce_all.py             # quick tier: tests and every short experiment again, into scratch/reproduced/
python scripts/reproduce_all.py --tier full --mutation   # also the two long sweeps (about three hours) and the planted-bug check
python scripts/build_report.py              # rebuild REPORT.md from the saved results
python scripts/mutation_check.py            # plants 140 bugs; all should be CAUGHT
```

A reproduction never writes into `results/` or `figures/`; it compares each new result file with the committed one and
says what it found. Steps with a seed should give identical counts on the same machine and library versions; steps that use
Sinter cannot be repeated shot for shot and are judged by their own pass rules. The two long experiments (E9.3, 93 minutes; E10.3, 80 minutes)
are only redrawn from their saved counts unless `--tier full` is given. Each experiment script can also be run alone,
for example `python scripts/phase4_logical_error.py`; its docstring has its rules, and `--plot-only` or `--report`
shows saved results again.

## Layout

- `src/qec/` library code (`gf2.py`, `stats.py`, `classical.py`, `statevector.py`, `pauli.py`, `noise.py`, `codes.py`, `stabilizer.py`, `clifford.py`, `stim_tools.py`, `tableau.py`, `surface.py`, `decoders.py`, `threshold.py`, `experiment.py`, `provenance.py`, `plotting.py`, `report.py`, `reproduce.py`)
- `scripts/` one script per experiment (they write to `results/`: raw CSV + JSON metadata, and to `figures/`), `reproduce_all.py`, `build_report.py`, and `mutation_check.py`, which plants deliberate bugs to see whether the tests notice
- `notebooks/` the two demo notebooks; the tests re-run them
- `tests/` pytest tests, written before the code they test
- `docs/` `report_template.md` (the prose of the report), `study/` one study note per phase, `noise_models.md` (which noise model each phase uses), `experiment_plan.md` (the plan of Phase 10, written before its code)
- `logs/` the experiment log (every run: plan fixed in advance, settings, seed, commit, results, caveats), the learning log (with the real pytest output of each phase) and the decisions log
- `project-state.md` where things stand, for a fresh session
- `docs/learning_companion/` the Learning Companion: three volumes of chapters and solutions, the navigation guide, the contribution roadmap, verification scripts, and in `build/` the three PDFs with their build and check scripts
- `prompts/` the brief the Learning Companion was written from; `CLAUDE.md` instructions for study sessions with Claude Code

## Limitations

Short version; the report has the full list (section 6). Simulations of Pauli noise only, no hardware. Distances up to 11, memory experiments only.
Intervals are statistical only; the main runs have one seed and were not replicated. Tests and the planted-bug check are spot checks.
Literature numbers are recalled and UNVERIFIED unless the report says it checked them. The whole project is AI-built and has had no human review.
The same holds for the Learning Companion: it is an AI-written draft, its literature references are UNVERIFIED unless its
bibliography says they were checked, and whether its explanations work for a beginner has not yet been tested on a real reader.

## Claim labels

Docs and logs tag claims as ESTABLISHED (standard textbook fact), DERIVED (worked out
here, by hand or by exact computation), SIMULATED (Monte Carlo result from this repo),
HYPOTHESIS, or UNVERIFIED (recalled, not yet checked).
