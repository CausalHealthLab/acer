> **DEMO RUN.** Gates were auto-approved (`AUTO-DEMO`). Synthetic data only. Not valid for any real-world conclusion.

# Synthetic demo: SGLT2i vs comparator and heart-failure hospitalisation

Run `demo` · config hash `7584fe4f75574ff9`

## 1. Main result

Estimand: **ATE** of `sglt2i` on `hf_hosp_2y`, risk difference scale.

Pooled AIPW estimate (random effects, 4 sites): **-0.0732** (95% CI -0.0826 to -0.0637; HKSJ -0.0886 to -0.0577). Heterogeneity I² = 1%, τ² = 5.79e-07; 95% prediction interval -0.0942 to -0.0521.

E-value: 2.80 for the point estimate, 2.50 for the CI bound (strength of association, on the risk-ratio scale, that an unmeasured confounder would need with both treatment and outcome to explain the result away).

## 2. Question and data

| site | path | exists | n_rows | n_columns | data_source_card | declared_unavailable |
|---|---|---|---|---|---|---|
| site_a | data/raw/site_a.csv | True | 7000 | 9 |  | egfr;cvd_history;prescriber_pref;weight_change_6m |
| site_b | data/raw/site_b.csv | True | 6000 | 9 |  | smoking;hba1c;cvd_history;cataract_surgery_2y |
| site_c | data/raw/site_c.csv | True | 5000 | 9 |  | bmi;prescriber_pref;weight_change_6m;cataract_surgery_2y |
| site_d | data/raw/site_d.csv | True | 6000 | 9 |  | smoking;egfr;hba1c;weight_change_6m |

### Fields recorded at each site

| variable | site_a | site_b | site_c | site_d |
|---|---|---|---|---|
| age | True | True | True | True |
| sex | True | True | True | True |
| smoking | True | False | True | False |
| bmi | True | True | False | True |
| egfr | False | True | True | False |
| hba1c | True | False | True | False |
| cvd_history | False | False | True | True |
| prescriber_pref | False | True | False | True |
| sglt2i | True | True | True | True |
| weight_change_6m | False | True | False | False |
| hf_hosp_2y | True | True | True | True |
| cataract_surgery_2y | True | False | False | True |

### Cohort flow

| site | step | n |
|---|---|---|
| site_a | harmonised records | 7000 |
| site_a | inclusion: age >= 18 | 7000 |
| site_a | not applied (field not recorded): egfr >= 15 | 7000 |
| site_a | complete cases on 8 analysis variables | 6848 |
| site_b | harmonised records | 6000 |
| site_b | inclusion: age >= 18 | 6000 |
| site_b | inclusion: egfr >= 15 | 5999 |
| site_b | complete cases on 8 analysis variables | 5752 |
| site_c | harmonised records | 5000 |
| site_c | inclusion: age >= 18 | 5000 |
| site_c | inclusion: egfr >= 15 | 5000 |
| site_c | complete cases on 8 analysis variables | 5000 |
| site_d | harmonised records | 6000 |
| site_d | inclusion: age >= 18 | 6000 |
| site_d | not applied (field not recorded): egfr >= 15 | 6000 |
| site_d | complete cases on 8 analysis variables | 6000 |

### Baseline characteristics

