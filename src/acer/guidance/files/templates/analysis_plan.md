# Statistical analysis plan (SAP)

Version: v1 | Frozen on: | Hash (filled by ACER):

1. **Estimand** (from question.yaml):
2. **Data sources and multi-site mode** (federated / pooled):
3. **Cohort** (reference cohort_definition.md):
4. **Causal model**: expert_dag.json version; how discovery results may change it (only via gate 06).
5. **Identification**: adjustment strategy (minimal set / all pre-treatment confounders); fallback if not identified.
6. **Primary estimator**: e.g. AIPW, 5-fold cross-fitting, gradient boosting nuisances, influence-function SE.
7. **Secondary estimators**: g-computation, stabilised IPW, (TMLE).
8. **Positivity handling**: trimming threshold or overlap weights (and the changed estimand).
9. **Pooling**: random-effects (DL / REML + HKSJ); heterogeneity measures; prediction interval.
10. **Missing data**: complete case / MI (m =, variables in imputation model).
11. **Subgroups / effect modification** (pre-specified only):
12. **Sensitivity analyses**: E-value; negative controls (named); refuters; alternative DAG; leave-one-site-out; missing data.
13. **Multiplicity and interpretation**: what result would change practice; how null results are reported.
14. **Deviations**: any change after freezing is logged in decision_log.md with reason.
