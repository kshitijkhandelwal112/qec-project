"""Tools for threshold experiments on the surface code (Phase 9).

A threshold experiment samples the memory circuit for several distances d and
noise strengths p, decodes every shot, and looks for the p below which a larger
code fails less often. This module has four parts:

    per shot / per round   convert between the failure rate of a whole shot of
                           r rounds and the rate per round (per_round_rate, ...)
    sampling               sweep_tasks + collect run the sweep with Sinter (which
                           takes no seed); seeded_sweep does the same with our own
                           Stim + PyMatching pipeline and fixed seeds
    crossing estimates     pair_crossing: where the fitted curves of two distances
                           cross; scaling_fit: one curve for all distances,
                           rate = a + b x + c x^2 with x = (p - p_th) d^(1/nu)
    uncertainty            bootstrap: redraw every count as Binomial(shots,
                           count / shots), repeat the estimate, take percentiles

Everything here estimates where curves of FINITE size cross. Whether that is
"the threshold" depends on how far the crossings still move with d.
"""

import json
import math
import multiprocessing
import time
from pathlib import Path

import numpy as np
import sinter
from numpy.polynomial import Polynomial
from scipy import optimize

from qec import decoders, surface

_EDGE = 1e-12        # relative slack so that a p equal to a window end counts as inside


# ---------------------------------------------------------------- per shot, per round

def _plain(value):
    return float(value) if np.ndim(value) == 0 else value


def per_shot_rate(round_rate, rounds):
    """Chance that an odd number of `rounds` independent rounds flip, each with chance `round_rate`.

    (1 - (1 - 2e)^r) / 2, written with log1p and expm1 so that tiny rates stay accurate.
    """
    with np.errstate(divide="ignore"):
        return _plain(-np.expm1(rounds * np.log1p(-2 * np.asarray(round_rate, dtype=float))) / 2)


def per_round_rate(shot_rate, rounds):
    """The per-round flip chance that gives `shot_rate` after `rounds` independent rounds.

    (1 - (1 - 2s)^(1/r)) / 2. It treats every round alike, which the first and
    last round of a memory experiment are not: a convention, not a measurement.
    """
    shot_rate = np.asarray(shot_rate, dtype=float)
    if ((shot_rate < 0) | (shot_rate > 0.5)).any():
        raise ValueError("a per-shot rate must lie between 0 and 0.5 to be converted")
    with np.errstate(divide="ignore"):
        return _plain(-np.expm1(np.log1p(-2 * shot_rate) / rounds) / 2)


def per_round_sigma(shot_rate, shot_sigma, rounds):
    """Standard error of per_round_rate: the slope (1 - 2s)^(1/r - 1) / r times the error of s."""
    shot_rate = np.asarray(shot_rate, dtype=float)
    return _plain((1 - 2 * shot_rate) ** (1 / np.asarray(rounds, dtype=float) - 1) / rounds * shot_sigma)


def binomial_sigma(count, shots):
    """Standard error sqrt(r (1 - r) / shots) of the rate r = count / shots."""
    rate = np.asarray(count, dtype=float) / shots
    return _plain(np.sqrt(rate * (1 - rate) / shots))


# ---------------------------------------------------------------- sampling

def task(circuit, max_shots=None, decoder="pymatching", **metadata):
    """A Sinter task: decode `circuit` with PyMatching built from the same error list as decoders.stim_matching.

    decoder="pymatching-correlated" asks for Sinter's own route to correlated matching (Phase 10).
    """
    return sinter.Task(circuit=circuit, decoder=decoder,
                       detector_error_model=circuit.detector_error_model(decompose_errors=True),
                       json_metadata=metadata, collection_options=sinter.CollectionOptions(max_shots=max_shots))


def sweep_tasks(distances, p_values, bases=("z", "x"), max_shots=None):
    """One task per (basis, distance, p): Stim's memory circuit with rounds = distance and every noise setting = p."""
    return [task(surface.memory_circuit(distance, distance, basis=basis, p=p), max_shots=max_shots,
                 basis=basis, distance=distance, rounds=distance, p=p)
            for basis in bases for distance in distances for p in p_values]


