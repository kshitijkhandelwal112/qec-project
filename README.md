# Quantum Error Correction (qec-project)
A repository for simulating, testing, and evaluating quantum error correction codes and noise models.

> **Disclosure: this is an AI-built prototype.** Most of the code, tests and notes here
> were written by Claude Code (an AI coding assistant) under my direction, following
> [PLAN.md](PLAN.md). It exists so the project can be demoed and then studied properly
> by me. It is **not my claimed research**. Everything here is classical simulation;
> none of it is a hardware result.

## Status

| Phase | Topic | Status |
|-------|-------|--------|
| 0 | Foundations: GF(2) linear algebra, confidence intervals | done |
| 1 | Classical error correction (repetition, Hamming) | done |
| 2 | Quantum basics in NumPy (statevector simulator, Pauli algebra) | done |
| 3 | Noise models (definitions in `docs/noise_models.md`) | done |
| 4 | First quantum codes (3-qubit, Shor) | not started |
| 5-9 | Stabilizers, Stim, surface code, decoders, thresholds | not started |
| 10-11 | One original question, write-up | not started |

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
pytest
```

## Results so far

Phase 1: the simulated block error rate of the repetition codes (n = 3, 5, 7) and of
Hamming(7,4) on a bit-flip channel matches the exact formulas (SIMULATED; details and
caveats in `logs/experiment_log.md`, entries E1.1 to E1.3).

![Phase 1 result](figures/phase1_classical_mc.png)

Phase 3: sampled bit-flip, phase-flip and depolarizing channels flip measurements as
often as theory says; depolarizing(p) flips with probability 2p/3, not p (SIMULATED,
entry E3.1). A separate check of 6,000 repeats found the random samplers calibrated
(entry E3.2).

![Phase 3 result](figures/phase3_channel_statistics.png)

```bash
python scripts/phase1_classical_mc.py         # about 25 s; rewrites results/ and figures/
python scripts/phase3_channel_statistics.py   # about 5 s
python scripts/phase3_calibration.py          # about 10 s
python scripts/mutation_check.py              # plants 17 bugs; all should be CAUGHT
```

## Layout

- `src/qec/` library code (`gf2.py`, `stats.py`, `classical.py`, `statevector.py`, `pauli.py`, `noise.py`, `experiment.py`, `provenance.py`, `plotting.py` so far)
- `scripts/` experiments that write to `results/` (raw CSV + JSON metadata) and `figures/`, and `mutation_check.py`, which plants deliberate bugs to see whether the tests notice
- `tests/` pytest tests, written before the code they test
- `docs/study/` one study note per phase; `docs/noise_models.md` defines the noise models and which phase uses which
- `logs/learning_log.md` what each phase covered and verified, with the real pytest output
- `logs/decisions.md` non-obvious decisions (what, why, alternative)
- `logs/experiment_log.md` every simulation run: plan fixed in advance, settings, seed, commit, results, caveats

## Claim labels

Docs and logs tag claims as ESTABLISHED (standard textbook fact), DERIVED (worked out
here, by hand or by exact computation), SIMULATED (Monte Carlo result from this repo),
HYPOTHESIS, or UNVERIFIED (recalled, not yet checked).
