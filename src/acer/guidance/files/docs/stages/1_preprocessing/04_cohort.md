# Stage 04: Cohort construction (target trial emulation)

## Purpose
Build, at each site, the analysis cohort that emulates the target trial from
stage 01.

## Inputs
- Harmonised data (gate 03 approved).
- Target-trial table from `question.yaml`.

## Steps
1. **Eligibility at time zero**: apply inclusion and exclusion criteria using
   only information available at or before time zero.
2. **Treatment assignment**: new users vs comparator (active comparator
   preferred). Define grace periods.
3. **Baseline covariates**: measured in a look-back window before time zero.
4. **Follow-up and outcome**: from time zero to outcome, censoring event or
   horizon. Record censoring reasons.
5. **Flow diagram**: counts at each step, per site (suppress small cells).
6. **Table 1** by treatment group and site, with standardised mean differences.

## Outputs
Written by `acer`:
- `cohort/<site>.csv` and `imputed/imputed.csv.gz` (patient-level: stay in the
  trusted environment; imputation needs `governance.pooling: row_level`)
- `flow.csv`, `table1.csv`, `missingness.csv`
- `cohort_definition.md` (inclusion rules and missing-data handling)

Prepared by the team, with the agent drafting:
- code lists, look-back windows and grace periods. The engine applies the rules
  in `cohort.inclusion` but cannot check that they match the target trial.

## Gate 04 (human: clinical lead)
- [ ] Cohort definitions match the target-trial table.
- [ ] No covariate is measured after time zero.
- [ ] Each arm at each site has ≥ `privacy.min_cell_size` patients and
      ≥ `cohort.min_events` outcome events (or the site is flagged).

## Agent notes
- Compare each `cohort.inclusion` rule with the target-trial table, line by line,
  and list any that differ or that a site could not apply.
- Say which exclusions depend on something that happens after time zero.
- Baseline imbalance is expected here. Do not change the cohort to remove it.
- This is the last stage before the causal model. Confirm the list "Before
  discovery starts" in `docs/causal_workflow.md`.

## Pitfalls
- Immortal time from defining treatment during follow-up.
- Selection on post-baseline information (e.g. requiring survival to a visit).
- Conditioning on a collider through eligibility (e.g. hospitalised patients only).
