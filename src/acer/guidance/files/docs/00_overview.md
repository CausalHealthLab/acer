# Overview: roles, stages, gates, artefacts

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
2. **Discover** per site, then compare: edges stable across sites are stronger
   evidence; edges that differ suggest effect modification, measurement
   differences, or selection.
3. **Estimate** per site with the same adjustment set and estimator, then pool
   by random-effects meta-analysis (works under federated constraints, only
   aggregates leave a site). Pooled individual-level analysis with a site
   indicator is a secondary analysis where governance allows.
4. **Interpret heterogeneity** with site-level covariates and, where the target
   population differs, transportability methods.

## Order of reading for a new team

1. This file. 2. `AGENTS.md`. 3. `docs/background/methods_guide.md`. 4. Stage files as you reach them.
