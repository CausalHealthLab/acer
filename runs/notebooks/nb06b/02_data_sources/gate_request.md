# Gate 02 request: 02_data_sources

**Run:** nb06b | **Prepared by:** ACER agent | **Time:** 2026-12-21T10:16:40+00:00

## What was done
- Inventoried site files (schema and row counts only; no row-level data read).

## Key results (aggregates only)
- site_a: 7000 rows, 9 columns
- site_b: 6000 rows, 9 columns
- site_c: 5000 rows, 9 columns
- site_d: 6000 rows, 9 columns

## Gate criteria
- [x] All site files present: PASS. 4/4 present
- [x] Disclosure rule configured: PASS. min_cell_size=10
- [x] Pooling mode recorded: PASS. governance.pooling = row_level

## Problems, surprises, open questions
- site_a: no data-source card linked (sites[].card); use templates/data_source_card.md
- site_b: no data-source card linked (sites[].card); use templates/data_source_card.md
- site_c: no data-source card linked (sites[].card); use templates/data_source_card.md
- site_d: no data-source card linked (sites[].card); use templates/data_source_card.md
- Sites record different fields (see declared_unavailable). Discovery is federated (aggregates only); estimation needs row-level pooling for imputation.

## Decisions needed from a human
- Data stewards confirm approvals cover this question, and the pooling mode (governance.pooling = row_level): row_level lets harmonised rows be stacked for imputation.

## Agent recommendation
**approve after decisions**

Sign off with:
```
acer signoff 02 --config examples/synthetic_multisite/project.yaml --by "NAME" --decision approve|revise|stop --note "..."
```
