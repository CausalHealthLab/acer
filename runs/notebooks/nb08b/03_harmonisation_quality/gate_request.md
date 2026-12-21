# Gate 03 request: 03_harmonisation_quality

**Run:** nb08b | **Prepared by:** ACER agent | **Time:** 2026-12-21T10:19:11+00:00

## What was done
- Harmonised 4 sites to the variable dictionary; ran QC; built the field-availability matrix.

## Key results (aggregates only)
- site_a: 7000 rows, 8 of 12 fields recorded
- site_b: 6000 rows, 8 of 12 fields recorded
- site_c: 5000 rows, 8 of 12 fields recorded
- site_d: 6000 rows, 8 of 12 fields recorded
- Sites recording every field: none

## Gate criteria
- [x] No recorded variable > 20% missing: PASS. 0 variable-site pairs over threshold
- [x] No out-of-range values: PASS. 0 variable-site pairs with out-of-range values
- [x] Fields absent at each site match its declared `unavailable` list: PASS. ok
- [x] Every dictionary variable recorded at one or more sites: PASS. ok

## Problems, surprises, open questions
- site_a/bmi: 2.2% missing
- site_b/bmi: 4.1% missing
- site_b/age: |SMD vs other sites| = 0.60 (population difference or coding?)
- site_c/age: |SMD vs other sites| = 0.59 (population difference or coding?)
- smoking is recorded at 2 of 4 sites
- bmi is recorded at 3 of 4 sites
- egfr is recorded at 2 of 4 sites
- hba1c is recorded at 2 of 4 sites
- cvd_history is recorded at 2 of 4 sites
- prescriber_pref is recorded at 2 of 4 sites
- weight_change_6m is recorded at 1 of 4 sites
- cataract_surgery_2y is recorded at 2 of 4 sites

## Decisions needed from a human
- Data stewards approve the variable mappings in mapping_log.md and the availability matrix.
- Explain large between-site differences (see between_site_smd.csv).

## Agent recommendation
**approve after decisions**

Sign off with:
```
acer signoff 03 --config examples/synthetic_multisite/project.yaml --by "NAME" --decision approve|revise|stop --note "..."
```
