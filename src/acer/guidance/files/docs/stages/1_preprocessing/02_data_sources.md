# Stage 02: Data sources and governance

## Purpose
Know exactly what each dataset is, who may use it, how, and whether it can
answer the stage 01 question.

## Inputs
- Approved `question.yaml`.
- Candidate datasets (EHR extracts, registries, claims, trial data, biobanks).

## Steps
1. **One data-source card per dataset** (`templates/data_source_card.md`):
   provenance, population, period, coding systems (ICD-10, SNOMED CT, Read,
   ATC, LOINC), data model (OMOP CDM, i2b2, PCORnet, bespoke), size, known
   quirks, access route.
2. **Governance**: ethics/IRB approval, data-sharing agreements, legal basis
   (e.g. UK GDPR Art. 6 and 9, HIPAA), trusted research environment rules,
   output-checking rules (minimum cell size), whether row-level data can leave
   the site. Record in `approvals_register.md`.
3. **Fitness for purpose**: can each source define the population, treatment,
   comparator, outcome and key confounders? Mark each as yes / proxy / no.
4. **Decide the multi-site mode**: federated (aggregates only), pooled
   (row-level centralised), or hybrid. This decides which stage 08 pooling
   options are available. In `project.yaml` this is `governance.pooling`:
   `row_level` or `aggregates`. The built-in stage 08 needs `row_level`; with
   `aggregates`, estimate inside each site and combine the results (see
   `docs/reference.md`, Limits to know about).

## Outputs
Written by `acer`:
- `site_inventory.csv` (row counts, column names and declared unavailable fields)

Prepared by the team, with the agent drafting:
- `data_source_cards/<site>.md`, linked from `sites[].card`
- `approvals_register.md`
- `fitness_matrix.csv` (rows: sites; columns: P, I, C, O, each confounder)

## Gate 02 (human: data steward per site)
- [ ] Every site has a valid approval covering this question.
- [ ] Output rules are written into `project.yaml` → `privacy`.
- [ ] Every site can define P, I, C, O (at least by proxy, documented).

## Agent notes
- You may profile metadata and schema. Do not open row-level data until the
  approval is registered.
- Flag sites missing a key confounder: they may still be used, with a
  sensitivity analysis planned in stage 09.

## Pitfalls
- Same patients appearing in two sources (linkage overlap) → double counting.
- Coding changes over time (ICD-9 → ICD-10, QOF changes) within a source.
