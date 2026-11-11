"""Phase 1 tests: run metadata (library: src/qec/provenance.py).

Honesty rule 5 needs every result to carry its seed, library versions and git
commit. These tests only check that the metadata is collected and well-formed.
"""

import json
import re

import numpy as np
import pytest

from qec import provenance


def test_git_commit_is_a_full_hash():
    commit = provenance.git_commit()
    if commit is None:
        pytest.skip("not running inside a git checkout")
    assert re.fullmatch(r"[0-9a-f]{40}", commit)


def test_git_is_dirty_returns_a_boolean_or_none():
    assert provenance.git_is_dirty() in (True, False, None)


def test_library_versions():
    versions = provenance.library_versions(["numpy", "not-a-real-package-xyz"])
    assert versions["numpy"] == np.__version__
    assert versions["not-a-real-package-xyz"] is None


def test_run_metadata_has_the_required_fields_and_is_json_serialisable():
    metadata = provenance.run_metadata(seed=123, shots=10)
    for key in ("timestamp_utc", "git_commit", "git_dirty", "python", "platform", "versions"):
        assert key in metadata
    assert metadata["seed"] == 123 and metadata["shots"] == 10
    assert "numpy" in metadata["versions"]
    json.dumps(metadata)  # must not raise
