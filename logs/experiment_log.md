# Experiment log

Simulation runs, written by Claude Code (PLAN.md honesty rules 4-8). All results are
classical computer simulations. Raw data and metadata are in `results/`.

## E1.1 Classical codes on a bit-flip channel: Monte Carlo vs exact formula (2026-11-11)

**Plan, fixed before the run** (docstring of `scripts/phase1_classical_mc.py`, commit `7883653`):

| Item | Value |
|---|---|
| Codes (distance) | repetition n = 3, 5, 7 (d = n); Hamming(7,4) (d = 3) |
| Noise model | binary symmetric channel: each transmitted bit flips independently with probability p |
| Rounds | not applicable: one transmission per shot, no measurement rounds |
| Decoder | minimum-weight syndrome lookup table (equals majority vote for the repetition codes) |
| Metric | block error rate **per shot** (decoded codeword differs from the sent codeword) |
| Shots | set from the formula before sampling: enough for about 1000 expected failures, clamped to [1e6, 2e7] |
| Uncertainty | 95% Wilson interval per point |
| Agreement rule | a point disagrees if its exact two-sided binomial p-value < 0.01 / 36 = 2.78e-4 (Bonferroni). PASS = no point disagrees |
| Seed | 20261111; point (code i, p j) uses `numpy.random.default_rng([seed, i, j])` |

**Run:** git commit `7883653741c763c091aae9e920bbd5f4f8444342` (clean tree), Python 3.14.7,
numpy 2.5.4. 111,404,989 shots in 22 s. Files: `results/phase1_classical_mc.csv`,
`results/phase1_classical_mc.json`, `figures/phase1_classical_mc.png`.

**Result (SIMULATED): PASS by the pre-registered rule.** No point disagrees; the
smallest p-value is 0.019 against a threshold of 0.00028.

**Caveats, stated up front:**

1. **5 of the 36 95% intervals miss the formula; about 1.8 are expected by chance.**
   Getting 5 or more has probability 3.2% if everything is correct (binomial tail,
   36 points at 5% each). All five are borderline (between 1.96 and 2.35 standard
   errors), three are low and two are high, and none is in the Hamming code. This did
   not trip the pre-registered rule, but it is unusual enough to check. See E1.2.
2. **Three points are below the 1000-failure target** even at the 2e7-shot cap:
   repetition n=5 at p=0.01 (184 failures), n=7 at p=0.02 (100 failures) and n=7 at
   p=0.01 (11 failures). They agree with the formula, but they are weak checks. The
   n=7, p=0.01 point would need about 3e9 shots to reach the target.
3. The exact formulas were already confirmed without sampling (exhaustive tests over
   all error patterns), so this run tests the sampler and the Monte Carlo pipeline
   more than it tests the formulas.
4. The four curves are not a fair "which code is better" comparison: the codes have
   different rates (1/3, 1/5, 1/7 and 4/7) and Hamming's block carries 4 message bits.

