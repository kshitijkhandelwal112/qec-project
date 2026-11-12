"""Phase 9 tests: threshold experiments (library: src/qec/threshold.py).

A threshold experiment runs the surface-code memory circuit for several
distances d and noise strengths p, decodes every shot, and asks: below which p
does a larger code fail less often? The answer is read off where the curves for
different d cross. Nothing in this file runs the real sweep; it tests the tools.

Verification plan (written before the implementation existed)
-------------------------------------------------------------
A. Per shot and per round. If each of r rounds flips the stored bit with
   probability e, independently, the bit is wrong at the end when an odd number
   of rounds flipped it. The average of (-1)^flips is (1 - 2e)^r, so
       per-shot rate s = (1 - (1 - 2e)^r) / 2,   e = (1 - (1 - 2s)^(1/r)) / 2.
   By hand: e = 0.1 gives s = 0.18 for r = 2 and 0.244 for r = 3 (3 * 0.1 * 0.81
   + 0.001). Checked against a listing of all 2^r outcomes and against
   sinter.shot_error_rate_to_piece_error_rate. s = 0.1, r = 2: (1 - sqrt(0.8))/2.
B. Crossing of two curves. Each curve is fitted as a polynomial for log(rate)
   in log(p) inside a window; the crossing is where the two fits are equal.
   - A power law is a straight line in log-log, so two exact power laws
     0.05 (p/0.007)^2 and 0.05 (p/0.007)^3 must give 0.007.
   - No crossing, or two crossings, inside the window: no answer (nan).
   - A real case with a known answer: the exact code-capacity curves of Phase 8
     for d = 3 and d = 5 (bit flips, minimum weight) cross at p = 0.0925. The
     exact crossing is found here by bisection; the fit must land within 5e-4.
C. Bootstrap. A point with k failures in n shots is redrawn as Binomial(n, k/n).
   The spread of the redrawn rate must be sqrt(p(1-p)/n). A 95% interval built
   this way for a crossing must contain the true crossing in roughly 95% of
   repeated synthetic experiments (tested: at least 51 of 60).
D. Scaling fit. Model: rate = a + b x + c x^2 with x = (p - p_th) d^(1/nu).
   Hand value: p_th = 0.006, nu = 0.5, a = 0.1, b = 2, c = 100, d = 4,
   p = 0.007: x = 0.001 * 16 = 0.016, rate = 0.1 + 0.032 + 0.0256 = 0.1576.
   Exact data from the model must give the parameters back, starting from an
   automatic guess that is not the truth. Noisy data: within 4 bootstrap
   standard deviations, and chi-square near the number of degrees of freedom.
E. Sinter. It has no seed argument (its source never mentions one), so these
   tests draw fresh samples every time and use a very loose rule (p-value
   above 1e-9) that only a real fault would break.
   - the tasks are Stim's memory circuits with rounds = d and carry the same
     error list that decoders.stim_matching uses;
   - a noiseless circuit gives 0 failures and exactly max_shots shots;
   - at code capacity (d = 3, one round) the exact rate of Phase 8 is found,
     and the wrong formula is rejected;
   - with a checkpoint file a second call adds no shots.
"""

import itertools
import math

import numpy as np
import pytest
import sinter

from qec import decoders, stats, surface, threshold

LOOKUP_COUNTS = [0, 0, 18, 56, 57, 69, 28, 18, 9, 1]
LOOKUP_COUNTS_D5 = [0, 0, 0, 292, 4333, 25814, 88170, 254740, 539644, 1042924, 1591492, 2240902, 2549751, 2650549,
                    2216498, 1677268, 1000051, 541931, 225960, 88930, 27316, 8317, 2008, 300, 25, 1]


# ---------------------------------------------------------------- per shot, per round

def test_per_shot_rate_hand_cases():
    assert threshold.per_shot_rate(0.1, 1) == pytest.approx(0.1)
    assert threshold.per_shot_rate(0.1, 2) == pytest.approx(0.18)
    assert threshold.per_shot_rate(0.1, 3) == pytest.approx(0.244)


@pytest.mark.parametrize("rounds", [1, 2, 3, 5, 7])
@pytest.mark.parametrize("chance", [0.0, 0.003, 0.1, 0.37, 0.5])
def test_per_shot_rate_equals_a_listing_of_every_outcome(rounds, chance):
    odd = math.fsum(chance ** sum(flips) * (1 - chance) ** (rounds - sum(flips))
                    for flips in itertools.product((0, 1), repeat=rounds) if sum(flips) % 2)
    assert threshold.per_shot_rate(chance, rounds) == pytest.approx(odd, abs=1e-15)