| site | variable | treated | control | smd |
|---|---|---|---|---|
| site_a | N | 3388 | 3460 |  |
| site_a | age | 58.80 (10.03) | 61.57 (9.92) | -0.2780 |
| site_a | sex | 1585 (46.8%) | 1496 (43.2%) | 0.0710 |
| site_a | smoking | 937 (27.7%) | 876 (25.3%) | 0.0530 |
| site_a | bmi | 32.52 (4.34) | 30.25 (4.43) | 0.5190 |
| site_a | hba1c | 8.38 (0.99) | 8.02 (1.00) | 0.3570 |
| site_b | N | 2725 | 3027 |  |
| site_b | age | 64.90 (10.02) | 67.49 (9.85) | -0.2610 |
| site_b | sex | 1415 (51.9%) | 1471 (48.6%) | 0.0670 |
| site_b | bmi | 32.38 (4.40) | 30.04 (4.28) | 0.5400 |
| site_b | egfr | 76.10 (15.13) | 72.26 (15.16) | 0.2530 |
| site_b | prescriber_pref | 1663 (61.0%) | 1255 (41.5%) | 0.3990 |
| site_c | N | 2527 | 2473 |  |
| site_c | age | 55.80 (9.61) | 58.17 (9.97) | -0.2420 |
| site_c | sex | 996 (39.4%) | 930 (37.6%) | 0.0370 |
| site_c | smoking | 683 (27.0%) | 643 (26.0%) | 0.0230 |
| site_c | egfr | 81.62 (15.02) | 77.09 (14.92) | 0.3030 |
| site_c | hba1c | 8.39 (1.00) | 8.02 (0.99) | 0.3640 |
| site_c | cvd_history | 482 (19.1%) | 281 (11.4%) | 0.2160 |
| site_d | N | 2992 | 3008 |  |
| site_d | age | 61.62 (9.76) | 64.22 (10.07) | -0.2620 |
| site_d | sex | 1686 (56.4%) | 1601 (53.2%) | 0.0630 |
| site_d | bmi | 32.58 (4.31) | 30.20 (4.36) | 0.5480 |
| site_d | cvd_history | 756 (25.3%) | 465 (15.5%) | 0.2450 |
| site_d | prescriber_pref | 1834 (61.3%) | 1216 (40.4%) | 0.4270 |

## 3. Causal model

Expert DAG (stage 05) in dagitty syntax:

```
dag {
  age
  sex
  smoking
  bmi
  egfr
  hba1c
  cvd_history
  prescriber_pref
  frailty [latent]
  sglt2i [exposure]
  weight_change_6m
  hf_hosp_2y [outcome]
  cataract_surgery_2y
  age -> bmi
  age -> egfr
  age -> cvd_history
  age -> sglt2i
  age -> hf_hosp_2y
  age -> cataract_surgery_2y
  sex -> smoking
  sex -> bmi
  sex -> cvd_history
  smoking -> cvd_history
  smoking -> hf_hosp_2y
  bmi -> hba1c
  bmi -> sglt2i
  egfr -> sglt2i
  egfr -> hf_hosp_2y
  hba1c -> sglt2i
  hba1c -> cataract_surgery_2y
  cvd_history -> sglt2i
  cvd_history -> hf_hosp_2y
  prescriber_pref -> sglt2i
  frailty -> sglt2i
  frailty -> cvd_history
  sglt2i -> weight_change_6m
  sglt2i -> hf_hosp_2y
  weight_change_6m -> hf_hosp_2y
}
```

### Discovery vs expert DAG

Variables: age, sex, smoking, bmi, egfr, hba1c, cvd_history, prescriber_pref, sglt2i, hf_hosp_2y
Algorithm: causal-learn FCI over the union of variables with the federated overlap Fisher-z test (alpha=0.01, max conditioning set 3); 20 federated subsamples of 80%; edge kept if found in >= 60%.

## Coverage

Pairs recorded together at no site (untestable; only the expert DAG can settle them): 2: hba1c–prescriber_pref, prescriber_pref–smoking

## Summary

- **agree**: 17: age→bmi, age→cvd_history, age→egfr, age→hf_hosp_2y, age→sglt2i, bmi←sex, bmi→sglt2i, cvd_history→hf_hosp_2y, cvd_history←sex, cvd_history→sglt2i, egfr→hf_hosp_2y, egfr→sglt2i, hba1c→sglt2i, hf_hosp_2y←sglt2i, hf_hosp_2y←smoking, prescriber_pref→sglt2i, sex→smoking
- **data only**: 1: bmi→hf_hosp_2y
- **expert only**: 0
- **orientation conflict**: 0
- **possible hidden cause**: 2: bmi↔hba1c, cvd_history↔smoking
- **untestable**: 2: hba1c↔prescriber_pref, prescriber_pref↔smoking

Implied independencies of the expert DAG: 20; testable at some site: 17; rejected after Holm correction: 0.

