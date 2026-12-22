# Reference: commands, configuration, files and Python functions

For researchers and AI agents who need to look something up. For how the pieces fit
together, read [Structuring causal discovery and causal inference](causal_workflow.md).

## Start a study from a pip install

```bash
pip install acer-learn
acer guide copy .                      # AGENTS.md, CLAUDE.md, docs/ and templates/
mkdir -p config
cp templates/project.yaml templates/variables.yaml templates/expert_dag.json config/
cp templates/causal_question.yaml config/question.yaml
cp templates/analysis_plan.md config/analysis_plan.md
```

Fill in the files in `config/`, then set these paths in `config/project.yaml`:
`question.file: config/question.yaml`, `sap: config/analysis_plan.md` and
`dag.expert: config/expert_dag.json`. Paths are relative to the folder you run `acer` from.

`acer guide copy` keeps files that already exist, and lists them. If your project already has
an `AGENTS.md` or `CLAUDE.md`, add a line to it telling the agent to read ACER's rules
(`acer guide show AGENTS.md`).

The synthetic example and notebooks are not in the package. They are on
[GitHub](https://github.com/CausalHealthLab/acer); paths beginning `examples/`, `notebooks/`,
`dev/` or `src/` in these documents refer to that repository.

## Commands

`--config` (or `-c`) defaults to `config/project.yaml`.

| Command | What it does | Who runs it |
|---|---|---|
| `acer status` | Shows the gate status of every stage | Anyone |
| `acer stage NN` | Runs one stage; refuses if the previous gate is not approved | Agent or person |
| `acer stage NN --force` | Skips that check. The stage still needs its own sign-off | Only a person, for debugging; log it |
| `acer run` | Runs stages in order and stops at the first gate needing a person. Run it again after sign-off to continue. `--from` and `--to` limit the range | Agent or person |
| `acer run --auto-approve-demo` | Approves every gate as `AUTO-DEMO` | Synthetic data only |
| `acer signoff NN --by NAME --decision approve\|revise\|stop --note "..." [--role ROLE]` | Records a gate decision | **A person only** |
| `acer dag validate FILE` | Checks for cycles, arrows backwards in time and missing nodes | Anyone |
| `acer dag adjust FILE` | Prints the optimal and minimal adjustment sets (`--treatment`, `--outcome` override the file) | Anyone |
| `acer dag export FILE` | Prints dagitty syntax | Anyone |
| `acer guide list\|show FILE\|copy [FOLDER]` | Lists, prints or copies this guidance (`--overwrite` replaces existing files) | Anyone |

Exit codes: 0 success; 1 invalid DAG; 2 blocked by a gate, or a bad argument.

## Study configuration (`project.yaml`)

`templates/project.yaml` is a commented template. "Default" is what the engine uses if a key is
left out, which can differ from the template's suggested value.

| Key | Default | Meaning |
|---|---|---|
| `project.run_id`, `output_dir`, `seed` | `run`, `runs`, `0` | Outputs go to `<output_dir>/<run_id>/` |
| `question.treatment`, `question.outcome` | required | Dictionary names. Every site must record both. The treatment must be coded 0/1 |
| `question.file` | none | Filled-in `causal_question.yaml` |
| `question.estimand` | `ATE` | `ATE` or `ATT` |
| `question.scale` | `risk_difference` | A label for the report; use `mean_difference` for a continuous outcome |
| `question.negative_control_outcomes` | `[]` | Used in stage 09 |
| `variables` | none | Path to the variable dictionary. Needed in practice |
| `sap` | none | Path to the frozen analysis plan |
| `sites[]` | required | `id`, `path` (CSV), `card`, `unavailable` (fields the site lacks), `mapping` (`rename`, `recode`, `units`) |
| `governance.pooling` | `row_level` | `row_level` or `aggregates`. See limits below |
| `qc.max_missing`, `qc.max_smd_between_sites` | `0.2`, `0.5` | Thresholds flagged at gate 03 |
| `cohort.inclusion` | `[]` | pandas query strings, applied in order |
| `cohort.missing` | `complete_case` | `complete_case` (on the fields a site records) or `none` |
| `cohort.min_events` | `20` | Per arm and site |
| `cohort.imputation.m`, `iterations`, `site_effects` | `20`, `10`, `false` | Multiple imputation of fields a site lacks |
| `dag.expert` | required at stage 05 | Path to the expert DAG |
| `discovery.method` | `fci_overlap` | Or `pc`, only if every site records every variable |
| `discovery.variables` | all observed DAG nodes | List them to leave out mediators and derived variables |
| `discovery.alpha`, `max_cond_set` | `0.01`, `3` | Test threshold; largest conditioning set |
| `discovery.bootstrap`, `bootstrap_fraction`, `edge_freq_threshold` | `20`, `0.8`, `0.6` | Subsamples, their size, and how often an edge must appear |
| `discovery.cross_checks`, `cross_check_rows` | `[]`, `4000` | Any of `ges`, `notears`, `lingam` |
| `discovery.forbidden_edges`, `required_edges` | `[]` | Lists of `[from, to]` |
| `identification.adjustment` | `optimal` | `optimal`, `minimal`, `all_pretreatment` or an explicit list |
| `identification.trim` | `0.01` | Propensities are clipped to `[trim, 1 - trim]` |
| `estimation.primary`, `secondary` | `aipw`, `[gcomp, ipw]` | From `aipw`, `ipw`, `gcomp`, `doubleml` |
| `estimation.learner`, `folds` | `logistic`, `5` | `logistic` or `gbm`; cross-fitting folds |
| `sensitivity.*` | see template | Repetitions, leave-one-site-out, DoWhy refuters |
| `privacy.min_cell_size` | `10` | Smaller counts are suppressed |
| `gates."NN"` | `human` | `human` or `auto` |

## Variable dictionary (`variables.yaml`)

One entry per variable, under `variables:`. For example
`age: {type: continuous, unit: years, range: [18, 110], tier: 0, role: confounder}`.

- **`type`**: `id`, `continuous`, `binary` (coded 0/1), `count`, `categorical`, `date`. Discovery
  and estimation need numbers, so recode a category into binary variables.
- **`tier`**: 0 fixed, 1 baseline, 2 treatment, 3 after treatment, 4 outcome.
- **`role`**: `treatment`, `outcome`, `confounder`, `mediator`, `instrument`, `effect_modifier`,
  `negative_control_outcome`, `negative_control_exposure`, `auxiliary`, `id`.

> Only variables with role `confounder`, plus the treatment and outcome, are carried into
> imputation. Estimation runs on the imputed data, so **any variable that might enter the
> adjustment set needs role `confounder`**, including causes of the outcome only.

## Expert DAG (`expert_dag.json`)

Start from `templates/expert_dag.json`.

- **`treatment`**, **`outcome`**: node names.
- **`nodes`**: each has a `name`, matching the dictionary, and optionally `tier`, `role` and
  `"latent": true` for something unmeasured.
- **`edges`**: each has `from`, `to` and a `rationale`. Gate 05 fails for an edge without one.

Edges are one-way arrows. Bidirected edges are not supported: show hidden confounding as a
latent node with an arrow to each variable it affects.

## What each stage writes

Everything is under `<output_dir>/<run_id>/<stage>/`. Every stage also writes `manifest.json`
and `gate_request.md`; `signoff.json` appears after a person decides. `decision_log.md` is in
the run folder. Files marked * contain **patient-level rows** and must not leave the trusted
environment or be shown to an AI model outside it.

| Stage | Files written by `acer` | Prepared by the team or agent |
|---|---|---|
| 01 | `estimand.json`, `question.yaml` (copy) | The question file; literature summary |
| 02 | `site_inventory.csv` | Data-source cards; approvals register; fitness matrix |
| 03 | `harmonised/<site>.csv`*, `qc_summary.csv`, `availability.csv`, `between_site_smd.csv`, `mapping_log.md` | Mappings and code lists |
| 04 | `cohort/<site>.csv`*, `imputed/imputed.csv.gz`*, `flow.csv`, `table1.csv`, `missingness.csv`, `cohort_definition.md` | Clinical definitions |
| 05 | `expert_dag.json`, `expert_dag.dagitty`, `implied_independencies.csv` | The DAG with rationales; the analysis plan |
| 06 | `site_summaries.json`, `coverage.csv`, `graphs/<site>.json`, `graph_combined.json`, `graph_consensus.json`, `edge_stability.csv`, `consensus_edges.csv`, `dag_comparison.csv`, `dag_comparison.md`, `ci_tests.csv`, `proposed_edits.csv`, `cross_checks.csv` (if requested) | **People** fill in `decision`, `decided_by` and `reason` in `proposed_edits.csv` |
| 07 | `working_dag.json`, `working_dag.dagitty`, `identification.json`, `identification.md`, `paths.csv`, `positivity.csv` | Explanation of the adjustment set |
| 08 | `estimates_by_site.csv`, `pooled.json`, `balance.csv` | Results of the preferred methods; comparison table |
| 09 | `e_values.csv`, `negative_controls.csv`, `refuters.csv`, `alternative_adjustment.csv`, `own_variables_only.csv`, `imputation_sensitivity.csv`, `loso.csv`, `dowhy_refuters.csv` (if requested) | Any other analyses in the plan |
| 10 | `report.md`, `results_package.zip` (patient-level folders excluded) | Limitations; reporting checklist |

The file list for stage 06 is for `fci_overlap`; `pc` writes a similar but smaller set.

## Limits to know about

- **Estimation needs `governance.pooling: row_level`.** With `aggregates`, discovery works but
  stage 08 stops. Estimate inside each site and combine with `acer.estimation.meta.random_effects`.
- **Raw data files are not watched.** If a site's file changes but its path does not, rerun from stage 02.
- **The analysis plan is not checked against the run.** The engine records the plan's hash; people
  must confirm that the primary analysis matches it.
- **`code_version` in the manifest** is the git commit of the folder you run from, not of ACER.
  Record `acer.__version__` in the decision log as well.
- **Not automated:** ATC, time-to-event outcomes, treatments with more than two levels, instrument
  or front-door estimation, the three preferred methods, and splitting data between discovery and estimation.

## When an approval stops counting

A sign-off approves one run of one stage. `acer status` shows when it no longer applies, and the
next stage will not run until that is put right.

| Status | Meaning | What to do |
|---|---|---|
| `awaiting sign-off (rerun since the last decision, ...)` | The stage was rerun after it was signed | Review the new outputs and sign again |
| `out of date: the settings or files stage NN uses changed after it ran` | Its config, the variable dictionary (stage 03), the question file (01), or the expert DAG or analysis plan (05) changed | Rerun from stage NN |
| `out of date: stage NN was rerun after stage MM` | An earlier stage has new outputs | Rerun stage MM and every later one |
| `out of date: ... older ACER ...` | The run was made before approvals were tied to runs | Rerun from the stage named |

A change affects only the stages that use it: editing `sensitivity` leaves the cohort's approval in
place, except `sensitivity.imputations`, which stage 06 also uses. Every decision stays in `decision_log.md`.

## Python functions

The CLI covers a whole study. These are useful on their own.

```python
from acer.graph import CausalDAG

dag = CausalDAG.from_json("config/expert_dag.json")
dag.validate()                       # list of problems; empty if valid
dag.optimal_adjustment_set()         # a set, or None if it is invalid or needs an unmeasured
                                     # variable; a minimal set may still exist, so check those
dag.minimal_adjustment_sets()        # list of sets; an empty LIST means not identified,
                                     # while [set()] means no adjustment is needed
dag.is_valid_adjustment({"age", "severity"})
dag.implied_independencies()         # what the data should show if the DAG is right
```

```python
from acer.discovery.overlap import summarise_site, pair_coverage, fci_overlap

# frames: {site: DataFrame}; variables: list of names; tiers: {name: tier}
summaries = [summarise_site(df, site, variables) for site, df in frames.items()]
pair_coverage(summaries, variables)          # n_sites_comeasured == 0 means untestable
fci_overlap(summaries, variables, tiers, alpha=0.01, max_cond=3)
```

```python
from acer.estimation.estimators import aipw
from acer.estimation.meta import random_effects

# adjustment: a list taken from the working DAG, never chosen by hand
fits = [aipw(df, "treatment", "outcome", adjustment, estimand="ATE") for df in frames.values()]
random_effects([f.estimate for f in fits], [f.se for f in fits])
```

| Module | Contents |
|---|---|
| `acer.guidance` | `list_files()`, `read(name)`, `copy_to(folder)` |
| `acer.config`, `acer.run`, `acer.pipeline` | `load_config`, `RunContext`, `run_stage`, `run_all` |
| `acer.data` | `harmonise`, `cohort`, `quality`, `impute` |
| `acer.graph` | `CausalDAG` |
| `acer.discovery` | `overlap` (default FCI), `pc`, `multisite`, `crosscheck`, `iod` |
| `acer.estimation` | `estimators`, `mi` (Rubin's rules), `meta` (random-effects pooling) |
| `acer.sensitivity` | `e_value_rr`, `e_values_from_rd`, `e_values_from_md`, `refute` |

Calling functions directly skips the gates and manifests. In a real study, use the CLI for the
planned analysis and log anything run outside it.
