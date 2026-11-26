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

**Results of E1.2 (SIMULATED).** Both runs at git commit
`a1fd524b4c15b05e4224a87e947813add48ee1b1` (clean tree), Python 3.14.7, numpy 2.5.4.

- **Run A** (`results/phase1_classical_mc_seed20261112.*`, seed 20261112, 111,404,989
  shots): PASS, no point disagrees, smallest p-value 0.019. **2 of 36** intervals miss
  the formula (1.8 expected), and they are different points from E1.1 (repetition n=3
  at p=0.2 and Hamming at p=0.5).
- **Run B** (`results/phase1_classical_mc_recheck10x.*`, seed 20261113, 210,492,840
  shots): PASS by the rule fixed above, smallest p-value 0.011 against a threshold of 0.002.

| code | d | p | shots | failures | rate | 95% Wilson interval | formula | p-value | notes |
|---|---|---|---|---|---|---|---|---|---|
| repetition n=3 | 3 | 0.02 | 10000000 | 11565 | 1.1565e-03 | [1.1356e-03, 1.1778e-03] | 1.1840e-03 | 0.011 | formula outside 95% interval |
| repetition n=5 | 5 | 0.02 | 128834110 | 10145 | 7.8745e-05 | [7.7227e-05, 8.0292e-05] | 7.7619e-05 | 0.149 |  |
| repetition n=7 | 7 | 0.05 | 51658730 | 9970 | 1.9300e-04 | [1.8925e-04, 1.9682e-04] | 1.9358e-04 | 0.769 |  |
| repetition n=7 | 7 | 0.2 | 10000000 | 333935 | 3.3393e-02 | [3.3282e-02, 3.3505e-02] | 3.3344e-02 | 0.384 |  |
| repetition n=7 | 7 | 0.3 | 10000000 | 1260515 | 1.2605e-01 | [1.2585e-01, 1.2626e-01] | 1.2604e-01 | 0.883 |  |

By the decision rule, the E1.1 misses are attributed to chance. Four of the five
rechecked points moved back onto the formula with 10 times the data.

**One point still needs an answer.** Repetition n=3 at p=0.02 was low in E1.1
(-2.1 standard errors) and low again in Run B (-2.5), though normal in Run A (-0.2).
Pooling the three runs for this point gives 13,855 failures in 12,000,000 shots,
rate 1.1546e-03 against the formula 1.1840e-03: -3.0 standard errors, exact p-value
0.003. That pooled number was computed after choosing the point because it looked
low, so it overstates the evidence, but it is too small to leave alone.

## E1.3 Decisive check of repetition n=3 at p=0.02 (2026-11-11)

**Unplanned, added after E1.2.** The plan below was written before the run. Unlike
the E1.2 plan (committed in `a1fd524` before its runs), it was not committed on its
own first, so the order rests on this log.

- One point: repetition n=3, p=0.02, **200,000,000 shots**, seed 20261114, output tag
  `recheck200x`. Same code as E1.2 (commit `a1fd524`).
- Expected failures 236,800, standard error about 487. If the true rate were the
  pooled estimate above (2.5% below the formula), the result would sit about 12
  standard errors low.
- **Decision rule, fixed now:** if the exact p-value is below 0.002, the discrepancy
  is real and Phase 1 is marked INCOMPLETE until it is explained. Otherwise the low
  values in E1.1 and Run B are attributed to chance, and the pooled estimate over all
  four runs is reported alongside.

**Result of E1.3 (SIMULATED).** Git commit `a1fd524b4c15b05e4224a87e947813add48ee1b1`
(clean tree), Python 3.14.7, numpy 2.5.4. Files: `results/phase1_classical_mc_recheck200x.*`.

| code | d | p | shots | failures | rate | 95% Wilson interval | formula | p-value |
|---|---|---|---|---|---|---|---|---|
| repetition n=3 | 3 | 0.02 | 200000000 | 236628 | 1.1831e-03 | [1.1784e-03, 1.1879e-03] | 1.1840e-03 | 0.725 |

No discrepancy: 236,628 failures against 236,800 expected (-0.35 standard errors).
A rate 2.5% below the formula is excluded; the interval's lower end is 0.5% below it.
By the decision rule, the low values in E1.1 and Run B are attributed to chance.

Pooled over all four runs for this point: 250,483 failures in 212,000,000 shots, rate
1.18152e-03, 95% Wilson interval [1.17691e-03, 1.18616e-03], formula 1.18400e-03,
exact p-value 0.295.

## Phase 1 summary across E1.1 to E1.3

- 633,302,818 simulated shots in four runs with four different seeds. Every run
  passed the rule fixed before it ran. (SIMULATED)
- Across the 77 simulated points of E1.1 and E1.2, 8 of the 95% intervals missed the
  formula, where 3.85 are expected. That many or more has probability 3.8% by chance.
  The excess came from E1.1; the replication had 2 of 36. (SIMULATED)
- What the runs do and do not show: they show no detectable error in the sampler,
  decoder or formulas at the 0.5% level for the one point tested hardest, and at the
  level of each point's interval elsewhere. They do not prove the code is free of
  errors smaller than those intervals.
- Honest reading of the follow-up: it was triggered by looking at the data. E1.1 alone
  already met the phase's exit criterion; E1.2 and E1.3 were done because the number
  of borderline misses was higher than expected, and they are reported whichever way
  they came out.

## E3.1 Single-qubit noise channels: sampled flip rates vs theory (2026-11-11)

**Plan, fixed before the run** (docstring of `scripts/phase3_channel_statistics.py`, commit `4abdf21`):

| Item | Value |
|---|---|
| What is simulated | a mathematical noise model on one qubit; there is no code and no decoder in this experiment |
| Noise models | bit flip (X with probability p); phase flip (Z with probability p); depolarizing (X, Y, Z with probability p/3 each) |
| Tests | "Z": prepare \|0>, apply the sampled Pauli, measure 0/1. "X": prepare \|+>, apply it, measure +/-. A flip is the "wrong" outcome |
| Theory (DERIVED) | flip probability: bit flip p (Z test), 0 (X test); phase flip 0, p; depolarizing 2p/3, 2p/3 |
| p values | 0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5 |
| Shots | 1,000,000 per count, fixed in advance; 42 counts; an independent sample for each count |
| Metric | fraction of shots that flipped, **per shot** |
| Uncertainty | 95% Wilson interval per count |
| Agreement rule | a count disagrees if its exact two-sided binomial p-value < 0.01 / 42 = 2.38e-4. PASS = no count disagrees |
| Follow-up rule | replicate once with seed + 1 if the chance of the observed number of 95% misses (among the 28 counts with a random outcome) is below 1% |
| Seed | 20261111; count (channel i, p j, test t) uses `numpy.random.default_rng([seed, 3, i, j, t])` |

**Shortcut, stated plainly:** shots are not pushed through the statevector simulator.
Each sampled Pauli is turned into "flip / no flip" with the rule "X and Y flip the Z
test; Z and Y flip the X test". That rule is checked exactly against the simulator in
`tests/test_noise.py::test_which_paulis_flip_which_measurement`, and a slower
end-to-end test through the simulator (5,000 shots) is in the same file.

**Run:** git commit `4abdf216eb37c3e82017551b9ddb7b13999ef691` (clean tree), Python 3.14.7,
numpy 2.5.4. 42,000,000 shots. Files: `results/phase3_channel_statistics.csv`,
`results/phase3_channel_statistics.json`, `figures/phase3_channel_statistics.png`.

**Result (SIMULATED): PASS by the pre-registered rule.** No count disagrees; the
smallest p-value is 0.0088 against a threshold of 0.00024. All 14 counts whose theory
value is 0 were exactly 0.

**Caveats:**

1. **4 of the 28 random-outcome intervals miss the theory; about 1.4 are expected.**
   The chance of 4 or more is 4.9%, which is above the 1% follow-up trigger fixed in
   advance, so this run on its own asks for no rerun.
2. **Looking across runs changes the picture.** E1.1 and E3.1, the two planned main
   runs, together have 9 misses in 64 intervals (3.2 expected; chance 0.44%). All
   runs so far have 12 in 106 (5.3 expected; chance 0.68%), and the mean squared
   standardised difference is 1.27 where 1 is expected. Neither run tripped its own
   rule, but together this is too unusual to put down to luck without a test. See E3.2.
3. Depolarizing(p) flips a measurement with probability 2p/3, not p. The test suite
   contains a negative control showing that "p" is rejected.

| channel | p | test | shots | count | rate | 95% Wilson interval | theory | p-value | theory inside interval |
|---|---|---|---|---|---|---|---|---|---|
| bit flip | 0.01 | Z | 1000000 | 9906 | 0.00991 | [0.00971, 0.01010] | 0.01000 | 0.347 | yes |
| bit flip | 0.02 | Z | 1000000 | 20328 | 0.02033 | [0.02005, 0.02061] | 0.02000 | 0.020 | **no** |
| bit flip | 0.05 | Z | 1000000 | 50219 | 0.05022 | [0.04979, 0.05065] | 0.05000 | 0.316 | yes |
| bit flip | 0.1 | Z | 1000000 | 99656 | 0.09966 | [0.09907, 0.10024] | 0.10000 | 0.252 | yes |
| bit flip | 0.2 | Z | 1000000 | 199536 | 0.19954 | [0.19875, 0.20032] | 0.20000 | 0.247 | yes |
| bit flip | 0.3 | Z | 1000000 | 300015 | 0.30001 | [0.29912, 0.30091] | 0.30000 | 0.975 | yes |
| bit flip | 0.5 | Z | 1000000 | 498690 | 0.49869 | [0.49771, 0.49967] | 0.50000 | 0.009 | **no** |
| phase flip | 0.01 | X | 1000000 | 10044 | 0.01004 | [0.00985, 0.01024] | 0.01000 | 0.661 | yes |
| phase flip | 0.02 | X | 1000000 | 19917 | 0.01992 | [0.01965, 0.02019] | 0.02000 | 0.556 | yes |
| phase flip | 0.05 | X | 1000000 | 50368 | 0.05037 | [0.04994, 0.05080] | 0.05000 | 0.092 | yes |
| phase flip | 0.1 | X | 1000000 | 99700 | 0.09970 | [0.09911, 0.10029] | 0.10000 | 0.318 | yes |
| phase flip | 0.2 | X | 1000000 | 200098 | 0.20010 | [0.19932, 0.20088] | 0.20000 | 0.807 | yes |
| phase flip | 0.3 | X | 1000000 | 298933 | 0.29893 | [0.29804, 0.29983] | 0.30000 | 0.020 | **no** |
| phase flip | 0.5 | X | 1000000 | 500591 | 0.50059 | [0.49961, 0.50157] | 0.50000 | 0.238 | yes |
| depolarizing | 0.01 | Z | 1000000 | 6620 | 0.00662 | [0.00646, 0.00678] | 0.00667 | 0.571 | yes |
| depolarizing | 0.01 | X | 1000000 | 6663 | 0.00666 | [0.00651, 0.00682] | 0.00667 | 0.971 | yes |
| depolarizing | 0.02 | Z | 1000000 | 13202 | 0.01320 | [0.01298, 0.01343] | 0.01333 | 0.254 | yes |
| depolarizing | 0.02 | X | 1000000 | 13511 | 0.01351 | [0.01329, 0.01374] | 0.01333 | 0.123 | yes |
| depolarizing | 0.05 | Z | 1000000 | 33549 | 0.03355 | [0.03320, 0.03390] | 0.03333 | 0.231 | yes |
| depolarizing | 0.05 | X | 1000000 | 33285 | 0.03329 | [0.03294, 0.03364] | 0.03333 | 0.790 | yes |
| depolarizing | 0.1 | Z | 1000000 | 66868 | 0.06687 | [0.06638, 0.06736] | 0.06667 | 0.421 | yes |
| depolarizing | 0.1 | X | 1000000 | 67214 | 0.06721 | [0.06672, 0.06771] | 0.06667 | 0.029 | **no** |
| depolarizing | 0.2 | Z | 1000000 | 133730 | 0.13373 | [0.13306, 0.13440] | 0.13333 | 0.244 | yes |
| depolarizing | 0.2 | X | 1000000 | 133389 | 0.13339 | [0.13272, 0.13406] | 0.13333 | 0.871 | yes |
| depolarizing | 0.3 | Z | 1000000 | 199679 | 0.19968 | [0.19890, 0.20046] | 0.20000 | 0.423 | yes |
| depolarizing | 0.3 | X | 1000000 | 199786 | 0.19979 | [0.19900, 0.20057] | 0.20000 | 0.594 | yes |
| depolarizing | 0.5 | Z | 1000000 | 333686 | 0.33369 | [0.33276, 0.33461] | 0.33333 | 0.455 | yes |
| depolarizing | 0.5 | X | 1000000 | 333977 | 0.33398 | [0.33305, 0.33490] | 0.33333 | 0.172 | yes |

The 14 counts with theory 0 (bit flip in the X test, phase flip in the Z test, at
every p) each had 0 flips in 1,000,000 shots and are in the CSV.

## E3.2 Calibration of the samplers (2026-11-11)

**Unplanned.** It was added after E3.1 because of caveat 2 above, and it tests one
question: do the counts produced by this project's samplers scatter like a binomial
distribution, or more widely?

**Plan, fixed before the run** (docstring of `scripts/phase3_calibration.py`; this
entry and that script are committed together before the run):

| Item | Value |
|---|---|
| Sampler A | `classical.sample_bit_flips`, p = 0.1, 100,000 bits; expected fraction 0.1 |
| Sampler B | `noise.sample_codes` on depolarizing(0.3), 100,000 draws, count X parts; expected 0.2 |
| Sampler C | `classical.count_block_errors`, repetition n=3, p = 0.1, 20,000 shots; expected 0.028 |
| Repeats | 2000 independent repeats each, `default_rng([20261111, 33, sampler, repeat])` |
| Statistics | mean z, mean z², fraction of 95% Wilson intervals that miss |
| Pass rule | for each sampler: \|mean z\| < 0.08, 0.9 < mean z² < 1.1, 0.035 <= miss fraction <= 0.065 |
| False alarm | a correct sampler fails one of the nine checks about 2% of the time (DERIVED from the standard deviations of the three statistics) |
| Power | if the scatter seen so far (mean z² = 1.27) were real, mean z² would exceed the limit by about 8 standard deviations |
| If it fails | Phase 3 is marked INCOMPLETE until the cause is found |

> **Correction note, added 2026-11-26, after the experiment.** The plan above is kept word for word as it was fixed
> before the run; no result, verdict or conclusion of E3.2 changes. Two statements in it are inexact:
> - *False alarm* (C13): "about 2%" overstates it. For three correct samplers the chance of failing at least one of
>   the nine checks is about **1.1%**: union bound 1.13% (per sampler 3.5e-4 for mean z, 1.6e-3 for mean z²,
>   1.8e-3 for the misses), and 67 of 6,000 simulated calibrations with exact binomial counts (1.12%, 95% interval
>   0.88% to 1.42%). The stated figure was on the safe side.
> - *Power* (C14): with sd = √(2/2000) = 0.032, a mean z² of 1.27 is about 8.5 standard deviations above **1.0** but
>   about **5.4 above the limit 1.1** (about 4.2 with the larger spread of an over-dispersed sampler). Detection would
>   still have been essentially certain.
>
> Found by the learning companion (Chapter 21 §D.7; `docs/learning_companion/verification/verify_ch21.py`). The same
> note was added to the docstring of `scripts/phase3_calibration.py`.

**HYPOTHESIS (before running):** calibrated. Each count comes from independent draws
of NumPy's default generator, and I could not find a mechanism for extra scatter.

**Result of E3.2 (SIMULATED): CALIBRATED.** Git commit
`704073f299e67e4c97b1dea3eed63ea8bd33024d` (clean tree), Python 3.14.7, numpy 2.5.4,
seed 20261111, 440,000,000 random draws in 8 s. Files: `results/phase3_calibration.csv`
(all 6,000 counts), `results/phase3_calibration.json`, `figures/phase3_calibration.png`.

| Sampler | Repeats | Shots each | Expected | mean z | mean z² | Intervals that miss |
|---|---|---|---|---|---|---|
| A: bit flips | 2000 | 100,000 | 0.1 | +0.009 | 1.011 | 98 (4.90%) |
| B: Pauli codes | 2000 | 100,000 | 0.2 | -0.014 | 1.004 | 95 (4.75%) |
| C: repetition n=3 decoding | 2000 | 20,000 | 0.028 | +0.003 | 1.025 | 107 (5.35%) |
| Limits fixed in advance | | | | within ±0.08 | 0.9 to 1.1 | 3.5% to 6.5% |

All nine checks hold. Pooled, 300 of 6,000 intervals miss: 5.0%.

**Reading.** The counts scatter as a binomial distribution says they should. The
excess of borderline misses in E1.1 and E3.1 (12 of 106 over all earlier runs, a
0.7% event) is attributed to chance.

**Limits of that conclusion.**
- The calibration covers three samplers at one setting each, with moderate
  probabilities and 20,000 to 100,000 shots. It does not directly test the very small
  rates and 2e7-shot counts of E1.1.
- It was added after seeing the data. The earlier 0.7% fluctuation remains an
  observed fact, now explained as luck by independent evidence rather than by assumption.
- From here on the follow-up trigger inside `qec.experiment.summarise` (rerun when
  the chance of the observed number of misses is below 1%) applies to every run.

## E4.1 Logical error rate of the 3-qubit bit-flip code and the Shor code (2026-11-11)

**Plan, fixed before the run** (docstring of `scripts/phase4_logical_error.py`, commit `3c5da78`):

| Item | Value |
|---|---|
| Codes (distance) | 3-qubit bit-flip code: distance 3 against bit flips only, [[3,1,1]] as a quantum code. Shor code: [[9,1,3]] |
| Noise model | code capacity: one independent single-qubit Pauli error per data qubit (bit flip, or depolarizing with p/3 each); perfect encoding, syndrome measurement and recovery |
| Rounds | 1 (the syndrome is measured once and is trusted) |
| Decoder | minimum-weight lookup table over all Pauli errors |
| Metric | logical error rate **per shot** |
| Methods | "simulation": every shot on the statevector simulator (random stored state, sampled errors, stabilizer measurement, correction, compare). "fast": sampled error pattern plus the algebraic failure rule |
| Arms | A 3-qubit / bit flip / simulation (150,000 shots per point); B 3-qubit / bit flip / fast; C Shor / depolarizing / fast; D Shor / depolarizing / simulation (40,000 shots per point); E 3-qubit / depolarizing / fast |
| Shots, fast arms | from the prediction, enough for about 1000 expected failures, clamped to [1e6, 2e7] |
| Predictions | 3-qubit, bit flip: 3p² - 2p³ (DERIVED). The other two: sum over w of N_w (p/3)^w (1-p)^(n-w) with N = 0, 6, 18, 24 (3-qubit) and N = 0, 0, 117, 1437, 7677, 23949, 46791, 57519, 43335, 15783 (Shor). N_1 = 6 and N_2 = 117 were derived by hand; the rest come from listing all 4^n error patterns |
| Uncertainty | 95% Wilson interval per point |
| Agreement rule | a point disagrees if its exact two-sided binomial p-value < 0.01 / 29 = 3.45e-4. PASS = no point disagrees |
| Follow-up rule | replicate with seed + 1 if the chance of the observed number of 95% misses is below 1% |
| Seed | 20261111; point (arm a, p index j) uses `numpy.random.default_rng([seed, 4, a, j])` |

**Run:** git commit `3c5da7836e9470608110590f1af8cb9b1e2df2c5` (clean tree), Python 3.14.7,
numpy 2.5.4. 26,347,701 shots, about 2.5 minutes. Files: `results/phase4_logical_error.csv`,
`results/phase4_logical_error.json`, `figures/phase4_logical_error.png`.

**Result (SIMULATED): PASS by the pre-registered rule.** No point disagrees. 2 of 29
intervals miss the prediction (about 1.45 expected; chance of 2 or more is 43%), so
the follow-up rule does not fire.

**What each arm shows:**

- **Arm A** (3-qubit code, every shot simulated): the logical error rate follows
  3p² - 2p³ at all five values of p. This is the plan's "DERIVED, then SIMULATED" check.
- **Arm D** (Shor code, every shot simulated): agrees with the prediction built from
  the failing-pattern counts at p = 0.05, 0.1 and 0.2. This is the independent check
  of the decoder and of the algebraic failure rule.
- **Arms B, C, E** (fast): agree with the predictions. For C and E the prediction and
  the simulation share the same failure rule, so agreement there checks the sampling
  and the bookkeeping, not the decoder.
- **Exact, not sampled (DERIVED):** the Shor code's rate equals the bare qubit's at
  p = 0.1049 for this noise model and decoder. The 3-qubit code under depolarizing
  noise is above the bare qubit's rate at every p tested.

**Caveats:**

1. **The smallest p-value is 0.0016**, at the Shor code, fast arm, p = 0.005: 1102
   failures where 1000.0 are expected, 3.2 standard errors high. It is above the
   pass threshold of 0.000345. The chance that the smallest of 29 p-values is this
   small is about 4.4%. Its neighbours do not show the same direction (p = 0.01 is
   1.3 standard errors low, p = 0.02 is 1.7 high). The rules fixed in advance ask for
   nothing further. Because this is the point that tests the "13 p²" behaviour most
   directly, it is rechecked in E4.2.
2. The independent arm D has only three points and 40,000 shots each, and its
   lowest p is 0.05. The small-p behaviour of the Shor code is supported by the exact
   enumeration and the tests, not by full simulation.