def test_per_round_rate_undoes_per_shot_rate():
    for rounds in (1, 3, 9):
        for chance in (1e-7, 0.004, 0.2, 0.5):
            shot = threshold.per_shot_rate(chance, rounds)
            assert threshold.per_round_rate(shot, rounds) == pytest.approx(chance, rel=1e-9)
    assert threshold.per_round_rate(0.0, 5) == 0.0
    assert threshold.per_round_rate(0.1, 2) == pytest.approx((1 - math.sqrt(0.8)) / 2)


def test_per_round_rate_agrees_with_sinter():
    for shot, rounds in ((0.1, 2), (0.03, 7), (0.4, 5)):
        theirs = sinter.shot_error_rate_to_piece_error_rate(shot, pieces=rounds)
        assert threshold.per_round_rate(shot, rounds) == pytest.approx(theirs, rel=1e-12)


def test_per_round_rate_rejects_impossible_rates():
    for bad in (0.6, -0.1):
        with pytest.raises(ValueError):
            threshold.per_round_rate(bad, 3)


def test_per_round_rate_works_on_arrays():
    rates = np.array([0.01, 0.05, 0.2])
    per_round = threshold.per_round_rate(rates, np.array([5, 5, 5]))
    assert per_round.shape == (3,)
    assert (np.diff(per_round) > 0).all() and (per_round < rates).all()


def test_per_round_sigma_is_the_slope_times_sigma():
    shot, rounds, step = 0.08, 5, 1e-6
    slope = (threshold.per_round_rate(shot + step, rounds) - threshold.per_round_rate(shot - step, rounds)) / (2 * step)
    assert threshold.per_round_sigma(shot, 0.002, rounds) == pytest.approx(slope * 0.002, rel=1e-6)
    assert threshold.per_round_sigma(shot, 0.002, 1) == pytest.approx(0.002)


def test_binomial_sigma_hand_case():
    assert threshold.binomial_sigma(50, 200) == pytest.approx(math.sqrt(0.25 * 0.75 / 200))
    assert threshold.binomial_sigma(np.array([50, 0]), np.array([200, 10])) == pytest.approx([0.030618621784789725, 0])


# ---------------------------------------------------------------- curves and crossings

def power(p, exponent, at=0.007):
    return 0.05 * (p / at) ** exponent


def curve(p, rate):
    return p, rate, 0.01 * rate


def test_fit_log_curve_recovers_a_power_law():
    p = np.linspace(0.005, 0.009, 9)
    fitted = threshold.fit_log_curve(p, 3 * p**2, 0.03 * p**2, window=(0.005, 0.009))
    for point in (0.005, 0.0061, 0.0087):
        assert math.exp(fitted(math.log(point))) == pytest.approx(3 * point**2, rel=1e-10)
        assert fitted.deriv()(math.log(point)) == pytest.approx(2, abs=1e-8)     # the slope in log-log


def test_fit_log_curve_uses_only_the_window_and_the_weights():
    p = np.array([0.004, 0.006, 0.007, 0.008, 0.010])
    rate = np.array([9.0, 0.02, 0.03, 0.04, 9.0])                # absurd values outside the window
    inside = threshold.fit_log_curve(p, rate, 0.01 * rate, window=(0.006, 0.008), degree=1)
    alone = threshold.fit_log_curve(p[1:4], rate[1:4], 0.01 * rate[1:4], window=(0.006, 0.008), degree=1)
    assert inside(math.log(0.007)) == pytest.approx(alone(math.log(0.007)), rel=1e-12)
    # A point with a huge error bar hardly pulls the line: the other two decide it.
    loose = threshold.fit_log_curve(p[1:4], rate[1:4], np.array([2e-4, 30.0, 4e-4]), window=(0.006, 0.008), degree=1)
    through_the_ends = math.log(0.02) + (math.log(0.04) - math.log(0.02)) * math.log(7 / 6) / math.log(8 / 6)
    assert loose(math.log(0.007)) == pytest.approx(through_the_ends, abs=1e-6)


