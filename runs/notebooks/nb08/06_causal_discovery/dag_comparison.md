# Discovery vs expert DAG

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