| code | d | p | shots | failures | rate | 95% Wilson interval | formula | p-value | notes |
|---|---|---|---|---|---|---|---|---|---|
| repetition n=3 | 3 | 0.01 | 3355705 | 964 | 2.8727e-04 | [2.6970e-04, 3.0598e-04] | 2.9800e-04 | 0.261 |  |
| repetition n=3 | 3 | 0.02 | 1000000 | 1112 | 1.1120e-03 | [1.0486e-03, 1.1793e-03] | 1.1840e-03 | 0.036 | formula outside 95% interval |
| repetition n=3 | 3 | 0.05 | 1000000 | 7204 | 7.2040e-03 | [7.0401e-03, 7.3717e-03] | 7.2500e-03 | 0.593 |  |
| repetition n=3 | 3 | 0.1 | 1000000 | 28063 | 2.8063e-02 | [2.7741e-02, 2.8389e-02] | 2.8000e-02 | 0.704 |  |
| repetition n=3 | 3 | 0.15 | 1000000 | 60726 | 6.0726e-02 | [6.0260e-02, 6.1196e-02] | 6.0750e-02 | 0.922 |  |
| repetition n=3 | 3 | 0.2 | 1000000 | 103996 | 1.0400e-01 | [1.0340e-01, 1.0460e-01] | 1.0400e-01 | 0.991 |  |
| repetition n=3 | 3 | 0.3 | 1000000 | 215974 | 2.1597e-01 | [2.1517e-01, 2.1678e-01] | 2.1600e-01 | 0.951 |  |
| repetition n=3 | 3 | 0.4 | 1000000 | 351651 | 3.5165e-01 | [3.5072e-01, 3.5259e-01] | 3.5200e-01 | 0.466 |  |
| repetition n=3 | 3 | 0.5 | 1000000 | 500491 | 5.0049e-01 | [4.9951e-01, 5.0147e-01] | 5.0000e-01 | 0.327 |  |
| repetition n=5 | 5 | 0.01 | 20000000 | 184 | 9.2000e-06 | [7.9633e-06, 1.0629e-05] | 9.8506e-06 | 0.374 | below target (197 expected failures) |
| repetition n=5 | 5 | 0.02 | 12883411 | 934 | 7.2496e-05 | [6.7994e-05, 7.7297e-05] | 7.7619e-05 | 0.037 | formula outside 95% interval |
| repetition n=5 | 5 | 0.05 | 1000000 | 1142 | 1.1420e-03 | [1.0777e-03, 1.2101e-03] | 1.1581e-03 | 0.649 |  |
| repetition n=5 | 5 | 0.1 | 1000000 | 8548 | 8.5480e-03 | [8.3694e-03, 8.7303e-03] | 8.5600e-03 | 0.902 |  |
| repetition n=5 | 5 | 0.15 | 1000000 | 26827 | 2.6827e-02 | [2.6512e-02, 2.7146e-02] | 2.6612e-02 | 0.183 |  |
| repetition n=5 | 5 | 0.2 | 1000000 | 57635 | 5.7635e-02 | [5.7180e-02, 5.8093e-02] | 5.7920e-02 | 0.223 |  |
| repetition n=5 | 5 | 0.3 | 1000000 | 163258 | 1.6326e-01 | [1.6253e-01, 1.6398e-01] | 1.6308e-01 | 0.631 |  |
| repetition n=5 | 5 | 0.4 | 1000000 | 317160 | 3.1716e-01 | [3.1625e-01, 3.1807e-01] | 3.1744e-01 | 0.548 |  |
| repetition n=5 | 5 | 0.5 | 1000000 | 500046 | 5.0005e-01 | [4.9907e-01, 5.0103e-01] | 5.0000e-01 | 0.927 |  |
| repetition n=7 | 7 | 0.01 | 20000000 | 11 | 5.5000e-07 | [3.0712e-07, 9.8495e-07] | 3.4167e-07 | 0.174 | below target (7 expected failures) |
| repetition n=7 | 7 | 0.02 | 20000000 | 100 | 5.0000e-06 | [4.1114e-06, 6.0807e-06] | 5.3357e-06 | 0.554 | below target (107 expected failures) |
| repetition n=7 | 7 | 0.05 | 5165873 | 938 | 1.8158e-04 | [1.7032e-04, 1.9357e-04] | 1.9358e-04 | 0.050 | formula outside 95% interval |
| repetition n=7 | 7 | 0.1 | 1000000 | 2710 | 2.7100e-03 | [2.6100e-03, 2.8138e-03] | 2.7280e-03 | 0.739 |  |
| repetition n=7 | 7 | 0.15 | 1000000 | 12085 | 1.2085e-02 | [1.1873e-02, 1.2301e-02] | 1.2103e-02 | 0.873 |  |
| repetition n=7 | 7 | 0.2 | 1000000 | 33765 | 3.3765e-02 | [3.3413e-02, 3.4121e-02] | 3.3344e-02 | 0.019 | formula outside 95% interval |
| repetition n=7 | 7 | 0.3 | 1000000 | 126693 | 1.2669e-01 | [1.2604e-01, 1.2735e-01] | 1.2604e-01 | 0.048 | formula outside 95% interval |
| repetition n=7 | 7 | 0.4 | 1000000 | 289899 | 2.8990e-01 | [2.8901e-01, 2.9079e-01] | 2.8979e-01 | 0.814 |  |
| repetition n=7 | 7 | 0.5 | 1000000 | 500479 | 5.0048e-01 | [4.9950e-01, 5.0146e-01] | 5.0000e-01 | 0.339 |  |
| Hamming(7,4) | 3 | 0.01 | 1000000 | 1996 | 1.9960e-03 | [1.9104e-03, 2.0854e-03] | 2.0310e-03 | 0.444 |  |
| Hamming(7,4) | 3 | 0.02 | 1000000 | 7812 | 7.8120e-03 | [7.6413e-03, 7.9865e-03] | 7.8565e-03 | 0.619 |  |
| Hamming(7,4) | 3 | 0.05 | 1000000 | 44544 | 4.4544e-02 | [4.4141e-02, 4.4950e-02] | 4.4381e-02 | 0.429 |  |
| Hamming(7,4) | 3 | 0.1 | 1000000 | 149363 | 1.4936e-01 | [1.4867e-01, 1.5006e-01] | 1.4969e-01 | 0.354 |  |
| Hamming(7,4) | 3 | 0.15 | 1000000 | 283332 | 2.8333e-01 | [2.8245e-01, 2.8422e-01] | 2.8342e-01 | 0.853 |  |
| Hamming(7,4) | 3 | 0.2 | 1000000 | 423487 | 4.2349e-01 | [4.2252e-01, 4.2446e-01] | 4.2328e-01 | 0.681 |  |
| Hamming(7,4) | 3 | 0.3 | 1000000 | 669691 | 6.6969e-01 | [6.6877e-01, 6.7061e-01] | 6.7058e-01 | 0.058 |  |
| Hamming(7,4) | 3 | 0.4 | 1000000 | 841346 | 8.4135e-01 | [8.4063e-01, 8.4206e-01] | 8.4137e-01 | 0.949 |  |
| Hamming(7,4) | 3 | 0.5 | 1000000 | 937622 | 9.3762e-01 | [9.3715e-01, 9.3809e-01] | 9.3750e-01 | 0.616 |  |

