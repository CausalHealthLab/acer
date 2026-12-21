# Stage 05: Expert causal model (DAG) and analysis plan

## Purpose
Write down, before estimation, what the team believes causes what. This DAG is
the primary basis for identification. Freeze the statistical analysis plan (SAP).

## Inputs
- Approved cohort and variable dictionary.
- Literature summary from stage 01.

## Steps
1. **Elicit** with `templates/dag_elicitation.md`: start from treatment and
   outcome, add common causes, then causes of either that share a cause,
   mediators, selection nodes, and unmeasured variables (mark `latent: true`).
2. **Encode** as `expert_dag.json` (nodes with roles and tiers, directed
   edges, optional bidirected edges for latent confounding). The same file
   can be exported to dagitty syntax (`acer dag export`) and drawn at
   dagitty.net or in R.
3. **Check** the DAG against temporal tiers (no edge from a later tier to an
   earlier one) and acyclicity (`acer` does this).
4. **Testable implications**: list conditional independencies the DAG implies;
   stage 06 tests them in the data.
5. **SAP v1** (`templates/analysis_plan.md`): estimand, primary adjustment
   strategy, primary and secondary estimators, pooling, missing data,
   sensitivity analyses, negative controls, subgroups. **Freeze it** (hash
   recorded in the manifest).

## Outputs
- `expert_dag.json`, `expert_dag.dagitty`
- `implied_independencies.csv`
- `sap_v1.md` (frozen)

## Gate 05 (human: PI and clinical lead)
- [ ] Every edge has a stated rationale (citation or expert judgement).
- [ ] Unmeasured confounders are drawn, not omitted.
- [ ] SAP names one primary analysis.

## Agent notes
- Draft from literature, but a clinician must approve each edge.
- Prefer drawing an edge when unsure; omitting an edge is the strong assumption.

## Pitfalls
- Omitting arrows from confounders to each other (changes collider structure).
- Treating a mediator as a confounder.
