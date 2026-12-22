# Gate 04 request: 04_cohort

**Run:** nb06a | **Prepared by:** ACER agent | **Time:** 2026-12-22T08:09:19+00:00

## What was done
- Applied eligibility and missing-data rules; built flow and Table 1; multiply imputed fields that sites do not record.

## Key results (aggregates only)
- site_a: treated 3388, control 3460, events 346 / 561
- site_b: treated 2725, control 3027, events 344 / 595
- site_c: treated 2527, control 2473, events 225 / 345
- site_d: treated 2992, control 3008, events 345 / 538

## Gate criteria
- [x] Each arm >= 10 patients at every site: PASS. 
- [x] >= 20 outcome events per arm at every site: PASS. 
- [x] No covariate measured after time zero (tiers 0-1 only in Table 1): PASS. enforced by variable dictionary tiers; clinical lead to confirm windows
- [x] Site-missing fields imputed (row-level pooling approved at gate 02): PASS. governance.pooling = row_level

## Problems, surprises, open questions
- site_a: not applied (field not recorded): egfr >= 15: eligibility differs from other sites
- site_d: not applied (field not recorded): egfr >= 15: eligibility differs from other sites
- Baseline imbalance (|SMD| > 0.1) present: expected under confounding; adjustment must remove it (checked in stage 08).

## Decisions needed from a human
- Clinical lead confirms cohort matches the target trial.
- Methodologist accepts the imputation model and its transportability assumption.

## Agent recommendation
**approve after decisions**

Sign off with:
```
acer signoff 04 --config examples/synthetic_multisite/project.yaml --by "NAME" --decision approve|revise|stop --note "..."
```