## Exploratory cross-checks (one imputed dataset)

- ges: 20 edges; skeleton agreement with FCI consensus (Jaccard) 0.83
- notears: 3 edges; skeleton agreement with FCI consensus (Jaccard) 0.14
- lingam: 21 edges; skeleton agreement with FCI consensus (Jaccard) 0.79

### Proposed edits and decisions

| action | from | to | evidence | freq | n_sites_comeasured | sepset_testable | mi_test_p | affects_adjustment | priority | decision | decided_by | reason |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| add_latent | bmi | hba1c | bmi ↔ hba1c in 100% of subsamples: a possible unmeasured common cause; the expert DAG draws bmi → hba1c. Missed weak associations can also produce this mark, so judge it clinically. accept = add an unmeasured common cause and keep the arrow; if a direct arrow is the better explanation, reject | 1.0000 | 1 | False |  | False | normal | reject | AUTO-DEMO | demo rule: not auto-accepted |
| add | bmi | hf_hosp_2y | found in 100% of subsamples, but no site records bmi, hf_hosp_2y and the expert separating set {age,smoking,egfr,cvd_history,sglt2i} together; on the imputed data the expert's separation is rejected (p = 1.2e-56; model-based, assumes relationships transport across sites) | 1.0000 | 3 | False | 0.0000 | True | high | accept | AUTO-DEMO | demo rule: add-edit found in >= 80% of subsamples and the expert's separation is rejected on the imputed data (model-based) |
| add_latent | cvd_history | smoking | cvd_history ↔ smoking in 100% of subsamples: a possible unmeasured common cause; the expert DAG draws smoking → cvd_history. Missed weak associations can also produce this mark, so judge it clinically. accept = add an unmeasured common cause and keep the arrow; if a direct arrow is the better explanation, reject | 1.0000 | 1 | False |  | False | normal | reject | AUTO-DEMO | demo rule: not auto-accepted |

## 4. Identification

Adjustment set (optimal (O-set, Henckel et al. 2022)): `age, bmi, cvd_history, egfr, smoking`; valid under working DAG: True. DoWhy back-door set (cross-check): `['age', 'bmi', 'cvd_history', 'egfr', 'smoking']`. Sites recording the whole set: none.

| site | n | ps_min_treated | ps_max_control | ps_p01 | ps_p99 | frac_outside_trim | ess_treated | ess_control | max_weight |
|---|---|---|---|---|---|---|---|---|---|
| site_a | 6848 | 0.1019 | 0.9205 | 0.1546 | 0.8545 | 0.0000 | 2926.2546 | 2918.4699 | 12.5749 |
| site_b | 5752 | 0.1000 | 0.8948 | 0.1425 | 0.8461 | 0.0000 | 2318.0811 | 2641.2565 | 10.0029 |
| site_c | 5000 | 0.1456 | 0.8723 | 0.1757 | 0.8418 | 0.0000 | 2257.4755 | 2183.4485 | 7.8291 |
| site_d | 6000 | 0.0929 | 0.8828 | 0.1438 | 0.8619 | 0.0000 | 2516.1818 | 2585.8336 | 10.7632 |

## 5. Estimates