def test_fit_log_curve_refuses_a_point_without_failures():
    p = np.linspace(0.006, 0.008, 5)
    with pytest.raises(ValueError):
        threshold.fit_log_curve(p, np.array([0.01, 0.0, 0.02, 0.03, 0.04]), np.full(5, 1e-3), window=(0.006, 0.008))


def test_two_power_laws_cross_where_they_should():
    p = np.linspace(0.006, 0.008, 9)
    crossing = threshold.pair_crossing(curve(p, power(p, 2)), curve(p, power(p, 3)), window=(0.006, 0.008))
    assert crossing == pytest.approx(0.007, rel=1e-9)
    # The grids need not be the same, and the order of the two curves does not matter.
    q = np.linspace(0.0062, 0.0079, 6)
    crossing = threshold.pair_crossing(curve(q, power(q, 3, at=0.0071)), curve(p, power(p, 2, at=0.0071)),
                                       window=(0.006, 0.008), degree=1)
    assert crossing == pytest.approx(0.0071, rel=1e-9)


def test_no_crossing_or_two_crossings_give_no_answer():
    p = np.linspace(0.006, 0.008, 9)
    window = (0.006, 0.008)
    assert math.isnan(threshold.pair_crossing(curve(p, power(p, 2)), curve(p, 2 * power(p, 2)), window=window))
    # Crossing at 0.0095, outside the window:
    assert math.isnan(threshold.pair_crossing(curve(p, power(p, 2, at=0.0095)), curve(p, power(p, 3, at=0.0095)),
                                              window=window))
    # log(second / first) = 200 (u^2 - 0.01) with u = log(p / 0.007): zero at u = -0.1 and u = +0.1, both inside.
    u = np.log(p / 0.007)
    assert math.isnan(threshold.pair_crossing(curve(p, power(p, 2)), curve(p, power(p, 2) * np.exp(200 * (u**2 - 0.01))),
                                              window=window))


def test_crossing_of_the_exact_code_capacity_curves_of_phase_8():
    def exact(counts, p):
        return decoders.rate_from_counts(counts, p, 1 - p)

    low, high = 0.05, 0.15
    assert exact(LOOKUP_COUNTS_D5, low) < exact(LOOKUP_COUNTS, low)       # the larger code is better here
    assert exact(LOOKUP_COUNTS_D5, high) > exact(LOOKUP_COUNTS, high)     # and worse here
    for _ in range(60):
        middle = (low + high) / 2
        if exact(LOOKUP_COUNTS_D5, middle) < exact(LOOKUP_COUNTS, middle):
            low = middle
        else:
            high = middle
    exact_crossing = (low + high) / 2
    assert exact_crossing == pytest.approx(0.0925, abs=6e-5)              # the value recorded in Phase 8
    p = np.linspace(0.07, 0.12, 11)
    three = np.array([exact(LOOKUP_COUNTS, x) for x in p])
    five = np.array([exact(LOOKUP_COUNTS_D5, x) for x in p])
    fitted = threshold.pair_crossing(curve(p, three), curve(p, five), window=(0.07, 0.12))
    assert fitted == pytest.approx(exact_crossing, abs=5e-4)


def test_grid_crossings_between_neighbouring_grid_points():
    # For a first look (the pilot run): where does the ratio of two measured curves pass 1,
    # by a straight line in log-log between neighbouring grid points? Exact for power laws.
    p = np.array([0.005, 0.006, 0.007, 0.008, 0.009])
    assert threshold.grid_crossings(p, power(p, 2, at=0.0073), power(p, 3, at=0.0073)) == pytest.approx([0.0073])
    assert threshold.grid_crossings(p, power(p, 2), 2 * power(p, 2)) == []
    wavy = power(p, 2) * np.array([1.25, 0.8, 0.8, 1.25, 1.25])        # below, then above again: two crossings
    twice = threshold.grid_crossings(p, power(p, 2), wavy)
    assert len(twice) == 2 and 0.005 < twice[0] < 0.006 and 0.007 < twice[1] < 0.008
    # log(1.25) = -log(0.8), so the straight line passes zero exactly halfway in log p.
    assert twice[0] == pytest.approx(math.sqrt(0.005 * 0.006))
    assert twice[1] == pytest.approx(math.sqrt(0.007 * 0.008))
    assert threshold.grid_crossings(p, np.array([0.0, 1, 1, 1, 1]), power(p, 2)) == []    # no failures: skipped


# ---------------------------------------------------------------- bootstrap

