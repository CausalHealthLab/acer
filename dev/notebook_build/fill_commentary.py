"""Fill commentary into notebooks that have already been executed, without rebuilding them.

The builder writes a placeholder ("[COMMENTARY: to be written after run] <!-- key -->") wherever commentary.json has no
entry yet. After the notebooks have run and the commentary has been written in commentary.py from their outputs:

    python dev/notebook_build/commentary.py
    python dev/notebook_build/fill_commentary.py notebooks/3_inference/08b_target_trial_emulation.ipynb ...

The result is the same as rebuilding and re-executing, because only those placeholder cells change. The script reports
any placeholder that still has no commentary."""
import json
import re
import sys
from pathlib import Path

import nbformat as nbf

COMM = json.loads((Path(__file__).with_name("commentary.json")).read_text())
PLACEHOLDER = re.compile(r"^\[COMMENTARY: to be written after run\] <!-- (.+?) -->$")


def fill(path) -> tuple[int, list[str]]:
    nb = nbf.read(path, as_version=4)
    filled, missing = 0, []
    for c in nb.cells:
        m = PLACEHOLDER.match(c.source.strip()) if c.cell_type == "markdown" else None
        if m:
            if m.group(1) in COMM:
                c.source = COMM[m.group(1)]
                filled += 1
            else:
                missing.append(m.group(1))
    nbf.write(nb, path)
    return filled, missing


if __name__ == "__main__":
    for p in sys.argv[1:]:
        n, miss = fill(p)
        print(f"{p}: filled {n}" + (f"; still missing {miss}" if miss else ""))