## E1.2 Follow-up to caveat 1 of E1.1 (2026-11-11)

**This follow-up was not in the original plan.** It was added after seeing E1.1, so it
is a check on an observed oddity, not an independent confirmation planned in advance.
Everything below the line "Plan" was written and committed before either run.

**Question:** are the 5 borderline misses in E1.1 chance, or a small real discrepancy
(a subtle bug in the sampler, the decoder or the formula)?

**Plan:**

- **Run A, replication.** All 36 points again, identical settings, new seed 20261112.
  Output tag `seed20261112`.
- **Run B, recheck with 10 times the shots.** Only the 5 points that missed in E1.1,
  each with 10 times its E1.1 shot count, seed 20261113. Output tag `recheck10x`.
  If an E1.1 deviation were real, the same relative deviation would be about
  sqrt(10) = 3.2 times larger in standard errors (6 to 7 standard errors) and the
  exact test would reject it.
- **Decision rule, fixed now:** a real discrepancy is suspected if Run B has any point
  with p-value < 0.01 / 5 = 0.002, or if Run A fails its own Bonferroni rule
  (p-value < 0.01 / 36), or if Run A again has 5 or more 95% intervals missing the
  formula. Otherwise the E1.1 misses are attributed to chance. In either case all
  three runs stay in this log.

**HYPOTHESIS (before running):** chance. The five misses are all close to 2 standard
errors and point in both directions.