def test_bootstrap_counts_shape_limits_and_reproducibility():
    count, shots = np.array([0, 50, 200]), np.array([100, 100, 200])
    draws = threshold.bootstrap_counts(count, shots, 500, np.random.default_rng(1))
    assert draws.shape == (500, 3)
    assert (draws[:, 0] == 0).all() and (draws[:, 2] == 200).all()
    assert 20 < draws[:, 1].min() and draws[:, 1].max() < 80
    assert (draws == threshold.bootstrap_counts(count, shots, 500, np.random.default_rng(1))).all()


def test_bootstrap_spread_of_a_rate_is_the_binomial_standard_error():
    rng = np.random.default_rng([20261112, 9, 1])
    draws = threshold.bootstrap_counts(np.array([300]), np.array([10_000]), 4000, rng)[:, 0]
    assert (draws / 10_000).std() == pytest.approx(threshold.binomial_sigma(300, 10_000), rel=0.05)
    assert draws.mean() == pytest.approx(300, abs=1.1)                    # 4 standard errors of the mean


def test_bootstrap_applies_the_estimator_to_every_redraw():
    count, shots = np.array([10, 40]), np.array([100, 100])
    values = threshold.bootstrap(lambda redrawn: [redrawn[0] + redrawn[1], 7.0], count, shots, 50,
                                 np.random.default_rng(3))
    draws = threshold.bootstrap_counts(count, shots, 50, np.random.default_rng(3))
    assert values.shape == (50, 2)
    assert (values[:, 0] == draws.sum(axis=1)).all() and (values[:, 1] == 7.0).all()


def test_percentile_interval():
    assert threshold.percentile_interval(np.arange(1001)) == pytest.approx((25, 975))
    assert threshold.percentile_interval(np.arange(1001), confidence=0.5) == pytest.approx((250, 750))
    assert threshold.percentile_interval(np.append(np.arange(1001.0), np.nan)) == pytest.approx((25, 975))
    assert all(math.isnan(end) for end in threshold.percentile_interval(np.array([np.nan, np.nan])))


def test_bootstrap_interval_of_a_crossing_covers_the_truth_about_as_often_as_it_says():
    rng = np.random.default_rng([20261112, 9, 2])
    p = np.linspace(0.006, 0.008, 9)
    shots = np.full(18, 20_000)
    truth = np.concatenate([power(p, 2), power(p, 3)])

    def crossing(count):
        rate, sigma = count / shots, threshold.binomial_sigma(count, shots)
        return [threshold.pair_crossing((p, rate[:9], sigma[:9]), (p, rate[9:], sigma[9:]), window=(0.006, 0.008))]

    covered = 0
    for _ in range(60):
        count = rng.binomial(shots, truth)
        low, high = threshold.percentile_interval(threshold.bootstrap(crossing, count, shots, 150, rng)[:, 0])
        covered += low <= 0.007 <= high
    assert covered >= 51                                                  # 95% of 60 is 57


# ---------------------------------------------------------------- scaling fit

TRUTH = (0.0067, 1.4, 0.05, 1.5, 20.0)        # p_th, nu, a, b, c


def synthetic(distances=(3, 5, 7, 9)):
    p = np.linspace(0.0055, 0.0075, 11)
    distance = np.repeat(distances, p.size)
    p = np.tile(p, len(distances))
    return distance, p, threshold.scaling_curve(TRUTH, distance, p)


def test_scaling_curve_hand_value():
    assert threshold.scaling_curve((0.006, 0.5, 0.1, 2, 100), 4, 0.007) == pytest.approx(0.1576)
    assert threshold.scaling_curve((0.006, 0.5, 0.1, 2, 100), np.array([3, 4, 9]), 0.006) == pytest.approx([0.1] * 3)


def test_scaling_fit_recovers_exact_parameters():
    distance, p, rate = synthetic()
    fit = threshold.scaling_fit(distance, p, rate, np.full(rate.size, 1e-4))
    assert [fit[name] for name in ("p_th", "nu", "a", "b", "c")] == pytest.approx(TRUTH, rel=1e-6)
    assert fit["chi2"] == pytest.approx(0, abs=1e-8)
    assert fit["dof"] == 44 - 5
    assert fit["converged"] is True


def test_scaling_fit_chi_square_counts_misfit_in_standard_errors():
    distance, p, rate = synthetic()
    sigma = np.full(rate.size, 1e-4)
    shifted = rate.copy()
    shifted[0] += 5e-4                       # one point moved by 5 standard errors
    fit = threshold.scaling_fit(distance, p, shifted, sigma)
    assert 15 < fit["chi2"] < 25             # 25 if the curve did not move; the fit absorbs a little


