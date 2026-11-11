"""Phase 4 exit criterion: the demo notebook runs end to end.

The notebook is executed in a fresh kernel; any cell that raises fails the test.
Skipped if the notebook runner is not installed or the notebook is absent (for
example in the temporary copies made by scripts/mutation_check.py).
"""

from pathlib import Path

import pytest

nbclient = pytest.importorskip("nbclient")
nbformat = pytest.importorskip("nbformat")

NOTEBOOK = Path(__file__).resolve().parents[1] / "notebooks" / "demo_mvp.ipynb"


def test_demo_notebook_runs_end_to_end():
    if not NOTEBOOK.exists():
        pytest.skip("notebooks/demo_mvp.ipynb is not present")
    notebook = nbformat.read(NOTEBOOK, as_version=4)
    client = nbclient.NotebookClient(notebook, timeout=300, kernel_name="python3",
                                     resources={"metadata": {"path": str(NOTEBOOK.parent)}})
    client.execute()   # raises CellExecutionError if any cell fails
    code_cells = [cell for cell in notebook.cells if cell.cell_type == "code" and cell.source.strip()]
    assert len(code_cells) >= 8
    assert all(cell.get("execution_count") for cell in code_cells)
