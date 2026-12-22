# Gate 06 request: 06_causal_discovery

**Run:** nb08d | **Prepared by:** ACER agent | **Time:** 2026-12-22T08:14:13+00:00

## What was done
- Shared per-site correlation summaries; per-site FCI; combined FCI over the union of variables with federated subsampling; compared with expert DAG; tested implied independencies where data allow; exploratory cross-checks.

## Key results (aggregates only)
- 22 edges at >= threshold
- 2 untestable pairs
- 3 proposed edits (1 high priority)

## Gate criteria
- [x] Every site summarised (aggregates only): PASS. 4 sites
- [x] Combined graph non-empty: PASS. 22 edges at >= threshold

## Problems, surprises, open questions
- HIGH PRIORITY: proposed add bmi→hf_hosp_2y touches treatment/outcome (found in 100% of subsamples, but no site records bmi, hf_hosp_2y and the expert separating set {age,smoking,egfr,cvd_history,sglt2i} together; on the imputed data the expert's separation is rejected (p = 1.2e-56; model-based, assumes relationships transport across sites))
- 2 possible hidden common causes: bmi ↔ hba1c, cvd_history ↔ smoking. Each needs an accept or reject decision (action add_latent in proposed_edits.csv).
- 2 variable pairs are recorded together at no site; any edge between them is retained by the algorithm and must be judged from background knowledge.

## Decisions needed from a human
- Fill the `decision` column (accept/reject) and `reason` for all 3 rows of proposed_edits.csv, then sign off. Stage 07 builds the working DAG from these decisions.

## Agent recommendation
**approve after decisions**

Sign off with:
```
acer signoff 06 --config examples/synthetic_multisite/project.yaml --by "NAME" --decision approve|revise|stop --note "..."
```