| site | estimator | estimate | se | ci_low | ci_high | fmi | n | n_treated |
|---|---|---|---|---|---|---|---|---|
| site_a | aipw | -0.0713 | 0.0088 | -0.0886 | -0.0541 | 0.0515 | 6848 | 3388 |
| site_b | aipw | -0.0840 | 0.0106 | -0.1048 | -0.0632 | 0.1359 | 5752 | 2725 |
| site_c | aipw | -0.0605 | 0.0099 | -0.0799 | -0.0411 | 0.0878 | 5000 | 2527 |
| site_d | aipw | -0.0783 | 0.0096 | -0.0972 | -0.0595 | 0.0414 | 6000 | 2992 |
| site_a | gcomp | -0.0710 | 0.0085 | -0.0877 | -0.0544 | 0.0580 | 6848 | 3388 |
| site_b | gcomp | -0.0854 | 0.0114 | -0.1078 | -0.0629 | 0.1038 | 5752 | 2725 |
| site_c | gcomp | -0.0616 | 0.0117 | -0.0846 | -0.0387 | 0.0499 | 5000 | 2527 |
| site_d | gcomp | -0.0785 | 0.0087 | -0.0955 | -0.0616 | 0.0389 | 6000 | 2992 |
| site_a | ipw | -0.0723 | 0.0092 | -0.0902 | -0.0543 | 0.0589 | 6848 | 3388 |
| site_b | ipw | -0.0853 | 0.0110 | -0.1069 | -0.0636 | 0.1263 | 5752 | 2725 |
| site_c | ipw | -0.0622 | 0.0101 | -0.0820 | -0.0423 | 0.0813 | 5000 | 2527 |
| site_d | ipw | -0.0801 | 0.0100 | -0.0998 | -0.0605 | 0.0373 | 6000 | 2992 |
| site_a | doubleml | -0.0715 | 0.0088 | -0.0888 | -0.0543 | 0.0563 | 6848 | 3388 |
| site_b | doubleml | -0.0852 | 0.0106 | -0.1060 | -0.0643 | 0.1419 | 5752 | 2725 |
| site_c | doubleml | -0.0618 | 0.0099 | -0.0811 | -0.0424 | 0.0901 | 5000 | 2527 |
| site_d | doubleml | -0.0784 | 0.0096 | -0.0973 | -0.0596 | 0.0408 | 6000 | 2992 |

FMI: fraction of missing information, the share of each estimate's variance due to imputed values.

Balance after weighting (max |SMD| per site): site_a: 0.004, site_b: 0.004, site_c: 0.005, site_d: 0.009

## 6. Sensitivity analyses

### E-values

| analysis | site | rr | rr_ci_low | rr_ci_high | e_value_point | e_value_ci |
|---|---|---|---|---|---|---|
| e_value | site_a | 0.5800 | 0.4785 | 0.6815 | 2.8415 | 2.2952 |
| e_value | site_b | 0.5864 | 0.4841 | 0.6887 | 2.8019 | 2.2621 |
| e_value | site_c | 0.5833 | 0.4498 | 0.7169 | 2.8208 | 2.1372 |
| e_value | site_d | 0.5813 | 0.4807 | 0.6820 | 2.8332 | 2.2931 |
| e_value | pooled | 0.5870 | 0.5334 | 0.6406 | 2.7985 | 2.4970 |

### Negative-control outcomes

| outcome | site | estimate | ci_low | ci_high | passed |
|---|---|---|---|---|---|
| cataract_surgery_2y | site_a | 0.0094 | -0.0034 | 0.0221 | True |
| cataract_surgery_2y | site_d | 0.0045 | -0.0085 | 0.0175 | True |

### Refuters

| site | refuter | expected | mean | sd | reps | passed |
|---|---|---|---|---|---|---|
| site_a | placebo_treatment | 0.0000 | 0.0050 | 0.0053 | 10 | True |
| site_a | random_common_cause | -0.0713 | -0.0725 | 0.0001 | 5 | True |
| site_a | data_subset | -0.0713 | -0.0699 | 0.0033 | 10 | True |
| site_b | placebo_treatment | 0.0000 | 0.0037 | 0.0120 | 10 | True |
| site_b | random_common_cause | -0.0840 | -0.0835 | 0.0002 | 5 | True |
| site_b | data_subset | -0.0840 | -0.0842 | 0.0066 | 10 | True |
| site_c | placebo_treatment | 0.0000 | 0.0027 | 0.0089 | 10 | True |
| site_c | random_common_cause | -0.0605 | -0.0590 | 0.0001 | 5 | True |
| site_c | data_subset | -0.0605 | -0.0572 | 0.0038 | 10 | True |
| site_d | placebo_treatment | 0.0000 | 0.0000 | 0.0074 | 10 | True |
| site_d | random_common_cause | -0.0783 | -0.0744 | 0.0002 | 5 | True |
| site_d | data_subset | -0.0783 | -0.0742 | 0.0044 | 10 | True |

### DoWhy refuters (one imputed dataset)

