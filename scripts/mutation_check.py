"""Do the tests have teeth? Plant one deliberate bug at a time and see if pytest notices.

Each "mutation" below changes one line of the library in a temporary copy (the real
files are never touched) and runs the tests. CAUGHT means at least one test failed,
which is what we want. MISSED means the tests cannot see that bug.

This is a spot check with a handful of hand-picked bugs, not proof that the tests
catch every possible mistake.

Usage:  python scripts/mutation_check.py              # every planted bug
        python scripts/mutation_check.py surface.py   # only the bugs planted in that file
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

# (description, file in src/qec, exact text to replace, replacement)
MUTATIONS = [
    # Phase 0
    ("rref: also clears the pivot row itself", "gf2.py",
     "        others = others[others != row]\n", ""),
    ("wilson_interval: wrong constant in the half-width", "stats.py",
     "z**2 / (4 * n**2)", "z**2 / (2 * n**2)"),
    ("binomial tails: stop summing far too early", "stats.py",
     "if term <= 1e-18 * total:", "if term <= 1e-3 * total:"),
    # Phase 1
    ("Hamming code: one wrong entry in the check matrix", "classical.py",
     "[0, 1, 1, 0, 0, 1, 1],", "[0, 1, 1, 0, 0, 1, 0],"),
    ("count_block_errors: compares with the received word", "classical.py",
     "(decoded != sent).any(axis=1)", "(decoded != received).any(axis=1)"),
    # Phase 2
    ("apply_gate: forget to move the axes back", "statevector.py",
     "    psi = np.moveaxis(psi, list(range(k)), targets)\n", ""),
    ("sample_bitstrings: reversed qubit order", "statevector.py",
     "shifts = np.arange(n - 1, -1, -1)", "shifts = np.arange(n)"),
    ("project: forget to renormalise", "statevector.py",
     "psi.reshape(-1) / np.sqrt(probability)", "psi.reshape(-1)"),
    ("T gate: wrong angle", "statevector.py",
     "np.exp(1j * np.pi / 4)", "np.exp(1j * np.pi / 8)"),
    ("Pauli product: wrong sign for XY", "pauli.py",
     '("X", "Y"): (1, "Z")', '("X", "Y"): (3, "Z")'),
    ("paulis_commute: parity inverted", "pauli.py",
     "return clashes % 2 == 0", "return clashes % 2 == 1"),
    # Phase 3
    ("depolarizing: p/4 per Pauli instead of p/3", "noise.py",
     "return pauli_channel(p / 3, p / 3, p / 3)", "return pauli_channel(p / 4, p / 4, p / 4)"),
    ("two_qubit_depolarizing: p/16 instead of p/15", "noise.py",
     'else p / 15) for label in labels}', 'else p / 16) for label in labels}'),
    ("has_z: treats X as a phase flip", "noise.py",
     "return ((codes == 2) | (codes == 3)).astype(np.uint8)", "return ((codes == 1) | (codes == 3)).astype(np.uint8)"),
    ("sample_codes: ignores the probabilities", "noise.py",
     ", p=probabilities / probabilities.sum())", ")"),
    ("summarise: no Bonferroni correction", "experiment.py",
     "threshold = family_alpha / len(rows)", "threshold = family_alpha"),
    ("summarise: counts certain outcomes as possible chance misses", "experiment.py",
     "random_rows = [row for row in rows if 0.0 < row[\"expected\"] < 1.0]", "random_rows = list(rows)"),
    # Phase 4
    ("label_to_xz: Y loses its phase-flip part", "pauli.py",
     'z = np.array([letter in "ZY" for letter in label], dtype=np.uint8)',
     'z = np.array([letter in "Z" for letter in label], dtype=np.uint8)'),
    ("measure_pauli: probabilities of +1 and -1 swapped", "pauli.py",
     "p_plus = (1 + float(np.vdot(state, flipped).real)) / 2", "p_plus = (1 - float(np.vdot(state, flipped).real)) / 2"),
    ("syndrome: X and Z parts of the stabilizers swapped", "codes.py",
     "return (x @ self._stab_z.T + z @ self._stab_x.T) % 2", "return (x @ self._stab_x.T + z @ self._stab_z.T) % 2"),
    ("decoder table: not the lightest error", "codes.py",
     'lightest_first = np.argsort(weight, kind="stable")', "lightest_first = np.arange(weight.size)[::-1]"),
    ("failure rule: only checks one logical operator", "codes.py",
     "for logical in self._logicals:", "for logical in self._logicals[:1]:"),
    ("Shor encoding: one Hadamard missing", "codes.py",
     "(sv.H, 0), (sv.H, 3), (sv.H, 6)]", "(sv.H, 0), (sv.H, 3)]"),
    ("ancilla circuit: a CNOT from the wrong qubit", "codes.py",
     "(sv.CNOT, [1, 4]), (sv.CNOT, [2, 4])])", "(sv.CNOT, [0, 4]), (sv.CNOT, [2, 4])])"),
    # Phase 5
    ("commutation_matrix: x and z halves not swapped", "stabilizer.py",
     "return gf2.matmul(a, _swap_halves(b).T)", "return gf2.matmul(a, b.T)"),
    ("in_group: always says yes", "stabilizer.py",
     "return gf2.rank(extended) == gf2.rank(matrix)", "return gf2.rank(extended) >= gf2.rank(matrix)"),
    ("css_check_matrix: accepts checks that anticommute", "stabilizer.py",
     "if gf2.matmul(hx, hz.T).any():", "if False:"),
    ("distance: counts stabilizers as logical operators", "stabilizer.py",
     "if not commutation_matrix(row, matrix).any() and gf2.rank(np.vstack([matrix, row])) > rank:",
     "if not commutation_matrix(row, matrix).any():"),
    ("logical_operators: remaining strings are not adjusted", "stabilizer.py",
     "candidates[i] = other ^ fix", "candidates[i] = other"),
    ("Steane encoding: a CNOT to the wrong qubit", "codes.py",
     "(1, (2, 5, 6))", "(1, (2, 4, 6))"),
    ("encode: stored qubit placed on the wrong wire", "codes.py",
     "state[1 << (self.n - 1 - self.data_qubit)] = b", "state[1 << self.data_qubit] = b"),
    # Phase 6
    ("record_distribution: probabilities not multiplied along a branch", "clifford.py",
     "record + (outcome,), probability * p_outcome))", "record + (outcome,), probability))"),
    ("failed_shots: needs both logical checks to be wrong", "stim_tools.py",
     "return (x_check | z_check).astype(bool)", "return (x_check & z_check).astype(bool)"),
    ("memory_circuit: logical X paired with Z on the reference", "stim_tools.py",
     'products.append(_product(code.logical_x) + f"*X{reference}")',
     'products.append(_product(code.logical_x) + f"*Z{reference}")'),
    ("table_logical_flips: the two answers swapped", "codes.py",
     "return tuple(_anticommutes(x, z, logical).astype(np.uint8) for logical in self._logicals)",
     "return tuple(_anticommutes(x, z, logical).astype(np.uint8) for logical in self._logicals[::-1])"),
    ("tableau CNOT: sign rule wrong", "tableau.py",
     "& (self.x[:, b] ^ self.z[:, a] ^ 1)", "& (self.x[:, b] ^ self.z[:, a])"),
    ("tableau Y gate: sign rule wrong", "tableau.py",
     "self.r ^= self.x[:, a] ^ self.z[:, a]", "self.r ^= self.x[:, a]"),
    ("tableau phase rule: Y times something has the wrong sign", "tableau.py",
     "np.where((x1 == 1) & (z1 == 1), z2 - x2,", "np.where((x1 == 1) & (z1 == 1), x2 - z2,"),
    ("tableau measurement: certain outcomes always reported as 0", "tableau.py",
     "outcome = int(self.r[scratch])", "outcome = 0"),
    ("tableau measurement: other rows not updated after a random outcome", "tableau.py",
     "if i != p and self.x[i, a]:", "if False:"),
    # Phase 7
    ("rotated_layout: X and Z squares swapped", "surface.py",
     "is_x = (i + j) % 2 == 1 ", "is_x = (i + j) % 2 == 0 "),
    ("rotated_layout: two-qubit X checks on the wrong sides", "surface.py",
     "if is_x and i in (0, d):", "if is_x and j in (0, d):"),
    ("logical_labels: logical Z on a column instead of a row", "surface.py",
     '"Z" if y == 1 else "I" for _, y in layout.data', '"Z" if x == 1 else "I" for x, _ in layout.data'),
    ("expected_counts: too many detectors", "surface.py",
     '"detectors": rounds * measure,', '"detectors": rounds * measure + measure // 2,'),
    ("circuit_counts: takes Stim's num_qubits as the number of qubits", "surface.py",
     '"qubits": len(used),', '"qubits": circuit.num_qubits,'),
    ("checks_from_circuit: control and target mixed up", "surface.py",
     "if control in measure:", "if target in measure:"),
    ("memory_circuit: p does not reach the reset noise", "surface.py",
     "settings = {name: p for name in NOISE_ARGUMENTS}", "settings = {name: p for name in NOISE_ARGUMENTS[:3]}"),
    ("noise_locations: a two-qubit error split into two single ones", "surface.py",
     "size = _NOISE_GROUP[name]", "size = 1"),
    ("fault_paulis: two-qubit depolarizing with p/16", "surface.py",
     "p / 15", "p / 16"),
    ("with_fault: the error is placed at the end of the circuit", "surface.py",
     "flat[:position].without_noise() + fault + flat[position + 1:].without_noise()",
     "flat[:position].without_noise() + flat[position + 1:].without_noise() + fault"),
    ("run_once: accepts random detectors", "surface.py",
     "if (detectors != detectors[0]).any() or (observables != observables[0]).any():", "if False:"),
    ("count_detection_events: only the last batch is counted", "surface.py",
     "counts += sampler.sample(batch).sum(axis=0)", "counts = sampler.sample(batch).sum(axis=0)"),
    ("detection_probabilities: probabilities added, no odd-number rule", "surface.py",
     "keep *= 1 - 2 * flip_chance", "keep *= 1 - flip_chance"),
    # Phase 8
    ("stabilizer_code: logical X and Z swapped", "surface.py",
     "logical_x=logical_x, logical_z=logical_z, encoding_circuit=[])",
     "logical_x=logical_z, logical_z=logical_x, encoding_circuit=[])"),
    ("syndrome_index: last check most significant", "decoders.py",
     "weights = 2 ** np.arange(self.m - 1, -1, -1, dtype=np.int64)", "weights = 2 ** np.arange(self.m, dtype=np.int64)"),
    ("surface_problems: X errors paired with the X checks", "decoders.py",
     'X errors", hz, _support(logical_z)),', 'X errors", hx, _support(logical_z)),'),
    ("code_problems: X errors paired with the logical operator made of X", "decoders.py",
     'X errors", matrix(z_type), _support(made_of_z[0])),', 'X errors", matrix(z_type), _support(made_of_x[0])),'),
    ("LookupDecoder: ties between logical classes never reported", "decoders.py",
     "self.ambiguous |= classes.all(axis=1)", "self.ambiguous |= classes.all(axis=1) & False"),
    ("MatchingDecoder: checks given to PyMatching in the wrong order", "decoders.py",
     "self._matching = pymatching.Matching(problem.checks)", "self._matching = pymatching.Matching(problem.checks[::-1])"),
    ("UnionFindDecoder: clusters grow a whole edge per step", "decoders.py",
     "growth[edge] = min(2, growth[edge] + 1)", "growth[edge] = 2"),
    ("UnionFindDecoder: peeling does not pass the defect to the parent", "decoders.py",
     "                defect[parent] = not defect.get(parent, False)\n", ""),
    ("failures: looks at the error only, ignoring the correction", "decoders.py",
     "return problem.logical_flips(left_over).astype(bool)", "return problem.logical_flips(errors).astype(bool)"),
    ("failing_counts: counts the successes", "decoders.py",
     "wrong_class = 1 - problem.logical_flips(corrections).astype(np.int64)",
     "wrong_class = problem.logical_flips(corrections).astype(np.int64)"),
    ("class_weights: weight of the upper block of qubits forgotten", "decoders.py",
     "(low_keys ^ high_key) * (n + 1) + low_weights + high_weight", "(low_keys ^ high_key) * (n + 1) + low_weights"),
    ("pauli_failures: needs both letters to fail", "decoders.py",
     "            | failures(z_problem, z_decoder, noise.has_z(codes)))",
     "            & failures(z_problem, z_decoder, noise.has_z(codes)))"),
    ("rate_from_counts: wrong power for the unaffected qubits", "decoders.py",
     "count * hit**w * miss ** (n - w)", "count * hit**w * miss**n"),
    ("break_even: bisection goes the wrong way", "decoders.py",
     "if rate(middle) < middle:", "if rate(middle) > middle:"),
    ("count_stim_failures: counts the correct predictions", "decoders.py",
     "failed += int((predict(matching, detectors, correlated) != observables)",
     "failed += int((predict(matching, detectors, correlated) == observables)"),
    # Phase 9
    ("two_sample_p_value: only the lower tail is added", "stats.py",
     "        p_value += tail(upper_edge, +1)\n", "        p_value += 0.0\n"),
    ("evaluate_bounds: the upper bound is tested against the lower one", "experiment.py",
     "stats.binomial_tail(count, shots, upper)", "stats.binomial_tail(count, shots, lower)"),
    ("summarise_comparisons: no Bonferroni correction", "experiment.py",
     "limit = family_alpha / len(rows)", "limit = family_alpha"),
    ("fault_list: flips of the observable dropped", "decoders.py",
     "                flipped[target.val] ^= 1\n", "                pass\n"),
    ("fault_number_distribution: the chance of no fault is not reduced", "decoders.py",
     "        chances *= 1 - probability\n", "        chances *= 1\n"),
    ("fault_set_terms: forgets that the other faults must not happen", "decoders.py",
     '"probability": no_fault * math.fsum(parts)', '"probability": math.fsum(parts)'),
    ("failure_bounds: upper bound equal to the lower bound", "decoders.py",
     "return lower, lower + max(0.0, more)", "return lower, lower"),
    ("per_shot_rate: factor 2 forgotten", "threshold.py",
     "rounds * np.log1p(-2 * np.asarray(round_rate, dtype=float))",
     "rounds * np.log1p(-np.asarray(round_rate, dtype=float))"),
    ("per_round_rate: simply divides by the number of rounds", "threshold.py",
     "return _plain(-np.expm1(np.log1p(-2 * shot_rate) / rounds) / 2)", "return _plain(shot_rate / rounds)"),
    ("per_round_sigma: slope without the division by rounds", "threshold.py",
     "- 1) / rounds * shot_sigma)", "- 1) * shot_sigma)"),
    ("task: the error list is not decomposed", "threshold.py",
     "detector_error_model=circuit.detector_error_model(decompose_errors=True),",
     "detector_error_model=circuit.detector_error_model(),"),
    ("sweep_tasks: always three rounds", "threshold.py",
     "task(surface.memory_circuit(distance, distance, basis=basis, p=p)",
     "task(surface.memory_circuit(distance, 3, basis=basis, p=p)"),
    ("collect: counts the shots that were decoded correctly", "threshold.py",
     '"count": stat.errors,', '"count": stat.shots - stat.errors,'),
    ("seeded_sweep: every point uses seed 0", "threshold.py",
     "count_stim_failures(circuit, shots, stim_seed, batch_size", "count_stim_failures(circuit, shots, 0, batch_size"),
    ("fit_log_curve: points outside the window are used too", "threshold.py",
     "    inside = _inside(p, window)\n    if inside.sum() <= degree:",
     "    inside = np.ones(p.size, dtype=bool)\n    if inside.sum() <= degree:"),
    ("fit_log_curve: error bars ignored", "threshold.py",
     "degree, w=rate[inside] / sigma[inside],", "degree,"),
    ("curve_crossing: several crossings accepted", "threshold.py",
     "    if len(changes) != 1:", "    if len(changes) == 0:"),
    ("scaling_curve: distance to the power nu instead of 1/nu", "threshold.py",
     "np.asarray(distance, dtype=float) ** (1 / nu)", "np.asarray(distance, dtype=float) ** nu"),
    ("scaling_fit: chi-square adds misfits without squaring", "threshold.py",
     "float(np.sum(solution.fun**2))", "float(np.sum(np.abs(solution.fun)))"),
    ("bootstrap_counts: nothing is redrawn", "threshold.py",
     "return rng.binomial(shots, count / shots, size=(repeats, count.size))", "return np.tile(count, (repeats, 1))"),
    ("percentile_interval: wrong percentiles", "threshold.py",
     "[(1 - confidence) / 2, (1 + confidence) / 2]", "[1 - confidence, confidence]"),
    ("bootstrap_estimates: the per-round conversion is skipped", "threshold.py",
     "            if per_round:\n", "            if False:\n"),
    ("bootstrap_estimates: points outside the window are kept", "threshold.py",
     "    inside = _inside(p, window)\n    distance, rounds, p, count, shots = (values[inside]",
     "    inside = np.ones(p.size, dtype=bool)\n    distance, rounds, p, count, shots = (values[inside]"),
    # Phase 10
    ("uncorrelated_twin: X part with probability p/3", "surface.py",
     'twin.append("X_ERROR", instruction.targets_copy(), 2 * p / 3)',
     'twin.append("X_ERROR", instruction.targets_copy(), p / 3)'),
    ("uncorrelated_twin: repeat blocks are copied unchanged", "surface.py",
     "instruction.repeat_count, uncorrelated_twin(instruction.body_copy())",
     "instruction.repeat_count, instruction.body_copy()"),
    ("uncorrelated_twin: two-qubit noise is let through", "surface.py",
     "        elif instruction.name in _LINKED_NOISE:\n", "        elif False:\n"),
    ("noise_model_circuit: the twin is the dep circuit", "surface.py",
     '        return uncorrelated_twin(circuit) if model == "twin" else circuit\n', "        return circuit\n"),
    ("stim_matching: the graph is never prepared for correlations", "decoders.py",
     "                                                         enable_correlations=correlated)",
     "                                                         enable_correlations=False)"),
    ("predict: the correlated option is not passed on", "decoders.py",
     "    return matching.decode_batch(detectors, enable_correlations=correlated)",
     "    return matching.decode_batch(detectors, enable_correlations=False)"),
    ("count_paired_failures: 'only plain' counts every plain failure", "decoders.py",
     "only_plain += int((plain_wrong & ~correlated_wrong).sum())", "only_plain += int(plain_wrong.sum())"),
    ("count_paired_failures: 'only correlated' counts the shared failures", "decoders.py",
     "only_correlated += int((correlated_wrong & ~plain_wrong).sum())",
     "only_correlated += int((correlated_wrong & plain_wrong).sum())"),
    ("fault_set_terms: always the plain decoder", "decoders.py",
     "    matching = stim_matching(circuit, correlated)\n    odds", "    matching = stim_matching(circuit)\n    odds"),
    ("failure_bounds: the choice of decoder is not passed on", "decoders.py",
     "fault_set_terms(circuit, max_weight, correlated=correlated))", "fault_set_terms(circuit, max_weight))"),
    ("paired_p_value: one-sided", "stats.py",
     "    return binomial_two_sided_p_value(only_first, only_first + only_second, 0.5)",
     "    return binomial_tail(only_first, only_first + only_second, 0.5)"),
    ("paired_ratio_interval: shared failures counted as noise", "stats.py",
     "math.sqrt((only_first + only_second) / (first * second))", "math.sqrt((first + second) / (first * second))"),
    ("paired_ratio_interval: ratio upside down", "stats.py",
     "    ratio = first / second\n", "    ratio = second / first\n"),
    ("paired_verdict: the direction is ignored", "experiment.py",
     '    return "supported" if only_first > only_second else "contradicted"', '    return "supported"'),
    ("paired_verdict: the limit is ignored", "experiment.py",
     ">= limit or only_first == only_second:", ">= 1.0 or only_first == only_second:"),
    ("task: the choice of Sinter decoder is ignored", "threshold.py",
     "    return sinter.Task(circuit=circuit, decoder=decoder,", '    return sinter.Task(circuit=circuit, decoder="pymatching",'),
    ("paired_sweep: every point uses seed 0", "threshold.py",
     "decoders.count_paired_failures(circuit, shots, stim_seed, batch_size=",
     "decoders.count_paired_failures(circuit, shots, 0, batch_size="),
    ("paired_sweep: always the circuit model", "threshold.py",
     "circuit = surface.noise_model_circuit(model, distance, rounds, basis, p)",
     'circuit = surface.noise_model_circuit("circuit", distance, rounds, basis, p)'),
    # Phase 11
    ("select: every step is taken whatever its tier", "reproduce.py",
     "if wanted & set(step.tiers)]", "if wanted | set(step.tiers)]"),
    ("select: the planted-bug check is always added", "reproduce.py",
     'wanted = {tier} | ({"mutation"} if mutation else set())', 'wanted = {tier} | {"mutation"}'),
    ("select: unknown step names are not noticed", "reproduce.py",
     "unknown = [name for name in only if name not in known]", "unknown = []"),
    ("command: a run writes into the committed results", "reproduce.py",
     'words += ["--results-dir", str(out_dir / "results")]', 'words += ["--results-dir", str(repo / "results")]'),
    ("command: a redraw overwrites the committed figure", "reproduce.py",
     '"--results-dir", str(repo / "results"), "--figures-dir", str(out_dir / "figures")]',
     '"--results-dir", str(repo / "results"), "--figures-dir", str(repo / "figures")]'),
    ("check_output_dir: only the folder itself is protected, not what is inside it", "reproduce.py",
     "if out_dir == protected or protected in out_dir.parents:", "if out_dir == protected:"),
    ("compare_csv: a changed count is called identical", "reproduce.py",
     'status = "differs" if real else "agrees to rounding" if rounding else "identical"', 'status = "identical"'),
    ("compare_csv: integer counts are compared with the tolerance of floats", "reproduce.py",
     'if not all("." in text or "e" in text.lower() for text in (a, b)):', "if False:"),
    ("compare_csv: the tolerance for floats is far too wide", "reproduce.py",
     "REL_TOL = 1e-6", "REL_TOL = 0.1"),
    ("judge: a real difference is accepted as well", "reproduce.py",
     'comparison["status"] not in ("identical", "agrees to rounding")', 'comparison["status"] not in ("identical", "agrees to rounding", "differs")'),
    ("stale_files: the raw-count files are left in the output folder", "reproduce.py",
     'found += sorted(results.glob(f"{step.results}.*")) + sorted(results.glob(f"{step.results}_*"))',
     'found += sorted(results.glob(f"{step.results}.*"))'),
    ("compare_csv: every column is named as changed", "reproduce.py",
     "pairs = [(row_a[i], row_b[i]) for row_a, row_b in zip(rows_a[1:], rows_b[1:]) if row_a[i] != row_b[i]]",
     "pairs = [(row_a[i], row_b[i]) for row_a, row_b in zip(rows_a[1:], rows_b[1:]) if row_a[i] == row_b[i]]"),
    ("compare_csv: timing columns are compared too", "reproduce.py",
     "if any(word in name for word in ignore)}", "if False}"),
    ("judge: an unseeded step must reproduce its counts too", "reproduce.py",
     "and step.seeded and comparison is not None", "and comparison is not None"),
    ("judge: the verdict of the new run is ignored", "reproduce.py",
     "if verdict is not None and verdict not in ACCEPTED_VERDICTS:", "if False:"),
    ("total_minutes: counts steps instead of minutes", "reproduce.py",
     "return sum(step.minutes for step in steps)", "return sum(1 for step in steps)"),
    ("format_shots: scientific notation from a thousand on", "report.py",
     "if n < 1_000_000:", "if n < 1_000:"),
    ("format_interval: the two ends are swapped", "report.py",
     'return f"{value:.{digits}f} [{low:.{digits}f}, {high:.{digits}f}]"', 'return f"{value:.{digits}f} [{high:.{digits}f}, {low:.{digits}f}]"'),
    ("markdown_table: a row of the wrong length is accepted", "report.py",
     "if len(row) != len(header):", "if False:"),
    ("milestones: the last phase asked for is dropped", "report.py",
     "if phase > max_phase:", "if phase >= max_phase:"),
    ("milestones: an INCOMPLETE status is not recognised", "report.py",
     'incomplete = "INCOMPLETE" in status.upper() or match is None', "incomplete = match is None"),
    ("milestone_summary: says nothing is incomplete whatever the log says", "report.py",
     'return text + ("" if incomplete else " No milestone is marked INCOMPLETE.")', 'return text + " No milestone is marked INCOMPLETE."'),
    ("crossings_table: per shot and per round swapped", "report.py",
     'wanted = [("z", "per_shot"), ("z", "per_round"), ("x", "per_shot"), ("x", "per_round")]',
     'wanted = [("z", "per_round"), ("z", "per_shot"), ("x", "per_shot"), ("x", "per_round")]'),
    ("ratio_table: R rounded to one digit", "report.py",
     'f"{by_distance[d]:.2f}" if d in by_distance', 'f"{by_distance[d]:.1f}" if d in by_distance'),
    ("render: a value with a placeholder inside is accepted", "report.py",
     "if PLACEHOLDER.search(str(value)):", "if False:"),
    ("placeholders: names are repeated and unsorted", "report.py",
     "return sorted(set(PLACEHOLDER.findall(template)))", "return list(PLACEHOLDER.findall(template))"),
    ("missing_paths: reports the files that exist", "report.py",
     "and not (repo / path).exists():", "and (repo / path).exists():"),
    ("missing_paths: patterns with a star are checked as files", "report.py",
     'if "*" not in path and path not in found', "if path not in found"),
    ("decoder_table: the ratio is upside down", "report.py",
     "exact[arm, top, p] / exact[arm, bottom, p]", "exact[arm, bottom, p] / exact[arm, top, p]"),
    ("overview: counts all points as disagreeing", "report.py",
     "{summary['points_that_disagree']} of {summary['points']} points disagree", "{summary['points']} of {summary['points']} points disagree"),
    ("p10_crossings_table: a missing estimate is shown as the plain one", "report.py",
     "if e[\"correlated_reported\"]:\n            correlated = format_interval(e[\"correlated_value\"]", "if True:\n            correlated = format_interval(e[\"plain_value\"]"),
]


def main():
    only = set(sys.argv[1:])
    unknown = only - {filename for _, filename, _, _ in MUTATIONS}
    if unknown:
        raise SystemExit(f"no planted bugs for {sorted(unknown)}")
    chosen = [mutation for mutation in MUTATIONS if not only or mutation[1] in only]
    missed = 0
    with tempfile.TemporaryDirectory() as tmp:
        for description, filename, old, new in chosen:
            copy = Path(tmp) / "copy"
            shutil.rmtree(copy, ignore_errors=True)
            ignore = shutil.ignore_patterns("*.egg-info", "__pycache__")
            shutil.copytree(REPO / "src", copy / "src", ignore=ignore)
            shutil.copytree(REPO / "tests", copy / "tests", ignore=ignore)
            target = copy / "src" / "qec" / filename
            text = target.read_text()
            if text.count(old) != 1:
                raise SystemExit(f"cannot plant '{description}': the line to change was not found exactly once")
            target.write_text(text.replace(old, new))

            env = dict(os.environ, PYTHONPATH=str(copy / "src"))
            probe = subprocess.run([sys.executable, "-c", "import qec; print(qec.__file__)"],
                                   cwd=copy, env=env, capture_output=True, text=True)
            if str(copy.resolve()) not in str(Path(probe.stdout.strip()).resolve()):
                raise SystemExit(f"the mutated copy was not the one imported: {probe.stdout} {probe.stderr}")
            # -x stops at the first failing test: one failure is enough to call the bug caught.
            # The module's own test file is tried first (if it exists); only if that
            # passes are all the tests run.
            command = [sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider"]
            own_tests = f"tests/test_{filename}"
            result = None
            if (copy / own_tests).exists():
                result = subprocess.run(command + [own_tests], cwd=copy, env=env, capture_output=True, text=True)
            if result is None or result.returncode == 0:
                result = subprocess.run(command + ["tests"], cwd=copy, env=env, capture_output=True, text=True)
            verdict = "CAUGHT" if result.returncode != 0 else "MISSED"
            missed += verdict == "MISSED"
            print(f"{verdict} | {description} | {result.stdout.strip().splitlines()[-1]}")
    print(f"{len(chosen) - missed} of {len(chosen)} planted bugs were caught")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