def test_estimates_from_noisy_synthetic_data():
    rng = np.random.default_rng([20261112, 9, 3])
    distance, p, rate = synthetic()
    shots = np.full(rate.size, 1_000_000)
    count = rng.binomial(shots, rate)
    result = threshold.bootstrap_estimates(distance, distance, p, count, shots, window=(0.0055, 0.0075),
                                           repeats=200, rng=rng)
    assert set(result) == {"scaling_p_th", "scaling_nu", "scaling_chi2_per_dof",
                           "crossing_3_5", "crossing_5_7", "crossing_7_9"}
    assert abs(result["scaling_p_th"]["value"] - 0.0067) < 4 * result["scaling_p_th"]["sd"]
    assert abs(result["scaling_nu"]["value"] - 1.4) < 4 * result["scaling_nu"]["sd"]
    assert 0.3 < result["scaling_chi2_per_dof"]["value"] < 1.8
    for name in ("crossing_3_5", "crossing_5_7", "crossing_7_9"):
        entry = result[name]
        # All four model curves pass through (p_th, a). The log-log polynomial is an approximation: allow 2e-5.
        assert abs(entry["value"] - 0.0067) < 4 * entry["sd"] + 2e-5
        assert entry["low"] < entry["value"] < entry["high"]
        assert entry["failed"] == 0
    assert result["scaling_p_th"]["sd"] < 1e-4                            # sharper than the grid spacing 2e-4


def test_estimates_per_round_use_the_converted_rates():
    # Here the PER-ROUND rates follow the model (all curves meet at 0.0067) and a shot has d rounds.
    # Per shot the larger code then has more rounds in which to fail, so its curve lies higher and the
    # per-shot curves do not meet at 0.0067 (worked out on paper: they do not meet inside the window at all).
    rng = np.random.default_rng([20261112, 9, 4])
    distance, p, round_rate = synthetic()
    shots = np.full(distance.size, 1_000_000)
    count = rng.binomial(shots, threshold.per_shot_rate(round_rate, distance))
    kwargs = dict(window=(0.0055, 0.0075), repeats=40)
    per_round = threshold.bootstrap_estimates(distance, distance, p, count, shots, per_round=True,
                                              rng=np.random.default_rng(5), **kwargs)
    per_shot = threshold.bootstrap_estimates(distance, distance, p, count, shots, rng=np.random.default_rng(5), **kwargs)
    one_round = threshold.bootstrap_estimates(distance, np.ones_like(distance), p, count, shots, per_round=True,
                                              rng=np.random.default_rng(5), **kwargs)
    assert abs(per_round["scaling_p_th"]["value"] - 0.0067) < 4 * per_round["scaling_p_th"]["sd"]
    for name in ("crossing_3_5", "crossing_5_7", "crossing_7_9"):
        assert abs(per_round[name]["value"] - 0.0067) < 4 * per_round[name]["sd"] + 2e-5
        assert math.isnan(per_shot[name]["value"]) and per_shot[name]["failed"] == 40
        assert math.isnan(per_shot[name]["low"]) and math.isnan(per_shot[name]["sd"])
        assert math.isnan(one_round[name]["value"])                      # one round per shot: nothing to convert
    assert one_round["scaling_p_th"]["value"] == pytest.approx(per_shot["scaling_p_th"]["value"], rel=1e-6, nan_ok=True)


def test_estimates_ignore_points_outside_the_window():
    # Added after the planted-bug check: a bug that kept points outside the window went unnoticed.
    distance, p, rate = synthetic()
    shots = np.full(rate.size, 1_000_000)
    count = np.random.default_rng([20261112, 9, 5]).binomial(shots, rate)
    kwargs = dict(window=(0.0055, 0.0075), repeats=10)
    alone = threshold.bootstrap_estimates(distance, distance, p, count, shots, rng=np.random.default_rng(6), **kwargs)
    far_distance, far_p = np.repeat([3, 5, 7, 9], 2), np.tile([0.004, 0.009], 4)      # absurd points far outside
    distance, p = np.concatenate([distance, far_distance]), np.concatenate([p, far_p])
    count, shots = np.concatenate([count, np.full(8, 400_000)]), np.concatenate([shots, np.full(8, 1_000_000)])
    more = threshold.bootstrap_estimates(distance, distance, p, count, shots, rng=np.random.default_rng(6), **kwargs)
    for name in alone:
        assert more[name]["value"] == pytest.approx(alone[name]["value"], rel=1e-12)
        assert more[name]["high"] == pytest.approx(alone[name]["high"], rel=1e-12)


