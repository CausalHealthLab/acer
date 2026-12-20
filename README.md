# ACER: Agentic Engine for Causal Research

ACER is a scaffold for running **causal discovery and causal inference across
multiple healthcare datasets**, carried out jointly by human researchers and an
AI agent. It turns a causal question ("what is the effect of treatment A on
outcome Y in population P?") into an auditable, stage-gated workflow that ends
in a treatment-effect estimate, its sensitivity analyses, and a reproducible
report.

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

## The workflow at a glance

```
 01 Question & estimand ──► 02 Data sources & governance ──► 03 Harmonisation & quality
                                                                     │
 06 Causal discovery ◄── 05 Expert DAG ◄── 04 Cohort (target trial) ◄┘
        │
        ▼
 07 Identification ──► 08 Estimation ──► 09 Sensitivity & refutation ──► 10 Reporting
```

Every stage writes its artefacts to `runs/<run_id>/<stage>/` with a
`manifest.json`, and every stage ends at a **gate** (`templates/gate_signoff.md`).
Gates marked *human* must be signed by a named person before the agent may
start the next stage. See `docs/00_overview.md`.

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
docs/overlapping_sites_design.md  Combining sites that record different fields
docs/glossary.md
templates/                Fill-in templates (question, data-source card, DAG elicitation, SAP, decision log, gate sign-off)
config/                   Study config + harmonised variable dictionary (blank templates)
src/acer/                 Python engine and CLI
examples/synthetic_multisite/  Four-site simulated EHR data, overlapping fields, known effect
notebooks/                Worked examples, one per stage, an end-to-end run and IOD (06b)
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
