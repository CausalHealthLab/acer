# ACER: Agentic Engine for Causal Research

**Does a treatment work?** A randomised trial is the best way to find out, but often there isn't
one. ACER shows how to answer the question carefully from data collected in ordinary care, with
an AI assistant to guide you.

It is a set of seven short notebooks and a guide for your AI assistant. There is nothing to
install beyond a standard Python environment.

## The example

**Does thrombolysis, a clot-dissolving medicine, prevent deaths after stroke?**

We use one set of 10,000 simulated patients. Because we made the data, we know the true answer,
so you can see how close each method gets.

| | Fewer deaths per 100 treated patients (95% CI) |
|---|---|
| **The truth** | **13.9** |
| Target trial emulation | 12.1 (9.6 to 14.5) |
| S-learner | 13.3 (11.8 to 15.4) |
| Doubly robust causal forest | 13.5 (11.5 to 15.4) |

The data are invented. These results say nothing about real stroke care.

## How it works

```mermaid
flowchart LR
  A["<b>1. Data preparation</b><br/>What are we asking,<br/>and of whom?"]
  B["<b>2. Causal discovery</b><br/>What causes what?"]
  C["<b>3. Causal inference</b><br/>How big is the effect,<br/>and how sure are we?"]
  A -- "patients who can<br/>be compared" --> B -- "a causal diagram:<br/>what to adjust for" --> C
```

The second phase makes the third possible. A causal diagram (or DAG) shows what affects what, and
so tells us what must be adjusted for to make a fair comparison.

## The notebooks

Read them in order. Each explains itself, and assumes no knowledge of causal methods.

| Phase | Notebook | What it does |
|---|---|---|
| 1 | [1. Create synthetic data](notebooks/01_create_synthetic_data.ipynb) | Makes the patients, and records the true effect |
| 1 | [2. Prepare the data](notebooks/02_prepare_data.ipynb) | States the question, checks the data, chooses who can be compared |
| 2 | [3. Causal discovery](notebooks/03_causal_discovery.ipynb) | Draws a causal diagram, tests it, and decides what to adjust for |
| 3 | [4. Target trial emulation](notebooks/04_target_trial_emulation.ipynb) | Pairs treated patients with similar untreated ones |
| 3 | [5. S-learner](notebooks/05_s_learner.ipynb) | Asks a model "what if they had not been treated?" |
| 3 | [6. Causal forest](notebooks/06_causal_forest.ipynb) | Combines two models, and looks for who benefits most |
| 3 | [7. Compare and stress-test](notebooks/07_compare_and_stress_test.ipynb) | Compares the answers, then tries to break them |

## Getting started

You need [conda](https://conda-forge.org/download/).

```bash
git clone https://github.com/CausalHealthLab/acer
cd acer
conda env create -f environment.yml
conda activate acer
jupyter lab
```

If you already have an environment called `acer` from an earlier version, remove it first with
`conda env remove -n acer`.

Then open the first notebook. The data files are included, so you can also start at any notebook.

## Working with an AI assistant

[AGENTS.md](AGENTS.md) teaches an AI assistant how to guide you: what to ask, what to check at each
step, how to explain it, and when to stop and let you decide. Many coding assistants read it
automatically. Otherwise, ask yours to read it. For example:

> Read AGENTS.md, then take me through the worked example one step at a time.

> Read AGENTS.md. I have data on patients with [condition] and want to know whether [treatment]
> improves [outcome]. Help me plan the study before we look at any data.

**You make the decisions.** The assistant explains, runs the code and points out problems. What
the question is, what causes what, and what the result means are up to you.

**Before using real patient data,** check that you are allowed to share it with an AI tool. If not,
the assistant can write code for you to run yourself.

## What is in this repository

```
README.md           This page
AGENTS.md           Guide for AI assistants
environment.yml     Every package the notebooks need
notebooks/          The seven notebooks
modules/            create_data.py makes the patients; estimators.py holds a few shared functions
data/               The synthetic data, and files passed between notebooks
results/            Estimates, and figures (recreated when you run the notebooks)
docs/               Background reading
```

## Background reading

- [Glossary](docs/glossary.md)
- [Causal discovery methods](docs/causal_discovery_methods.md)
- [Causal inference methods](docs/causal_inference_methods.md)
- [How the notebooks are written](docs/notebook_guidelines.md)

The synthetic data method comes from
[treatment_effect_examples](https://github.com/CausalHealthLab/treatment_effect_examples).