def test_estimates_can_be_limited_to_one_kind():
    distance, p, rate = synthetic()
    shots = np.full(rate.size, 1_000_000)
    count = np.random.default_rng([20261112, 9, 6]).binomial(shots, rate)
    kwargs = dict(window=(0.0055, 0.0075), repeats=10)
    both = threshold.bootstrap_estimates(distance, distance, p, count, shots, rng=np.random.default_rng(7), **kwargs)
    pairs = threshold.bootstrap_estimates(distance, distance, p, count, shots, rng=np.random.default_rng(7),
                                          parts=("pairs",), **kwargs)
    scaling = threshold.bootstrap_estimates(distance, distance, p, count, shots, rng=np.random.default_rng(7),
                                            parts=("scaling",), **kwargs)
    assert set(pairs) == {"crossing_3_5", "crossing_5_7", "crossing_7_9"}
    assert set(scaling) == {"scaling_p_th", "scaling_nu", "scaling_chi2_per_dof"}
    for name, entry in {**pairs, **scaling}.items():
        assert entry == pytest.approx(both[name], rel=1e-12)
    with pytest.raises(ValueError):
        threshold.bootstrap_estimates(distance, distance, p, count, shots, parts=("other",), **kwargs)


# ---------------------------------------------------------------- seeded sweep (our own pipeline)

def test_seeded_sweep_equals_direct_calls_and_repeats_exactly():
    points = [("z", 3, 3, 0.01, 20_000, 11), ("x", 3, 3, 0.01, 20_000, 12), ("z", 5, 5, 0.008, 5_000, 13)]
    rows = threshold.seeded_sweep(points, num_workers=2)
    assert [(row["basis"], row["distance"], row["rounds"], row["p"], row["shots"], row["stim_seed"])
            for row in rows] == points
    for row in rows:
        circuit = surface.memory_circuit(row["distance"], row["rounds"], basis=row["basis"], p=row["p"])
        assert row["count"] == decoders.count_stim_failures(circuit, row["shots"], row["stim_seed"]) > 0
    assert [row["count"] for row in threshold.seeded_sweep(points, num_workers=1)] == [row["count"] for row in rows]


# ---------------------------------------------------------------- sinter

def test_sweep_tasks_are_stims_memory_circuits_with_rounds_equal_to_distance():
    tasks = threshold.sweep_tasks(distances=(3, 5), p_values=(0.002, 0.004, 0.006), bases=("z", "x"), max_shots=1234)
    assert len(tasks) == 2 * 3 * 2
    seen = set()
    for task in tasks:
        info = task.json_metadata
        seen.add((info["basis"], info["distance"], info["p"]))
        assert info["rounds"] == info["distance"]
        circuit = surface.memory_circuit(info["distance"], info["distance"], basis=info["basis"], p=info["p"])
        assert task.circuit == circuit
        assert task.detector_error_model == circuit.detector_error_model(decompose_errors=True)
        assert task.decoder == "pymatching"
        assert task.collection_options.max_shots == 1234
    assert len(seen) == 12


def test_sinters_default_error_list_is_the_one_we_pass():
    # Read in sinter's source: without an error list it uses approximate_disjoint_errors=True as well.
    # For these circuits that changes nothing.
    circuit = surface.memory_circuit(3, 3, p=0.004)
    assert (circuit.detector_error_model(decompose_errors=True, approximate_disjoint_errors=True)
            == circuit.detector_error_model(decompose_errors=True))


def test_collect_on_a_noiseless_circuit():
    tasks = [threshold.task(surface.memory_circuit(3, 3, basis=basis), basis=basis, distance=3, rounds=3, p=0.0)
             for basis in ("x", "z")]
    rows = threshold.collect(tasks, num_workers=1, max_shots=3000)
    assert [(row["basis"], row["distance"], row["rounds"], row["p"]) for row in rows] == [("x", 3, 3, 0.0), ("z", 3, 3, 0.0)]
    assert all(row["shots"] == 3000 and row["count"] == 0 for row in rows)
    assert all(row["decoder"] == "pymatching" for row in rows)


