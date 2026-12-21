# Gate 07 request: 07_identification

**Run:** nb08b | **Prepared by:** ACER agent | **Time:** 2026-12-21T10:19:23+00:00

## What was done
- Built working DAG from gate-06 decisions; computed adjustment sets; cross-checked with DoWhy; checked positivity.

## Key results (aggregates only)
- Adjustment set: ['age', 'bmi', 'cvd_history', 'egfr', 'smoking']
- DoWhy back-door set: ['age', 'bmi', 'cvd_history', 'egfr', 'smoking']
- site_a: ESS treated 2926, control 2918, max weight 12.6
- site_b: ESS treated 2318, control 2641, max weight 10.0
- site_c: ESS treated 2257, control 2183, max weight 7.8
- site_d: ESS treated 2516, control 2586, max weight 10.8

## Gate criteria
- [x] Working DAG valid: PASS. ok
- [x] Effect identified by back-door adjustment: PASS. optimal (O-set, Henckel et al. 2022)
- [x] Adjustment set available for estimation (recorded, or imputable under row-level pooling): PASS. sites recording the full set: none
- [x] Positivity adequate (<5% outside trim bounds at every site): PASS. max fraction outside = 0.000

## Problems, surprises, open questions
- Adjustment set changed because of discovery edits: expert ['age', 'cvd_history', 'egfr', 'smoking'] -> working ['age', 'bmi', 'cvd_history', 'egfr', 'smoking']. Stage 09 re-estimates with the expert set as a sensitivity analysis.
- No site records the whole adjustment set: every estimate depends on imputed values and on the transportability assumption.

## Decisions needed from a human
- Methodologist approves the adjustment set and positivity handling.

## Agent recommendation
**approve after decisions**

Sign off with:
```
acer signoff 07 --config examples/synthetic_multisite/project.yaml --by "NAME" --decision approve|revise|stop --note "..."
```
