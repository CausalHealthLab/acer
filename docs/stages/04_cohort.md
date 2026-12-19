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
- `cohort/<site>.csv`
- `flow.csv`, `table1.csv`
- `cohort_definition.md` (code lists and windows; reproducible)

## Gate 04 (human: clinical lead)
- [ ] Cohort definitions match the target-trial table.
- [ ] No covariate is measured after time zero.
- [ ] Each arm at each site has ≥ `privacy.min_cell_size` patients and
      ≥ `cohort.min_events` outcome events (or the site is flagged).

## Pitfalls
- Immortal time from defining treatment during follow-up.
- Selection on post-baseline information (e.g. requiring survival to a visit).
- Conditioning on a collider through eligibility (e.g. hospitalised patients only).