| refuter | estimate | new_effect | expected | p_value | passed |
|---|---|---|---|---|---|
| placebo_treatment_refuter | -0.0742 | 0.0000 | 0.0000 | 0.4998 | True |
| random_common_cause | -0.0742 | -0.0742 | -0.0742 | 0.4007 | True |
| data_subset_refuter | -0.0742 | -0.0732 | -0.0742 | 0.3584 | True |

### Each site alone, with only the variables it records

| site | adjustment | missing | valid_under_working_dag | estimate | ci_low | ci_high |
|---|---|---|---|---|---|---|
| site_a | age,bmi,smoking | cvd_history,egfr | False | -0.0635 | -0.0801 | -0.0470 |
| site_b | age,bmi,egfr | cvd_history,smoking | False | -0.0664 | -0.0857 | -0.0472 |
| site_c | age,cvd_history,egfr,smoking | bmi | False | -0.0450 | -0.0625 | -0.0274 |
| site_d | age,bmi,cvd_history | egfr,smoking | False | -0.0849 | -0.1033 | -0.0665 |
| pooled | own variables |  | False | -0.0648 | -0.0807 | -0.0488 |

### Imputation model

| analysis | site | estimate | ci_low | ci_high | fmi |
|---|---|---|---|---|---|
| imputation_with_site_indicators | site_a | -0.0770 | -0.0954 | -0.0587 | 0.1379 |
| imputation_with_site_indicators | site_b | -0.0839 | -0.1042 | -0.0636 | 0.0532 |
| imputation_with_site_indicators | site_c | -0.0606 | -0.0797 | -0.0415 | 0.0586 |
| imputation_with_site_indicators | site_d | -0.0776 | -0.0963 | -0.0588 | 0.0319 |
| imputation_with_site_indicators | pooled | -0.0746 | -0.0842 | -0.0650 |  |

### Alternative adjustment sets

| analysis | site | adjustment | estimate | ci_low | ci_high |
|---|---|---|---|---|---|
| expert_dag_set | site_a | age,cvd_history,egfr,smoking | -0.0547 | -0.0711 | -0.0383 |
| expert_dag_set | site_b | age,cvd_history,egfr,smoking | -0.0625 | -0.0822 | -0.0428 |
| expert_dag_set | site_c | age,cvd_history,egfr,smoking | -0.0450 | -0.0625 | -0.0274 |
| expert_dag_set | site_d | age,cvd_history,egfr,smoking | -0.0582 | -0.0770 | -0.0394 |
| expert_dag_set | pooled | age,cvd_history,egfr,smoking | -0.0546 | -0.0636 | -0.0456 |
| all_pretreatment | site_a | age,bmi,cvd_history,egfr,hba1c,sex,smoking | -0.0733 | -0.0910 | -0.0557 |
| all_pretreatment | site_b | age,bmi,cvd_history,egfr,hba1c,sex,smoking | -0.0838 | -0.1046 | -0.0629 |
| all_pretreatment | site_c | age,bmi,cvd_history,egfr,hba1c,sex,smoking | -0.0599 | -0.0791 | -0.0406 |
| all_pretreatment | site_d | age,bmi,cvd_history,egfr,hba1c,sex,smoking | -0.0796 | -0.1004 | -0.0587 |
| all_pretreatment | pooled | age,bmi,cvd_history,egfr,hba1c,sex,smoking | -0.0736 | -0.0836 | -0.0636 |
| unadjusted | site_a |  | -0.0599 | -0.0758 | -0.0439 |
| unadjusted | site_b |  | -0.0700 | -0.0889 | -0.0511 |
| unadjusted | site_c |  | -0.0504 | -0.0680 | -0.0328 |
| unadjusted | site_d |  | -0.0634 | -0.0813 | -0.0455 |
| unadjusted | pooled |  | -0.0606 | -0.0693 | -0.0518 |

### Leave one site out

| left_out | estimate | ci_low | ci_high | I2 |
|---|---|---|---|---|
| site_a | -0.0740 | -0.0878 | -0.0603 | 0.3235 |
| site_b | -0.0703 | -0.0809 | -0.0597 | 0.0000 |
| site_c | -0.0771 | -0.0880 | -0.0663 | 0.0000 |
| site_d | -0.0715 | -0.0841 | -0.0589 | 0.2394 |

