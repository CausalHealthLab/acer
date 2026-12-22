# Gate 09 request: 09_sensitivity

**Run:** nb00 | **Prepared by:** ACER agent | **Time:** 2026-12-22T08:08:47+00:00

## What was done
- E-values, negative controls, ACER and DoWhy refuters, alternative adjustment sets, each site with its own variables only, imputation with site indicators, leave-one-site-out.

## Key results (aggregates only)
- Pooled E-value: 2.80 (CI bound: 2.50); RR ≈ 0.59
- expert_dag_set pooled: -0.0546 (-0.0636 to -0.0456)
- all_pretreatment pooled: -0.0736 (-0.0836 to -0.0636)
- unadjusted pooled: -0.0606 (-0.0693 to -0.0518)
- Own variables only, pooled: -0.0648
- imputation_with_site_indicators pooled: -0.0746
- LOSO without site_a: -0.0740
- LOSO without site_b: -0.0703
- LOSO without site_c: -0.0771
- LOSO without site_d: -0.0715

## Gate criteria
- [x] Placebo / random-cause / subset refuters pass at every site: PASS. 0 failures
- [x] DoWhy refuters pass: PASS. 0 failures
- [x] Negative-control outcomes null (CI covers 0): PASS. 0 of 2 non-null

## Problems, surprises, open questions
- None noted.

## Decisions needed from a human
- Methodologist reviews; every failed check must be discussed in the report.

## Agent recommendation
**approve after decisions**

Sign off with:
```
acer signoff 09 --config examples/synthetic_multisite/project.yaml --by "NAME" --decision approve|revise|stop --note "..."
```
