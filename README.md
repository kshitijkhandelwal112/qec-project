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
| 1 | Classical error correction (repetition, Hamming) | not started |
| 2 | Quantum basics in NumPy | not started (one H·H = I test exists) |
| 3 | Noise models | not started |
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

## Layout

- `src/qec/` library code (`gf2.py`, `stats.py` so far)
- `tests/` pytest tests, written before the code they test
- `docs/study/` one study note per phase
- `logs/learning_log.md` what each phase covered and verified, with the real pytest output
- `logs/decisions.md` non-obvious decisions (what, why, alternative)
- `logs/experiment_log.md` simulation runs (empty until the first Monte Carlo experiment)

## Claim labels

Docs and logs tag claims as ESTABLISHED (standard textbook fact), DERIVED (worked out
here, by hand or by exact computation), SIMULATED (Monte Carlo result from this repo),
HYPOTHESIS, or UNVERIFIED (recalled, not yet checked).
