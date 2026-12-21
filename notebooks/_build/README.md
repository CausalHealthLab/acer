# Notebook builder

Notebooks follow `docs/notebook_guidelines.md` (structure, shared rules and study-type
checks). `plain_language.py` adds each notebook's plain-language orientation, aims and
definitions after it is built.

`build_notebooks.py` writes the worked-example notebooks in `notebooks/`. Stage 06 is split
by `build_discovery.py` (06a federated FCI, 06c comparison with the expert DAG; 06b IOD is in
`build_notebooks.py`), and the stage 08 method notebooks (08b target trial emulation, 08c
S-learner, 08d doubly robust causal forest, 08e comparison) are in `build_methods.py`. The commentary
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

To add commentary to notebooks that have already been executed (same result as rebuilding and
re-executing, without the wait):

```bash
python notebooks/_build/commentary.py
python notebooks/_build/fill_commentary.py notebooks/08b_target_trial_emulation.ipynb
```
