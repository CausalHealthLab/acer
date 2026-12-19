# Notebook builder

`build_notebooks.py` writes the worked-example notebooks in `notebooks/`. The commentary
cells come from `commentary.json`, which `commentary.py` generates; the methods,
references and package versions in each header come from `methods_text.py`.

The commentary was written from executed outputs (data seed 11, analysis seed 2026).
If you change the data, the config or the code, rebuild, re-execute, and re-check every
commentary cell against the new outputs before trusting it.

```bash
python notebooks/_build/commentary.py
python notebooks/_build/build_notebooks.py
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=acer notebooks/[0-9]*.ipynb
```
