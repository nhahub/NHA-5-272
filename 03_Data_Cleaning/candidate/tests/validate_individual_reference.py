"""Rebuild only required in-memory state; execute/save Omar's two final cells.

No profiling, outliers, SQL or exports are run. All original data stays read-only.
"""
from pathlib import Path
import contextlib
import io
import os
import nbformat

ROOT = Path(__file__).resolve().parents[3]
NOTEBOOK = ROOT / '03_Data_Cleaning/01_Full_Data_Cleaning.ipynb'


def main():
    old_cwd = Path.cwd()
    os.chdir(ROOT)
    try:
        notebook = nbformat.read(NOTEBOOK, as_version=4)
        state = {}
        # Inputs, overview, exact type conversions, C001, references and comparison only.
        for index in [2, 3, 6, 11, 12, 18, 19, 27, 35]:
            with contextlib.redirect_stdout(io.StringIO()):
                exec(compile(notebook.cells[index].source, f'{NOTEBOOK}:cell{index}', 'exec'), state)
        for count, index in [(28,38),(29,39)]:
            captured=io.StringIO()
            with contextlib.redirect_stdout(captured):
                exec(compile(notebook.cells[index].source, f'{NOTEBOOK}:cell{index}', 'exec'), state)
            notebook.cells[index].outputs=[nbformat.v4.new_output('stream',name='stdout',text=captured.getvalue())]
            notebook.cells[index].execution_count=count
            print(captured.getvalue(),end='')
        nbformat.validate(notebook)
        nbformat.write(notebook, NOTEBOOK)
    finally:
        os.chdir(old_cwd)


if __name__=='__main__': main()
