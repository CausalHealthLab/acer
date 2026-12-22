# Overview: roles, stages, gates, artefacts

For researchers and AI agents. This page covers who does what and how work is signed
off. [Structuring causal discovery and causal inference](causal_workflow.md) explains how
the stages fit together, and the [reference](reference.md) lists commands, settings and files.

## Roles

| Role | Who | Responsibilities |
|---|---|---|
| **Principal investigator (PI)** | Human | Owns the question, signs gates 01, 05, 08 and 10. |
| **Clinical lead** | Human | Domain knowledge: DAG elicitation, plausibility of discovered edges, cohort definitions. Signs gates 04 and 05. |
| **Data steward** (one per site) | Human | Access, governance, variable mapping, data-quality sign-off. Signs gates 02 and 03. |
| **Methodologist / statistician** | Human | SAP, estimator choice, sensitivity plan. Signs gates 07 and 09. |
| **ACER agent** | AI | Drafts, runs code, checks, documents, writes gate requests. Signs nothing. |

One person can hold several roles in a small study. A role must be filled by
a named human before the stage that needs it.

## The ten stages

Stages 01-04 are data pre-processing, 05-06 causal discovery and 07-10 causal inference.

| # | Stage | Main output | Gate |
|---|---|---|---|
| 01 | [Question & estimand](stages/1_preprocessing/01_question_estimand.md) | `question.yaml`, target-trial table | human (PI) |
| 02 | [Data sources & governance](stages/1_preprocessing/02_data_sources.md) | data-source cards, approvals register | human (data stewards) |
| 03 | [Harmonisation & quality](stages/1_preprocessing/03_harmonisation_quality.md) | harmonised datasets, QC report | human (data stewards) |
| 04 | [Cohort construction](stages/1_preprocessing/04_cohort.md) | analysis cohort per site, flow diagram | human (clinical lead) |
| 05 | [Expert causal model](stages/2_discovery/05_expert_dag.md) | `expert_dag.json`, SAP v1 frozen | human (PI + clinical lead) |
| 06 | [Causal discovery](stages/2_discovery/06_causal_discovery.md) | discovered graphs, edge stability, proposed DAG edits | human (clinical lead decides edits) |
| 07 | [Identification](stages/3_inference/07_identification.md) | adjustment set(s), positivity report | human (methodologist) |
| 08 | [Estimation](stages/3_inference/08_estimation.md) | per-site and pooled effects | human (PI) |
| 09 | [Sensitivity & refutation](stages/3_inference/09_sensitivity.md) | E-values, negative controls, refuters, heterogeneity | human (methodologist) |
| 10 | [Reporting](stages/3_inference/10_reporting.md) | report, results package | human (PI) |

## Gate types

- **human**: the agent writes `gate_request.md` and stops. A human runs
  `acer signoff NN --by NAME --decision approve|revise|stop --note "..."`,
  which writes `signoff.json`.
- **auto**: the agent proceeds if every listed criterion passes, and records
  the check in the manifest. (No stage is auto by default; studies may relax
  gates 03 and 06 in `project.yaml` once the pipeline is trusted.)
- **An approval covers one run.** Rerunning a stage, changing a setting it uses, or
  rerunning an earlier stage ends the approval, and the work must be signed again
  (see [When an approval stops counting](reference.md#when-an-approval-stops-counting)).
- **demo**: `--auto-approve-demo` writes signoffs with `"by": "AUTO-DEMO"`.
  The final report carries a banner saying so. Never use on real data.

## Artefact contract

```
runs/<run_id>/
  decision_log.md
  <NN_stage>/
    manifest.json        # stage, started/finished, config hash, inputs, outputs, code version
    gate_request.md      # agent's summary for the human
    signoff.json         # human decision
    ...stage outputs
```

`manifest.json` records the SHA-256 of the config and of each input, so any
number in the report can be traced back to the data and code that produced it.

## Multi-dataset strategy

Healthcare causal questions usually span datasets that differ in population,
coding and measurement. ACER treats each dataset as a **site** and keeps them
separate until a deliberate pooling step:

1. **Harmonise** to a common variable dictionary (`config/variables.yaml`),
   ideally mapped from a common data model such as OMOP CDM.
2. **Discover** per site and across sites combined, then compare: edges stable across sites are stronger
   evidence; edges that differ suggest effect modification, measurement
   differences, or selection.
3. **Estimate** per site with the same adjustment set and estimator, then pool
   by random-effects meta-analysis. The built-in stage 08 imputes missing fields from
   other sites first, so it needs row-level pooling. If only aggregates may leave a
   site, run the estimator inside each site and pool the results. Pooled individual-level analysis with a site
   indicator is a secondary analysis where governance allows.
4. **Interpret heterogeneity** with site-level covariates and, where the target
   population differs, transportability methods.

## Order of reading for a new team

1. This file.
2. [Structuring causal discovery and causal inference](causal_workflow.md).
3. `AGENTS.md`, to see what the AI agent may and may not do.
4. [Methods guide](background/methods_guide.md), when choosing methods.
5. Stage guides, as you reach them, with the [reference](reference.md) to hand.

An AI agent reads `AGENTS.md` first, then this file, then `causal_workflow.md`.