def test_collect_finds_the_exact_code_capacity_rate():
    p, shots = 0.06, 200_000
    q = 2 * p / 3
    exact = decoders.rate_from_counts(LOOKUP_COUNTS, q, 1 - q)
    wrong = decoders.rate_from_counts(LOOKUP_COUNTS, p, 1 - p)
    circuit = surface.memory_circuit(3, 1, basis="z", before_round_data_depolarization=p)
    row, = threshold.collect([threshold.task(circuit, basis="z", distance=3, rounds=1, p=p)], num_workers=2,
                             max_shots=shots)
    assert row["shots"] == shots
    assert stats.binomial_two_sided_p_value(row["count"], shots, exact) > 1e-9
    assert stats.binomial_two_sided_p_value(row["count"], shots, wrong) < 1e-9


def test_collect_sorts_rows_and_honours_per_task_shots():
    tasks = threshold.sweep_tasks(distances=(5, 3), p_values=(0.008, 0.004), bases=("z",), max_shots=500)
    tasks.append(threshold.task(surface.memory_circuit(3, 3, basis="x", p=0.004), max_shots=700,
                                basis="x", distance=3, rounds=3, p=0.004))
    rows = threshold.collect(tasks, num_workers=2)
    assert [(row["basis"], row["distance"], row["p"]) for row in rows] == [
        ("x", 3, 0.004), ("z", 3, 0.004), ("z", 3, 0.008), ("z", 5, 0.004), ("z", 5, 0.008)]
    assert [row["shots"] for row in rows] == [700, 500, 500, 500, 500]
    assert all(0 <= row["count"] <= row["shots"] for row in rows)


def test_collect_with_a_checkpoint_file_does_not_sample_twice(tmp_path):
    checkpoint = tmp_path / "sweep.csv"
    make = lambda: [threshold.task(surface.memory_circuit(3, 3, p=0.01), basis="z", distance=3, rounds=3, p=0.01)]
    first, = threshold.collect(make(), num_workers=1, max_shots=20_000, resume_path=checkpoint)
    assert checkpoint.exists() and first["shots"] == 20_000 and first["count"] > 0
    second, = threshold.collect(make(), num_workers=1, max_shots=20_000, resume_path=checkpoint)
    assert (second["shots"], second["count"]) == (first["shots"], first["count"])
    # Asking for more shots continues from the file instead of starting again.
    third, = threshold.collect(make(), num_workers=1, max_shots=30_000, resume_path=checkpoint)
    assert third["shots"] == 30_000 and third["count"] >= first["count"]


def test_seeded_batches_stay_small_for_large_circuits():
    # Added before the main sweep: 250,000 shots of a distance-11 circuit (1320 detectors) would need
    # 330 MB per worker. Small circuits keep the batch size the earlier runs used.
    assert threshold.batch_size(24) == 250_000
    assert threshold.batch_size(120) == 250_000
    assert threshold.batch_size(1320) == 37_878


def test_seeded_sweep_with_a_checkpoint_file_keeps_finished_points(tmp_path):
    # Added before the main sweep (which takes most of an hour): finished points are written to a
    # file as they complete and are not sampled again.
    import json
    checkpoint = tmp_path / "seeded.jsonl"
    points = [("z", 3, 3, 0.01, 20_000, 11), ("x", 3, 3, 0.01, 20_000, 12), ("z", 5, 5, 0.008, 5_000, 13)]
    first = threshold.seeded_sweep(points[:2], num_workers=2, checkpoint_path=checkpoint)
    lines = [json.loads(line) for line in checkpoint.read_text().splitlines()]
    assert sorted(line["stim_seed"] for line in lines) == [11, 12]
    # Mark the stored result of the first point, to see that it is read back and not sampled again.
    lines[[line["stim_seed"] for line in lines].index(11)]["count"] = -5
    checkpoint.write_text("".join(json.dumps(line) + "\n" for line in lines))
    second = threshold.seeded_sweep(points, num_workers=2, checkpoint_path=checkpoint)
    assert [row["stim_seed"] for row in second] == [11, 12, 13]                 # in the order asked for
    assert second[0]["count"] == -5 and second[1]["count"] == first[1]["count"]
    assert second[2]["count"] == threshold.seeded_sweep(points[2:], num_workers=1)[0]["count"]
    assert len(checkpoint.read_text().splitlines()) == 3
