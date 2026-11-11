"""Run metadata for results files: when a result was made, from which code, with
which library versions (honesty rule 5 in PLAN.md)."""

import platform
import subprocess
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
# Files that decide what a simulation computes. Results and docs are not included.
CODE_PATHS = ("src", "scripts", "pyproject.toml")
DEFAULT_LIBRARIES = ("numpy", "scipy", "matplotlib", "stim", "pymatching", "sinter")


def _git(*args):
    try:
        result = subprocess.run(
            ["git", *args], cwd=REPO_ROOT, capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return None
    return result.stdout.strip()


def git_commit():
    """Full hash of the current commit, or None outside a git checkout."""
    return _git("rev-parse", "HEAD")


def git_is_dirty():
    """True if the code differs from the current commit (uncommitted changes)."""
    status = _git("status", "--porcelain", "--", *CODE_PATHS)
    return None if status is None else status != ""


def library_versions(names=DEFAULT_LIBRARIES):
    """Installed version of each named package, or None if it is not installed."""
    versions = {}
    for name in names:
        try:
            versions[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            versions[name] = None
    return versions


def run_metadata(**extra):
    """Dictionary to store next to every result. Pass seed, shots, etc. as keywords."""
    info = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "git_commit": git_commit(),
        "git_dirty": git_is_dirty(),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "versions": library_versions(),
    }
    info.update(extra)
    return info