3. Code-capacity noise is the most forgiving model: the checks are perfect. None of
   these numbers says how the codes do with noisy measurements.
4. The comparison with "no code" is fair only in the sense stated: one bare qubit
   under the same single-qubit channel. The Shor code uses nine qubits to get there.
5. The lookup decoder lists all 4⁹ error patterns. It cannot be used for larger codes.

| arm | code | noise | method | p | shots | failures | rate | 95% Wilson interval | prediction | p-value | prediction inside interval |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 3-qubit | bit flip | simulation | 0.05 | 150000 | 1087 | 7.2467e-03 | [6.8299e-03, 7.6887e-03] | 7.2500e-03 | 1.000 | yes |
| A | 3-qubit | bit flip | simulation | 0.1 | 150000 | 4216 | 2.8107e-02 | [2.7282e-02, 2.8955e-02] | 2.8000e-02 | 0.807 | yes |
| A | 3-qubit | bit flip | simulation | 0.2 | 150000 | 15755 | 1.0503e-01 | [1.0349e-01, 1.0660e-01] | 1.0400e-01 | 0.192 | yes |
| A | 3-qubit | bit flip | simulation | 0.3 | 150000 | 32616 | 2.1744e-01 | [2.1536e-01, 2.1953e-01] | 2.1600e-01 | 0.176 | yes |
| A | 3-qubit | bit flip | simulation | 0.5 | 150000 | 75156 | 5.0104e-01 | [4.9851e-01, 5.0357e-01] | 5.0000e-01 | 0.422 | yes |
| B | 3-qubit | bit flip | fast | 0.01 | 3355705 | 1002 | 2.9860e-04 | [2.8067e-04, 3.1766e-04] | 2.9800e-04 | 0.958 | yes |
| B | 3-qubit | bit flip | fast | 0.02 | 1000000 | 1165 | 1.1650e-03 | [1.1000e-03, 1.2338e-03] | 1.1840e-03 | 0.593 | yes |
| B | 3-qubit | bit flip | fast | 0.05 | 1000000 | 7218 | 7.2180e-03 | [7.0540e-03, 7.3858e-03] | 7.2500e-03 | 0.712 | yes |
| B | 3-qubit | bit flip | fast | 0.1 | 1000000 | 28024 | 2.8024e-02 | [2.7702e-02, 2.8349e-02] | 2.8000e-02 | 0.886 | yes |
| B | 3-qubit | bit flip | fast | 0.2 | 1000000 | 103558 | 1.0356e-01 | [1.0296e-01, 1.0416e-01] | 1.0400e-01 | 0.148 | yes |
| B | 3-qubit | bit flip | fast | 0.3 | 1000000 | 215951 | 2.1595e-01 | [2.1515e-01, 2.1676e-01] | 2.1600e-01 | 0.906 | yes |
| B | 3-qubit | bit flip | fast | 0.5 | 1000000 | 499606 | 4.9961e-01 | [4.9863e-01, 5.0059e-01] | 5.0000e-01 | 0.431 | yes |
| C | Shor | depolarizing | fast | 0.005 | 3121996 | 1102 | 3.5298e-04 | [3.3275e-04, 3.7444e-04] | 3.2031e-04 | 0.002 | **no** |
| C | Shor | depolarizing | fast | 0.01 | 1000000 | 1218 | 1.2180e-03 | [1.1515e-03, 1.2883e-03] | 1.2627e-03 | 0.212 | yes |
| C | Shor | depolarizing | fast | 0.02 | 1000000 | 5022 | 5.0220e-03 | [4.8853e-03, 5.1625e-03] | 4.9054e-03 | 0.097 | yes |
| C | Shor | depolarizing | fast | 0.05 | 1000000 | 28047 | 2.8047e-02 | [2.7725e-02, 2.8372e-02] | 2.8071e-02 | 0.889 | yes |
| C | Shor | depolarizing | fast | 0.1 | 1000000 | 96884 | 9.6884e-02 | [9.6306e-02, 9.7465e-02] | 9.6755e-02 | 0.664 | yes |
| C | Shor | depolarizing | fast | 0.2 | 1000000 | 285889 | 2.8589e-01 | [2.8500e-01, 2.8678e-01] | 2.8561e-01 | 0.535 | yes |
| C | Shor | depolarizing | fast | 0.3 | 1000000 | 471067 | 4.7107e-01 | [4.7009e-01, 4.7205e-01] | 4.7113e-01 | 0.897 | yes |
| D | Shor | depolarizing | simulation | 0.05 | 40000 | 1112 | 2.7800e-02 | [2.6234e-02, 2.9457e-02] | 2.8071e-02 | 0.758 | yes |
| D | Shor | depolarizing | simulation | 0.1 | 40000 | 3988 | 9.9700e-02 | [9.6802e-02, 1.0267e-01] | 9.6755e-02 | 0.048 | **no** |
| D | Shor | depolarizing | simulation | 0.2 | 40000 | 11439 | 2.8597e-01 | [2.8157e-01, 2.9042e-01] | 2.8561e-01 | 0.875 | yes |
| E | 3-qubit | depolarizing | fast | 0.005 | 1000000 | 9802 | 9.8020e-03 | [9.6108e-03, 9.9970e-03] | 9.9501e-03 | 0.136 | yes |
| E | 3-qubit | depolarizing | fast | 0.01 | 1000000 | 19892 | 1.9892e-02 | [1.9620e-02, 2.0168e-02] | 1.9801e-02 | 0.515 | yes |
| E | 3-qubit | depolarizing | fast | 0.02 | 1000000 | 39442 | 3.9442e-02 | [3.9062e-02, 3.9825e-02] | 3.9207e-02 | 0.227 | yes |
| E | 3-qubit | depolarizing | fast | 0.05 | 1000000 | 94994 | 9.4994e-02 | [9.4421e-02, 9.5570e-02] | 9.5111e-02 | 0.691 | yes |
| E | 3-qubit | depolarizing | fast | 0.1 | 1000000 | 180589 | 1.8059e-01 | [1.7984e-01, 1.8134e-01] | 1.8089e-01 | 0.437 | yes |
| E | 3-qubit | depolarizing | fast | 0.2 | 1000000 | 326979 | 3.2698e-01 | [3.2606e-01, 3.2790e-01] | 3.2711e-01 | 0.779 | yes |
| E | 3-qubit | depolarizing | fast | 0.3 | 1000000 | 443637 | 4.4364e-01 | [4.4266e-01, 4.4461e-01] | 4.4400e-01 | 0.466 | yes |

All points have at least 1000 failures.

## E4.2 Recheck of the Shor code at p = 0.005 (2026-11-11)

**Unplanned.** The rules of E4.1 did not ask for it. It was added because of caveat 1
above. This entry is committed before the run.

**Plan:**

