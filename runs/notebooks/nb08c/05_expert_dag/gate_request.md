# Gate 05 request: 05_expert_dag

**Run:** nb08c | **Prepared by:** ACER agent | **Time:** 2026-12-21T10:19:59+00:00

## What was done
- Loaded expert DAG from examples/synthetic_multisite/expert_dag.json; validated; exported dagitty; derived 41 testable implied independencies.

## Key results (aggregates only)
- 13 nodes, 25 edges

## Gate criteria
- [x] DAG acyclic and respects tiers: PASS. ok
- [x] Every edge has a rationale: PASS. ok
- [x] Observed DAG nodes exist in the dictionary: PASS. ok
- [ ] SAP linked and frozen: FAIL. no `sap:` path in config

## Problems, surprises, open questions
- Latent (unmeasured) nodes declared: ['frailty']. Good practice; identification will avoid them.
- No SAP linked. Fill templates/analysis_plan.md and set `sap:` in the config before real use.

## Decisions needed from a human
- PI and clinical lead approve every edge and the SAP.

## Agent recommendation
**revise**

Sign off with:
```
acer signoff 05 --config examples/synthetic_multisite/project.yaml --by "NAME" --decision approve|revise|stop --note "..."
```
