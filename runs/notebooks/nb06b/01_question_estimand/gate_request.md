# Gate 01 request: 01_question_estimand

**Run:** nb06b | **Prepared by:** ACER agent | **Time:** 2026-12-22T08:09:25+00:00

## What was done
- Validated causal question and estimand from config/question file.

## Key results (aggregates only)
- Estimand: {'treatment': 'sglt2i', 'outcome': 'hf_hosp_2y', 'estimand': 'ATE', 'scale': 'risk_difference', 'negative_control_outcomes': ['cataract_surgery_2y']}

## Gate criteria
- [x] Treatment and outcome named: PASS. sglt2i -> hf_hosp_2y
- [x] Estimand and scale named: PASS. ATE on risk_difference
- [x] No TBD fields in question file: PASS. none

## Problems, surprises, open questions
- No filled templates/causal_question.yaml linked (question.file). Fine for the demo; required for a real study.

## Decisions needed from a human
- PI confirms treatment strategies, time zero, comparator and estimand.

## Agent recommendation
**approve after decisions**

Sign off with:
```
acer signoff 01 --config examples/synthetic_multisite/project.yaml --by "NAME" --decision approve|revise|stop --note "..."
```