- One point: Shor code, depolarizing noise, p = 0.005, fast method, **60,000,000
  shots** (about 19 times E4.1's), seed stream `numpy.random.default_rng([20261111, 4, 99])`.
- Prediction 3.20308e-04 per shot, so about 19,218 failures expected, standard error
  about 139. If the true rate were 10% above the prediction, as the E4.1 point
  suggests, the count would be about 14 standard errors high.
- **Decision rule, fixed now:** if the exact two-sided p-value is below 0.01, the
  discrepancy is real and Phase 4 is marked INCOMPLETE until it is explained.
  Otherwise the E4.1 point is attributed to chance.
- The run is this snippet, executed on the unchanged code of commit `3c5da78`:

  ```python
  import numpy as np
  from qec import codes, experiment, noise, provenance
  shor, p, shots = codes.shor_code(), 0.005, 60_000_000
  count = shor.sample_failures(noise.depolarizing(p), shots, np.random.default_rng([20261111, 4, 99]))
  expected = sum(c * (p / 3) ** w * (1 - p) ** (9 - w)
                 for w, c in enumerate((0, 0, 117, 1437, 7677, 23949, 46791, 57519, 43335, 15783)))
  row = {"code": "Shor", "noise": "depolarizing", "method": "fast", "p": p, "shots": shots,
         "count": count, "expected": expected, **experiment.evaluate_point(count, shots, expected)}
  experiment.write_results("phase4_recheck_shor_p0005", [row],
                           provenance.run_metadata(experiment="phase4_recheck_shor_p0005",
                                                   seed=[20261111, 4, 99]), "results")
  print(row)
  ```

**Result of E4.2 (SIMULATED).** Git commit `d49f816468aed4fadd503409e55628ea2d060377`
(clean tree; the library code is unchanged since `3c5da78`), Python 3.14.7, numpy 2.5.4.
Files: `results/phase4_recheck_shor_p0005.csv`, `results/phase4_recheck_shor_p0005.json`.

| code | noise | method | p | shots | failures | rate | 95% Wilson interval | prediction | p-value |
|---|---|---|---|---|---|---|---|---|---|
| Shor | depolarizing | fast | 0.005 | 60000000 | 19169 | 3.1948e-04 | [3.1499e-04, 3.2404e-04] | 3.2031e-04 | 0.725 |

19,169 failures against 19,218.5 expected: 0.36 standard errors low. By the decision
rule, the E4.1 point is attributed to chance. A rate 10% above the prediction is
excluded; the interval's upper end is 1.2% above it.

## Phase 4 summary

- 86,347,701 simulated shots in two runs. Both passed the rule fixed before they ran. (SIMULATED)
- The 3-qubit code's logical error rate under bit-flip noise is 3p² - 2p³: derived
  by hand, confirmed by exact enumeration, and reproduced with every shot on the
  statevector simulator. (DERIVED, then SIMULATED)
- The Shor code corrects all 27 single-qubit Pauli errors and fails on 117 of the 324
  two-qubit ones: derived by hand, confirmed by enumeration. (DERIVED)
- E4.2 was a recheck chosen after seeing E4.1. It is reported whichever way it came out.

## E5.1 Logical error rate of the Steane code under depolarizing noise (2026-11-11)

**Plan, fixed before the run** (docstring of `scripts/phase5_steane.py`, commit `69bc393`):

| Item | Value |
|---|---|
| Code (distance) | Steane code, [[7,1,3]] |
| Noise model | code capacity: one independent depolarizing error per data qubit (X, Y, Z with probability p/3 each); perfect encoding, syndrome measurement and recovery |
| Rounds | 1 |
| Decoder | minimum-weight lookup table over all Pauli errors |
| Metric | logical error rate **per shot** |
| Arm F ("fast") | sampled error pattern plus the algebraic failure rule; p = 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3; shots from the prediction, about 1000 expected failures, clamped to [1e6, 2e7] |
| Arm S ("simulation") | every shot on the statevector simulator; p = 0.02 (170,000 shots) and p = 0.05, 0.1, 0.2 (40,000 shots each) |
| Prediction | sum over w of N_w (p/3)^w (1-p)^(7-w) with N = 0, 0, 147, 693, 2226, 3822, 3675, 1725. N_2 = 147 was derived by hand; the rest come from listing all 4⁷ error patterns |
| Uncertainty | 95% Wilson interval per point |
| Agreement rule | a point disagrees if its exact two-sided binomial p-value < 0.01 / 11 = 9.1e-4. PASS = no point disagrees |
| Follow-up rule | replicate with seed + 1 if the chance of the observed number of 95% misses is below 1% |
| Seed | 20261111; point (arm a, p index j) uses `numpy.random.default_rng([seed, 5, a, j])` |

**Run:** git commit `69bc39380a77aa59565b0d9aa5e6c6d91ddb8f78` (clean tree), Python 3.14.7,
numpy 2.5.4. 8,781,354 shots, about 2 minutes. Files: `results/phase5_steane.csv`,
`results/phase5_steane.json`, `figures/phase5_steane.png`.

**Result (SIMULATED): PASS by the pre-registered rule.** No point disagrees; the
smallest p-value is 0.23. None of the 11 intervals misses the prediction (0.55
expected). The follow-up rule does not fire. Every point has at least 1000 failures.

- **Arm S** is the independent check of the decoder: its four points, down to p = 0.02,
  agree with the prediction built from the failing-pattern counts.
- **Arm F** shares the failure rule with the prediction, so it checks the sampling.
- **Exact, not sampled (DERIVED):** the Steane code's rate equals the bare qubit's at
  p = 0.0811. For the Shor code under the same model the value is 0.1049 (E4.1).

**Caveats:**

1. Eleven points all inside their 95% intervals is itself a little lucky (chance about
   57%); it is not evidence of anything beyond agreement.
2. The comparison line for the Shor code is its exact formula from Phase 4. It was not
   re-simulated here.
3. Steane against Shor on this figure is not a fair ranking: 7 qubits against 9, one
   noise model (code capacity, perfect checks), one decoder.
4. The fully simulated arm still stops at p = 0.02. Below that, the p² behaviour rests
   on the enumeration and the exhaustive tests.

| arm | method | p | shots | failures | rate | 95% Wilson interval | prediction | p-value | prediction inside interval |
|---|---|---|---|---|---|---|---|---|---|
| F | fast | 0.005 | 2491354 | 1027 | 4.1223e-04 | [3.8778e-04, 4.3821e-04] | 4.0139e-04 | 0.401 | yes |
| F | fast | 0.01 | 1000000 | 1564 | 1.5640e-03 | [1.4884e-03, 1.6434e-03] | 1.5782e-03 | 0.733 | yes |
| F | fast | 0.02 | 1000000 | 6112 | 6.1120e-03 | [5.9611e-03, 6.2667e-03] | 6.0992e-03 | 0.873 | yes |
| F | fast | 0.05 | 1000000 | 34353 | 3.4353e-02 | [3.3998e-02, 3.4712e-02] | 3.4361e-02 | 0.968 | yes |
| F | fast | 0.1 | 1000000 | 115803 | 1.1580e-01 | [1.1518e-01, 1.1643e-01] | 1.1542e-01 | 0.234 | yes |
| F | fast | 0.2 | 1000000 | 324569 | 3.2457e-01 | [3.2365e-01, 3.2549e-01] | 3.2419e-01 | 0.420 | yes |
| F | fast | 0.3 | 1000000 | 511585 | 5.1158e-01 | [5.1061e-01, 5.1256e-01] | 5.1128e-01 | 0.538 | yes |
| S | simulation | 0.02 | 170000 | 1026 | 6.0353e-03 | [5.6781e-03, 6.4148e-03] | 6.0992e-03 | 0.750 | yes |
| S | simulation | 0.05 | 40000 | 1374 | 3.4350e-02 | [3.2609e-02, 3.6180e-02] | 3.4361e-02 | 1.000 | yes |
| S | simulation | 0.1 | 40000 | 4661 | 1.1653e-01 | [1.1342e-01, 1.1971e-01] | 1.1542e-01 | 0.494 | yes |
| S | simulation | 0.2 | 40000 | 12914 | 3.2285e-01 | [3.1829e-01, 3.2745e-01] | 3.2419e-01 | 0.571 | yes |


## E6.1 The three codes with Stim as the sampler (2026-11-12)

**Plan, fixed before the run** (docstring of `scripts/phase6_stim_codes.py`, commit `3534516`):

| Item | Value |
|---|---|
| Codes (distance) | 3-qubit bit-flip code (3 against X only; [[3,1,1]]), Shor [[9,1,3]], Steane [[7,1,3]] |
| Noise model | code capacity, applied by Stim once to every code qubit: `X_ERROR(p)` or `DEPOLARIZE1(p)`; noiseless encoding and measurements |
| Rounds | 1 |
| Method | half of an entangled pair is stored in the code, the other half is a noiseless reference qubit. Stim samples the noise and measures every stabilizer, then X_ref·(logical X) and Z_ref·(logical Z). A shot fails if either logical check is wrong after our decoder's correction |
| Decoder | minimum-weight lookup table over all Pauli errors |
| Metric | logical error rate **per shot** (any logical error) |
| p values | 0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3; four arms, 36 points |
| Shots | from the prediction, about 1000 expected failures, clamped to [1e6, 1e8] |
| Predictions | the same exact formulas as E4.1 and E5.1 (failing-pattern counts written in the script) |
| Uncertainty | 95% Wilson interval per point |
| Agreement rule | a point disagrees if its exact two-sided binomial p-value < 0.01 / 36 = 2.78e-4. PASS = no point disagrees |
| Follow-up rule | replicate with seed + 1 if the chance of the observed number of 95% misses is below 1% |
| Seed | 20261112; point (arm a, p index j) uses Stim sampler seed 20261112·1000 + 100a + j |

**Run:** git commit `3534516d69d60afd876c88cdc95dfcd5378ffaf7` (clean tree), Python 3.14.7, stim 1.16.0,
numpy 2.5.4. 405,127,717 shots in 15 s. Files:
`results/phase6_stim_codes.csv`, `results/phase6_stim_codes.json`, `figures/phase6_stim_codes.png`.

**Result (SIMULATED): PASS by the pre-registered rule.** No point disagrees; the
smallest p-value is 0.011. 3 of 36 intervals miss the prediction (1.8 expected;
chance of 3 or more is 27%). The follow-up rule does not fire.

- The Shor and Steane codes now agree with their exact formulas down to p = 0.001,
  with about 1000 failures per point. Phases 4 and 5 stopped at p = 0.005.
- The 3-qubit code follows 3p² - 2p³ over five orders of magnitude of the error rate.

**Caveats:**

1. **What is independent of what.** Stim supplies the error sampling and the
   stabilizer measurements. The correction table is ours, and the predictions are
   counts of that same table's failures. So this run shows that Stim's noise and
   measurements, our translation of the circuits and our decoding bookkeeping are
   consistent with the exact enumeration. It does not test the table independently;
   the statevector arms of E4.1 and E5.1 did that.
2. One point is below the 1000-failure target: the 3-qubit code under bit-flip noise at
   p = 0.001 has 289 failures in 1e8 shots (300 expected). It would need 3.3e8 shots.
3. Code-capacity noise with perfect measurements, as before.

| code and noise | p | shots | failures | rate | 95% Wilson interval | prediction | p-value | prediction inside interval | note |
|---|---|---|---|---|---|---|---|---|---|
| 3-qubit code, bit-flip noise | 0.001 | 100000000 | 289 | 2.8900e-06 | [2.5755e-06, 3.2430e-06] | 2.9980e-06 | 0.556 | yes | below target |
| 3-qubit code, bit-flip noise | 0.002 | 83444593 | 993 | 1.1900e-05 | [1.1183e-05, 1.2664e-05] | 1.1984e-05 | 0.841 | yes |  |
| 3-qubit code, bit-flip noise | 0.005 | 13377927 | 996 | 7.4451e-05 | [6.9969e-05, 7.9220e-05] | 7.4750e-05 | 0.916 | yes |  |
| 3-qubit code, bit-flip noise | 0.01 | 3355705 | 982 | 2.9264e-04 | [2.7490e-04, 3.1152e-04] | 2.9800e-04 | 0.582 | yes |  |
| 3-qubit code, bit-flip noise | 0.02 | 1000000 | 1250 | 1.2500e-03 | [1.1826e-03, 1.3212e-03] | 1.1840e-03 | 0.058 | yes |  |
| 3-qubit code, bit-flip noise | 0.05 | 1000000 | 7176 | 7.1760e-03 | [7.0124e-03, 7.3433e-03] | 7.2500e-03 | 0.387 | yes |  |
| 3-qubit code, bit-flip noise | 0.1 | 1000000 | 27659 | 2.7659e-02 | [2.7339e-02, 2.7982e-02] | 2.8000e-02 | 0.039 | **no** |  |
| 3-qubit code, bit-flip noise | 0.2 | 1000000 | 104115 | 1.0411e-01 | [1.0352e-01, 1.0472e-01] | 1.0400e-01 | 0.707 | yes |  |
| 3-qubit code, bit-flip noise | 0.3 | 1000000 | 215406 | 2.1541e-01 | [2.1460e-01, 2.1621e-01] | 2.1600e-01 | 0.149 | yes |  |
| 3-qubit code, depolarizing noise | 0.001 | 1000000 | 2040 | 2.0400e-03 | [1.9535e-03, 2.1304e-03] | 1.9980e-03 | 0.352 | yes |  |
| 3-qubit code, depolarizing noise | 0.002 | 1000000 | 3964 | 3.9640e-03 | [3.8427e-03, 4.0891e-03] | 3.9920e-03 | 0.664 | yes |  |
| 3-qubit code, depolarizing noise | 0.005 | 1000000 | 9919 | 9.9190e-03 | [9.7266e-03, 1.0115e-02] | 9.9501e-03 | 0.759 | yes |  |
| 3-qubit code, depolarizing noise | 0.01 | 1000000 | 19737 | 1.9737e-02 | [1.9466e-02, 2.0011e-02] | 1.9801e-02 | 0.650 | yes |  |
| 3-qubit code, depolarizing noise | 0.02 | 1000000 | 39124 | 3.9124e-02 | [3.8746e-02, 3.9506e-02] | 3.9207e-02 | 0.671 | yes |  |
| 3-qubit code, depolarizing noise | 0.05 | 1000000 | 95088 | 9.5088e-02 | [9.4515e-02, 9.5664e-02] | 9.5111e-02 | 0.939 | yes |  |
| 3-qubit code, depolarizing noise | 0.1 | 1000000 | 180555 | 1.8055e-01 | [1.7980e-01, 1.8131e-01] | 1.8089e-01 | 0.386 | yes |  |
| 3-qubit code, depolarizing noise | 0.2 | 1000000 | 327012 | 3.2701e-01 | [3.2609e-01, 3.2793e-01] | 3.2711e-01 | 0.834 | yes |  |
| 3-qubit code, depolarizing noise | 0.3 | 1000000 | 442729 | 4.4273e-01 | [4.4176e-01, 4.4370e-01] | 4.4400e-01 | 0.011 | **no** |  |
| Shor code, depolarizing noise | 0.001 | 77146978 | 1022 | 1.3247e-05 | [1.2460e-05, 1.4085e-05] | 1.2962e-05 | 0.495 | yes |  |
| Shor code, depolarizing noise | 0.002 | 19342902 | 963 | 4.9786e-05 | [4.6739e-05, 5.3031e-05] | 5.1699e-05 | 0.248 | yes |  |
| Shor code, depolarizing noise | 0.005 | 3121996 | 977 | 3.1294e-04 | [2.9393e-04, 3.3319e-04] | 3.2031e-04 | 0.478 | yes |  |
| Shor code, depolarizing noise | 0.01 | 1000000 | 1266 | 1.2660e-03 | [1.1982e-03, 1.3376e-03] | 1.2627e-03 | 0.934 | yes |  |
| Shor code, depolarizing noise | 0.02 | 1000000 | 4779 | 4.7790e-03 | [4.6457e-03, 4.9161e-03] | 4.9054e-03 | 0.071 | yes |  |
| Shor code, depolarizing noise | 0.05 | 1000000 | 28290 | 2.8290e-02 | [2.7967e-02, 2.8617e-02] | 2.8071e-02 | 0.185 | yes |  |
| Shor code, depolarizing noise | 0.1 | 1000000 | 96949 | 9.6949e-02 | [9.6371e-02, 9.7530e-02] | 9.6755e-02 | 0.513 | yes |  |
| Shor code, depolarizing noise | 0.2 | 1000000 | 286322 | 2.8632e-01 | [2.8544e-01, 2.8721e-01] | 2.8561e-01 | 0.114 | yes |  |
| Shor code, depolarizing noise | 0.3 | 1000000 | 472142 | 4.7214e-01 | [4.7116e-01, 4.7312e-01] | 4.7113e-01 | 0.043 | **no** |  |
| Steane code, depolarizing noise | 0.001 | 61434793 | 986 | 1.6050e-05 | [1.5079e-05, 1.7083e-05] | 1.6277e-05 | 0.673 | yes |  |
| Steane code, depolarizing noise | 0.002 | 15411469 | 1021 | 6.6249e-05 | [6.2309e-05, 7.0439e-05] | 6.4887e-05 | 0.515 | yes |  |
| Steane code, depolarizing noise | 0.005 | 2491354 | 966 | 3.8774e-04 | [3.6405e-04, 4.1297e-04] | 4.0139e-04 | 0.289 | yes |  |
| Steane code, depolarizing noise | 0.01 | 1000000 | 1545 | 1.5450e-03 | [1.4699e-03, 1.6239e-03] | 1.5782e-03 | 0.411 | yes |  |
| Steane code, depolarizing noise | 0.02 | 1000000 | 6193 | 6.1930e-03 | [6.0411e-03, 6.3487e-03] | 6.0992e-03 | 0.231 | yes |  |
| Steane code, depolarizing noise | 0.05 | 1000000 | 34263 | 3.4263e-02 | [3.3908e-02, 3.4621e-02] | 3.4361e-02 | 0.593 | yes |  |
| Steane code, depolarizing noise | 0.1 | 1000000 | 115385 | 1.1539e-01 | [1.1476e-01, 1.1601e-01] | 1.1542e-01 | 0.909 | yes |  |
| Steane code, depolarizing noise | 0.2 | 1000000 | 323544 | 3.2354e-01 | [3.2263e-01, 3.2446e-01] | 3.2419e-01 | 0.167 | yes |  |
| Steane code, depolarizing noise | 0.3 | 1000000 | 511211 | 5.1121e-01 | [5.1023e-01, 5.1219e-01] | 5.1128e-01 | 0.896 | yes |  |

## E6.2 Stim against the NumPy simulator on random Clifford circuits (2026-11-12)

**Plan, fixed before the run** (docstring of `scripts/phase6_random_clifford.py`, commit `3534516`):

| Item | Value |
|---|---|
| What is compared | two simulators on the same noiseless circuits. No code, no noise, no decoder |
| Circuits | 300 random circuits; circuit i has 2 + (i mod 5) qubits, 8n operations from H, S, X, Y, Z, CNOT, each step replaced by a measurement of a random qubit with probability 0.12, then every qubit measured |
| Ours | exact probability of every possible measurement record, following every outcome on the statevector simulator |
| Stim | 20,000 sampled records per circuit |
| Check 1 (exact) | the state vector before the first measurement agrees with Stim's up to a global phase |
| Check 2 (exact) | Stim produces no record our simulator calls impossible |
| Check 3 (exact) | if at most 64 records are possible, Stim produces every one |
| Check 4 (sampled) | one possible record, chosen before sampling, appears as often as predicted: exact two-sided binomial test, 95% Wilson interval |
| Agreement rule | PASS needs zero failures of checks 1 to 3 and no check-4 p-value below 0.01 / 300 = 3.3e-5 |
| Follow-up rule | replicate with seed + 1 if the chance of the observed number of 95% misses is below 1% |
| Seed | 20261112 (circuits `default_rng([seed, 6, 0])`, chosen records `default_rng([seed, 6, 1])`, Stim sampler seed·1000 + i) |

**Run:** git commit `3534516d69d60afd876c88cdc95dfcd5378ffaf7` (clean tree), Python 3.14.7, stim 1.16.0,
numpy 2.5.4. 6,000,000 Stim shots in 13 s. Files: `results/phase6_random_clifford.csv`
(one row per circuit), `results/phase6_random_clifford.json`, `figures/phase6_random_clifford.png`.

**Result (SIMULATED and exact): PASS.**

| Check | Result |
|---|---|
| 1 state vectors | 0 mismatches in 300 circuits |
| 2 impossible records | 0 among 6,000,000 Stim records |
| 3 possible records never produced | 0, on the 295 circuits with at most 64 possible records |
| 4 chosen record | no circuit disagrees; smallest p-value 0.0017; 14 of 293 intervals miss (14.7 expected) |

7 circuits have a single possible record; Stim produced exactly that record in all 20,000 shots.

| Qubits | Circuits | Most measurements in a circuit | Most possible records |
|---|---|---|---|
| 2 | 60 | 9 | 8 |
| 3 | 60 | 11 | 16 |
| 4 | 60 | 12 | 64 |
| 5 | 60 | 15 | 128 |
| 6 | 60 | 20 | 128 |

**Caveats:**

1. The circuits are small (at most 6 qubits and 54 operations), because our side keeps all
   2^n amplitudes and follows every measurement outcome. Agreement here says nothing
   about either simulator's behaviour on large circuits.
2. Check 4 tests one record per circuit. Checks 2 and 3 cover the whole set of
   possible records but not their frequencies.
3. The gate set is H, S, X, Y, Z, CNOT with measurements in the 0/1 basis only. No
   resets, no other measurement bases, no noise.

## E7.1 How often detectors fire: Stim's four noise settings (2026-11-12)

**Plan, fixed before the run** (docstring of `scripts/phase7_detection_rates.py`, commit `6728390`):

| Item | Value |
|---|---|
| Circuits | Stim `surface_code:rotated_memory_z`, distance 3 and 5, 3 rounds |
| Decoder | none. This run counts detection events; it gives no logical error rate |
| Arms | `data`: only `before_round_data_depolarization` = p; `measure`: only `before_measure_flip_probability` = p; `reset`: only `after_reset_flip_probability` = p; `gates`: only `after_clifford_depolarization` = p; `all`: all four = p |
| p values | 0.001 and 0.01 |
| Points | per circuit, the first detector (in Stim's order) of each kind: time slice 0 to 3 × check type × check weight, 12 per circuit, 240 in all. Each point has its own sample and seed |
| Metric | detection fraction per shot of that detector |
| Predictions, `data`/`measure`/`reset` | hand formulas with odd(q, n) = (1 - (1 - 2q)^n)/2; see the table in `docs/study/phase7.md` |
| Predictions, `gates`/`all` | exact enumeration of every single error (`surface.detection_probabilities`), computed at run time |
| Shots | ceil(1000 / prediction), between 1e5 and 2e6; 1e5 where the prediction is 0 |
| Agreement rule | a point disagrees if its exact two-sided binomial p-value is below 0.01 / 240 = 4.2e-5 |
| Follow-up rule | replicate with seed + 1 if the chance of the observed number of 95% misses is below 1% |
| Seed | 20261112; point i uses Stim seed 20261112 × 100000 + 70000 + i |

**Run:** git commit `672839070db6b22a7b8c2b3626868e29232eee88` (clean tree), Python 3.14.7, stim 1.16.0,
numpy 2.5.4. 58,161,218 Stim shots in 25 s. Files: `results/phase7_detection_rates.csv`
(one row per point), `results/phase7_detection_rates.json`, `figures/phase7_detection_rates.png`.
One run; no reruns.

**Result (SIMULATED): PASS.** No point disagrees. Smallest p-value 0.0090 (threshold
4.2e-5). 7 of 232 95% intervals miss the prediction (11.6 expected by chance; chance
of 7 or more: 0.95), so no follow-up. Every random point had at least 1000 expected events.

| Arm | p | Points | Prediction (min to max) | Shots | Events | Largest abs z | Smallest p-value | Intervals missing |
|---|---|---|---|---|---|---|---|---|
| data | 0.001 | 24 | 0 to 0.002661 | 11,662,520 | 20,213 | 2.09 | 0.040 | 1 of 20 |
| data | 0.01 | 24 | 0 to 0.02614 | 2,400,000 | 39,182 | 1.97 | 0.051 | 1 of 20 |
| measure | 0.001 | 24 | 0.001 to 0.00498 | 13,077,622 | 23,932 | 2.03 | 0.042 | 1 of 24 |
| measure | 0.01 | 24 | 0.01 to 0.04804 | 2,400,000 | 50,857 | 2.32 | 0.020 | 1 of 24 |
| reset | 0.001 | 24 | 0.001 to 0.00498 | 13,077,622 | 23,963 | 2.66 | 0.009 | 1 of 24 |
| reset | 0.01 | 24 | 0.01 to 0.04804 | 2,400,000 | 50,916 | 2.36 | 0.018 | 1 of 24 |
| gates | 0.001 | 24 | 0.001066 to 0.01264 | 5,738,849 | 24,826 | 1.94 | 0.053 | 0 of 24 |
| gates | 0.01 | 24 | 0.01061 to 0.1135 | 2,400,000 | 146,140 | 1.95 | 0.053 | 0 of 24 |
| all | 0.001 | 24 | 0.006365 to 0.01911 | 2,604,605 | 31,492 | 2.09 | 0.038 | 1 of 24 |
| all | 0.01 | 24 | 0.06056 to 0.1621 | 2,400,000 | 265,671 | 1.72 | 0.086 | 0 of 24 |

The 8 points predicted never to fire (`data` arm, final time slice) fired 0 times in 800,000 shots.

Exact firing probabilities with all four settings at p (DERIVED by enumeration, stored in the JSON file):

| d | Rounds | p | Detectors | Average | Smallest | Largest |
|---|---|---|---|---|---|---|
| 3 | 3 | 0.001 | 24 | 0.01228 | 0.00505 | 0.01808 |
| 3 | 3 | 0.01 | 24 | 0.10969 | 0.04860 | 0.15481 |
| 5 | 3 | 0.001 | 72 | 0.01401 | 0.00505 | 0.02064 |
| 5 | 3 | 0.01 | 72 | 0.12312 | 0.04860 | 0.17283 |

**Caveats:**

1. This is not a logical error rate and involves no decoder. It shows that the
   generated circuits put noise where we think they do.
2. For the `gates` and `all` arms the prediction is computed by our enumeration, which
   uses Stim to follow each single error through the circuit. What is independent of
   it is Stim's random sampling. For the other three arms the predictions are formulas.
3. 240 of the 960 detectors in the 20 circuits were sampled, one of each kind. For
   the first three arms the formula depends only on the kind. For `gates` and `all`
   detectors of the same kind can differ by position; those were compared with the
   exact value for that one detector only.
4. Distance 3 and 5, 3 rounds, Z basis, two values of p. Nothing is claimed beyond that.
5. Before the real run the script was smoke-tested once with 0.1% of the shots, with
   output written outside the repository. That output is not a result and was not kept.

## E8.1 Three decoders and the full lookup on the same sampled errors (2026-11-12)

**Plan, fixed before the run** (docstring of `scripts/phase8_decoders.py`, commit `dbc4f1b`):

| Item | Value |
|---|---|
| Code | rotated surface code, distance 3 and 5, one round |
| Noise | code capacity, perfect checks: bit flip (X with probability p) or depolarizing (X, Y, Z with p/3 each) |
| Sampler | `qec.noise.sample_codes` (NumPy); no Stim |
| Decoders | lookup per letter (ours); MWPM (PyMatching 2.4.0 from the check matrix, equal weights); union-find (ours); full Pauli lookup with Y counted once (ours, distance 3 only) |
| Arms | A: d = 3, bit flip (3 decoders). B: d = 3, depolarizing (4 decoders). C: d = 5, bit flip (3 decoders) |
| Same samples | one set of sampled errors per arm and p, given to every decoder of the arm; every decoder called on every shot |
| p values | A, B: 0.001 0.002 0.005 0.01 0.02 0.05 0.1 0.2 0.3. C: 0.01 0.02 0.05 0.1 0.2 0.3 |
| Metric | logical error rate per shot (depolarizing: logical X or Z or both) |
| Predictions | exact, from the number of failing patterns of each weight, written into the script as numbers (see below) |
| Predicted exactly | MWPM and the lookup give the same verdict on every shot |
| Shots | ceil(1000 / smallest prediction in the arm), between 1e6 and 1e8 |
| Agreement rule | ten series; a point disagrees if its exact two-sided binomial p-value is below (0.01 / 10) / (points in the series); PASS also needs 0 shots judged differently by MWPM and the lookup |
| Follow-up rule | per series: replicate with seed + 1 if the chance of the observed number of 95% misses is below 1% |
| Seed | 20261112; arm a, p index j uses `default_rng([seed, 8, a, j])` |

Failing error patterns by weight (DERIVED by listing all patterns; pinned in `tests/test_decoders.py`):

| Used for | N_0, N_1, ... |
|---|---|
| d = 3, one letter, lookup and MWPM | 0, 0, 18, 56, 57, 69, 28, 18, 9, 1 |
| d = 3, X errors, union-find | 0, 0, 21, 49, 63, 63, 35, 15, 9, 1 |
| d = 3, Pauli errors, full lookup | 0, 0, 132, 1592, 7692, 23424, 46716, 58104, 43380, 15568 |
| d = 3, Pauli errors, letters apart, lookup and MWPM | 0, 0, 144, 1576, 7704, 23424, 46656, 58152, 43416, 15536 |
| d = 3, Pauli errors, letters apart, union-find | 0, 0, 153, 1581, 7713, 23373, 46611, 58239, 43443, 15495 |
| d = 5, one letter, lookup and MWPM | 0, 0, 0, 292, 4333, 25814, 88170, ... (26 numbers, in the script) |
| d = 5, X errors, union-find | 0, 0, 0, 473, 5103, 25562, 90331, ... (26 numbers, in the script) |

Derived by hand before the run: N_2 = 18 (one letter) and N_2 = 144 (letters apart).

**Run:** git commit `dbc4f1bac819f96787cb546a9486ffee747687c1` (clean tree), Python 3.14.7, numpy 2.5.4,
pymatching 2.4.0. 181,021,936 sampled errors, 637,366,875 decoder verdicts, 137 s. Files:
`results/phase8_decoders.csv` (one row per arm, decoder and p), `results/phase8_decoders.json`,
`figures/phase8_decoders.png`. One run; no reruns.

**Result (SIMULATED): PASS.** No point disagrees with its prediction in any of the ten
series (smallest p-value 0.0099; threshold per series 1.1e-4 or 1.7e-4). 4 of 81 95%
intervals miss; no series triggers a follow-up. MWPM judged 0 shots differently from
the lookup. Every point had at least 1000 expected failures.

Arm A, distance 3, bit flip. Failures (rate; predicted):

| p | Shots | Lookup | MWPM | Union-find | Shots where union-find and lookup differ |
|---|---|---|---|---|---|
| 0.001 | 55,772,141 | 1,018 (1.825e-05; 1.793e-05) | 1,018 | 1,167 (2.092e-05; 2.090e-05) | 149 |
| 0.002 | 13,997,451 | 1,012 (7.230e-05; 7.144e-05) | 1,012 | 1,184 (8.459e-05; 8.322e-05) | 174 |
| 0.005 | 2,265,972 | 959 (4.232e-04; 4.413e-04) | 959 | 1,107 (4.885e-04; 5.129e-04) | 148 |
| 0.01 | 1,000,000 | 1,745 (1.745e-03; 1.731e-03) | 1,745 | 1,991 (1.991e-03; 2.004e-03) | 278 |
| 0.02 | 1,000,000 | 6,634 (6.634e-03; 6.656e-03) | 6,634 | 7,692 (7.692e-03; 7.649e-03) | 1,124 |
| 0.05 | 1,000,000 | 36,924 (3.692e-02; 3.686e-02) | 36,924 | 41,500 (4.150e-02; 4.149e-02) | 5,830 |
| 0.1 | 1,000,000 | 119,358 (1.194e-01; 1.197e-01) | 119,358 | 130,292 (1.303e-01; 1.306e-01) | 18,616 |
| 0.2 | 1,000,000 | 308,315 (3.083e-01; 3.085e-01) | 308,315 | 320,958 (3.210e-01; 3.215e-01) | 43,891 |
| 0.3 | 1,000,000 | 438,440 (4.384e-01; 4.385e-01) | 438,440 | 445,039 (4.450e-01; 4.446e-01) | 58,461 |

Arm B, distance 3, depolarizing. Failures (rate; predicted):

| p | Shots | Full lookup | Lookup, letters apart | MWPM | Union-find |
|---|---|---|---|---|---|
| 0.001 | 68,385,364 | 985 (1.440e-05; 1.462e-05) | 1,059 (1.549e-05; 1.595e-05) | 1,059 | 1,127 (1.648e-05; 1.694e-05) |
| 0.002 | 17,147,417 | 1,060 (6.182e-05; 5.832e-05) | 1,102 (6.427e-05; 6.357e-05) | 1,102 | 1,176 (6.858e-05; 6.752e-05) |
| 0.005 | 2,768,286 | 1,017 (3.674e-04; 3.612e-04) | 1,101 (3.977e-04; 3.934e-04) | 1,101 | 1,171 (4.230e-04; 4.175e-04) |
| 0.01 | 1,000,000 | 1,374 (1.374e-03; 1.424e-03) | 1,520 (1.520e-03; 1.547e-03) | 1,520 | 1,602 (1.602e-03; 1.641e-03) |
| 0.02 | 1,000,000 | 5,531 (5.531e-03; 5.525e-03) | 5,961 (5.961e-03; 5.984e-03) | 5,961 | 6,301 (6.301e-03; 6.332e-03) |
| 0.05 | 1,000,000 | 31,713 (3.171e-02; 3.151e-02) | 34,005 (3.401e-02; 3.378e-02) | 34,005 | 35,650 (3.565e-02; 3.555e-02) |
| 0.1 | 1,000,000 | 108,041 (1.080e-01; 1.078e-01) | 113,885 (1.139e-01; 1.138e-01) | 113,885 | 118,798 (1.188e-01; 1.187e-01) |
| 0.2 | 1,000,000 | 312,227 (3.122e-01; 3.114e-01) | 322,165 (3.222e-01; 3.215e-01) | 322,165 | 330,829 (3.308e-01; 3.303e-01) |
| 0.3 | 1,000,000 | 501,273 (5.013e-01; 5.007e-01) | 508,788 (5.088e-01; 5.089e-01) | 508,788 | 516,816 (5.168e-01; 5.169e-01) |

Arm C, distance 5, bit flip. Failures (rate; predicted):

| p | Shots | Lookup | MWPM | Union-find | Shots where union-find and lookup differ |
|---|---|---|---|---|---|
| 0.01 | 3,685,305 | 980 (2.659e-04; 2.714e-04) | 980 | 1,547 (4.198e-04; 4.227e-04) | 599 |
| 0.02 | 1,000,000 | 2,065 (2.065e-03; 2.011e-03) | 2,065 | 3,130 (3.130e-03; 3.019e-03) | 1,165 |
| 0.05 | 1,000,000 | 24,478 (2.448e-02; 2.453e-02) | 24,478 | 33,373 (3.337e-02; 3.347e-02) | 11,715 |
| 0.1 | 1,000,000 | 123,565 (1.236e-01; 1.244e-01) | 123,565 | 149,834 (1.498e-01; 1.505e-01) | 48,591 |
| 0.2 | 1,000,000 | 371,677 (3.717e-01; 3.711e-01) | 371,677 | 392,917 (3.929e-01; 3.926e-01) | 119,912 |
| 0.3 | 1,000,000 | 481,049 (4.810e-01; 4.808e-01) | 481,049 | 485,369 (4.854e-01; 4.852e-01) | 153,402 |

Wilson intervals for every point are in the CSV file.

**What the comparison shows** (exact ratios of the predicted rates; the samples agree with them):

- Lookup and MWPM are the same decoder in effect: identical verdict on all 181,021,936 sampled errors.
- Union-find against minimum weight, bit flip: 17% more logical errors at d = 3 for
  p = 0.001 (ratio 1.166), 56% more at d = 5 for p = 0.01 (ratio 1.558); the gap
  closes towards p = 0.3 (1.014 and 1.009).
- Decoding the letters apart against the full lookup, depolarizing, d = 3: 9% more
  logical errors at p = 0.001 (ratio 1.091), 1.6% more at p = 0.3.

**Caveats:**

1. The predictions were computed from the same decoders that were run. Agreement
   with them checks the sampling and the bookkeeping, not the decoders. The decoders
   are checked in the tests (hand-derived N_2 = 18 and 144, minimum weight on every
   syndrome, valid corrections).
2. Series in one arm share their samples, so the 81 points are not 81 independent
   tests, and the lookup and MWPM series are the same numbers twice. All four
   intervals that miss are in arm C, three of them at p = 0.1 on one sample.
3. The union-find numbers describe our simple implementation (decision D8.4). The
   bit-flip arms use X errors; for Z errors our union-find has other counts.
4. Code capacity only: one error per data qubit and perfect checks. Nothing here
   says how the decoders compare with noisy checks.
5. The full lookup resolves ties between Pauli errors of equal weight by listing
   order; another order would give other counts than 132, 1592, ...
6. Smoke test before the real run: 1% of the shots, same seeds, output outside the
   repository. It showed one sample with z = -3.2 for the three letters-apart
   decoders (arm B, p = 0.3, 10,000 shots; p-value 0.001 to 0.002). I checked the
   prediction with two fresh seeds and 2,000,000 shots each (z = +0.55 and -0.43),
   took the smoke value as chance, and changed nothing. In the real run that point
   has p-values 0.83 (lookup and MWPM) and 0.84 (union-find). The smoke output is not a result and was not kept.

## E8.2 MWPM built from Stim's error list, at code capacity (2026-11-12)

**Plan, fixed before the run** (docstring of `scripts/phase8_stim_matching.py`, commit `dbc4f1b`):

| Item | Value |
|---|---|
| Code | rotated surface code, distance 3 |
| Circuits | Stim memory circuits, ONE round, `before_round_data_depolarization` = p and no other noise; Z basis and X basis |
| Noise model | code capacity: depolarizing(p) on every data qubit before the round; perfect checks and read-out. Each basis sees flips with probability q = 2p/3 |
| Sampler | Stim (`compile_detector_sampler`) |
| Decoder | MWPM: PyMatching 2.4.0 built from `circuit.detector_error_model(decompose_errors=True)`; edges weighted by log((1 - P)/P) |
| Metric | logical error rate per shot; one kind of logical error per basis (Z basis: logical X errors; X basis: logical Z errors) |
| p values | 0.001 0.002 0.005 0.01 0.02 0.05 0.1 0.2 0.3 (18 points) |
| Prediction | sum over w of N_w q^w (1 - q)^(9 - w), N = 0, 0, 18, 56, 57, 69, 28, 18, 9, 1; valid because this matcher has the lookup's logical effect on all 16 syndromes for every p in the list (tested) |
| Shots | ceil(1000 / prediction), between 1e6 and 2e8 |
| Agreement rule | a point disagrees if its exact two-sided binomial p-value is below 0.01 / 18 = 5.6e-4 |
| Follow-up rule | replicate with seed + 1 if the chance of the observed number of 95% misses is below 1% |
| Seed | 20261112; Stim seed = seed × 100000 + 80000 + 100 × basis number + p index |

**Run:** git commit `dbc4f1bac819f96787cb546a9486ffee747687c1` (clean tree), Python 3.14.7, stim 1.16.0,
pymatching 2.4.0. 336,170,970 Stim shots in 13 s. Files: `results/phase8_stim_matching.csv`,
`results/phase8_stim_matching.json`, `figures/phase8_stim_matching.png`. One run; no reruns.

**Result (SIMULATED): PASS.** No point disagrees (smallest p-value 0.014). 1 of 18 95%
intervals misses (0.9 expected by chance); no follow-up. Every point had at least
1000 expected failures. Distance 3, 1 round, per shot:

| Basis | p | Shots | Failures | Rate | 95% Wilson interval | Predicted | p-value |
|---|---|---|---|---|---|---|---|
| Z | 0.001 | 125,324,610 | 923 | 7.365e-06 | 6.905e-06 to 7.856e-06 | 7.979e-06 | 0.014 |
| Z | 0.002 | 31,412,573 | 969 | 3.085e-05 | 2.897e-05 to 3.285e-05 | 3.183e-05 | 0.335 |
| Z | 0.005 | 5,065,353 | 1,045 | 2.063e-04 | 1.942e-04 to 2.192e-04 | 1.974e-04 | 0.161 |
| Z | 0.01 | 1,282,949 | 1,001 | 7.802e-04 | 7.334e-04 to 8.301e-04 | 7.795e-04 | 0.983 |
| Z | 0.02 | 1,000,000 | 3,004 | 3.004e-03 | 2.899e-03 to 3.113e-03 | 3.037e-03 | 0.554 |
| Z | 0.05 | 1,000,000 | 17,378 | 1.738e-02 | 1.712e-02 to 1.764e-02 | 1.753e-02 | 0.251 |
| Z | 0.1 | 1,000,000 | 61,180 | 6.118e-02 | 6.071e-02 to 6.165e-02 | 6.119e-02 | 0.957 |
| Z | 0.2 | 1,000,000 | 183,978 | 1.840e-01 | 1.832e-01 to 1.847e-01 | 1.843e-01 | 0.362 |
| Z | 0.3 | 1,000,000 | 308,824 | 3.088e-01 | 3.079e-01 to 3.097e-01 | 3.085e-01 | 0.416 |
| X | 0.001 | 125,324,610 | 1,028 | 8.203e-06 | 7.716e-06 to 8.720e-06 | 7.979e-06 | 0.384 |
| X | 0.002 | 31,412,573 | 1,005 | 3.199e-05 | 3.008e-05 to 3.403e-05 | 3.183e-05 | 0.883 |
| X | 0.005 | 5,065,353 | 1,010 | 1.994e-04 | 1.875e-04 to 2.121e-04 | 1.974e-04 | 0.760 |
| X | 0.01 | 1,282,949 | 967 | 7.537e-04 | 7.077e-04 to 8.027e-04 | 7.795e-04 | 0.304 |
| X | 0.02 | 1,000,000 | 3,012 | 3.012e-03 | 2.907e-03 to 3.121e-03 | 3.037e-03 | 0.655 |
| X | 0.05 | 1,000,000 | 17,557 | 1.756e-02 | 1.730e-02 to 1.782e-02 | 1.753e-02 | 0.834 |
| X | 0.1 | 1,000,000 | 60,998 | 6.100e-02 | 6.053e-02 to 6.147e-02 | 6.119e-02 | 0.416 |
| X | 0.2 | 1,000,000 | 184,413 | 1.844e-01 | 1.837e-01 to 1.852e-01 | 1.843e-01 | 0.835 |
| X | 0.3 | 1,000,000 | 308,555 | 3.086e-01 | 3.077e-01 to 3.095e-01 | 3.085e-01 | 0.817 |

**Caveats:**

1. One round with perfect checks. This shows that the pipeline circuit -> error list
   -> PyMatching is wired correctly in a case with a known answer. It says nothing
   about its performance with noisy checks (Phase 9).
2. Each basis counts one kind of logical error, so these rates are lower than those
   of E8.1's depolarizing arm, which counts any logical error.
3. The weighted matcher is a different decoder from the equal-weight one. They have
   the same logical effect here only because p <= 0.3; above p = 0.34 they differ
   (derived by hand, tested at p = 0.36).
4. Distance 3 only. For distance 5 the same equality was tested per syndrome at
   p = 0.01, not sampled.
5. A smoke test with 1% of the shots was run before the real run, with output outside
   the repository; it is not a result and was not kept.

## E9.1 The decoding pipeline with noisy checks, against exact bounds (2026-11-12)

**Why.** From Phase 9 on, every operation is noisy and the checks are measured
several times. No formula gives the logical error rate then. For small p an exact
statement is still possible: Stim lists the circuit's independent faults, and every
set of at most three faults can be given to the decoder (`decoders.fault_set_terms`).
This run tests sampling, error list, PyMatching and counting against those bounds,
once through Sinter and once through our seeded code.

**Plan, fixed before the run** (docstring of `scripts/phase9_low_p_check.py`, commit `24ab2f9`):

| Item | Value |
|---|---|
| Code | rotated surface code, distance 3, 3 rounds |
| Circuits | `surface.memory_circuit(3, 3, basis, p=p)`, Z basis and X basis |
| Noise model | circuit level: depolarizing after every Clifford gate, flip before measurement and after reset, depolarizing on the data qubits before every round, all with probability p |
| Decoder | MWPM: PyMatching 2.4.0 from `circuit.detector_error_model(decompose_errors=True)`, weighted edges |
| Metric | logical error rate per shot (3 rounds); one kind of logical error per basis |
| Prediction (DERIVED) | lower bound = probability of the failing sets of at most 3 faults; upper bound = lower + probability of more than 3 faults. Written into the script as numbers before any sampling; recomputed at run time |
| p values | 0.0002, 0.0005, 0.001 |
| Shots | 4e8, 1e8, 4e7 per sample |
| Samplers | Sinter 1.16.0 (no seed exists); our `count_stim_failures` in 8 seeded chunks |
| Agreement rule | (a) 12 samples against their bounds: 2 × min(lower tail at the lower bound, upper tail at the upper bound) below 0.01 / 12 disagrees. (b) Sinter against seeded at 6 points, Fisher's exact test: below 0.01 / 6 disagrees |
| Follow-up rule | replicate with seed + 1 if the chance of the observed number of 95% misses, or of pairs below 0.05, is below 1% |
| Seed | 20261112; Stim seed = seed × 100000 + 91000 + 100 × basis number + 10 × p index + chunk |

Fault sets (DERIVED by enumeration; singles and pairs are the same for all three p and are pinned in the script; the triples are for p = 0.0002 and change slightly with p, because the decoder's weights do):

| Basis | Faults listed by Stim | Single faults that fool the decoder | Pairs that do | Triples that do |
|---|---|---|---|---|
| Z | 219 | 0 | 3,483 of 23,871 | 499,285 of 1,726,669 |
| X | 221 | 0 | 3,870 of 24,310 | 514,404 of 1,774,630 |

**Run:** git commit `24ab2f958f137783c5b79f1019db0c7ecdb4f385` (clean tree), Python 3.14.7, stim 1.16.0,
pymatching 2.4.0, sinter 1.16.0, 10 workers. 2,160,000,000 shots in 75 s (16 s of it to recompute
the bounds). Files: `results/phase9_low_p_check.csv`, `.json`, `figures/phase9_low_p_check.png`.
One run; no reruns.

**Result (SIMULATED): PASS.** No sample disagrees with its bounds (smallest p-value 0.44);
all 12 Wilson intervals touch the allowed range. Sinter and the seeded sampler agree at
all 6 points (smallest p-value 0.29). No follow-up. Distance 3, 3 rounds, per shot:

| Sampler | Basis | p | Shots | Failures | Rate | 95% Wilson interval | Lower bound | Upper bound |
|---|---|---|---|---|---|---|---|---|
| sinter | Z | 0.0002 | 400,000,000 | 12,624 | 3.1560e-05 | 3.1014e-05 to 3.2115e-05 | 3.1470e-05 | 3.1521e-05 |
| seeded | Z | 0.0002 | 400,000,000 | 12,617 | 3.1542e-05 | 3.0997e-05 to 3.2098e-05 | 3.1470e-05 | 3.1521e-05 |
| sinter | Z | 0.0005 | 100,000,000 | 19,531 | 1.9531e-04 | 1.9259e-04 to 1.9807e-04 | 1.9470e-04 | 1.9662e-04 |
| seeded | Z | 0.0005 | 100,000,000 | 19,699 | 1.9699e-04 | 1.9426e-04 to 1.9976e-04 | 1.9470e-04 | 1.9662e-04 |
| sinter | Z | 0.001 | 40,000,000 | 30,810 | 7.7025e-04 | 7.6170e-04 to 7.7890e-04 | 7.6314e-04 | 7.9174e-04 |
| seeded | Z | 0.001 | 40,000,000 | 30,727 | 7.6817e-04 | 7.5964e-04 to 7.7681e-04 | 7.6314e-04 | 7.9174e-04 |
| sinter | X | 0.0002 | 400,000,000 | 14,362 | 3.5905e-05 | 3.5323e-05 to 3.6497e-05 | 3.5624e-05 | 3.5675e-05 |
| seeded | X | 0.0002 | 400,000,000 | 14,181 | 3.5452e-05 | 3.4874e-05 to 3.6041e-05 | 3.5624e-05 | 3.5675e-05 |
| sinter | X | 0.0005 | 100,000,000 | 22,089 | 2.2089e-04 | 2.1800e-04 to 2.2382e-04 | 2.2023e-04 | 2.2215e-04 |
| seeded | X | 0.0005 | 100,000,000 | 21,945 | 2.1945e-04 | 2.1657e-04 to 2.2237e-04 | 2.2023e-04 | 2.2215e-04 |
| sinter | X | 0.001 | 40,000,000 | 34,973 | 8.7433e-04 | 8.6521e-04 to 8.8353e-04 | 8.6215e-04 | 8.9091e-04 |
| seeded | X | 0.001 | 40,000,000 | 34,862 | 8.7155e-04 | 8.6245e-04 to 8.8074e-04 | 8.6215e-04 | 8.9091e-04 |

**Caveats:**

1. The bounds come from Stim's own list of faults. The test compares Stim's circuit
   sampler with Stim's error analysis plus PyMatching plus our counting. It would not
   notice a mistake that the circuit generator and the error analysis share.
2. Distance 3 and small p only. With 3.3% to 3.7% between the bounds at p = 0.001 and
   sampling errors of 0.6% to 0.9%, the test sees mistakes of a few percent or more,
   not subtle ones. Near the crossing (p around 0.007) more than three faults per shot
   are common and these bounds say nothing.
3. The X basis fails about 13% more often than the Z basis (3,870 against 3,483
   failing pairs). Not explained here (HYPOTHESIS: the same asymmetry of the circuit
   that makes X-type checks fire more often, Phase 7).
4. A smoke test with 1% of the shots and seed 1 was run before the real run, with
   output outside the repository; it is not a result and was not kept.

## E9.2 Pilot sweep: where to look (2026-11-12)

**Purpose.** Choose the p values and fit windows of the main run and measure what a
shot costs. **The pilot's counts are not used in any estimate.**

**Plan and rule, fixed before the pilot** (docstring of `scripts/phase9_pilot.py`, commit `24ab2f9`):
distances 3, 5, 7, 9, 11 with rounds = distance; Z and X basis; circuit-level noise as
in E9.1; MWPM run by Sinter (no seed); 14 values of p from 0.003 to 0.02; 100,000 shots
per point. Rule: (1) rough crossing of neighbouring distances by a straight line in
log-log between grid points, per shot and per round; (2) a pair gets a fit window if it
has exactly one rough crossing in each basis: centre = mean of the two, window = centre
× [0.85, 1.15], rounded outwards to multiples of 0.0002; (3) the scaling-fit window of a
metric runs from the lowest window start to the highest window end; (4) the main run
samples every multiple of 0.0002 inside any window with 1,000,000 shots per point and
sampler; (5) distance 11 is included if it costs less than 150 core-seconds per
million shots on average for p up to 0.012.

**Run:** git commit `24ab2f958f137783c5b79f1019db0c7ecdb4f385` (clean tree), Python 3.14.7, stim 1.16.0,
pymatching 2.4.0, sinter 1.16.0, 10 workers. 140 points, 14,000,000 shots, 100 s.
Files: `results/phase9_pilot.csv`, `.json`. No figure. One run.

Failures in 100,000 shots, per shot of d rounds (SIMULATED):

| p | Z: d = 3 | 5 | 7 | 9 | 11 | X: d = 3 | 5 | 7 | 9 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.003 | 661 | 331 | 164 | 57 | 12 | 747 | 382 | 136 | 80 | 27 |
| 0.004 | 1,129 | 742 | 460 | 215 | 127 | 1,284 | 813 | 539 | 311 | 168 |
| 0.005 | 1,709 | 1,371 | 1,033 | 690 | 440 | 1,946 | 1,648 | 1,262 | 895 | 615 |
| 0.006 | 2,332 | 2,366 | 1,987 | 1,569 | 1,304 | 2,613 | 2,656 | 2,380 | 2,041 | 1,807 |
| 0.007 | 3,124 | 3,471 | 3,383 | 3,171 | 2,912 | 3,438 | 3,992 | 4,153 | 4,066 | 3,975 |
| 0.008 | 4,055 | 4,867 | 5,343 | 5,304 | 5,580 | 4,419 | 5,531 | 6,283 | 6,982 | 7,658 |
| 0.009 | 5,018 | 6,701 | 7,643 | 8,522 | 9,478 | 5,290 | 7,651 | 9,116 | 10,896 | 12,785 |
| 0.010 | 5,948 | 8,382 | 10,363 | 12,169 | 14,459 | 6,440 | 9,470 | 12,414 | 15,343 | 18,684 |
| 0.011 | 6,995 | 10,300 | 13,564 | 16,599 | 20,251 | 7,712 | 11,828 | 15,979 | 20,258 | 25,009 |
| 0.012 | 7,845 | 12,471 | 16,558 | 21,497 | 25,984 | 8,857 | 14,354 | 19,577 | 25,521 | 31,242 |
| 0.014 | 10,402 | 17,455 | 23,751 | 30,304 | 36,780 | 11,263 | 18,987 | 26,816 | 34,596 | 40,930 |
| 0.016 | 12,712 | 22,027 | 30,426 | 38,298 | 43,742 | 13,682 | 23,911 | 33,771 | 41,320 | 46,339 |
| 0.018 | 15,057 | 26,264 | 35,953 | 43,182 | 47,670 | 16,735 | 28,464 | 39,156 | 45,954 | 48,756 |
| 0.020 | 17,295 | 30,423 | 40,590 | 46,464 | 49,338 | 19,065 | 32,487 | 42,951 | 48,099 | 49,693 |

Rough crossings and the windows the rule gives (every pair had exactly one crossing in each basis):

| Metric | Pair | Rough crossing, Z | Rough crossing, X | Centre | Window for the main run |
|---|---|---|---|---|---|
| per shot | 3, 5 | 0.00593 | 0.00590 | 0.00592 | 0.0050 to 0.0070 |
| per shot | 5, 7 | 0.00720 | 0.00672 | 0.00696 | 0.0058 to 0.0082 |
| per shot | 7, 9 | 0.00806 | 0.00716 | 0.00761 | 0.0064 to 0.0088 |
| per shot | 9, 11 | 0.00761 | 0.00719 | 0.00740 | 0.0062 to 0.0086 |
| per shot | scaling fit | | | | 0.0050 to 0.0088 |
| per round | 3, 5 | 0.01190 | 0.01145 | 0.01168 | 0.0098 to 0.0136 |
| per round | 5, 7 | 0.01194 | 0.01060 | 0.01127 | 0.0094 to 0.0130 |
| per round | 7, 9 | 0.01109 | 0.01002 | 0.01056 | 0.0088 to 0.0122 |
| per round | 9, 11 | 0.00998 | 0.00927 | 0.00963 | 0.0080 to 0.0112 |
| per round | scaling fit | | | | 0.0080 to 0.0136 |

Cost for p up to 0.012, core-seconds per million shots: 0.8 (d = 3), 6.2 (5), 22.7 (7),
59.1 (9), 134.2 (11). Distance 11 is below the limit of 150, so it is in the main run.

**What the pilot shows (a first look, not an estimate):** per shot, the rough
crossings move up with the distance (about 0.006 to 0.0075); per round they move down
(about 0.012 to 0.0095). The two definitions give clearly different numbers at these
sizes. With 100,000 shots the rough crossings are uncertain by several percent (the
Z value for the pair 7, 9 is higher than for 9, 11).

**Caveats:** no seed (Sinter); no intervals for the rough crossings; the windows are
only as good as the pilot's noise allows, which is why they are 15% wide on each side.
Before the pilot, a short exploration at p = 0.007 (50,000 to 400,000 shots, seed 5,
our pipeline, output on screen only) had shown rates near 3% for d = 3 to 9; it set the
pilot's range and is not a result.

## E9.3 Threshold sweep: where the curves of distances 3 to 11 cross (2026-11-12)

**Question.** With noise on every operation and d rounds of checks, at which p do the
logical-error curves of different distances cross, and has that crossing stopped moving
with the distance?

**Plan and rules, fixed before the run** (docstring of `scripts/phase9_threshold.py`, commit `87a6b14`):

- Code and circuits: rotated surface code, distances 3, 5, 7, 9, 11, rounds = distance,
  `surface.memory_circuit(d, d, basis, p=p)`, Z and X basis analysed separately.
- Noise: circuit level, all four of Stim's settings equal p (as in E9.1).
- Decoder: MWPM, PyMatching built from Stim's error list (checked against exact bounds in E9.1).
- Samplers: Sinter (no seed) and our seeded pipeline, each on every fit point.
- Fit points: p = 0.0050, 0.0052, ..., 0.0136 (44 values), 1,000,000 shots per point and
  sampler. Other points, Sinter only, for the figure only: p = 0.001 to 0.004 with
  10,000,000 shots, p = 0.016 and 0.02 with 200,000 shots.
- Windows: from the pilot's rule (table in E9.2).
- Estimates: pair crossings (quadratic in log-log inside the pair's window) and scaling
  fits (all five distances, and without distance 3), per shot and per round.
- Uncertainty: 2000 bootstrap redraws, 95% percentile interval. Sampling noise only.
- Check: Sinter against seeded at 440 points, Fisher's exact test; a point DISAGREES
  below 0.01 / 440 = 2.3e-5. Follow-up run if the number of p-values below 0.05 is
  itself improbable (chance below 1%).
- **Headline rule:** the scaling fit of all five distances (Z basis, Sinter, per shot) is
  reported as "the crossing of these five curves". It may be called a threshold estimate
  only if its chi-square/dof is below 2 AND the 95% intervals of the pairs 7, 9 and 9, 11
  overlap. Otherwise the result is the list of crossings and how they move.

**Run:** git commit `87a6b141fde1806ce874e6217dd4902bfb02bf73` (clean tree, read before sampling started),
Python 3.14.7, numpy 2.5.4, scipy 1.18.1, stim 1.16.0, pymatching 2.4.0, sinter 1.16.0,
10 workers, seed 20261112 (seeded sampler: Stim seed = seed × 100000 + 92000 + 1000 ×
basis number + 100 × distance number + index of p; Sinter: none). 940 points,
1,284,000,000 shots, 5609 s (Sinter 2983 s, seeded 2573 s, estimates 46 s).
One run. Files: `results/phase9_threshold.csv` (all 940 points with Wilson intervals),
`results/phase9_threshold.json` (all estimates and all 440 comparisons),
`results/phase9_threshold_sinter_raw.csv` and `results/phase9_threshold_seeded_raw.jsonl`
(the counts as the samplers saved them), `figures/phase9_threshold.png`.
The figure was redrawn once from the saved results at commit `618d76e` (`--plot-only`):
the legend of one panel covered a data point. No number changed.

Failures per shot of d rounds in 1,000,000 shots, Sinter sample, every fifth fit point (SIMULATED;
the seeded sample and the other points are in the CSV):

| p | Z: d = 3 | 5 | 7 | 9 | 11 | X: d = 3 | 5 | 7 | 9 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.005 | 17,260 | 14,118 | 10,173 | 6,831 | 4,469 | 19,166 | 15,972 | 12,252 | 8,757 | 6,316 |
| 0.006 | 23,920 | 23,085 | 19,497 | 15,729 | 12,769 | 26,794 | 26,596 | 23,691 | 20,792 | 18,016 |
| 0.007 | 31,369 | 35,148 | 33,138 | 31,409 | 28,802 | 35,521 | 39,616 | 40,477 | 40,838 | 40,473 |
| 0.008 | 40,419 | 49,263 | 52,320 | 54,320 | 55,830 | 44,678 | 56,005 | 63,477 | 70,008 | 76,744 |
| 0.009 | 49,443 | 65,213 | 75,712 | 85,316 | 94,910 | 54,920 | 74,590 | 91,448 | 108,984 | 127,084 |
| 0.010 | 59,400 | 83,737 | 103,162 | 123,014 | 144,193 | 65,671 | 95,660 | 123,344 | 153,921 | 186,498 |
| 0.011 | 69,866 | 103,811 | 135,392 | 166,640 | 200,992 | 76,680 | 116,719 | 158,581 | 204,384 | 251,002 |
| 0.012 | 80,196 | 125,056 | 168,072 | 213,453 | 260,049 | 87,383 | 140,738 | 196,034 | 255,327 | 313,595 |
| 0.013 | 91,890 | 148,248 | 202,809 | 260,423 | 316,706 | 99,643 | 165,970 | 233,300 | 303,559 | 366,704 |

Points outside the windows: failures in 10,000,000 shots (Sinter only, used in no estimate):

| p | Z: d = 3 | 5 | 7 | 9 | 11 | X: d = 3 | 5 | 7 | 9 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.001 | 7,730 | 1,322 | 170 | 24 | 3 | 8,574 | 1,432 | 179 | 16 | 6 |
| 0.002 | 30,124 | 10,234 | 2,781 | 704 | 187 | 33,690 | 11,364 | 3,475 | 843 | 230 |
| 0.003 | 65,295 | 33,139 | 14,112 | 5,459 | 2,071 | 73,998 | 37,532 | 16,911 | 6,937 | 2,802 |
| 0.004 | 113,632 | 75,776 | 43,090 | 23,144 | 11,892 | 127,202 | 85,745 | 51,891 | 30,168 | 16,639 |

Ten of these (d = 7 at 0.001; d = 9 and 11 at 0.001 and 0.002; each basis) have fewer
than 1000 failures, down to 3 in 10,000,000 (Z, d = 11, p = 0.001: rate 3.0e-7, Wilson
1.0e-7 to 8.8e-7). Every point used in an estimate has at least
4,469 failures.

**Check, Sinter against seeded: PASS.** 0 of 440 points disagree.
Smallest p-value 0.0015 (limit 2.3e-5). 21 p-values are below 0.05;
22 are expected by chance (chance of at least 21: 0.62). No follow-up run was
required. The two samples also give the same estimates within their noise: of the 24
pairs of estimates below, the largest difference is 1.98 combined bootstrap standard deviations
(X, per shot, pair 5, 7), and one of 24 exceeds 1.96.

**Estimates** (SIMULATED): the p at which the curves cross, with 95% bootstrap intervals
(statistical only).

| Metric | Estimate | Z, Sinter | Z, seeded | X, Sinter | X, seeded |
|---|---|---|---|---|---|
| per shot | pair 3, 5 | 0.00624 [0.00619, 0.00629] | 0.00618 [0.00612, 0.00623] | 0.00613 [0.00608, 0.00618] | 0.00617 [0.00611, 0.00622] |
| per shot | pair 5, 7 | 0.00740 [0.00735, 0.00745] | 0.00739 [0.00734, 0.00744] | 0.00677 [0.00672, 0.00682] | 0.00670 [0.00666, 0.00675] |
| per shot | pair 7, 9 | 0.00759 [0.00754, 0.00765] | 0.00762 [0.00757, 0.00767] | 0.00700 [0.00696, 0.00705] | 0.00705 [0.00701, 0.00709] |
| per shot | pair 9, 11 | 0.00777 [0.00773, 0.00782] | 0.00775 [0.00769, 0.00780] | 0.00705 [0.00701, 0.00709] | 0.00707 [0.00703, 0.00711] |
| per shot | scaling fit, all five | 0.00717 [0.00716, 0.00717] | 0.00717 [0.00716, 0.00717] | 0.00669 [0.00668, 0.00669] | 0.00669 [0.00669, 0.00670] |
| per shot | scaling fit, without 3 | 0.00750 [0.00749, 0.00751] | 0.00750 [0.00749, 0.00751] | 0.00689 [0.00688, 0.00690] | 0.00690 [0.00689, 0.00691] |
| per round | pair 3, 5 | 0.01228 [0.01222, 0.01233] | 0.01226 [0.01220, 0.01231] | 0.01152 [0.01147, 0.01158] | 0.01153 [0.01147, 0.01158] |
| per round | pair 5, 7 | 0.01168 [0.01163, 0.01173] | 0.01172 [0.01167, 0.01177] | 0.01068 [0.01064, 0.01073] | 0.01071 [0.01066, 0.01076] |
| per round | pair 7, 9 | 0.01089 [0.01083, 0.01094] | 0.01085 [0.01080, 0.01090] | 0.00983 [0.00979, 0.00987] | 0.00987 [0.00982, 0.00991] |
| per round | pair 9, 11 | 0.01029 [0.01024, 0.01033] | 0.01032 [0.01028, 0.01037] | 0.00932 [0.00927, 0.00936] | 0.00926 [0.00921, 0.00930] |
| per round | scaling fit, all five | 0.01121 [0.01120, 0.01121] | 0.01121 [0.01120, 0.01121] | 0.01024 [0.01023, 0.01024] | 0.01024 [0.01023, 0.01024] |
| per round | scaling fit, without 3 | 0.01088 [0.01087, 0.01089] | 0.01088 [0.01087, 0.01089] | 0.00987 [0.00986, 0.00988] | 0.00987 [0.00986, 0.00988] |

Scaling fits: how well one formula describes all the curves.

| Metric | Distances | Basis | Sample | Points | nu | chi-square / dof |
|---|---|---|---|---|---|---|
| per shot | all five | Z | sinter | 100 | 1.29 | 86.4 |
| per shot | all five | Z | seeded | 100 | 1.29 | 86.4 |
| per shot | all five | X | sinter | 100 | 1.20 | 41.4 |
| per shot | all five | X | seeded | 100 | 1.20 | 45.4 |
| per shot | 5 to 11 | Z | sinter | 80 | 1.27 | 10.4 |
| per shot | 5 to 11 | Z | seeded | 80 | 1.26 | 9.4 |
| per shot | 5 to 11 | X | sinter | 80 | 1.17 | 6.2 |
| per shot | 5 to 11 | X | seeded | 80 | 1.17 | 7.4 |
| per round | all five | Z | sinter | 145 | 1.60 | 91.7 |
| per round | all five | Z | seeded | 145 | 1.59 | 90.7 |
| per round | all five | X | sinter | 145 | 1.48 | 155.9 |
| per round | all five | X | seeded | 145 | 1.49 | 154.8 |
| per round | 5 to 11 | Z | sinter | 116 | 1.52 | 42.7 |
| per round | 5 to 11 | Z | seeded | 116 | 1.52 | 41.9 |
| per round | 5 to 11 | X | sinter | 116 | 1.43 | 55.2 |
| per round | 5 to 11 | X | seeded | 116 | 1.43 | 56.4 |

**Result, by the headline rule.** The crossing of the five curves (Z basis, Sinter, per
shot) is at p = 0.007167, interval [0.007159, 0.007174]. Its chi-square/dof is 86.4,
far above 2, and the intervals of the two largest pairs, [0.007541, 0.007646] for 7, 9
and [0.007725, 0.007821] for 9, 11, do not overlap. **Both conditions fail, so this
number is NOT called a threshold estimate.** The same holds per round: 0.011206
[0.011198, 0.011214], chi-square/dof 91.7, pair intervals [0.010834, 0.010936] and
[0.010242, 0.010333].

**The result of this phase is therefore the list of crossings and how they move:**

- Per shot the crossing rises with the distance: Z basis 0.00624, 0.00740, 0.00759,
  0.00777 for the pairs 3, 5 to 9, 11; X basis 0.00613, 0.00677, 0.00700, 0.00705.
  The steps get smaller (Z: +0.00115, +0.00020, +0.00018; X: +0.00064, +0.00023, +0.00005).
- Per round the crossing falls: Z 0.01228, 0.01168, 0.01089, 0.01029; X 0.01152,
  0.01068, 0.00983, 0.00932. The steps do not get smaller (Z: −0.00061, −0.00079, −0.00060).
- One place where two neighbouring intervals overlap: X basis, per shot, pairs 7, 9 and
  9, 11 (Sinter [0.006958, 0.007048] and [0.007007, 0.007095]; seeded [0.007005,
  0.007088] and [0.007029, 0.007110]). The headline rule was written for the Z basis.
  Applied to the X basis it would still fail: chi-square/dof of the X scaling fit is 41,
  and per round the same two X pairs are 0.0005 apart.
- The two metrics disagree by 0.0025 (Z) and 0.0023 (X) even for the largest pair.
- The one-formula fit fails everywhere (chi-square/dof 41 to 156 with all five
  distances; 6 to 56 without distance 3). The narrow intervals of the scaling fits
  (±0.00001 or less) are intervals of a model that does not describe the data. They are
  not uncertainties of a threshold.
- The X basis crosses at lower p than the Z basis in every row of the Sinter sample (by
  0.0001 to 0.0011). For the pair 3, 5 per shot the difference is within the noise
  (seeded sample: 0.00001).

**What can be said about the threshold.** HYPOTHESIS, not an estimate: if the per-shot
crossings keep rising and the per-round crossings keep falling towards a common limit,
that limit lies between the last two values, about 0.0078 and 0.0103 in the Z basis
(0.0071 and 0.0093 in the X basis). Nothing in this run shows that they keep doing so,
and the range is wide. Distances up to 11 with rounds = d do not pin the threshold of
this model down better than that.

**Next to the UNVERIFIED recollection** that circuit-level thresholds of the surface
code are "around 1%": our finite-size crossings lie between 0.6% and 1.2%. That is the
same region. It neither confirms nor contradicts the recollection, which is for
whatever noise model and decoder its source used.

**Well below the crossings the code works as hoped** (SIMULATED, Z basis, 10,000,000
shots): at p = 0.001 the failure rate per shot is 7.7e-4, 1.3e-4, 1.7e-5, 2.4e-6, 3.0e-7
for d = 3 to 11, about a factor 6 to 8 per step in distance (the last two rest on 24
and 3 failures). At p = 0.004 it is 1.1e-2, 7.6e-3, 4.3e-3, 2.3e-3, 1.2e-3: less than a
factor 2 per step.

**Caveats:**

1. Finite size: the crossings still move with the distance, in opposite directions for
   the two metrics. No extrapolation to infinite distance was made.
2. The intervals are statistical only. They do not include the choice of window, of the
   fitted curve (quadratic in log-log) or of the distances.
3. Each basis counts one kind of logical error. A real memory must survive both.
4. One noise model (Stim's four settings, all equal p). Other circuit-level models give
   other numbers.
5. Sinter has no seed: its half of the data cannot be regenerated shot for shot. The
   seeded half can.
6. The per-round rate assumes every round fails alike and independently. The first and
   last round differ, so it is a convention, more so at small d.
7. One decoder (MWPM without correlations between X and Z errors).
8. The windows came from a noisy pilot. For the pair 3, 5 per shot the fitted crossing
   (0.0062) is well inside its window (0.0050 to 0.0070); all 32 pair estimates gave
   exactly one crossing in every one of the 2000 redraws (column `failed` = 0).
9. A simulation of a mathematical model, not a hardware measurement.

## E9.4 Are the bootstrap intervals honest? (synthetic data) (2026-11-12)

**Question.** E9.3 reports 95% bootstrap intervals. A unit test of such intervals
covered the truth in 51 of 60 synthetic experiments, the lowest count the test accepts.
Do the intervals contain the truth 95% of the time when the model is right?

**Plan and rule, fixed before the run** (docstring of `scripts/phase9_bootstrap_calibration.py`,
commit `9dea56a`): synthetic binomial counts from curves with a known crossing; no
circuit is simulated. Part A, pair crossing: rates 0.05 (p/0.007)² and 0.05 (p/0.007)³,
crossing at 0.007; 9 values of p from 0.006 to 0.008; 20,000 shots per point; 400
experiments with 300 redraws each. Part B, scaling fit: p_th = 0.0067, nu = 1.4,
a = 0.05, b = 1.5, c = 20; distances 3, 5, 7, 9; 11 values of p from 0.0055 to 0.0075;
1,000,000 shots per point; 200 experiments with 200 redraws each. Rule: CALIBRATED if
in both parts (a) the coverage count is consistent with 95% (exact two-sided binomial
p-value at least 0.005) and (b) the mean bootstrap standard deviation is within 15% of
the actual spread of the estimates.

**Seen before the run:** a look at part A with other random numbers (300 experiments,
not saved) had given 282 of 300. So part A was not a blind prediction.

**Run:** git commit `9dea56ac6a963f7d1fcdd85249a50659b6bfef53` (clean tree), versions as in E9.3,
seed 20261112 (`default_rng([seed, 9, 4, part, experiment])`), 10 workers, 20.6 s
(the docstring guessed 3 minutes). One run. Files: `results/phase9_bootstrap_calibration.csv`, `.json`.

| Part | Experiments | With an estimate | Intervals containing the truth | Coverage | p-value against 95% | Bootstrap sd / actual spread | Mean estimate − truth (± its standard error) |
|---|---|---|---|---|---|---|---|
| A, pair crossing | 400 | 399 | 382 | 0.957 | 0.59 | 0.993 | -1.19e-05 ± 7.3e-06 |
| B, scaling fit | 200 | 200 | 191 | 0.955 | 0.91 | 1.053 | 3.80e-08 ± 1.7e-06 |

**Verdict by the rule: CALIBRATED.**

**Things the rule did not ask about, reported anyway:**

- In part A one experiment of 400 gave no estimate (its two fitted curves did not cross
  exactly once inside the window), and 813 of 119,700 redraws (0.7%) gave none. Those
  are left out of the interval. With 20,000 shots per point this is a much noisier
  setting than E9.3, where no redraw failed.
- In part A the mean estimate is 1.2e-5 below the truth, 1.6 standard errors: no clear bias.

**Caveat.** This says the intervals are right when the fitted model is right. In E9.3
the scaling model is not right (chi-square/dof 41 to 156), so this run does not rescue
those intervals. For the pair crossings the model is a local quadratic, which the
exact curves of Phase 8 follow to 1e-6; whether the sampled curves of E9.3 do is not
tested here.

## E10.1 Plain and correlated matching at distance 3, exactly (2026-11-13)

**Question.** Before any large sample: on which sets of faults does each decoder fail
at distance 3, and what does that say about the ratio R = failures of plain / failures
of correlated?

**Plan and rules, fixed before the run** (`docs/experiment_plan.md`, section 8 and
amendment 1; docstring of `scripts/phase10_exact.py`, commit `e10bfd1`):

- Part 1: distance 3, 3 rounds, every set of at most three faults, both decoders.
  CIRCUIT noise (Phase 9's) in both bases at p = 0.0002, 0.0005, 0.001; DEP and TWIN
  noise in the Z basis at p = 0.0005, 0.001, 0.002. Lower bound = probability of the
  failing sets; upper bound = that plus the chance of four or more faults.
- Reproduced check: the plain bounds for CIRCUIT must be the numbers of E9.1.
- Sampled check: one seeded sample per point, both decoders on the same shots, shots =
  10,000 / (plain lower bound) rounded up to a million. A count DISAGREES with its
  bounds below 0.005 / 12 (each decoder is its own series). PASS = none disagrees.
- Part 2: sets of fewer faults than the distance should need. (a) Single faults, CIRCUIT,
  distances 3, 5, 7, nine values of p. (b) Pairs, CIRCUIT, distance 5, p = 0.001 and
  0.004. Expectation for plain (HYPOTHESIS): none in (a), none in (b). For correlated:
  no expectation stated.

**Run:** git commit `e10bfd1b9753563e4c10da03c1e84facf23abbc8` (clean tree), Python 3.14.7, stim 1.16.0,
pymatching 2.4.0, sinter 1.16.0, 10 workers, seed 20261113 (Stim seed = seed × 100000 +
10000 + 100 × point number + chunk, 10 chunks per point). 1,789,000,000 shots,
79.7 s (enumeration 19 s, sampling 61 s). One run. Files: `results/phase10_exact.csv`,
`.json`, `figures/phase10_exact.png`. A smoke run (1% of the shots, seed 1, outside the
repo) had already shown the exact numbers of this entry: they are calculations and do
not depend on a seed.

**Exact (DERIVED): sets of faults on which each decoder fails, distance 3, 3 rounds.**

| Noise | Basis | p | Decoder | Faults | Failing single faults | Failing pairs (of) | Failing triples (of) | Lower bound | Upper bound |
|---|---|---|---|---|---|---|---|---|---|
| CIRCUIT | Z | 0.0002 | plain | 219 | 0 | 3,483 (23,871) | 499,285 (1,726,669) | 3.14699e-05 | 3.15209e-05 |
| CIRCUIT | Z | 0.0002 | correlated | 219 | 6 | 3,760 (23,871) | 510,300 (1,726,669) | 1.10405e-04 | 1.10456e-04 |
| CIRCUIT | Z | 0.0005 | plain | 219 | 0 | 3,483 (23,871) | 499,285 (1,726,669) | 1.94702e-04 | 1.96615e-04 |
| CIRCUIT | Z | 0.0005 | correlated | 219 | 6 | 3,720 (23,871) | 508,805 (1,726,669) | 3.82722e-04 | 3.84635e-04 |
| CIRCUIT | Z | 0.001 | plain | 219 | 0 | 3,483 (23,871) | 499,413 (1,726,669) | 7.63141e-04 | 7.91744e-04 |
| CIRCUIT | Z | 0.001 | correlated | 219 | 6 | 3,689 (23,871) | 506,589 (1,726,669) | 1.10897e-03 | 1.13757e-03 |
| CIRCUIT | X | 0.0002 | plain | 221 | 0 | 3,870 (24,310) | 514,404 (1,774,630) | 3.56238e-05 | 3.56750e-05 |
| CIRCUIT | X | 0.0002 | correlated | 221 | 4 | 3,686 (24,310) | 513,557 (1,774,630) | 8.35198e-05 | 8.35711e-05 |
| CIRCUIT | X | 0.0005 | plain | 221 | 0 | 3,870 (24,310) | 514,564 (1,774,630) | 2.20227e-04 | 2.22150e-04 |
| CIRCUIT | X | 0.0005 | correlated | 221 | 4 | 3,678 (24,310) | 513,492 (1,774,630) | 3.20681e-04 | 3.22604e-04 |
| CIRCUIT | X | 0.001 | plain | 221 | 0 | 3,870 (24,310) | 514,588 (1,774,630) | 8.62150e-04 | 8.90908e-04 |
| CIRCUIT | X | 0.001 | correlated | 221 | 4 | 3,688 (24,310) | 513,078 (1,774,630) | 9.97177e-04 | 1.02594e-03 |
| DEP | Z | 0.0005 | plain | 76 | 0 | 281 (2,850) | 16,100 (70,300) | 2.37347e-05 | 2.37588e-05 |
| DEP | Z | 0.0005 | correlated | 76 | 0 | 220 (2,850) | 13,930 (70,300) | 2.12194e-05 | 2.12435e-05 |
| DEP | Z | 0.001 | plain | 76 | 0 | 280 (2,850) | 16,064 (70,300) | 9.44936e-05 | 9.48711e-05 |
| DEP | Z | 0.001 | correlated | 76 | 0 | 220 (2,850) | 13,934 (70,300) | 8.45940e-05 | 8.49715e-05 |
| DEP | Z | 0.002 | plain | 76 | 0 | 280 (2,850) | 16,064 (70,300) | 3.73884e-04 | 3.79671e-04 |
| DEP | Z | 0.002 | correlated | 76 | 0 | 220 (2,850) | 13,934 (70,300) | 3.35556e-04 | 3.41343e-04 |
| TWIN | Z | 0.0005 | plain | 58 | 0 | 108 (1,653) | 5,162 (30,856) | 2.37330e-05 | 2.37683e-05 |
| TWIN | Z | 0.0005 | correlated | 58 | 0 | 108 (1,653) | 5,162 (30,856) | 2.37330e-05 | 2.37683e-05 |
| TWIN | Z | 0.001 | plain | 58 | 0 | 108 (1,653) | 5,166 (30,856) | 9.44673e-05 | 9.50188e-05 |
| TWIN | Z | 0.001 | correlated | 58 | 0 | 108 (1,653) | 5,166 (30,856) | 9.44673e-05 | 9.50188e-05 |
| TWIN | Z | 0.002 | plain | 58 | 0 | 108 (1,653) | 5,166 (30,856) | 3.73488e-04 | 3.81898e-04 |
| TWIN | Z | 0.002 | correlated | 58 | 0 | 108 (1,653) | 5,166 (30,856) | 3.73488e-04 | 3.81898e-04 |

**Reproduced:** the plain bounds for CIRCUIT equal E9.1's numbers (6 of 6).

**Sampled check: PASS** (SIMULATED). Smallest p-value 0.16; limit 0.005 / 12 = 0.0004.
No follow-up required.

| Noise | Basis | p | Shots | Decoder | Failures | Rate per shot | Wilson 95% | Exact bounds | p-value |
|---|---|---|---|---|---|---|---|---|---|
| CIRCUIT | Z | 0.0002 | 318,000,000 | plain | 9,979 | 3.1381e-05 | 3.0771e-05 to 3.2002e-05 | 3.1470e-05 to 3.1521e-05 | 0.78 |
| CIRCUIT | Z | 0.0002 | 318,000,000 | correlated | 35,143 | 1.1051e-04 | 1.0936e-04 to 1.1167e-04 | 1.1041e-04 to 1.1046e-04 | 0.93 |
| CIRCUIT | Z | 0.0005 | 52,000,000 | plain | 10,023 | 1.9275e-04 | 1.8901e-04 to 1.9656e-04 | 1.9470e-04 to 1.9662e-04 | 0.32 |
| CIRCUIT | Z | 0.0005 | 52,000,000 | correlated | 19,873 | 3.8217e-04 | 3.7690e-04 to 3.8752e-04 | 3.8272e-04 to 3.8463e-04 | 0.84 |
| CIRCUIT | Z | 0.001 | 14,000,000 | plain | 10,680 | 7.6286e-04 | 7.4853e-04 to 7.7746e-04 | 7.6314e-04 to 7.9174e-04 | 0.97 |
| CIRCUIT | Z | 0.001 | 14,000,000 | correlated | 15,622 | 1.1159e-03 | 1.0985e-03 to 1.1335e-03 | 1.1090e-03 to 1.1376e-03 | 1.00 |
| CIRCUIT | X | 0.0002 | 281,000,000 | plain | 10,069 | 3.5833e-05 | 3.5140e-05 to 3.6539e-05 | 3.5624e-05 to 3.5675e-05 | 0.66 |
| CIRCUIT | X | 0.0002 | 281,000,000 | correlated | 23,383 | 8.3214e-05 | 8.2154e-05 to 8.4287e-05 | 8.3520e-05 to 8.3571e-05 | 0.58 |
| CIRCUIT | X | 0.0005 | 46,000,000 | plain | 10,050 | 2.1848e-04 | 2.1425e-04 to 2.2279e-04 | 2.2023e-04 to 2.2215e-04 | 0.43 |
| CIRCUIT | X | 0.0005 | 46,000,000 | correlated | 14,703 | 3.1963e-04 | 3.1451e-04 to 3.2484e-04 | 3.2068e-04 to 3.2260e-04 | 0.69 |
| CIRCUIT | X | 0.001 | 12,000,000 | plain | 10,517 | 8.7642e-04 | 8.5983e-04 to 8.9332e-04 | 8.6215e-04 to 8.9091e-04 | 1.00 |
| CIRCUIT | X | 0.001 | 12,000,000 | correlated | 12,126 | 1.0105e-03 | 9.9268e-04 to 1.0286e-03 | 9.9718e-04 to 1.0259e-03 | 1.00 |
| DEP | Z | 0.0005 | 400,000,000 | plain | 9,552 | 2.3880e-05 | 2.3406e-05 to 2.4364e-05 | 2.3735e-05 to 2.3759e-05 | 0.62 |
| DEP | Z | 0.0005 | 400,000,000 | correlated | 8,575 | 2.1437e-05 | 2.0989e-05 to 2.1896e-05 | 2.1219e-05 to 2.1243e-05 | 0.40 |
| DEP | Z | 0.001 | 106,000,000 | plain | 10,076 | 9.5057e-05 | 9.3219e-05 to 9.6931e-05 | 9.4494e-05 to 9.4871e-05 | 0.85 |
| DEP | Z | 0.001 | 106,000,000 | correlated | 8,975 | 8.4670e-05 | 8.2936e-05 to 8.6440e-05 | 8.4594e-05 to 8.4971e-05 | 1.00 |
| DEP | Z | 0.002 | 27,000,000 | plain | 10,225 | 3.7870e-04 | 3.7144e-04 to 3.8611e-04 | 3.7388e-04 to 3.7967e-04 | 1.00 |
| DEP | Z | 0.002 | 27,000,000 | correlated | 9,138 | 3.3844e-04 | 3.3158e-04 to 3.4545e-04 | 3.3556e-04 to 3.4134e-04 | 1.00 |
| TWIN | Z | 0.0005 | 400,000,000 | plain | 9,356 | 2.3390e-05 | 2.2921e-05 to 2.3869e-05 | 2.3733e-05 to 2.3768e-05 | 0.16 |
| TWIN | Z | 0.0005 | 400,000,000 | correlated | 9,356 | 2.3390e-05 | 2.2921e-05 to 2.3869e-05 | 2.3733e-05 to 2.3768e-05 | 0.16 |
| TWIN | Z | 0.001 | 106,000,000 | plain | 9,999 | 9.4330e-05 | 9.2499e-05 to 9.6197e-05 | 9.4467e-05 to 9.5019e-05 | 0.89 |
| TWIN | Z | 0.001 | 106,000,000 | correlated | 9,999 | 9.4330e-05 | 9.2499e-05 to 9.6197e-05 | 9.4467e-05 to 9.5019e-05 | 0.89 |
| TWIN | Z | 0.002 | 27,000,000 | plain | 10,273 | 3.8048e-04 | 3.7320e-04 to 3.8791e-04 | 3.7349e-04 to 3.8190e-04 | 1.00 |
| TWIN | Z | 0.002 | 27,000,000 | correlated | 10,273 | 3.8048e-04 | 3.7320e-04 to 3.8791e-04 | 3.7349e-04 to 3.8190e-04 | 1.00 |

**The ratio R = failures of plain / failures of correlated** (above 1: correlated is better):

| Noise | Basis | p | Both fail | Only plain fails | Only correlated fails | R exact (range) | R sampled (95% interval) |
|---|---|---|---|---|---|---|---|
| CIRCUIT | Z | 0.0002 | 7,231 | 2,748 | 27,912 | 0.2849 to 0.2855 | 0.2840 (0.2788 to 0.2892) |
| CIRCUIT | Z | 0.0005 | 7,437 | 2,586 | 12,436 | 0.5062 to 0.5137 | 0.5044 (0.4958 to 0.5130) |
| CIRCUIT | Z | 0.001 | 7,958 | 2,722 | 7,664 | 0.6708 to 0.7139 | 0.6837 (0.6732 to 0.6943) |
| CIRCUIT | X | 0.0002 | 7,167 | 2,902 | 16,216 | 0.4263 to 0.4271 | 0.4306 (0.4231 to 0.4383) |
| CIRCUIT | X | 0.0005 | 7,176 | 2,874 | 7,527 | 0.6827 to 0.6927 | 0.6835 (0.6724 to 0.6949) |
| CIRCUIT | X | 0.001 | 7,522 | 2,995 | 4,604 | 0.8404 to 0.8934 | 0.8673 (0.8543 to 0.8805) |
| DEP | Z | 0.0005 | 7,680 | 1,872 | 895 | 1.1173 to 1.1197 | 1.1139 (1.1013 to 1.1267) |
| DEP | Z | 0.001 | 8,041 | 2,035 | 934 | 1.1121 to 1.1215 | 1.1227 (1.1101 to 1.1354) |
| DEP | Z | 0.002 | 8,202 | 2,023 | 936 | 1.0953 to 1.1315 | 1.1190 (1.1067 to 1.1314) |
| TWIN | Z | 0.0005 | 9,356 | 0 | 0 | 0.9985 to 1.0015 | 1.0000 (1.0000 to 1.0000) |
| TWIN | Z | 0.001 | 9,999 | 0 | 0 | 0.9942 to 1.0058 | 1.0000 (1.0000 to 1.0000) |
| TWIN | Z | 0.002 | 10,273 | 0 | 0 | 0.9780 to 1.0225 | 1.0000 (1.0000 to 1.0000) |

**Part 2a (DERIVED): how many single faults fool a decoder, CIRCUIT noise, rounds = distance.**

| Distance | Basis | Faults | Decoder | p = 0.0002 | p = 0.0005 | p = 0.001 | p = 0.002 | p = 0.003 | p = 0.004 | p = 0.006 | p = 0.008 | p = 0.01 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 | Z | 219 | plain | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3 | Z | 219 | correlated | 6 | 6 | 6 | 6 | 6 | 2 | 1 | 0 | 0 |
| 3 | X | 221 | plain | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3 | X | 221 | correlated | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 6 | 6 |
| 5 | Z | 1,677 | plain | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 5 | Z | 1,677 | correlated | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 5 | X | 1,679 | plain | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 5 | X | 1,679 | correlated | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 7 | Z | 6,023 | plain | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 7 | Z | 6,023 | correlated | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 7 | X | 6,025 | plain | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 7 | X | 6,025 | correlated | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

**Part 2b (DERIVED): pairs of faults that fool a decoder, CIRCUIT noise, distance 5, 5 rounds.**

| Basis | p | Decoder | Faults | Pairs | Failing pairs | Probability that exactly such a pair happens |
|---|---|---|---|---|---|---|
| Z | 0.001 | plain | 1,677 | 1,405,326 | 0 | 0.000e+00 |
| Z | 0.001 | correlated | 1,677 | 1,405,326 | 1,253 | 9.362e-06 |
| Z | 0.004 | plain | 1,677 | 1,405,326 | 24 | 1.468e-07 |
| Z | 0.004 | correlated | 1,677 | 1,405,326 | 1,109 | 8.318e-06 |
| X | 0.001 | plain | 1,679 | 1,408,681 | 0 | 0.000e+00 |
| X | 0.001 | correlated | 1,679 | 1,408,681 | 1,324 | 1.001e-05 |
| X | 0.004 | plain | 1,679 | 1,408,681 | 300 | 1.467e-06 |
| X | 0.004 | correlated | 1,679 | 1,408,681 | 1,279 | 9.578e-06 |

**What this shows.**

1. **Under CIRCUIT noise at distance 3, correlated matching is the worse decoder at all
   three p.** One fault alone fools it: 6 of 219 single faults in the Z basis, 4 of 221
   in the X basis (plain: none). Their total probability at p = 0.0002 is
   7.731e-05 (Z) and 5.154e-05 (X), more than the whole failure probability of
   plain MWPM (3.152e-05 and 3.568e-05). R is 0.28 (Z) and 0.43 (X) at p = 0.0002
   and rises towards 1 as p grows (0.67 to 0.71 and 0.84 to 0.89 at p = 0.001): a part
   proportional to p against a part proportional to p².
2. The number of single faults that fool it depends on p (Z basis: 6 up to p = 0.003,
   then 2, 1, 0; X basis: 4 up to 0.006, then 6). At distances 5 and 7 no single fault
   fools either decoder.
3. **At distance 5, pairs of faults fool both decoders, the correlated one far more
   often.** Correlated: 1,109 to 1,324 of 1.4 million pairs. Plain: none at p = 0.001,
   but 24 (Z) and 300 (X) at p = 0.004. My expectation "none for plain" was wrong at
   p = 0.004. So neither decoder always corrects two faults at distance 5 with this
   noise, and which pairs fail depends on p (through the edge weights).
4. **With noise on data qubits and measurements only (DEP), correlated matching is
   better at distance 3:** it fails on 220 pairs where plain fails on 280 or 281, and
   R is between 1.10 and 1.13 (sampled: 1.11 to 1.12). No single fault fools either.
5. **In TWIN the two decoders are the same:** the same failing pairs and triples (108;
   5,162 or 5,166), and not one of 533,000,000 sampled shots on which only one of them
   failed. This is H1 at distance 3.
6. **H0 at distance 3:** the exact bounds of plain MWPM in DEP and TWIN overlap at every
   p (p = 0.0005: DEP 2.37347e-05 to 2.37588e-05, TWIN 2.37330e-05 to 2.37683e-05; p = 0.001: DEP 9.44936e-05 to 9.48711e-05, TWIN 9.44673e-05 to 9.50188e-05; p = 0.002: DEP 3.73884e-04 to 3.79671e-04, TWIN 3.73488e-04 to 3.81898e-04).
7. Exploratory question 5 (amendment 1): at distance 3 under CIRCUIT noise correlated is
   worse at every p of this run (up to 0.001). Where it stops being worse is above 0.001
   and is left to the sampled points of E10.3.

**Why one fault can fool it** (reading of three cases; HYPOTHESIS about PyMatching's
internals, not checked in its source). Example, Z basis, p = 0.001: one part of the
two-qubit noise after a CNOT fires one Z-type detector and two X-type detectors and
flips the observable. Stim lists it as three pieces (each detector to the boundary).
Plain matching explains the two X-type detectors by one edge between them, which is
cheaper and belongs to a different physical error, and the Z-type detector by its
boundary edge: correct. Correlated matching then treats that different error as having
happened and makes its partner edges among the Z-type detectors cheap; the second pass
takes those cheap edges and predicts the observable wrongly. The first pass names the
wrong culprit and the second pass trusts it.

**Caveats:** distance 3 and 5 only for the exact part; the bounds cover sets of at most
three faults (the gap to the upper bound is the chance of four or more: up to 4% at
p = 0.001); CIRCUIT is one noise model (Stim's four settings equal); the single-fault
counts are those of PyMatching 2.4.0 and of Stim 1.16.0's way of splitting linked
errors into edges, and may differ with other versions or another splitting; one kind
of logical error per basis; the two decoders share the shots, so their two series are
not independent of each other. A calculation and a simulation, not hardware.

## E10.2 Pilot: cost of both decoders, and the baseline in DEP (2026-11-13)

**Purpose.** Fix the p values of part A and the size of the main run by rules written
before the pilot (`docs/experiment_plan.md`, section 8; docstring of
`scripts/phase10_pilot.py`, commit `e10bfd1`). **No failure count of the correlated
decoder was recorded** (its predictions were only timed), and none of the pilot's counts
is used in an estimate.

**Run:** git commit `cbee8eee242b263e900918bcb5a5424700ff635c` (clean tree; the commit of E10.1's results, same
code), versions as E10.1, 10 workers, seed 20261113 for the cost samples (Sinter: none),
34.2 s. Files: `results/phase10_pilot.csv`, `.json`. One run.

Cost, CIRCUIT noise, Z basis, 100,000 shots each, all ten points running at once
(core-seconds per million shots):

| Distance | p | Sampling | Plain decoding | Correlated decoding | All three | Correlated / plain decoding |
|---|---|---|---|---|---|---|
| 3 | 0.004 | 0.2 | 0.3 | 0.9 | 1.3 | 3.3 |
| 3 | 0.008 | 0.4 | 0.6 | 1.6 | 2.6 | 2.5 |
| 5 | 0.004 | 1.2 | 2.4 | 6.8 | 10.4 | 2.8 |
| 5 | 0.008 | 1.9 | 5.5 | 14.1 | 21.4 | 2.6 |
| 7 | 0.004 | 3.2 | 8.1 | 19.8 | 31.0 | 2.4 |
| 7 | 0.008 | 6.4 | 19.0 | 45.7 | 71.0 | 2.4 |
| 9 | 0.004 | 7.1 | 17.2 | 43.9 | 68.1 | 2.6 |
| 9 | 0.008 | 9.9 | 44.1 | 99.2 | 153.2 | 2.2 |
| 11 | 0.004 | 10.4 | 30.6 | 76.1 | 117.1 | 2.5 |
| 11 | 0.008 | 13.7 | 86.2 | 198.2 | 298.1 | 2.3 |

Baseline in DEP: failures of plain MWPM in 100,000 shots, Z basis, per shot of d rounds
(SIMULATED, Sinter, no seed):

| p | d = 3 | 5 | 7 |
|---|---|---|---|
| 0.005 | 222 | 33 | 3 |
| 0.0075 | 457 | 100 | 18 |
| 0.01 | 901 | 270 | 52 |
| 0.015 | 1,820 | 784 | 280 |
| 0.02 | 3,269 | 1,783 | 882 |
| 0.025 | 4,675 | 3,217 | 2,167 |
| 0.03 | 6,555 | 5,225 | 4,138 |
| 0.035 | 8,602 | 7,876 | 6,971 |
| 0.04 | 10,546 | 10,870 | 11,089 |
| 0.05 | 14,820 | 17,437 | 20,181 |

**Rule 1.** Rough per-shot crossing of distances 3 and 5: 0.0387 (exactly one; that of 5
and 7 is 0.0393). Part A therefore uses p = 0.012, 0.015, 0.019, 0.023, 0.027, 0.031
(0.3 to 0.8 of it, two significant digits).

**Rule 2.** Estimated time of the main run: 128 minutes as planned, above the limit of 120.
First cut, "part C without distance 11": 80 minutes. So **part C runs with distances
3, 5, 7, 9, and the pair 9, 11 gets no crossing estimate for the correlated decoder.**

Correlated decoding took 2.2 to 3.3 times as long as plain decoding in this pilot (one
machine, one run; a rough number).

**Caveats:** the rough crossing has no interval (100,000 shots per point); the cost of
part A was estimated with CIRCUIT timings because DEP was not timed.

## E10.3 Plain MWPM against correlated matching on the same shots (2026-11-13)

**Questions** (`docs/experiment_plan.md`, section 1). On the same shots: (1) does
PyMatching's correlated matching fail less often than plain MWPM? (2) Does the gain
grow with the distance? (3) Is the gain caused by the link that Y errors make between
X and Z? (4) Do the crossings of Phase 9 move? R = failures of plain / failures of
correlated; above 1 means correlated is better.

**Plan and rules, fixed before the run** (plan sections 6 to 8 and amendment 1; docstring
of `scripts/phase10_compare.py`, commit `9033d74`; p values of part A and the cut of part C
come from the pilot E10.2 by its rules):

- Part A, the control: DEP and TWIN noise, Z basis, distances 3, 5, 7, rounds = distance,
  p = 0.012, 0.015, 0.019, 0.023, 0.027, 0.031, 5,000,000 shots per point and model.
- Part B, the main question: CIRCUIT noise (Phase 9's), Z and X basis, the shots table of
  the plan (p = 0.001 to 0.004, distances 3 to 11 where 1000 failures are reachable).
- Part C, the crossings: the fit points of E9.3 (p = 0.0050 to 0.0136, 44 values, 1,000,000
  shots) sampled again with E9.3's seeds, distances 3, 5, 7, 9, both bases.
  **Cut by the pilot's budget rule: distance 11**, so the pair 9, 11 has no crossing here.
  Pair crossings with Phase 9's estimator and Phase 9's windows, 2000 bootstrap redraws.
  An estimate counts only if fewer than 5% of its redraws fail; otherwise "no estimate in
  the pre-set window" and only the rough grid crossing is given.
- H0: plain MWPM fails equally often in DEP and TWIN (Fisher's exact test, limit 0.01 / 18).
  H1: in TWIN the two decoders predict the same on every shot. H2: in DEP correlated is
  better (paired exact test, limit 0.01 / 18). H3: in CIRCUIT correlated is better at
  every point (limit 0.01 / 34; amendment 1 expected this to fail at distance 3 and small
  p). H4: R grows with the distance (95% intervals of R at distance 3 and at the largest
  distance do not overlap). H5: per-shot crossings lie higher with correlated matching
  (95% bootstrap intervals do not overlap).
- Checks: plain counts of part C equal E9.3's seeded counts; the distance-3, p = 0.001
  counts of part B lie inside the exact bounds of E10.1 (limit 0.01 / 4); Sinter's own
  `pymatching-correlated` decoder at distances 5 and 7, p = 0.004 (limit 0.01 / 4).

**Run:** git commit `9033d742c02fa06736bb877b8a1f5422f1caffaa` (clean tree, read before sampling started),
Python 3.14.7, stim 1.16.0, pymatching 2.4.0, sinter 1.16.0, 10 workers, seed 20261113
(parts A and B: Stim seed = seed × 10⁷ + part × 10⁶ + 1000 × point number + piece, pieces
of 1,000,000 shots; part C: the seeds of E9.3; Sinter: none). 954,000,000 shots
through both decoders (180,000,000 + 422,000,000 + 352,000,000) and
4,000,000 through Sinter; 422 points; 4785.5 s (80 minutes;
the pilot had estimated 80). Core-seconds: part A 2,957, part B 11,276, part C 33,369.
One run. Files: `results/phase10_compare.csv` (every point: the four paired counts,
both rates with Wilson intervals, R with its interval, the paired p-value), `.json`,
`results/phase10_compare_raw.jsonl` (every piece with its seed), `figures/phase10_compare.png`.
A smoke run (0.5% of the shots, seed 1, outside the repo) only checked that the script
works. The figure was redrawn once from the saved results (commit `0526036`: tick labels
in one panel; no number changed).

**Checks: all passed.**

- Plain counts of part C equal E9.3's seeded counts at 352 of 352 points (same seeds,
  so this shows that the shots and the plain decoder are the same as in Phase 9; it is
  not a second independent sample).
- Distance 3, p = 0.001, against the exact bounds of E10.1: PASS.

| Basis | Decoder | Failures | Shots | Expected from the exact bounds of E10.1 | p-value |
|---|---|---|---|---|---|
| Z | plain | 3,805 | 5,000,000 | 3,816 to 3,959 | 0.87 |
| Z | correlated | 5,638 | 5,000,000 | 5,545 to 5,688 | 1.00 |
| X | plain | 4,420 | 5,000,000 | 4,311 to 4,455 | 1.00 |
| X | correlated | 5,101 | 5,000,000 | 4,986 to 5,130 | 1.00 |

- Sinter's own correlated decoder on fresh shots, CIRCUIT, p = 0.004: PASS by the
  pre-set rule (no p-value below 0.01 / 4 = 0.0025). The smallest is 0.0089
  (X basis, distance 7). One of four below 0.05 happens by chance with probability
  0.19, so the follow-up rule did not ask for a replication. I rechecked this
  point anyway, with more shots: E10.4.

| Basis | d | Failures, Sinter's correlated decoder | Failures, ours (part B) | Shots each | p-value |
|---|---|---|---|---|---|
| Z | 5 | 5,568 | 5,674 | 1,000,000 | 0.32 |
| Z | 7 | 2,340 | 2,282 | 1,000,000 | 0.40 |
| X | 5 | 6,169 | 6,067 | 1,000,000 | 0.36 |
| X | 7 | 2,655 | 2,467 | 1,000,000 | 8.9e-03 |

**Part A, the control (SIMULATED): DEP and TWIN noise, Z basis, 5,000,000 shots per point and model.**

| d | p | Plain fails, DEP | Plain fails, TWIN | p-value DEP = TWIN (H0) | Correlated fails, DEP | Only plain fails | Only correlated fails | R in DEP (95%) | Paired p-value (H2) | TWIN shots that differ (H1) |
|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 0.012 | 62,080 | 61,846 | 0.51 | 57,227 | 10,999 | 6,146 | 1.085 (1.080 to 1.089) | 1.1e-304 | 0 |
| 3 | 0.015 | 95,219 | 94,923 | 0.49 | 87,946 | 16,637 | 9,364 | 1.083 (1.079 to 1.086) | < 1e-300 | 0 |
| 3 | 0.019 | 146,456 | 146,083 | 0.49 | 136,276 | 24,931 | 14,751 | 1.075 (1.072 to 1.078) | < 1e-300 | 0 |
| 3 | 0.023 | 206,934 | 205,487 | 0.02 | 187,665 | 30,274 | 11,005 | 1.103 (1.100 to 1.105) | < 1e-300 | 0 |
| 3 | 0.027 | 274,007 | 274,160 | 0.83 | 250,385 | 39,171 | 15,549 | 1.094 (1.092 to 1.096) | < 1e-300 | 0 |
| 3 | 0.031 | 348,103 | 347,263 | 0.30 | 321,648 | 47,436 | 20,981 | 1.082 (1.081 to 1.084) | < 1e-300 | 0 |
| 5 | 0.012 | 20,962 | 20,986 | 0.91 | 14,347 | 8,651 | 2,036 | 1.461 (1.444 to 1.478) | < 1e-300 | 0 |
| 5 | 0.015 | 39,396 | 39,611 | 0.44 | 27,638 | 16,062 | 4,304 | 1.425 (1.413 to 1.438) | < 1e-300 | 0 |
| 5 | 0.019 | 78,282 | 77,630 | 0.10 | 56,698 | 30,793 | 9,209 | 1.381 (1.373 to 1.389) | < 1e-300 | 0 |
| 5 | 0.023 | 132,801 | 132,287 | 0.31 | 99,056 | 49,842 | 16,097 | 1.341 (1.335 to 1.347) | < 1e-300 | 0 |
| 5 | 0.027 | 203,900 | 202,684 | 0.05 | 157,458 | 73,936 | 27,494 | 1.295 (1.290 to 1.299) | < 1e-300 | 0 |
| 5 | 0.031 | 290,424 | 291,254 | 0.26 | 231,980 | 101,020 | 42,576 | 1.252 (1.248 to 1.256) | < 1e-300 | 0 |
| 7 | 0.012 | 5,885 | 5,949 | 0.56 | 2,908 | 3,536 | 559 | 2.024 (1.963 to 2.086) | < 1e-300 | 0 |
| 7 | 0.015 | 14,436 | 14,468 | 0.86 | 7,699 | 8,299 | 1,562 | 1.875 (1.841 to 1.910) | < 1e-300 | 0 |
| 7 | 0.019 | 36,955 | 36,479 | 0.08 | 21,126 | 20,568 | 4,739 | 1.749 (1.730 to 1.769) | < 1e-300 | 0 |
| 7 | 0.023 | 77,360 | 76,927 | 0.27 | 46,643 | 41,618 | 10,901 | 1.659 (1.646 to 1.671) | < 1e-300 | 0 |
| 7 | 0.027 | 141,813 | 141,071 | 0.16 | 90,741 | 73,955 | 22,883 | 1.563 (1.554 to 1.571) | < 1e-300 | 0 |
| 7 | 0.031 | 233,352 | 232,773 | 0.39 | 158,203 | 117,210 | 42,061 | 1.475 (1.469 to 1.481) | < 1e-300 | 0 |

**Part B, the main question (SIMULATED): CIRCUIT noise, rounds = distance.**

| Basis | p | d | Shots | Plain fails | Correlated fails | Both fail | Only plain | Only correlated | R (95%) | Paired p-value | H3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Z | 0.001 | 3 | 5,000,000 | 3,805 | 5,638 | 2,821 | 984 | 2,817 | 0.675 (0.658 to 0.693) | 3.0e-202 | contradicted |
| Z | 0.001 | 5 | 30,000,000 | 3,866 | 3,105 | 1,688 | 2,178 | 1,417 | 1.245 (1.204 to 1.288) | 4.4e-37 | supported |
| Z | 0.001 | 7 | 100,000,000 | 1,802 | 827 | 446 | 1,356 | 381 | 2.179 (2.038 to 2.330) | 6.0e-128 | supported |
| Z | 0.002 | 3 | 2,000,000 | 6,080 | 6,877 | 4,600 | 1,480 | 2,277 | 0.884 (0.868 to 0.901) | 7.7e-39 | contradicted |
| Z | 0.002 | 5 | 5,000,000 | 5,119 | 3,695 | 2,361 | 2,758 | 1,334 | 1.385 (1.346 to 1.426) | 6.6e-112 | supported |
| Z | 0.002 | 7 | 10,000,000 | 2,813 | 1,290 | 761 | 2,052 | 529 | 2.181 (2.070 to 2.298) | 1.9e-210 | supported |
| Z | 0.002 | 9 | 30,000,000 | 2,126 | 667 | 372 | 1,754 | 295 | 3.187 (2.959 to 3.434) | 4.9e-252 | supported |
| Z | 0.003 | 3 | 1,000,000 | 6,628 | 7,134 | 5,158 | 1,470 | 1,976 | 0.929 (0.914 to 0.945) | 6.8e-18 | contradicted |
| Z | 0.003 | 5 | 2,000,000 | 6,629 | 4,882 | 3,294 | 3,335 | 1,588 | 1.358 (1.325 to 1.391) | 1.2e-139 | supported |
| Z | 0.003 | 7 | 3,000,000 | 4,239 | 2,174 | 1,336 | 2,903 | 838 | 1.950 (1.874 to 2.028) | 5.2e-264 | supported |
| Z | 0.003 | 9 | 5,000,000 | 2,771 | 941 | 545 | 2,226 | 396 | 2.945 (2.767 to 3.134) | 6.3e-308 | supported |
| Z | 0.003 | 11 | 10,000,000 | 2,009 | 491 | 271 | 1,738 | 220 | 4.092 (3.750 to 4.465) | 1.7e-292 | supported |
| Z | 0.004 | 3 | 1,000,000 | 11,248 | 10,947 | 8,884 | 2,364 | 2,063 | 1.027 (1.015 to 1.040) | 6.5e-06 | supported |
| Z | 0.004 | 5 | 1,000,000 | 7,540 | 5,674 | 3,943 | 3,597 | 1,731 | 1.329 (1.300 to 1.358) | 4.9e-147 | supported |
| Z | 0.004 | 7 | 1,000,000 | 4,250 | 2,282 | 1,442 | 2,808 | 840 | 1.862 (1.793 to 1.935) | 2.4e-245 | supported |
| Z | 0.004 | 9 | 2,000,000 | 4,509 | 1,809 | 1,114 | 3,395 | 695 | 2.493 (2.386 to 2.604) | < 1e-300 | supported |
| Z | 0.004 | 11 | 3,000,000 | 3,554 | 978 | 587 | 2,967 | 391 | 3.634 (3.419 to 3.862) | < 1e-300 | supported |
| X | 0.001 | 3 | 5,000,000 | 4,420 | 5,101 | 3,162 | 1,258 | 1,939 | 0.866 (0.847 to 0.887) | 1.5e-33 | contradicted |
| X | 0.001 | 5 | 30,000,000 | 4,267 | 3,306 | 1,800 | 2,467 | 1,506 | 1.291 (1.249 to 1.334) | 7.0e-53 | supported |
| X | 0.001 | 7 | 100,000,000 | 1,907 | 960 | 489 | 1,418 | 471 | 1.986 (1.865 to 2.116) | 7.7e-110 | supported |
| X | 0.002 | 3 | 2,000,000 | 6,687 | 6,837 | 4,878 | 1,809 | 1,959 | 0.978 (0.961 to 0.996) | 0.02 | undecided |
| X | 0.002 | 5 | 5,000,000 | 5,688 | 3,948 | 2,536 | 3,152 | 1,412 | 1.441 (1.401 to 1.482) | 8.1e-150 | supported |
| X | 0.002 | 7 | 10,000,000 | 3,283 | 1,514 | 910 | 2,373 | 604 | 2.168 (2.067 to 2.275) | 4.3e-246 | supported |
| X | 0.002 | 9 | 30,000,000 | 2,606 | 729 | 425 | 2,181 | 304 | 3.575 (3.330 to 3.837) | < 1e-300 | supported |
| X | 0.003 | 3 | 1,000,000 | 7,340 | 7,078 | 5,346 | 1,994 | 1,732 | 1.037 (1.020 to 1.054) | 1.9e-05 | supported |
| X | 0.003 | 5 | 2,000,000 | 7,540 | 5,285 | 3,629 | 3,911 | 1,656 | 1.427 (1.394 to 1.460) | 2.8e-206 | supported |
| X | 0.003 | 7 | 3,000,000 | 5,035 | 2,395 | 1,518 | 3,517 | 877 | 2.102 (2.025 to 2.182) | < 1e-300 | supported |
| X | 0.003 | 9 | 5,000,000 | 3,569 | 1,135 | 674 | 2,895 | 461 | 3.144 (2.972 to 3.327) | < 1e-300 | supported |
| X | 0.003 | 11 | 10,000,000 | 2,798 | 572 | 327 | 2,471 | 245 | 4.892 (4.512 to 5.303) | < 1e-300 | supported |
| X | 0.004 | 3 | 1,000,000 | 12,764 | 12,141 | 9,392 | 3,372 | 2,749 | 1.051 (1.038 to 1.064) | 1.8e-15 | supported |
| X | 0.004 | 5 | 1,000,000 | 8,605 | 6,067 | 4,316 | 4,289 | 1,751 | 1.418 (1.389 to 1.449) | 4.5e-241 | supported |
| X | 0.004 | 7 | 1,000,000 | 4,962 | 2,467 | 1,574 | 3,388 | 893 | 2.011 (1.939 to 2.086) | < 1e-300 | supported |
| X | 0.004 | 9 | 2,000,000 | 5,968 | 2,146 | 1,289 | 4,679 | 857 | 2.781 (2.670 to 2.897) | < 1e-300 | supported |
| X | 0.004 | 11 | 3,000,000 | 5,075 | 1,293 | 775 | 4,300 | 518 | 3.925 (3.722 to 4.139) | < 1e-300 | supported |

The same R, read across the distances:

| Basis | p | R at d = 3 | 5 | 7 | 9 | 11 |
|---|---|---|---|---|---|---|
| Z | 0.001 | 0.67 | 1.25 | 2.18 | not run | not run |
| Z | 0.002 | 0.88 | 1.39 | 2.18 | 3.19 | not run |
| Z | 0.003 | 0.93 | 1.36 | 1.95 | 2.94 | 4.09 |
| Z | 0.004 | 1.03 | 1.33 | 1.86 | 2.49 | 3.63 |
| X | 0.001 | 0.87 | 1.29 | 1.99 | not run | not run |
| X | 0.002 | 0.98 | 1.44 | 2.17 | 3.57 | not run |
| X | 0.003 | 1.04 | 1.43 | 2.10 | 3.14 | 4.89 |
| X | 0.004 | 1.05 | 1.42 | 2.01 | 2.78 | 3.92 |

H4, R at distance 3 against R at the largest distance:

| Basis | p | R at d = 3 (95%) | Largest d | R there (95%) | H4 |
|---|---|---|---|---|---|
| Z | 0.001 | 0.675 (0.658 to 0.693) | 7 | 2.18 (2.04 to 2.33) | supported |
| Z | 0.002 | 0.884 (0.868 to 0.901) | 9 | 3.19 (2.96 to 3.43) | supported |
| Z | 0.003 | 0.929 (0.914 to 0.945) | 11 | 4.09 (3.75 to 4.47) | supported |
| Z | 0.004 | 1.027 (1.015 to 1.040) | 11 | 3.63 (3.42 to 3.86) | supported |
| X | 0.001 | 0.866 (0.847 to 0.887) | 7 | 1.99 (1.87 to 2.12) | supported |
| X | 0.002 | 0.978 (0.961 to 0.996) | 9 | 3.57 (3.33 to 3.84) | supported |
| X | 0.003 | 1.037 (1.020 to 1.054) | 11 | 4.89 (4.51 to 5.30) | supported |
| X | 0.004 | 1.051 (1.038 to 1.064) | 11 | 3.92 (3.72 to 4.14) | supported |

**Part C (SIMULATED): CIRCUIT noise near Phase 9's crossings, the shots of E9.3, 1,000,000 per point.**
All 352 points are in the CSV. R at four of the 44 values of p:

| Basis | d | R at p = 0.005 | 0.008 | 0.011 | 0.0136 | Lowest lower end of a 95% interval among the 44 points |
|---|---|---|---|---|---|---|
| Z | 3 | 1.033 | 1.028 | 1.017 | 1.018 | 1.011 |
| Z | 5 | 1.285 | 1.195 | 1.125 | 1.079 | 1.075 |
| Z | 7 | 1.670 | 1.381 | 1.197 | 1.109 | 1.105 |
| Z | 9 | 2.186 | 1.583 | 1.253 | 1.114 | 1.111 |
| X | 3 | 1.053 | 1.036 | 1.033 | 1.030 | 1.023 |
| X | 5 | 1.372 | 1.233 | 1.160 | 1.107 | 1.103 |
| X | 7 | 1.784 | 1.452 | 1.243 | 1.136 | 1.132 |
| X | 9 | 2.352 | 1.685 | 1.311 | 1.141 | 1.138 |

Crossings of neighbouring distances. The plain values are those of E9.3 (difference 0
at all twelve: same counts, same estimator).

| Basis | Rate | Distances | Window (from Phase 9) | Plain: crossing (95%) | Correlated: crossing (95%) | Correlated: redraws without exactly one crossing | Correlated: rough grid crossing (no interval) | Shift | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| Z | per shot | 3 and 5 | 0.005 to 0.007 | 0.00618 (0.00612 to 0.00623) | no estimate | 2000 of 2000 | 0.0076 | - | no estimate in the pre-set window |
| Z | per shot | 5 and 7 | 0.0058 to 0.0082 | 0.00739 (0.00735 to 0.00744) | no estimate | 2000 of 2000 | 0.0086 | - | no estimate in the pre-set window |
| Z | per shot | 7 and 9 | 0.0064 to 0.0088 | 0.00762 (0.00756 to 0.00767) | no estimate | 963 of 2000 | 0.0088 | - | no estimate in the pre-set window |
| Z | per round | 3 and 5 | 0.0098 to 0.0136 | 0.01226 (0.01220 to 0.01232) | no estimate | 1887 of 2000 | none on the grid (up to 0.0136) | - | no estimate in the pre-set window |
| Z | per round | 5 and 7 | 0.0094 to 0.013 | 0.01172 (0.01167 to 0.01177) | 0.01283 (0.01276 to 0.01291) | 1 of 2000 | 0.0129 | +0.00111 | supported |
| Z | per round | 7 and 9 | 0.0088 to 0.0122 | 0.01085 (0.01080 to 0.01090) | 0.01194 (0.01188 to 0.01200) | 0 of 2000 | 0.0119 | +0.00109 | supported |
| X | per shot | 3 and 5 | 0.005 to 0.007 | 0.00617 (0.00611 to 0.00622) | no estimate | 2000 of 2000 | 0.0077 | - | no estimate in the pre-set window |
| X | per shot | 5 and 7 | 0.0058 to 0.0082 | 0.00670 (0.00665 to 0.00675) | no estimate | 1998 of 2000 | 0.0083 | - | no estimate in the pre-set window |
| X | per shot | 7 and 9 | 0.0064 to 0.0088 | 0.00705 (0.00701 to 0.00709) | 0.00840 (0.00835 to 0.00845) | 0 of 2000 | 0.0084 | +0.00135 | supported |
| X | per round | 3 and 5 | 0.0098 to 0.0136 | 0.01153 (0.01147 to 0.01158) | 0.01336 (0.01330 to 0.01344) | 0 of 2000 | 0.0134 | +0.00184 | supported |
| X | per round | 5 and 7 | 0.0094 to 0.013 | 0.01071 (0.01066 to 0.01076) | 0.01220 (0.01216 to 0.01224) | 0 of 2000 | 0.0123 | +0.00149 | supported |
| X | per round | 7 and 9 | 0.0088 to 0.0122 | 0.00987 (0.00983 to 0.00992) | 0.01121 (0.01117 to 0.01125) | 0 of 2000 | 0.0112 | +0.00134 | supported |

**Verdicts by the pre-set rules.**

- **H0: holds.** 0 of 18 points disagree; smallest p-value 0.021; 1 below 0.05 where
  0.9 are expected by chance.
- **H1: holds.** The two decoders gave different predictions on 0 of 90,000,000 TWIN
  shots (E10.1 found none either). Zero differences in a sample is not a proof; the
  exact statement is the unit test over all 65,536 syndromes at distance 3 with 2 rounds.
- **H2: supported at 18 of 18 points**, contradicted at 0, undecided at 0.
  R from 1.075 to 2.024.
- **H3: supported at 29, contradicted at 4, undecided at 1 of 34 points.** So H3 as
  written ("at every point") is **false**. All 26 points at distances 5 to 11 are
  "supported" (R from 1.25 to 4.89). The exceptions are all at distance 3:
  Z basis p = 0.001: R = 0.675, contradicted; Z basis p = 0.002: R = 0.884, contradicted; Z basis p = 0.003: R = 0.929, contradicted; Z basis p = 0.004: R = 1.027, supported; X basis p = 0.001: R = 0.866, contradicted; X basis p = 0.002: R = 0.978, undecided; X basis p = 0.003: R = 1.037, supported; X basis p = 0.004: R = 1.051, supported.
  Amendment 1 had predicted this from the single faults found by the unit tests.
- **H4: supported at 8 of 8** (basis, p) combinations.
- **H5: supported at 1 of 6 pairs; at the other 5 there is no estimate in the pre-set window.**
  The windows were Phase 9's, fixed around the crossings of the *plain* decoder. With
  the correlated decoder the curves cross above the upper end of the window at 5 of
  the 6 pairs (rough grid crossings), so the estimator found nothing inside. The one
  estimate that the rule accepts: X basis, distances 7 and 9, plain 0.00705, correlated
  0.00840 (95% interval 0.00835 to 0.00845).

**Answers to the four questions.**

1. *Does correlated matching fail less often?* SIMULATED. **From distance 5 on, yes, at
   every point we ran** (CIRCUIT: 26 of 26 points; DEP: 18 of 18). **At distance 3 under
   CIRCUIT noise, no:** it fails more often at small p and only slightly less often at
   the larger p (R = 1.027 to 1.051 where it is better). The reason at distance 3 is
   exact (E10.1, DERIVED): single faults fool the correlated decoder and not the plain one.
2. *Does the gain grow with the distance?* SIMULATED. **Yes, in the range we ran**
   (distances 3 to 11; H4 at 8 of 8). At p = 0.003 each step of 2 in the distance
   multiplies R by about 1.4 to 1.6 (Z basis: 1.46, 1.44, 1.51, 1.39; X basis: 1.38, 1.47, 1.50, 1.56). At p = 0.003 and
   distance 11 plain MWPM fails 4.1 (Z) to 4.9 (X) times as often as correlated matching. I have no derivation for this
   growth, and nothing here says how it continues beyond distance 11.
3. *Is the gain caused by the X-Z link?* **For noise on the data qubits: yes**, by the rule
   written in the plan (H0, H1 and H2 all hold): with the link removed and the same
   rates, plain MWPM fails equally often and the two decoders did not differ on a single
   shot. SIMULATED at distances 3 to 7; exact at distance 3 for up to three faults (E10.1, DERIVED). **For
   CIRCUIT noise this is only suggested**: no twin model without the link exists there
   (plan, section 10), and E10.1 shows that under gate noise the same mechanism can also
   mislead the decoder.
4. *Do the crossings move?* SIMULATED. **To higher p wherever something could be
   measured**, but by the pre-set rule H5 is supported at only 1 of 6 pairs. Per shot: supported at 1 of 6 pairs; at the other 5 the
   crossing left the window. Rough grid crossings of the correlated decoder (a
   description, no interval): Z basis 0.0076, 0.0086, 0.0088; X basis 0.0077, 0.0083, 0.0084
   for the pairs 3, 5 / 5, 7 / 7, 9. They are 0.0012 to 0.0017 above the rough crossings of
   plain. Per round (described in the plan, not part of H5): higher at 5 of 6 pairs, by
   0.0011 to 0.0018; no estimate at 1 (Z basis, distances 3 and 5: the two curves do not
   cross anywhere on the grid, which ends at 0.0136).
   **The crossings of the correlated decoder still move with the distance** (per shot
   upward, per round downward, as for plain in E9.3). So nothing here is a threshold
   estimate, and "correlated matching raises the threshold by x" is NOT a result of this run.

**Exploratory question 5 (amendment 1): below which p is correlated matching worse at distance 3?**
Z basis: worse at p = 0.001, 0.002 and 0.003, better at 0.004, so the change-over lies
between 0.003 and 0.004. X basis: worse at 0.001, undecided at 0.002, better at 0.003 and
0.004, so it lies between 0.001 and 0.003. In part C (p from 0.005 to 0.0136) R at
distance 3 stays between 1.015 and 1.059.
How this fits the exact counts of E10.1 (DERIVED): a failure from one fault has a
probability proportional to p, a failure from two faults proportional to p². At small
p the single faults that fool only the correlated decoder dominate, so it loses; at
larger p its gain on sets of two and more faults outweighs them. Single faults that
fool the correlated decoder at distance 3, Z basis: 6 at p = 0.0002, 6 at p = 0.0005, 6 at p = 0.001, 6 at p = 0.002, 6 at p = 0.003, 2 at p = 0.004, 1 at p = 0.006, 0 at p = 0.008, 0 at p = 0.01.
X basis: 4 at p = 0.0002, 4 at p = 0.0005, 4 at p = 0.001, 4 at p = 0.002, 4 at p = 0.003, 4 at p = 0.004, 4 at p = 0.006, 6 at p = 0.008, 6 at p = 0.01.
No interval is given for the change-over: only four values of p were run.

**Seen, but not asked beforehand (exploratory).**

- In DEP and near the crossings in CIRCUIT, R falls as p rises (figure, right and lower
  left panels). The gain is largest where failures are rarest.
- In DEP at distance 3, R is not smooth in p: 1.0747 at p = 0.019 and 1.1027 at p = 0.023, far
  outside the intervals. Looked at in E10.4.
- At distances 9 and 11, R is larger in the X basis than in the Z basis at 5 of 5 points
  (for example 4.89 against 4.09 at distance 11, p = 0.003); the two 95% intervals are
  apart at 2 of them. UNVERIFIED whether this is a real difference and why; Stim builds
  the two kinds of checks differently (Phase 7).

**Reproduced, and new to this repo.**

- Reproduced: the plain failure counts of E9.3 (352 of 352, same seeds) and its twelve
  pair crossings; the exact bounds of E10.1 at distance 3; that correlated matching
  "is more accurate" (PyMatching's documentation) holds here from distance 5 on.
- New to this repo, **not claimed new to the field**: the sizes of the gain on paired
  shots; the control with TWIN noise; the exception at distance 3 with its single faults;
  the shift of the crossings. I have not checked the literature for any of these numbers
  (UNVERIFIED whether they are published).

**Caveats.**

- One run, one seed; no replication. Intervals are statistical only.
- Distances up to 11, rounds = distance, one family of noise models, one kind of logical
  error per basis. DEP and TWIN were run in the Z basis only and up to distance 7.
- The smallest count of correlated failures in part B is 491 (Z basis, distance 11,
  p = 0.003); no point has fewer than 1000 plain failures (0 marked).
- The interval of R uses a large-sample formula (tested on synthetic data in
  `tests/test_correlated.py`). Paired p-values below 1e-300 are printed as "< 1e-300".
- Part C uses the same shots as E9.3, so its plain counts are not independent of Phase 9.
  The bootstrap intervals were checked on synthetic data for the plain estimator in E9.4;
  that check was not repeated for the correlated decoder.
- H5 could not be decided at 5 of 6 pairs because the windows were fixed for the plain
  decoder. Measuring the correlated crossings properly needs new windows from a new
  pilot; that was not done (it would be a new experiment, not a repair of this one).
- Correlated matching is PyMatching's two-pass method used as a black box, version 2.4.0.
  It took 2.2 to 3.3 times as long as plain decoding in the pilot.
- Found afterwards (E10.4, E10.5): the sample at X basis, distance 7, p = 0.004 came out
  low for both decoders, by about three standard deviations. Its R is hardly affected.
  Part B's plain counts as a whole agree with Phase 9's independent samples (E10.5).
- A simulation of a mathematical model, not a hardware measurement.

## E10.4 Follow-up to E10.3: one comparison with Sinter, and the step at distance 3 (2026-11-13)

**Status: post hoc and exploratory.** Written after the results of E10.3 were seen. It
was not in the plan and it changes no verdict of E10.3. The rules below were fixed in
the docstring of `scripts/phase10_followup.py` (commit `435d354`) before the script ran.

**Run:** git commit `435d354733de83e6f15f2c9b5c7818c550993cdf` (clean tree), versions as E10.3,
10 workers, seed 20261113 (part 1: Stim seed = seed × 10⁷ + 4 × 10⁶ + piece number;
Sinter: none; part 2: no sampling), 10,000,000 shots, 179.6 s (exact part 128.4 s).
One run. Files: `results/phase10_followup.csv`, `.json`. A smoke run (1% of the shots, sets
of at most 3 faults, seed 1, outside the repo) had already shown part 2's counts for
up to three faults: they are calculations and do not depend on a seed. The rule had
been written before that.

**Part 1. Is our correlated decoder Sinter's?** In E10.3 one of the four comparisons
had a p-value of 0.0089 (X basis, distance 7, p = 0.004). Rule: 5,000,000 new shots
each way; Fisher's exact test; below 0.01 = "disagree".

| | Failures of the correlated decoder | Shots |
|---|---|---|
| Sinter, `pymatching-correlated`, fresh shots | 13,333 | 5,000,000 |
| Our pipeline, new seeds | 13,335 | 5,000,000 |

p-value 0.995: **agree** (SIMULATED). On our shots plain MWPM failed 26,006
times; both failed on 8,605, only plain on 17,401, only correlated on 4,730;
R = 1.950 (1.920 to 1.981). The statement of E10.3 stands: our correlated decoder behaves
like Sinter's. What was odd in E10.3 was our own sample at this point, not Sinter's: see E10.5.

**Part 2. Why is R not smooth in p at distance 3 under DEP noise?** HYPOTHESIS written
before the run: the decoders' choices on some sets of faults change in steps as p
changes, so the step between p = 0.019 and 0.023 belongs to the decoder and not to the
sampling. Exact check (DERIVED, no sampling): DEP, distance 3, 3 rounds, Z basis, 76
faults, every set of at most 5 of them (76 sets of 1, 2,850 sets of 2, 70,300 sets of 3, 1,282,975 sets of 4, 18,474,840 sets of 5).
Rule: "reproduced by exact counting" if L rises by at least 0.014 from p = 0.019 to 0.023.

| Decoder | p | Failing sets of 1 | Failing sets of 2 | Failing sets of 3 | Failing sets of 4 | Failing sets of 5 | Exact bounds on the failure rate | Sampled rate in E10.3 | p-value of the sampled count |
|---|---|---|---|---|---|---|---|---|---|
| plain | 0.012 | 0 | 280 | 16,064 | 437,302 | 7,711,970 | 0.01240 to 0.01247 | 0.01242 | 1.00 |
| plain | 0.015 | 0 | 280 | 16,064 | 437,302 | 7,711,970 | 0.01883 to 0.01904 | 0.01904 | 0.93 |
| plain | 0.019 | 0 | 280 | 16,064 | 437,302 | 7,711,970 | 0.02896 to 0.02969 | 0.02929 | 1.00 |
| plain | 0.023 | 0 | 280 | 16,064 | 437,302 | 7,711,970 | 0.04051 to 0.04244 | 0.04139 | 1.00 |
| plain | 0.027 | 0 | 280 | 16,064 | 437,302 | 7,711,970 | 0.05303 to 0.05726 | 0.05480 | 1.00 |
| plain | 0.031 | 0 | 280 | 16,064 | 437,302 | 7,711,970 | 0.06605 to 0.07418 | 0.06962 | 1.00 |
| correlated | 0.012 | 0 | 220 | 13,918 | 405,988 | 7,463,163 | 0.01141 to 0.01147 | 0.01145 | 1.00 |
| correlated | 0.015 | 0 | 220 | 13,914 | 405,816 | 7,459,937 | 0.01740 to 0.01761 | 0.01759 | 1.00 |
| correlated | 0.019 | 0 | 220 | 13,914 | 405,816 | 7,459,937 | 0.02696 to 0.02769 | 0.02726 | 1.00 |
| correlated | 0.023 | 0 | 216 | 13,806 | 403,525 | 7,428,755 | 0.03666 to 0.03858 | 0.03753 | 1.00 |
| correlated | 0.027 | 0 | 216 | 13,806 | 403,525 | 7,428,755 | 0.04837 to 0.05259 | 0.05008 | 1.00 |
| correlated | 0.031 | 0 | 216 | 13,808 | 403,570 | 7,429,103 | 0.06068 to 0.06880 | 0.06433 | 1.00 |

| p | L = lower bound of plain / lower bound of correlated (indication) | Exact range of R | R sampled in E10.3 (95%) |
|---|---|---|---|
| 0.012 | 1.0876 | 1.0816 to 1.0932 | 1.0848 (1.0801 to 1.0895) |
| 0.015 | 1.0821 | 1.0691 to 1.0942 | 1.0827 (1.0790 to 1.0864) |
| 0.019 | 1.0741 | 1.0458 to 1.1012 | 1.0747 (1.0717 to 1.0777) |
| 0.023 | 1.1052 | 1.0500 to 1.1577 | 1.1027 (1.1005 to 1.1049) |
| 0.027 | 1.0964 | 1.0083 to 1.1838 | 1.0943 (1.0924 to 1.0963) |
| 0.031 | 1.0886 | 0.9601 to 1.2225 | 1.0822 (1.0806 to 1.0839) |

- **Verdict by the rule: reproduced by exact counting.** L rises by 0.031 between p = 0.019 and
  0.023; the sampled R rose by 0.028.
- What changes (DERIVED): plain MWPM fails on the same sets of faults at all six p.
  The correlated decoder fails on the same sets at p = 0.015 and 0.019, and on fewer
  from p = 0.023 on: 4 pairs fewer (220 to 216), 108 triples fewer, 2,291 sets of four fewer.
  Somewhere between p = 0.019 and 0.023 it starts to decode those sets correctly.
  (Its counts also change, by much less, between p = 0.012 and 0.015 and between p = 0.027 and 0.031.)
- All 12 sampled counts of E10.3 lie inside these exact bounds (PASS, smallest p-value 0.93).
- Limits: L is an indication, not a bound. The exact ranges of R at the two p
  (1.046 to 1.101 and 1.050 to 1.158) overlap, because sets of six and more faults are
  not counted, so the step in R itself is shown by the sample and explained in kind,
  not proved exactly. Why the choices switch at this p is a HYPOTHESIS: the prices of
  the edges depend on p, and where two answers cost almost the same a small change in p
  can swap them. I did not look inside PyMatching.

**What to remember.** At a small distance a matching decoder's answers on particular
sets of faults can switch as p changes. A curve of R against p can therefore have real
steps. A step is not by itself a sign of a bug or of too few shots.

## E10.5 Cross-check: part B of E10.3 against Phase 9's independent samples (2026-11-13)

**Status: post hoc and exploratory; no new sampling.** Rules in the docstring of
`scripts/phase10_crosscheck.py` (commit `6e430f6`), fixed before the comparison was made.

**Why.** E10.4 sampled the point X basis, distance 7, p = 0.004 again with other seeds
and got clearly more failures per shot than E10.3 had, for both decoders:

| Decoder | E10.3 | E10.4 | p-value |
|---|---|---|---|
| plain | 4,962 in 1,000,000 | 26,006 in 5,000,000 | 2.2e-03 |
| correlated | 2,467 in 1,000,000 | 13,335 in 5,000,000 | 3.4e-04 |

(Check B. The two rows are the same shots, so they are one surprise, not two; and the
point was looked at because it had already stood out.) Either that sample of E10.3 was
unlucky, or something is wrong with part B. The plan had no independent check of the
plain counts of part B. Phase 9 has one: E9.3 sampled all these points with Sinter,
10,000,000 shots each.

**Rule (check A).** Fisher's exact test at each of the 34 points; a point disagrees below
0.01 / 34 = 0.00029; PASS = none. If the number of p-values below 0.05 were itself
improbable (chance below 1%), part B would have to be replicated with seed + 1.

**Run:** git commit `6e430f6a7629f39bf954bb2f06312145defc70d2` (clean tree), 0.04 s, no
sampling. Files: `results/phase10_crosscheck.csv`, `.json`.

| Basis | d | p | Plain failures in E9.3 (Sinter, 10,000,000 shots) | Plain failures in E10.3 | Shots in E10.3 | Rate, E9.3 | Rate, E10.3 | p-value |
|---|---|---|---|---|---|---|---|---|
| Z | 3 | 0.001 | 7,730 | 3,805 | 5,000,000 | 7.7300e-04 | 7.6100e-04 | 0.44 |
| Z | 5 | 0.001 | 1,322 | 3,866 | 30,000,000 | 1.3220e-04 | 1.2887e-04 | 0.42 |
| Z | 7 | 0.001 | 170 | 1,802 | 100,000,000 | 1.7000e-05 | 1.8020e-05 | 0.51 |
| Z | 3 | 0.002 | 30,124 | 6,080 | 2,000,000 | 3.0124e-03 | 3.0400e-03 | 0.52 |
| Z | 5 | 0.002 | 10,234 | 5,119 | 5,000,000 | 1.0234e-03 | 1.0238e-03 | 0.99 |
| Z | 7 | 0.002 | 2,781 | 2,813 | 10,000,000 | 2.7810e-04 | 2.8130e-04 | 0.68 |
| Z | 9 | 0.002 | 704 | 2,126 | 30,000,000 | 7.0400e-05 | 7.0867e-05 | 0.90 |
| Z | 3 | 0.003 | 65,295 | 6,628 | 1,000,000 | 6.5295e-03 | 6.6280e-03 | 0.24 |
| Z | 5 | 0.003 | 33,139 | 6,629 | 2,000,000 | 3.3139e-03 | 3.3145e-03 | 0.99 |
| Z | 7 | 0.003 | 14,112 | 4,239 | 3,000,000 | 1.4112e-03 | 1.4130e-03 | 0.94 |
| Z | 9 | 0.003 | 5,459 | 2,771 | 5,000,000 | 5.4590e-04 | 5.5420e-04 | 0.52 |
| Z | 11 | 0.003 | 2,071 | 2,009 | 10,000,000 | 2.0710e-04 | 2.0090e-04 | 0.34 |
| Z | 3 | 0.004 | 113,632 | 11,248 | 1,000,000 | 1.1363e-02 | 1.1248e-02 | 0.30 |
| Z | 5 | 0.004 | 75,776 | 7,540 | 1,000,000 | 7.5776e-03 | 7.5400e-03 | 0.69 |
| Z | 7 | 0.004 | 43,090 | 4,250 | 1,000,000 | 4.3090e-03 | 4.2500e-03 | 0.40 |
| Z | 9 | 0.004 | 23,144 | 4,509 | 2,000,000 | 2.3144e-03 | 2.2545e-03 | 0.11 |
| Z | 11 | 0.004 | 11,892 | 3,554 | 3,000,000 | 1.1892e-03 | 1.1847e-03 | 0.85 |
| X | 3 | 0.001 | 8,574 | 4,420 | 5,000,000 | 8.5740e-04 | 8.8400e-04 | 0.10 |
| X | 5 | 0.001 | 1,432 | 4,267 | 30,000,000 | 1.4320e-04 | 1.4223e-04 | 0.83 |
| X | 7 | 0.001 | 179 | 1,907 | 100,000,000 | 1.7900e-05 | 1.9070e-05 | 0.45 |
| X | 3 | 0.002 | 33,690 | 6,687 | 2,000,000 | 3.3690e-03 | 3.3435e-03 | 0.57 |
| X | 5 | 0.002 | 11,364 | 5,688 | 5,000,000 | 1.1364e-03 | 1.1376e-03 | 0.95 |
| X | 7 | 0.002 | 3,475 | 3,283 | 10,000,000 | 3.4750e-04 | 3.2830e-04 | 0.02 |
| X | 9 | 0.002 | 843 | 2,606 | 30,000,000 | 8.4300e-05 | 8.6867e-05 | 0.46 |
| X | 3 | 0.003 | 73,998 | 7,340 | 1,000,000 | 7.3998e-03 | 7.3400e-03 | 0.51 |
| X | 5 | 0.003 | 37,532 | 7,540 | 2,000,000 | 3.7532e-03 | 3.7700e-03 | 0.72 |
| X | 7 | 0.003 | 16,911 | 5,035 | 3,000,000 | 1.6911e-03 | 1.6783e-03 | 0.64 |
| X | 9 | 0.003 | 6,937 | 3,569 | 5,000,000 | 6.9370e-04 | 7.1380e-04 | 0.17 |
| X | 11 | 0.003 | 2,802 | 2,798 | 10,000,000 | 2.8020e-04 | 2.7980e-04 | 0.97 |
| X | 3 | 0.004 | 127,202 | 12,764 | 1,000,000 | 1.2720e-02 | 1.2764e-02 | 0.71 |
| X | 5 | 0.004 | 85,745 | 8,605 | 1,000,000 | 8.5745e-03 | 8.6050e-03 | 0.75 |
| X | 7 | 0.004 | 51,891 | 4,962 | 1,000,000 | 5.1891e-03 | 4.9620e-03 | 2.5e-03 |
| X | 9 | 0.004 | 30,168 | 5,968 | 2,000,000 | 3.0168e-03 | 2.9840e-03 | 0.45 |
| X | 11 | 0.004 | 16,639 | 5,075 | 3,000,000 | 1.6639e-03 | 1.6917e-03 | 0.30 |

**Result: PASS.** 0 of 34 points disagree. 2 p-values are below 0.05 where 1.7 are
expected by chance (chance of at least that many: 0.51), so no replication is required.
The smallest p-value, 0.0025, is at the point that started this. With 34 points the
smallest p-value is that small or smaller in about 8% of runs.

**Reading.** That one sample of E10.3 (1,000,000 shots, one seed) came out low: 4,962
plain failures where E9.3's rate predicts about 5,189 and E10.4's about 5,201
(about 3.2 standard deviations low). It is the kind of miss that happens among 34
points, and nothing else in part B looks wrong. It also explains the p-value of 0.0089 in E10.3's comparison with Sinter: our
count was low, Sinter's was not high. **R is hardly affected**, because both decoders
saw the same shots and both counts are low together: R = 2.011 (1.939 to 2.086) in
E10.3 and 1.950 (1.920 to 1.981) in E10.4; the intervals overlap. No number of E10.3 is
replaced: its table stands as sampled, and this entry says which point to read with care.

**Caveats:** post hoc; only the plain counts could be checked this way (Phase 9 has no
correlated counts); the Phase 9 samples have no seed and cannot be redrawn shot for shot.
