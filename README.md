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
| 4 | First quantum codes (3-qubit, Shor), demo notebook | done |
| 5 | Stabilizer formalism, CSS codes, Steane code, first Stim cross-checks | done |
| 6 | Stabilizer simulation: Stim sampling, random Clifford circuits, own tableau simulator | done |
| 7 | Surface code: layout, Stim's memory circuits, detectors | done |
| 8 | Decoders: lookup table, MWPM (PyMatching), union-find | done |
| 9 | Thresholds: circuit-level noise, Sinter sweep, crossings with bootstrap intervals | done (no threshold estimate claimed, see below) |
| 10-11 | One original question, write-up | not started |

**The MVP (Phases 0 to 4) is complete.** The quickest tour is the demo notebook,
[`notebooks/demo_mvp.ipynb`](notebooks/demo_mvp.ipynb), which is saved with its outputs.

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
pytest
pip install -r requirements-optional.txt   # optional: Qiskit cross-check test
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

Phase 4: the 3-qubit bit-flip code follows 3p² - 2p³ under bit-flip noise and is worse
than no code under depolarizing noise; the Shor code corrects every single-qubit error
and, for code-capacity depolarizing noise with a lookup decoder, beats a bare qubit
below p = 0.105 (DERIVED and SIMULATED, entries E4.1 and E4.2). Rings mark points where
every shot ran on the statevector simulator.

![Phase 4 result](figures/phase4_logical_error.png)

Phase 5: stabilizer codes as binary matrices, and the Steane [[7,1,3]] code built from
the Hamming code of Phase 1. It corrects every single-qubit error and, under the same
noise model, beats a bare qubit below p = 0.081 (DERIVED and SIMULATED, entry E5.1).
The project's own Pauli algebra, states and syndromes agree with Stim.

![Phase 5 result](figures/phase5_steane.png)

Phase 6: with Stim as the sampler, all three codes agree with their exact formulas
down to p = 0.001 (36 points, 4×10⁸ shots, entry E6.1). On 300 random Clifford
circuits Stim and the NumPy simulator agree exactly on states and on which measurement
records are possible (entry E6.2). The repo also has its own small stabilizer simulator.

![Phase 6 result](figures/phase6_stim_codes.png)

Phase 7: the rotated surface code. Our own layout (below) is a valid code of distance
3 and 5 and matches what Stim's generated circuits measure. The derived sizes hold for
d = 3, 5, 7: 2d² - 1 qubits and r(d² - 1) detectors for r rounds. Without noise no
detector fires. With noise, detectors fire as often as predicted for each of Stim's
four noise settings (240 detectors, 5.8×10⁷ shots, entry E7.1). These are detection
events only: no decoder and no logical error rate yet.

![Phase 7 layout](figures/phase7_layout.png)

![Phase 7 result](figures/phase7_detection_rates.png)

Phase 8: decoders for the surface code at code capacity (one error per data qubit,
perfect checks). For one kind of error at a time, MWPM (PyMatching) and our
minimum-weight lookup table are the same decoder in effect: equal on every syndrome
at distance 3 and 5, and on every one of 1.8×10⁸ sampled errors. Our simple union-find
decoder makes 17% more logical errors at distance 3 and 56% more at distance 5 for
small p. Under depolarizing noise the full lookup table, which counts Y once, makes 9%
fewer logical errors than decoding X and Z separately (entry E8.1; all rates agree
with exact predictions). MWPM built from Stim's error list reproduces the exact rates
too (entry E8.2). No noisy checks yet: that is Phase 9.

![Phase 8 result](figures/phase8_decoders.png)

Phase 9: thresholds, with noise on every operation and the checks measured d times
(SIMULATED; distances 3 to 11, rounds = distance, MWPM, 1.28×10⁹ shots, entry E9.3).
The curves of neighbouring distances cross between p = 0.6% and 1.2%, and **the
crossing still moves with the distance**: per shot (d rounds) it rises from 0.0062
(distances 3, 5) to 0.0078 (9, 11); per round it falls from 0.0123 to 0.0103 (Z basis;
the X basis is 0.0001 to 0.0011 lower). One formula for all five curves does not fit
(chi-square per degree of freedom 86, where about 1 would be a fit). A rule written
before the run says when a number may be called a threshold estimate; its conditions
are not met, so **this project does not claim a threshold value.** If both sequences
keep moving towards a common limit, it lies between about 0.0078 and 0.0103 for this
noise model and decoder (HYPOTHESIS). The intervals in the figure are statistical only.

Checks behind this: at distance 3 the whole pipeline agrees with exact bounds computed
from every set of up to three faults (2.2×10⁹ shots, entry E9.1); Sinter, which has no
seed, agrees with our seeded pipeline at all 440 fit points (E9.3); the bootstrap
intervals contain the truth about 95% of the time on synthetic data (E9.4).

![Phase 9 result](figures/phase9_threshold.png)

![Phase 9 exact check](figures/phase9_low_p_check.png)

```bash
python scripts/phase1_classical_mc.py         # about 25 s; rewrites results/ and figures/
python scripts/phase3_channel_statistics.py   # about 5 s
python scripts/phase3_calibration.py          # about 10 s
python scripts/phase4_logical_error.py         # about 3 minutes
python scripts/phase5_steane.py                # about 2.5 minutes
python scripts/phase6_stim_codes.py            # about 20 s
python scripts/phase6_random_clifford.py       # about 15 s
python scripts/phase7_detection_rates.py       # about 30 s
python scripts/phase7_layout_figure.py         # redraws the layout figure (no simulation)
python scripts/phase8_decoders.py              # about 2.5 minutes
python scripts/phase8_stim_matching.py         # about 15 s
python scripts/phase9_low_p_check.py           # about 75 s
python scripts/phase9_pilot.py --report        # prints the saved pilot (without --report: re-runs it, about 100 s)
python scripts/phase9_threshold.py --plot-only # redraws the figure; the full sweep takes about 95 minutes
python scripts/phase9_bootstrap_calibration.py # about 20 s
python scripts/mutation_check.py              # plants 91 bugs; all should be CAUGHT
```

## Layout

- `src/qec/` library code (`gf2.py`, `stats.py`, `classical.py`, `statevector.py`, `pauli.py`, `noise.py`, `codes.py`, `stabilizer.py`, `clifford.py`, `stim_tools.py`, `tableau.py`, `surface.py`, `decoders.py`, `threshold.py`, `experiment.py`, `provenance.py`, `plotting.py` so far)
- `scripts/` experiments that write to `results/` (raw CSV + JSON metadata) and `figures/`, and `mutation_check.py`, which plants deliberate bugs to see whether the tests notice
- `notebooks/demo_mvp.ipynb` the MVP demo; the tests re-run it end to end
- `tests/` pytest tests, written before the code they test
- `docs/study/` one study note per phase; `docs/noise_models.md` defines the noise models and which phase uses which
- `logs/learning_log.md` what each phase covered and verified, with the real pytest output
- `logs/decisions.md` non-obvious decisions (what, why, alternative)
- `logs/experiment_log.md` every simulation run: plan fixed in advance, settings, seed, commit, results, caveats

## Claim labels

Docs and logs tag claims as ESTABLISHED (standard textbook fact), DERIVED (worked out
here, by hand or by exact computation), SIMULATED (Monte Carlo result from this repo),
HYPOTHESIS, or UNVERIFIED (recalled, not yet checked).
