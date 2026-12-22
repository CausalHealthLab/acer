# ACER: Agentic Engine for Causal Research

ACER is a scaffold for running **causal discovery and causal inference across
multiple healthcare datasets**, carried out jointly by human researchers and an
AI agent. Its documentation is written for both. It turns a causal question ("what is the effect of treatment A on
outcome Y in population P?") into an auditable, stage-gated workflow that ends
in a treatment-effect estimate, its sensitivity analyses, and a reproducible
report. The workflow has three phases: data pre-processing, causal discovery to
produce a causal diagram (DAG), and causal inference to measure the treatment
effect, which needs the DAG to structure its models.

The scaffold has three layers:

| Layer | Where | What it is for |
|---|---|---|
| **Protocol** | `docs/`, `templates/` | How discovery and inference are structured, the ten stages, what each one needs and produces, and how it is signed off. Written for people and AI agents. |
| **Agent playbook** | `AGENTS.md` | Rules the AI agent follows: what it may do alone, what needs a human gate, how it records decisions. |
| **Engine** | `src/acer/` (Python) | Working code for each stage: harmonisation, cohort building, DAG tools, discovery (causal-learn FCI over overlapping sites, multi-site consensus), identification, estimation (g-computation, IPW, AIPW with cross-fitting), meta-analysis, sensitivity analyses, reporting. |

## Installation

ACER is on PyPI as `acer-learn`. One command installs everything: the package (as
`acer`, both for `import acer` and as the command-line tool) and every library it uses.

```bash
pip install acer-learn
```

ACER needs Python 3.10 to 3.13, because DoWhy does not yet support 3.14. As well as the
standard scientific libraries (NumPy, pandas, SciPy, scikit-learn, statsmodels, NetworkX,
PyYAML), it installs:

| Used for | Libraries |
|---|---|
| Causal discovery | causal-learn (FCI, GES), lingam (DirectLiNGAM), gcastle (NOTEARS) with PyTorch |
| Cross-checks of identification and estimation | DoWhy, DoubleML |
| Preferred estimation methods: S-learner and causal forest | XGBoost, LightGBM, Optuna, SHAP, EconML |
| Survival analysis and tables | lifelines, tabulate |
| Running the worked-example notebooks | Jupyter, ipykernel, nbconvert, Matplotlib |

PyTorch makes the download large. For the smaller CPU-only build, install it first with
`pip install torch --index-url https://download.pytorch.org/whl/cpu`, then install ACER.

The protocol (`docs/` and `templates/`, including the blank study configuration) ships
with the package as well as the repository (see Guidance for people and AI agents below). The
synthetic example and the notebooks are only in the
[GitHub repository](https://github.com/CausalHealthLab/acer), so clone it to run the quick start.

## Three phases of work

ACER's ten stages fall into three phases, and each phase hands a defined product to the next:

1. **Data pre-processing** turns the question and each site's raw data into an analysis-ready cohort.
2. **Causal discovery** produces the causal diagram (DAG) the analysis will rely on.
3. **Causal inference** measures the treatment effect. It needs the DAG, because the DAG decides which variables the treatment and outcome models must adjust for.

![The three phases of an ACER study: data pre-processing (stages 01 to 04) produces an analysis-ready cohort; causal discovery (stages 05 and 06) produces an agreed working DAG; causal inference (stages 07 to 10) estimates and reports the treatment effect.](https://raw.githubusercontent.com/CausalHealthLab/acer/main/docs/images/three_phases.png)

Every stage writes its artefacts to `runs/<run_id>/<stage>/` with a
`manifest.json`, and every stage ends at a **gate** (`templates/gate_signoff.md`).
Gates marked *human* must be signed by a named person before the agent may
start the next stage. See `docs/00_overview.md`.

[Structuring causal discovery and causal inference](https://github.com/CausalHealthLab/acer/blob/main/docs/causal_workflow.md)
explains how the phases depend on each other, step by step: how to read each discovery
result, how the DAG becomes an adjustment set, when to go back a stage and when to stop.

### Where to find each stage

Stage guides are in `docs/stages/` and worked-example notebooks in `notebooks/`, each grouped into one folder per phase: `1_preprocessing/`, `2_discovery/` and `3_inference/`. Stages 06 and 08 have one notebook per method.

| Phase | Stage | Guide | Notebook(s) |
|---|---|---|---|
| **1. Data pre-processing** | 01 Question and estimand | [01](https://github.com/CausalHealthLab/acer/blob/main/docs/stages/1_preprocessing/01_question_estimand.md) | [`01_question_and_data_sources`](https://github.com/CausalHealthLab/acer/blob/main/notebooks/1_preprocessing/01_question_and_data_sources.ipynb) (covers stages 01 and 02) |
| | 02 Data sources | [02](https://github.com/CausalHealthLab/acer/blob/main/docs/stages/1_preprocessing/02_data_sources.md) | see 01 |
| | 03 Harmonisation and quality | [03](https://github.com/CausalHealthLab/acer/blob/main/docs/stages/1_preprocessing/03_harmonisation_quality.md) | [`03_harmonisation_quality`](https://github.com/CausalHealthLab/acer/blob/main/notebooks/1_preprocessing/03_harmonisation_quality.ipynb) |
| | 04 Cohort | [04](https://github.com/CausalHealthLab/acer/blob/main/docs/stages/1_preprocessing/04_cohort.md) | [`04_cohort`](https://github.com/CausalHealthLab/acer/blob/main/notebooks/1_preprocessing/04_cohort.ipynb) |
| **2. Causal discovery** | 05 Expert DAG | [05](https://github.com/CausalHealthLab/acer/blob/main/docs/stages/2_discovery/05_expert_dag.md) | [`05_expert_dag`](https://github.com/CausalHealthLab/acer/blob/main/notebooks/2_discovery/05_expert_dag.ipynb) |
| | 06 Causal discovery | [06](https://github.com/CausalHealthLab/acer/blob/main/docs/stages/2_discovery/06_causal_discovery.md) | [`06a_federated_fci`](https://github.com/CausalHealthLab/acer/blob/main/notebooks/2_discovery/06a_federated_fci.ipynb) (learning the links); [`06b_ion_iod`](https://github.com/CausalHealthLab/acer/blob/main/notebooks/2_discovery/06b_ion_iod.ipynb) (optional, more technical); [`06c_expert_comparison`](https://github.com/CausalHealthLab/acer/blob/main/notebooks/2_discovery/06c_expert_comparison.ipynb) (agreeing the working DAG) |
| **3. Causal inference** | 07 Identification | [07](https://github.com/CausalHealthLab/acer/blob/main/docs/stages/3_inference/07_identification.md) | [`07_identification`](https://github.com/CausalHealthLab/acer/blob/main/notebooks/3_inference/07_identification.ipynb) |
| | 08 Estimation | [08](https://github.com/CausalHealthLab/acer/blob/main/docs/stages/3_inference/08_estimation.md) | [`08a_estimation_aipw`](https://github.com/CausalHealthLab/acer/blob/main/notebooks/3_inference/08a_estimation_aipw.ipynb), [`08b_target_trial_emulation`](https://github.com/CausalHealthLab/acer/blob/main/notebooks/3_inference/08b_target_trial_emulation.ipynb), [`08c_s_learner`](https://github.com/CausalHealthLab/acer/blob/main/notebooks/3_inference/08c_s_learner.ipynb), [`08d_causal_forest`](https://github.com/CausalHealthLab/acer/blob/main/notebooks/3_inference/08d_causal_forest.ipynb), [`08e_method_comparison`](https://github.com/CausalHealthLab/acer/blob/main/notebooks/3_inference/08e_method_comparison.ipynb) |
| | 09 Sensitivity | [09](https://github.com/CausalHealthLab/acer/blob/main/docs/stages/3_inference/09_sensitivity.md) | [`09_sensitivity`](https://github.com/CausalHealthLab/acer/blob/main/notebooks/3_inference/09_sensitivity.ipynb) |
| | 10 Reporting | [10](https://github.com/CausalHealthLab/acer/blob/main/docs/stages/3_inference/10_reporting.md) | [`10_reporting`](https://github.com/CausalHealthLab/acer/blob/main/notebooks/3_inference/10_reporting.ipynb) |

The notebook [`00_end_to_end`](https://github.com/CausalHealthLab/acer/blob/main/notebooks/00_end_to_end.ipynb) runs all three phases in one go.

### 1. Data pre-processing (stages 01 to 04)

The question is written down as a *target trial*, the randomised trial we would run if we could (01). Each site's files and governance approvals are inventoried without reading patient rows (02). The sites are harmonised to one variable dictionary and quality-checked (03). Eligibility rules are applied, and fields a site does not record are filled in by multiple imputation across sites (04).

- **Produces:** harmonised, eligible cohorts for each site, the imputed datasets and the field-availability matrix.

### 2. Causal discovery to produce a DAG (stages 05 and 06)

The clinical team writes down its causal assumptions as an expert DAG (05). Causal discovery then tests the DAG against the data and proposes edits, which a clinician accepts or rejects (06). Here discovery is federated: causal-learn's FCI runs over sites that record different fields, and each site shares only a correlation matrix.

- **Produces:** the *working DAG*: the expert DAG plus the accepted edits.
- **Background reading:** [Causal discovery methods](https://github.com/CausalHealthLab/acer/blob/main/docs/background/causal_discovery_methods.md).

### 3. Causal inference to measure treatment effects (stages 07 to 10)

The working DAG is turned into an adjustment set: the variables that must be allowed for so that the comparison of treatments is fair (07). This is why causal inference needs a DAG: it decides how the treatment and outcome models are structured, and a wrong DAG gives models that adjust for the wrong variables or miss a confounder. Effects are estimated at each site on the imputed data from phase 1 and pooled (08), stress-tested (09) and reported (10).

- **Produces:** treatment-effect estimates with confidence intervals, sensitivity analyses, a report and an aggregate-only results package.
- **Background reading:** [Causal inference methods for estimating treatment effects](https://github.com/CausalHealthLab/acer/blob/main/docs/background/causal_inference_methods.md) (target trial emulation, S-learner and doubly robust causal forest, with stroke examples from the samuel-3 project).

## Quick start (synthetic demo)

```bash
conda env create -f environment.yml     # Python 3.12, causal-learn, gcastle, lingam, DoWhy, DoubleML
conda activate acer

# 1. Make four synthetic hospital datasets, each recording a different subset of fields
python examples/synthetic_multisite/generate_data.py --out data/raw

# 2. Run the whole pipeline in demo mode (gates auto-approved, clearly flagged)
acer run --config examples/synthetic_multisite/project.yaml --auto-approve-demo

# 3. Read the report
cat runs/demo/10_reporting/report.md

# 4. Score discovery and estimation against the known ground truth
python examples/synthetic_multisite/evaluate.py --run runs/demo --truth data/raw/truth.json

# 5. Run the tests
pytest -q
```

## Running a real study

ACER can be used in two ways.

**As a general guide.** The stage guides (`docs/stages/`), the fill-in templates (`templates/`) and the worked-example notebooks describe what each stage needs, produces and must have signed off. A team can follow them by hand, with its own code and tools, without installing anything.

**Automated with the `acer` command.** Run `acer guide copy .` to get the templates, copy `templates/project.yaml`, `templates/variables.yaml` and `templates/expert_dag.json` into a `config/` folder and fill them in, using the other templates to help. The [reference](https://github.com/CausalHealthLab/acer/blob/main/docs/reference.md) has the exact commands and explains every setting. `project.yaml` describes the study (question, sites, governance, cohort, DAG, methods and which gates need a human), and `variables.yaml` is the harmonised variable dictionary. `examples/synthetic_multisite/project.yaml` in the GitHub repository is a filled-in, runnable example. The `acer` command then runs the stages from these files and records every artefact and sign-off. `acer run --config config/project.yaml` runs the stages in order and stops at each human gate, or run one stage at a time:

```bash
acer status  --config config/project.yaml
acer stage 03 --config config/project.yaml
acer signoff 03 --config config/project.yaml --by "Name" --decision approve --note "QC ok"
acer stage 04 --config config/project.yaml
```

## What the synthetic demo shows

The four synthetic sites each record the core (age, sex, treatment, outcome)
plus four of eight other fields, and every site misses at least one confounder,
so no single site can answer the question. On the default seed:

- Federated discovery (causal-learn FCI over the union of variables, with each
  conditional-independence test run on the sites that recorded its variables)
  finds all 20 true edges between the discovery variables, and every edge it
  orients points the right way. Its only 2 extra edges are the 2 pairs no site
  records together, which it reports as *untestable*.
- It finds the BMI → heart-failure edge the expert DAG deliberately omits. The
  expert's claim that the two are separated cannot be tested at any single site,
  but it is rejected on the multiply imputed stacked data (p < 10⁻⁵⁰).
- The pooled AIPW estimate after multiple imputation is −0.073 (95% CI −0.083 to
  −0.064), covering the true effect (−0.075). With the expert DAG's adjustment
  set, which leaves out BMI, the estimate is −0.055 (−0.064 to −0.046), which
  misses the truth. Analysing each site alone with only its own fields gives
  −0.065 (−0.081 to −0.049): every one of those adjustment sets is invalid
  under the working DAG.

- The full IOD algorithm (notebook `06b_ion_iod`) shows the limits of the overlap
  design itself. Even with unlimited data, the sites' independence patterns leave
  the treatment–outcome link ambiguous (in 692 of 1,445 consistent graphs),
  because at every site the association could come through a field that site does
  not record. On the synthetic samples IOD's answer is distorted by missed weak
  associations, so the working graph comes from federated FCI and the expert DAG.

The design is in `docs/background/overlapping_sites_design.md`, and worked examples of
every stage are in `notebooks/`.

## Guidance for people and AI agents

ACER is designed to be run by researchers working with an AI agent, and both use the same
documents. They ship with the package as well as the repository, so they are available
however ACER is installed.

| Read | For | Researcher | AI agent |
|---|---|---|---|
| `docs/00_overview.md` | Roles, stages, gates | 1st | 2nd |
| `docs/causal_workflow.md` | How causal discovery and causal inference are structured | 2nd | 3rd |
| `AGENTS.md` | What the agent may do alone, and when it must stop | 3rd | **1st** |
| `docs/stages/` | One guide per stage | At each stage | At each stage |
| `docs/reference.md` | Commands, settings, files, Python functions | To look things up | To look things up |
| `docs/background/` | Methods, study design, glossary | As needed | When choosing or explaining a method |

```bash
acer guide list                               # every guidance file
acer guide show docs/causal_workflow.md       # print one
acer guide copy .                             # copy them all into your project (existing files are kept)
```

After `acer guide copy`, point your AI assistant at `AGENTS.md`. Claude Code reads
`CLAUDE.md` automatically, which points to it. A first message could be:

> Read AGENTS.md and docs/causal_workflow.md. Run `acer status`, tell me which stage we are
> at, what is missing, and what you need me to decide. Do not sign any gate.

From Python, use `from acer import guidance`.

The originals are `AGENTS.md`, `CLAUDE.md`, `docs/` and `templates/` in the repository. After
editing any of them, run `python dev/sync_guidance.py` to update the copies bundled in
the package; the test suite fails if they differ.

## Repository layout

```
AGENTS.md                 Agent operating rules (read first if you are the agent)
docs/00_overview.md       Roles, gates, artefact contract
docs/causal_workflow.md   How causal discovery and causal inference are structured
docs/reference.md         Commands, configuration, files and Python functions
docs/stages/<phase>/NN_*.md  One file per stage, grouped by phase: purpose, inputs, steps, outputs, gate, agent notes, pitfalls
docs/background/          Background reading: methods guide (which method when), causal discovery and causal inference methods, overlapping-sites design, glossary
docs/notebook_guidelines.md  How notebooks are written, edited and reviewed (read by the AI agent)
templates/                Fill-in templates (question, data-source card, DAG elicitation, expert DAG, SAP, decision log, gate sign-off) and the blank study config (project.yaml, variables.yaml)
src/acer/                 Python engine and CLI (src/acer/guidance/ bundles the guidance for PyPI)
dev/sync_guidance.py      Copies AGENTS.md, CLAUDE.md, docs/ and templates/ into the package
examples/synthetic_multisite/  Four-site simulated EHR data, overlapping fields, known effect
notebooks/<phase>/        Worked examples, grouped by phase: one or more per stage (one per method for stages 06 and 08) and an end-to-end run
dev/notebook_build/       Scripts that generate the notebooks (see its README)
environment.yml           Conda environment (Python 3.12 + causal libraries)
tests/                    Tests, including recovery of the known effect
runs/                     Run outputs, created when you run ACER or the notebooks (not kept in git)
```

## Status

Version 0.4. Discovery uses causal-learn (FCI, GES) as its main library,
with gcastle (NOTEARS) and lingam (DirectLiNGAM) as exploratory cross-checks.
DoWhy cross-checks identification and adds refuters, and DoubleML cross-checks
estimation. ACER's own estimators (g-computation, IPW, cross-fitted AIPW),
multiple imputation, meta-analysis and graph tools stay small and readable for
auditability.
