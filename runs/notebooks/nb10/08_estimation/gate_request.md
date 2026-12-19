# Gate 08 request: 08_estimation

**Run:** nb10 | **Prepared by:** ACER agent | **Time:** 2026-12-19T20:58:11+00:00

## What was done
- Estimated ATE at each site with aipw, gcomp, ipw, doubleml on 20 imputed datasets (Rubin's rules); checked balance; pooled by random-effects meta-analysis and on the stacked data.

## Key results (aggregates only)
- site_a aipw: -0.0713 (95% CI -0.0886 to -0.0541); FMI 0.05
- site_b aipw: -0.0840 (95% CI -0.1048 to -0.0632); FMI 0.14
- site_c aipw: -0.0605 (95% CI -0.0799 to -0.0411); FMI 0.09
- site_d aipw: -0.0783 (95% CI -0.0972 to -0.0595); FMI 0.04
- Pooled (aipw, random effects): -0.0732 (95% CI -0.0826 to -0.0637); I² = 1%, τ² = 5.79e-07
- Stacked (aipw, site indicators): -0.0739 (95% CI -0.0836 to -0.0641)

## Gate criteria
- [x] Primary estimator matches SAP/config: PASS. aipw
- [x] Weighted balance |SMD| < 0.1 (mean over imputations): PASS. 0 variable-site pairs imbalanced
- [x] Estimators agree within 2 SE at every site: PASS. ok

## Problems, surprises, open questions
- None noted.

## Decisions needed from a human
- PI reviews estimates, heterogeneity and reliance on imputation.

## Agent recommendation
**approve after decisions**

Sign off with:
```
acer signoff 08 --config examples/synthetic_multisite/project.yaml --by "NAME" --decision approve|revise|stop --note "..."
```
