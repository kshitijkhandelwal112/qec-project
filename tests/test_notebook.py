"""The demo notebooks run end to end (Phase 4 exit criterion for the first; Phase 11 for the second).

Each notebook is executed in a fresh kernel; any cell that raises fails the test.
Skipped if the notebook runner is not installed or the notebook is absent (for
example in the temporary copies made by scripts/mutation_check.py).
"""

from pathlib import Path

import pytest

nbclient = pytest.importorskip("nbclient")
nbformat = pytest.importorskip("nbformat")

NOTEBOOKS = Path(__file__).resolve().parents[1] / "notebooks"


@pytest.mark.parametrize("name", ["demo_mvp.ipynb", "demo_surface_code.ipynb"])
def test_demo_notebook_runs_end_to_end(name):
    path = NOTEBOOKS / name
    if not path.exists():
        pytest.skip(f"notebooks/{name} is not present")
    notebook = nbformat.read(path, as_version=4)
    client = nbclient.NotebookClient(notebook, timeout=300, kernel_name="python3",
                                     resources={"metadata": {"path": str(NOTEBOOKS)}})
    client.execute()   # raises CellExecutionError if any cell fails
    code_cells = [cell for cell in notebook.cells if cell.cell_type == "code" and cell.source.strip()]
    assert len(code_cells) >= 8
    assert all(cell.get("execution_count") for cell in code_cells)


@pytest.mark.parametrize("name", ["demo_mvp.ipynb", "demo_surface_code.ipynb"])
def test_demo_notebook_says_what_it_is(name):
    path = NOTEBOOKS / name
    if not path.exists():
        pytest.skip(f"notebooks/{name} is not present")
    first = " ".join(nbformat.read(path, as_version=4).cells[0].source.split())
    for phrase in ("AI-built prototype", "not claimed research", "classical"):
        assert phrase in first, phrase


def test_the_saved_outputs_of_the_second_notebook_have_no_errors():
    path = NOTEBOOKS / "demo_surface_code.ipynb"
    if not path.exists():
        pytest.skip("notebooks/demo_surface_code.ipynb is not present")
    notebook = nbformat.read(path, as_version=4)
    for cell in notebook.cells:
        if cell.cell_type == "code":
            assert cell.get("outputs"), "a code cell was saved without output"
            assert all(output.output_type != "error" for output in cell.outputs)