## 7. Limitations (fill in)

- Untestable assumptions: no unmeasured confounding beyond the DAG, correct DAG, positivity, consistency, no interference.
- Discovery and estimation used the same data; discovered edits should be treated as exploratory.
- Fields not recorded at a site were multiply imputed from other sites, assuming relationships transport across sites; variable pairs recorded together at no site could not be tested.
- Measurement and coding differences between sites.

## 8. Sign-offs

| Stage | Status |
|---|---|
| 01_question_estimand | approve by AUTO-DEMO [DEMO] |
| 02_data_sources | approve by AUTO-DEMO [DEMO] |
| 03_harmonisation_quality | approve by AUTO-DEMO [DEMO] |
| 04_cohort | approve by AUTO-DEMO [DEMO] |
| 05_expert_dag | approve by AUTO-DEMO [DEMO] |
| 06_causal_discovery | approve by AUTO-DEMO [DEMO] |
| 07_identification | approve by AUTO-DEMO [DEMO] |
| 08_estimation | approve by AUTO-DEMO [DEMO] |
| 09_sensitivity | approve by AUTO-DEMO [DEMO] |

## 9. Decision log

| # | Time (UTC) | Stage | Decision | Why | By |
|---|---|---|---|---|---|
| 1 | 2026-12-19T20:44:05+00:00 | 01 | Stage 01 run | gate type human; criteria passed | agent |
| 2 | 2026-12-19T20:44:05+00:00 | 01 | Gate 01: approve | auto-approved in demo mode (synthetic data only) | AUTO-DEMO |
| 3 | 2026-12-19T20:44:05+00:00 | 02 | Stage 02 run | gate type human; criteria passed | agent |
| 4 | 2026-12-19T20:44:05+00:00 | 02 | Gate 02: approve | auto-approved in demo mode (synthetic data only) | AUTO-DEMO |
| 5 | 2026-12-19T20:44:05+00:00 | 03 | Stage 03 run | gate type human; criteria passed | agent |
| 6 | 2026-12-19T20:44:05+00:00 | 03 | Gate 03: approve | auto-approved in demo mode (synthetic data only) | AUTO-DEMO |
| 7 | 2026-12-19T20:44:13+00:00 | 04 | Multiple imputation of site-missing fields (m=20) | no site records the whole adjustment set; assumes relationships transport across sites | agent |
| 8 | 2026-12-19T20:44:13+00:00 | 04 | Stage 04 run | gate type human; criteria passed | agent |
| 9 | 2026-12-19T20:44:13+00:00 | 04 | Gate 04: approve | auto-approved in demo mode (synthetic data only) | AUTO-DEMO |
| 10 | 2026-12-19T20:44:13+00:00 | 05 | Stage 05 run | gate type human; criteria not all passed | agent |
| 11 | 2026-12-19T20:44:13+00:00 | 05 | Gate 05: approve | auto-approved in demo mode (synthetic data only) | AUTO-DEMO |
| 12 | 2026-12-19T20:44:17+00:00 | 06 | Stage 06 run | gate type human; criteria not all passed | agent |
| 13 | 2026-12-19T20:44:17+00:00 | 06 | Gate 06: approve | auto-approved in demo mode (synthetic data only) | AUTO-DEMO |
| 14 | 2026-12-19T20:44:17+00:00 | 07 | DAG edit add bmi->hf_hosp_2y | demo rule: add-edit found in >= 80% of subsamples and the expert's separation is rejected on the imputed data (model-based) | AUTO-DEMO |
| 15 | 2026-12-19T20:44:17+00:00 | 07 | Stage 07 run | gate type human; criteria passed | agent |
| 16 | 2026-12-19T20:44:17+00:00 | 07 | Gate 07: approve | auto-approved in demo mode (synthetic data only) | AUTO-DEMO |
| 17 | 2026-12-19T20:44:30+00:00 | 08 | Stage 08 run | gate type human; criteria passed | agent |
| 18 | 2026-12-19T20:44:30+00:00 | 08 | Gate 08: approve | auto-approved in demo mode (synthetic data only) | AUTO-DEMO |
| 19 | 2026-12-19T20:44:37+00:00 | 09 | Stage 09 run | gate type human; criteria passed | agent |
| 20 | 2026-12-19T20:44:37+00:00 | 09 | Gate 09: approve | auto-approved in demo mode (synthetic data only) | AUTO-DEMO |
| 21 | 2026-12-19T20:44:37+00:00 | 10 | Stage 10 run | gate type human; criteria passed | agent |
| 22 | 2026-12-19T20:44:37+00:00 | 10 | Gate 10: approve | auto-approved in demo mode (synthetic data only) | AUTO-DEMO |
| 23 | 2026-12-22T08:06:15+00:00 | 01 | Stage 01 run | gate type human; criteria passed | agent |
| 24 | 2026-12-22T08:06:15+00:00 | 01 | Gate 01: approve | auto-approved in demo mode (synthetic data only) | AUTO-DEMO |
| 25 | 2026-12-22T08:06:15+00:00 | 02 | Stage 02 run | gate type human; criteria passed | agent |
| 26 | 2026-12-22T08:06:15+00:00 | 02 | Gate 02: approve | auto-approved in demo mode (synthetic data only) | AUTO-DEMO |
| 27 | 2026-12-22T08:06:15+00:00 | 03 | Stage 03 run | gate type human; criteria passed | agent |
| 28 | 2026-12-22T08:06:15+00:00 | 03 | Gate 03: approve | auto-approved in demo mode (synthetic data only) | AUTO-DEMO |
| 29 | 2026-12-22T08:06:23+00:00 | 04 | Multiple imputation of site-missing fields (m=20) | no site records the whole adjustment set; assumes relationships transport across sites | agent |
| 30 | 2026-12-22T08:06:23+00:00 | 04 | Stage 04 run | gate type human; criteria passed | agent |
| 31 | 2026-12-22T08:06:23+00:00 | 04 | Gate 04: approve | auto-approved in demo mode (synthetic data only) | AUTO-DEMO |
| 32 | 2026-12-22T08:06:23+00:00 | 05 | Stage 05 run | gate type human; criteria not all passed | agent |
| 33 | 2026-12-22T08:06:23+00:00 | 05 | Gate 05: approve | auto-approved in demo mode (synthetic data only) | AUTO-DEMO |
| 34 | 2026-12-22T08:06:27+00:00 | 06 | Stage 06 run | gate type human; criteria passed; edit decisions pending | agent |
| 35 | 2026-12-22T08:06:27+00:00 | 06 | Gate 06: approve | auto-approved in demo mode (synthetic data only) | AUTO-DEMO |
| 36 | 2026-12-22T08:06:27+00:00 | 07 | DAG edit add bmi->hf_hosp_2y | demo rule: add-edit found in >= 80% of subsamples and the expert's separation is rejected on the imputed data (model-based) | AUTO-DEMO |
| 37 | 2026-12-22T08:06:27+00:00 | 07 | Stage 07 run | gate type human; criteria passed | agent |
| 38 | 2026-12-22T08:06:27+00:00 | 07 | Gate 07: approve | auto-approved in demo mode (synthetic data only) | AUTO-DEMO |
| 39 | 2026-12-22T08:06:40+00:00 | 08 | Stage 08 run | gate type human; criteria passed | agent |
| 40 | 2026-12-22T08:06:40+00:00 | 08 | Gate 08: approve | auto-approved in demo mode (synthetic data only) | AUTO-DEMO |
| 41 | 2026-12-22T08:06:47+00:00 | 09 | Stage 09 run | gate type human; criteria passed | agent |
| 42 | 2026-12-22T08:06:47+00:00 | 09 | Gate 09: approve | auto-approved in demo mode (synthetic data only) | AUTO-DEMO |

## Appendix: reporting checklist

Complete STROBE + RECORD (+ RECORD-PE for drug studies) and TARGET (target trial emulation) items and attach.