def collect(tasks, num_workers, max_shots=None, resume_path=None, print_progress=False):
    """Run tasks with Sinter. Returns one row per task, sorted by (basis, distance, p).

    Sinter draws its random seeds from the operating system: a run cannot be
    repeated shot for shot. With `resume_path` it saves its counts to that file
    as it goes and continues from the file when called again.
    """
    collected = sinter.collect(num_workers=num_workers, tasks=tasks, max_shots=max_shots,
                               save_resume_filepath=resume_path, print_progress=print_progress)
    rows = [{**stat.json_metadata, "decoder": stat.decoder, "shots": stat.shots, "count": stat.errors,
             "discards": stat.discards, "seconds": stat.seconds} for stat in collected]
    return sorted(rows, key=lambda row: (row["basis"], row["distance"], row["p"]))


def batch_size(num_detectors):
    """Shots per batch for the seeded sampler: at most 250,000, and at most 5e7 detector values in memory."""
    return min(250_000, max(1, 50_000_000 // max(1, num_detectors)))


def _seeded_row(point):
    basis, distance, rounds, p, shots, stim_seed = point
    started = time.time()
    circuit = surface.memory_circuit(distance, rounds, basis=basis, p=p)
    count = decoders.count_stim_failures(circuit, shots, stim_seed, batch_size=batch_size(circuit.num_detectors))
    return {"basis": basis, "distance": distance, "rounds": rounds, "p": p, "shots": shots, "stim_seed": stim_seed,
            "count": count, "seconds": time.time() - started}


def _paired_row(point):
    model, basis, distance, rounds, p, shots, stim_seed = point
    started = time.time()
    circuit = surface.noise_model_circuit(model, distance, rounds, basis, p)
    counts = decoders.count_paired_failures(circuit, shots, stim_seed, batch_size=batch_size(circuit.num_detectors))
    return {"model": model, "basis": basis, "distance": distance, "rounds": rounds, "p": p, "stim_seed": stim_seed,
            **counts, "seconds": time.time() - started}


def _paired_point_of(row):
    return (row["model"], row["basis"], row["distance"], row["rounds"], row["p"], row["shots"], row["stim_seed"])


def paired_sweep(points, num_workers, checkpoint_path=None):
    """Plain and correlated matching on the same shots (decoders.count_paired_failures), Phase 10.

    Points are (model, basis, distance, rounds, p, shots, stim_seed) with a model of
    surface.NOISE_MODELS. For the model "circuit" the shots, and so the "plain"
    counts, are those of seeded_sweep with the same seeds. Checkpoints as in seeded_sweep.
    """
    return _sweep(points, _paired_row, _paired_point_of, num_workers, checkpoint_path)


def seeded_sweep(points, num_workers, checkpoint_path=None):
    """Our own pipeline (decoders.count_stim_failures) on points (basis, distance, rounds, p, shots, stim_seed).

    Repeatable: the same seeds give the same counts (same machine, Stim version and batch size).
    With `checkpoint_path` every finished point is added to that file (one JSON
    object per line), and points already in the file are not sampled again.
    """
    return _sweep(points, _seeded_row, _point_of, num_workers, checkpoint_path)


def _sweep(points, row_of, point_of, num_workers, checkpoint_path):
    points = [tuple(point) for point in points]
    done = {}
    if checkpoint_path is not None and Path(checkpoint_path).exists():
        for line in Path(checkpoint_path).read_text().splitlines():
            row = json.loads(line)
            done[point_of(row)] = row
    todo = [point for point in points if point not in done]

    def finished(row):
        done[point_of(row)] = row
        if checkpoint_path is not None:
            with open(checkpoint_path, "a") as handle:
                handle.write(json.dumps(row) + "\n")

    if num_workers <= 1 or len(todo) <= 1:
        for point in todo:
            finished(row_of(point))
    else:
        with multiprocessing.get_context("spawn").Pool(min(num_workers, len(todo))) as pool:
            for row in pool.imap_unordered(row_of, todo, chunksize=1):
                finished(row)
    return [done[point] for point in points]


def _point_of(row):
    return (row["basis"], row["distance"], row["rounds"], row["p"], row["shots"], row["stim_seed"])


# ---------------------------------------------------------------- crossing of two curves

def _inside(p, window):
    return (p >= window[0] * (1 - _EDGE)) & (p <= window[1] * (1 + _EDGE))


def fit_log_curve(p, rate, sigma, window, degree=2):
    """Weighted least-squares polynomial for log(rate) as a function of log(p), from the points inside the window.

    Returns a numpy Polynomial f with rate = exp(f(log p)). The error of log(rate) is sigma / rate.
    """
    p, rate, sigma = (np.asarray(values, dtype=float) for values in (p, rate, sigma))
    inside = _inside(p, window)
    if inside.sum() <= degree:
        raise ValueError("too few points inside the window for this degree")
    if (rate[inside] <= 0).any():
        raise ValueError("a point inside the window has no failures, so its logarithm does not exist")
    return Polynomial.fit(np.log(p[inside]), np.log(rate[inside]), degree, w=rate[inside] / sigma[inside],
                          domain=[math.log(window[0]), math.log(window[1])])


def curve_crossing(first, second, window, grid=2001):
    """The p inside the window where two fitted curves are equal; nan unless there is exactly one such p."""
    x = np.linspace(math.log(window[0]), math.log(window[1]), grid)

    def above(at):
        return first(at) - second(at) >= 0

    side = above(x)
    changes = np.nonzero(side[:-1] != side[1:])[0]
    if len(changes) != 1:
        return math.nan
    low, high = x[changes[0]], x[changes[0] + 1]
    for _ in range(60):
        middle = (low + high) / 2
        if above(middle) == side[changes[0]]:
            low = middle
        else:
            high = middle
    return math.exp((low + high) / 2)


def pair_crossing(first, second, window, degree=2):
    """Where two measured curves cross. Each curve is (p, rate, sigma); only points inside the window are used."""
    return curve_crossing(fit_log_curve(*first, window=window, degree=degree),
                          fit_log_curve(*second, window=window, degree=degree), window)


def grid_crossings(p, first, second):
    """Rough crossings of two measured curves on the same grid of p values (used for a first look).

    Wherever log(second / first) changes sign between neighbouring grid points,
    a straight line in log(p) gives the crossing. Points without failures are skipped.
    """
    p, first, second = (np.asarray(values, dtype=float) for values in (p, first, second))
    usable = (first > 0) & (second > 0)
    x, ratio = np.log(p[usable]), np.log(second[usable] / first[usable])
    crossings = []
    for i in range(len(x) - 1):
        if ratio[i] * ratio[i + 1] < 0:
            crossings.append(math.exp(x[i] - ratio[i] * (x[i + 1] - x[i]) / (ratio[i + 1] - ratio[i])))
    return crossings


# ---------------------------------------------------------------- one curve for all distances

def scaling_curve(parameters, distance, p):
    """a + b x + c x^2 with x = (p - p_th) * distance^(1 / nu); parameters = (p_th, nu, a, b, c)."""
    p_th, nu, a, b, c = parameters
    x = (np.asarray(p, dtype=float) - p_th) * np.asarray(distance, dtype=float) ** (1 / nu)
    return _plain(a + b * x + c * x * x)


def scaling_fit(distance, p, rate, sigma, start=None):
    """Weighted least-squares fit of scaling_curve to all points at once.

    Returns p_th, nu, a, b, c, "parameters" (the five as a tuple), chi2 (the sum
    of squared misfits in standard errors), dof (points minus 5) and "converged".
    Without `start` the search begins at the middle p and nu = 1.
    """
    distance, p, rate, sigma = (np.asarray(values, dtype=float) for values in (distance, p, rate, sigma))

    def misfit(values):                                   # values = (p_th, 1 / nu, a, b, c)
        x = (p - values[0]) * distance ** values[1]
        return (values[2] + values[3] * x + values[4] * x * x - rate) / sigma

    if start is None:
        p_th = float(np.mean(np.unique(p)))
        x = (p - p_th) * distance
        design = np.stack([np.ones_like(x), x, x * x], axis=1) / sigma[:, None]
        first = [p_th, 1.0, *np.linalg.lstsq(design, rate / sigma, rcond=None)[0]]
    else:
        first = [start[0], 1 / start[1], *start[2:]]
    solution = optimize.least_squares(misfit, first, method="lm", x_scale="jac", xtol=1e-14, ftol=1e-14, gtol=1e-14)
    p_th, inverse_nu, a, b, c = (float(value) for value in solution.x)
    converged = bool(solution.status > 0 and np.isfinite(solution.x).all() and inverse_nu > 0)
    nu = 1 / inverse_nu if inverse_nu != 0 else math.inf
    return {"p_th": p_th, "nu": nu, "a": a, "b": b, "c": c, "parameters": (p_th, nu, a, b, c),
            "chi2": float(np.sum(solution.fun**2)), "dof": int(rate.size - 5), "converged": converged}


# ---------------------------------------------------------------- bootstrap

def bootstrap_counts(count, shots, repeats, rng):
    """`repeats` redraws of every count: Binomial(shots, count / shots). Shape (repeats, number of points)."""
    count, shots = np.asarray(count), np.asarray(shots)
    return rng.binomial(shots, count / shots, size=(repeats, count.size))


def bootstrap(estimator, count, shots, repeats, rng):
    """estimator(redrawn counts) for every redraw. The estimator returns a list of numbers; shape (repeats, len)."""
    return np.array([estimator(redrawn) for redrawn in bootstrap_counts(count, shots, repeats, rng)], dtype=float)


def percentile_interval(values, confidence=0.95):
    """The middle `confidence` share of the values (nan entries are left out)."""
    values = np.asarray(values, dtype=float)
    values = values[~np.isnan(values)]
    if values.size == 0:
        return math.nan, math.nan
    low, high = np.quantile(values, [(1 - confidence) / 2, (1 + confidence) / 2])
    return float(low), float(high)


def bootstrap_estimates(distance, rounds, p, count, shots, window, per_round=False, repeats=2000, rng=None,
                        degree=2, parts=("scaling", "pairs")):
    """Every crossing estimate for one data set, with bootstrap uncertainty.

    Uses the points with p inside the window. Estimates:
        scaling_p_th, scaling_nu, scaling_chi2_per_dof   scaling_fit over all distances
        crossing_<d1>_<d2>                               pair_crossing for neighbouring distances
    With per_round=True the per-shot rates are first converted with per_round_rate.
    Each entry has "value" (from the data), "low" and "high" (95% percentile
    interval of the redraws), "sd" (their standard deviation) and "failed" (how
    many redraws gave no answer). An estimate that does not exist is nan.
    `parts` can leave out one of the two kinds ("scaling", "pairs").
    """
    if not set(parts) <= {"scaling", "pairs"}:
        raise ValueError('parts can contain "scaling" and "pairs"')
    rng = np.random.default_rng() if rng is None else rng
    distance, rounds, p, count, shots = (np.asarray(values) for values in (distance, rounds, p, count, shots))
    inside = _inside(p, window)
    distance, rounds, p, count, shots = (values[inside] for values in (distance, rounds, p, count, shots))
    sizes = sorted(set(distance.tolist()))
    pairs = list(zip(sizes, sizes[1:])) if "pairs" in parts else []
    scaling_names = ["scaling_p_th", "scaling_nu", "scaling_chi2_per_dof"] if "scaling" in parts else []
    names = scaling_names + [f"crossing_{a}_{b}" for a, b in pairs]

    def estimate(redrawn, start=None, keep=None):
        try:
            rate, sigma = redrawn / shots, binomial_sigma(redrawn, shots)
            if per_round:
                rate, sigma = per_round_rate(rate, rounds), per_round_sigma(rate, sigma, rounds)
            if (sigma <= 0).any():
                raise ValueError("a point has no failures (or nothing but failures)")
        except ValueError:
            return [math.nan] * len(names)
        values = [math.nan] * len(scaling_names)
        try:
            if scaling_names:
                with np.errstate(all="ignore"):
                    fit = scaling_fit(distance, p, rate, sigma, start)
                if fit["converged"]:
                    values = [fit["p_th"], fit["nu"], fit["chi2"] / fit["dof"]]
                    if keep is not None:
                        keep.append(fit["parameters"])
        except (ValueError, FloatingPointError, np.linalg.LinAlgError):
            pass
        for a, b in pairs:
            try:
                values.append(pair_crossing((p[distance == a], rate[distance == a], sigma[distance == a]),
                                            (p[distance == b], rate[distance == b], sigma[distance == b]),
                                            window, degree))
            except ValueError:
                values.append(math.nan)
        return values

    found = []
    values = estimate(count, keep=found)
    start = found[0] if found else None
    redraws = bootstrap(lambda redrawn: estimate(redrawn, start), count, shots, repeats, rng)
    result = {}
    for column, name in enumerate(names):
        finite = redraws[:, column][~np.isnan(redraws[:, column])]
        low, high = percentile_interval(finite)
        result[name] = {"value": values[column], "low": low, "high": high,
                        "sd": float(finite.std(ddof=1)) if finite.size > 1 else math.nan,
                        "failed": int(repeats - finite.size)}
    return result
