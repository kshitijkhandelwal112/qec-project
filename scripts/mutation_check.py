"""Do the tests have teeth? Plant one deliberate bug at a time and see if pytest notices.

Each "mutation" below changes one line of the library in a temporary copy (the real
files are never touched) and runs the tests. CAUGHT means at least one test failed,
which is what we want. MISSED means the tests cannot see that bug.

This is a spot check with a handful of hand-picked bugs, not proof that the tests
catch every possible mistake.

Usage:  python scripts/mutation_check.py
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

# (description, file in src/qec, exact text to replace, replacement, test files to run)
PHASE2_TESTS = ["tests/test_gates.py", "tests/test_statevector.py", "tests/test_pauli.py"]
MUTATIONS = [
    ("apply_gate: forget to move the axes back", "statevector.py",
     "    psi = np.moveaxis(psi, list(range(k)), targets)\n", "", PHASE2_TESTS),
    ("sample_bitstrings: reversed qubit order", "statevector.py",
     "shifts = np.arange(n - 1, -1, -1)", "shifts = np.arange(n)", PHASE2_TESTS),
    ("project: forget to renormalise", "statevector.py",
     "psi.reshape(-1) / np.sqrt(probability)", "psi.reshape(-1)", PHASE2_TESTS),
    ("T gate: wrong angle", "statevector.py",
     "np.exp(1j * np.pi / 4)", "np.exp(1j * np.pi / 8)", PHASE2_TESTS),
    ("Pauli product: wrong sign for XY", "pauli.py",
     '("X", "Y"): (1, "Z")', '("X", "Y"): (3, "Z")', PHASE2_TESTS),
    ("paulis_commute: parity inverted", "pauli.py",
     "return clashes % 2 == 0", "return clashes % 2 == 1", PHASE2_TESTS),
]


def main():
    missed = 0
    with tempfile.TemporaryDirectory() as tmp:
        for description, filename, old, new, tests in MUTATIONS:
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
            result = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *tests],
                                    cwd=copy, env=env, capture_output=True, text=True)
            verdict = "CAUGHT" if result.returncode != 0 else "MISSED"
            missed += verdict == "MISSED"
            print(f"{verdict} | {description} | {result.stdout.strip().splitlines()[-1]}")
    print(f"{len(MUTATIONS) - missed} of {len(MUTATIONS)} planted bugs were caught")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
