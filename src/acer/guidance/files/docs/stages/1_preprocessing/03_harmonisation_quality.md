# Stage 03: Harmonisation and data quality

## Purpose
Map every site to one variable dictionary with the same names, units, codes and
meanings, and measure data quality before any modelling.

## Inputs
- Approved data-source cards.
- `config/variables.yaml` (harmonised dictionary; start from `templates/variables.yaml`) and per-site mappings in
  `config/project.yaml` → `sites[*].mapping`.

## Steps
1. **Define the dictionary**: for every variable, a name, type, unit, allowed
   values or range, its **causal role** (treatment, outcome, confounder,
   mediator, effect modifier, instrument, negative control, auxiliary) and its
   **temporal tier** (0 = fixed at birth, 1 = baseline, 2 = treatment,
   3 = post-treatment, 4 = outcome). Tiers feed discovery background knowledge.
   Give role `confounder` to every variable that may enter the adjustment set,
   including causes of the outcome only: other roles are not imputed.
2. **Map** each site's columns to dictionary names: rename, recode categories,
   convert units (e.g. mmol/L ↔ mg/dL), derive variables from code lists.
   Store code lists under version control.
3. **Quality checks** (`acer stage 03` runs these): completeness, range
   violations, implausible values, category coverage, date logic, duplicates,
   distribution shift between sites (standardised differences).
4. **Missing data plan**: describe missingness by site and variable; decide
   complete-case vs multiple imputation; record in the SAP.

## Outputs
Written by `acer`:
- `harmonised/<site>.csv` (patient-level: stays in the trusted environment)
- `qc_summary.csv`, `availability.csv` (which site records which field),
  `between_site_smd.csv`, `mapping_log.md`

Prepared by the team, with the agent drafting:
- the mappings in `project.yaml` and the version-controlled code lists

## Gate 03 (human: data stewards)
- [ ] No variable needed for P, I, C, O or adjustment has > `qc.max_missing`
      missingness without a plan.
- [ ] Range violations explained or fixed.
- [ ] Cross-site differences are explainable (population vs coding).

## Agent notes
- Propose mappings; humans approve them. A wrong mapping is the most common
  silent error in multi-site studies.
- When two sites disagree wildly on a variable's distribution, suspect coding
  first and population second.

## Pitfalls
- Unit mix-ups inside one site.
- "Missing = absent" coding of diagnoses (no code ≠ no disease).
- Lab values measured only in sicker patients (informative missingness).
