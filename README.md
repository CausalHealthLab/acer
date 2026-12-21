# ACER: Agentic Engine for Causal Research

ACER is a scaffold for running **causal discovery and causal inference across
multiple healthcare datasets**, carried out jointly by human researchers and an
AI agent. It turns a causal question ("what is the effect of treatment A on
outcome Y in population P?") into an auditable, stage-gated workflow that ends
in a treatment-effect estimate, its sensitivity analyses, and a reproducible
report. The workflow has three phases: data pre-processing, causal discovery to
produce a causal diagram (DAG), and causal inference to measure the treatment
effect, which needs the DAG to structure its models.

The scaffold has three layers:

| Layer | Where | What it is for |
|---|---|---|
| **Protocol** | `docs/`, `templates/` | The ten stages, what each one needs, produces, and how it is signed off. Human-readable, method-neutral. |
| **Agent playbook** | `AGENTS.md` | Rules the AI agent follows: what it may do alone, what needs a human gate, how it records decisions. |
| **Engine** | `src/acer/` (Python) | Working code for each stage: harmonisation, cohort building, DAG tools, discovery (causal-learn FCI over overlapping sites, multi-site consensus), identification, estimation (g-computation, IPW, AIPW with cross-fitting), meta-analysis, sensitivity analyses, reporting. |

## Installation

ACER is on PyPI as `acer-learn`. The package installs as `acer`, both for
imports (`import acer`) and as the command-line tool (`acer`):

```bash
pip install acer-learn               # core engine, CLI and causal-learn
pip install "acer-learn[causal]"     # + lingam, DoWhy, DoubleML cross-checks
pip install "acer-learn[gcastle]"    # + gcastle (NOTEARS) and PyTorch
```

The core package needs Python 3.10 or later. The `causal` extra needs Python
3.10 to 3.13, because DoWhy does not yet support 3.14. The demo configuration
uses the DoubleML estimator, so install `[causal]` to run it.

The protocol (`docs/`, `templates/`, `config/`), the synthetic example and the
notebooks are in the [GitHub repository](https://github.com/CausalHealthLab/acer),
not in the PyPI package. To run the demo below, clone the repository.

## Guidance for AI agents

ACER is designed to be run by researchers working with an AI agent. The rules the agent
follows ship with the package as well as the repository, so they are available however
ACER is installed:

```bash
acer guide list                               # AGENTS.md, CLAUDE.md, docs/ and templates/
acer guide show AGENTS.md                     # the agent's operating rules
acer guide show docs/notebook_guidelines.md   # how notebooks are written, edited and reviewed
acer guide copy .                             # copy them all into your project (existing files are kept)
```

After `acer guide copy`, point your AI assistant at `AGENTS.md`. Claude Code reads
`CLAUDE.md` automatically, which points to it. From Python, use `from acer import guidance`.

The originals are `AGENTS.md`, `CLAUDE.md`, `docs/` and `templates/` in the repository. After
editing any of them, run `python scripts/sync_guidance.py` to update the copies bundled in
the package; the test suite fails if they differ.

## Three phases of work

ACER's ten stages fall into three phases, and each phase hands a defined product to the next:

1. **Data pre-processing** turns the question and each site's raw data into an analysis-ready cohort.
2. **Causal discovery** produces the causal diagram (DAG) the analysis will rely on.
3. **Causal inference** measures the treatment effect. It needs the DAG, because the DAG decides which variables the treatment and outcome models must adjust for.

```mermaid
flowchart LR
  subgraph P1["1. Data pre-processing"]
    direction TB
    s01["01 Question and estimand"] --> s02["02 Data sources and governance"] --> s03["03 Harmonisation and quality"] --> s04["04 Cohort and imputation"]
  end
  subgraph P2["2. Causal discovery"]
    direction TB
    s05["05 Expert DAG"] --> s06["06 Causal discovery"]
  end
  subgraph P3["3. Causal inference"]
    direction TB
    s07["07 Identification"] --> s08["08 Estimation"] --> s09["09 Sensitivity and refutation"] --> s10["10 Reporting"]
  end
  P1 -- "analysis-ready cohort" --> P2
  P2 -- "agreed working DAG" --> P3
```

Every stage writes its artefacts to `runs/<run_id>/<stage>/` with a
`manifest.json`, and every stage ends at a **gate** (`templates/gate_signoff.md`).
Gates marked *human* must be signed by a named person before the agent may
start the next stage. See `docs/00_overview.md`.

### 1. Data pre-processing (stages 01 to 04)

The question is written down as a *target trial*, the randomised trial we would run if we could (01). Each site's files and governance approvals are inventoried without reading patient rows (02). The sites are harmonised to one variable dictionary and quality-checked (03). Eligibility rules are applied, and fields a site does not record are filled in by multiple imputation across sites (04).

- **Produces:** harmonised, eligible cohorts for each site, the imputed datasets and the field-availability matrix.
- **Notebooks:** `01_question_and_data_sources`, `03_harmonisation_quality`, `04_cohort`.

### 2. Causal discovery to produce a DAG (stages 05 and 06)

The clinical team writes down its causal assumptions as an expert DAG (05). Causal discovery then tests the DAG against the data and proposes edits, which a clinician accepts or rejects (06). Here discovery is federated: causal-learn's FCI runs over sites that record different fields, and each site shares only a correlation matrix.

- **Produces:** the *working DAG*: the expert DAG plus the accepted edits.
- **Notebooks:** `05_expert_dag`; `06a_federated_fci` (learning the links); the optional, more technical `06b_ion_iod`; `06c_expert_comparison` (comparison with the expert DAG and the agreed working DAG).
- **Background reading:** [Causal discovery methods](docs/causal_discovery_methods.md).

### 3. Causal inference to measure treatment effects (stages 07 to 10)

The working DAG is turned into an adjustment set: the variables that must be allowed for so that the comparison of treatments is fair (07). This is why causal inference needs a DAG: it decides how the treatment and outcome models are structured, and a wrong DAG gives models that adjust for the wrong variables or miss a confounder. Effects are estimated at each site on the imputed data from phase 1 and pooled (08), stress-tested (09) and reported (10).

- **Produces:** treatment-effect estimates with confidence intervals, sensitivity analyses, a report and an aggregate-only results package.
- **Notebooks:** `07_identification`; one per estimation method: `08a_estimation_aipw` (AIPW with cross-checks), `08b_target_trial_emulation`, `08c_s_learner`, `08d_causal_forest`, and `08e_method_comparison`; then `09_sensitivity`, `10_reporting`.
- **Background reading:** [Causal inference methods for estimating treatment effects](docs/causal_inference_methods.md) (target trial emulation, S-learner and doubly robust causal forest, with stroke examples from the samuel-3 project).

The notebook `00_end_to_end` runs all three phases in one go.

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

The design is in `docs/overlapping_sites_design.md`, and worked examples of
every stage are in `notebooks/`.

For a real study, copy `config/project.yaml` and `config/variables.yaml`, fill
them in with the stage 01 to 03 templates, and run one stage at a time:

```bash
acer status  --config config/project.yaml
acer stage 03 --config config/project.yaml
acer signoff 03 --config config/project.yaml --by "Name" --decision approve --note "QC ok"
acer stage 04 --config config/project.yaml
```

## Repository layout

```
AGENTS.md                 Agent operating rules (read first if you are the agent)
docs/00_overview.md       Roles, gates, artefact contract
docs/stages/01..10_*.md   One file per stage: purpose, inputs, steps, outputs, gate, agent notes, pitfalls
docs/methods_guide.md     When to use which discovery / estimation method
docs/causal_discovery_methods.md   Background: causal discovery methods
docs/causal_inference_methods.md   Background: methods for estimating treatment effects
docs/overlapping_sites_design.md  Combining sites that record different fields
docs/glossary.md
docs/notebook_guidelines.md  How notebooks are written, edited and reviewed (read by the AI agent)
templates/                Fill-in templates (question, data-source card, DAG elicitation, SAP, decision log, gate sign-off)
config/                   Study config + harmonised variable dictionary (blank templates)
src/acer/                 Python engine and CLI (src/acer/guidance/ bundles the guidance for PyPI)
scripts/sync_guidance.py  Copies AGENTS.md, CLAUDE.md, docs/ and templates/ into the package
examples/synthetic_multisite/  Four-site simulated EHR data, overlapping fields, known effect
notebooks/                Worked examples: one or more per stage (one per method for stages 06 and 08) and an end-to-end run
environment.yml           Conda environment (Python 3.12 + causal libraries)
tests/                    Tests, including recovery of the known effect
runs/                     Run outputs (synthetic data only)
```

## Status

Scaffold v0.2. Discovery uses causal-learn (FCI, GES) as its main library,
with gcastle (NOTEARS) and lingam (DirectLiNGAM) as exploratory cross-checks.
DoWhy cross-checks identification and adds refuters, and DoubleML cross-checks
estimation. ACER's own estimators (g-computation, IPW, cross-fitted AIPW),
multiple imputation, meta-analysis and graph tools stay small and readable for
auditability.
