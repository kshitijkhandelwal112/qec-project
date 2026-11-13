# Quantum Error Correction (qec-project)
A repository for simulating, testing, and evaluating quantum error correction codes and noise models.

> **Disclosure: this is an AI-built prototype.** Most of the code, tests and notes here
> were written by Claude Code (an AI coding assistant) under my direction, following
> [PLAN.md](PLAN.md). It exists so the project can be demoed and then studied properly
> by me. It is **not my claimed research**. Everything here is classical simulation;
> none of it is a hardware result.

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
python scripts/mutation_check.py            # plants 136 bugs; all should be CAUGHT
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

## Limitations

Short version; the report has the full list (section 6). Simulations of Pauli noise only, no hardware. Distances up to 11, memory experiments only.
Intervals are statistical only; the main runs have one seed and were not replicated. Tests and the planted-bug check are spot checks.
Literature numbers are recalled and UNVERIFIED unless the report says it checked them. The whole project is AI-built and has had no human review.

## Claim labels

Docs and logs tag claims as ESTABLISHED (standard textbook fact), DERIVED (worked out
here, by hand or by exact computation), SIMULATED (Monte Carlo result from this repo),
HYPOTHESIS, or UNVERIFIED (recalled, not yet checked).
