# Developer tools

Tools for maintaining ACER itself. Researchers running a study do not need them.

- `sync_guidance.py`: copies `AGENTS.md`, `CLAUDE.md`, `docs/` and `templates/` into the package (`src/acer/guidance/files/`). Run it after editing any of them; the tests fail if the copies differ.
- `notebook_build/`: scripts that generate the worked-example notebooks in `notebooks/`. Edit these rather than the notebooks; see `notebook_build/README.md`.
