# Identification

Adjustment set (optimal (O-set, Henckel et al. 2022)): **age, bmi, cvd_history, egfr, smoking**
Valid under working DAG: **True**

Minimal adjustment sets: [['age', 'bmi', 'cvd_history', 'egfr', 'smoking']]
Set from expert DAG (before discovery edits): ['age', 'cvd_history', 'egfr', 'smoking'] (valid under working DAG: False)
DoWhy back-door set (cross-check): ['age', 'bmi', 'cvd_history', 'egfr', 'smoking']

## Which sites record the adjustment set

- site_a: age, bmi, smoking (missing cvd_history, egfr)
- site_b: age, bmi, egfr (missing cvd_history, smoking)
- site_c: age, cvd_history, egfr, smoking (missing bmi)
- site_d: age, bmi, cvd_history (missing egfr, smoking)

## DAG edits applied
- add bmi->hf_hosp_2y (AUTO-DEMO: demo rule: add-edit found in >= 80% of subsamples and the expert's separation is rejected on the imputed data (model-based))

## Paths between treatment and outcome

| path | causal | open given set |
|---|---|---|
| sglt2i - hf_hosp_2y | True | True |
| sglt2i - weight_change_6m - hf_hosp_2y | True | True |
| sglt2i - age - hf_hosp_2y | False | False |
| sglt2i - bmi - hf_hosp_2y | False | False |
| sglt2i - cvd_history - hf_hosp_2y | False | False |
| sglt2i - egfr - hf_hosp_2y | False | False |
| sglt2i - age - bmi - hf_hosp_2y | False | False |
| sglt2i - age - cvd_history - hf_hosp_2y | False | False |
| sglt2i - age - egfr - hf_hosp_2y | False | False |
| sglt2i - bmi - age - hf_hosp_2y | False | False |
| sglt2i - cvd_history - age - hf_hosp_2y | False | False |
| sglt2i - cvd_history - smoking - hf_hosp_2y | False | False |
| sglt2i - egfr - age - hf_hosp_2y | False | False |
| sglt2i - frailty - cvd_history - hf_hosp_2y | False | False |
| sglt2i - hba1c - bmi - hf_hosp_2y | False | False |
| sglt2i - age - cvd_history - smoking - hf_hosp_2y | False | False |
| sglt2i - bmi - age - cvd_history - hf_hosp_2y | False | False |
| sglt2i - bmi - age - egfr - hf_hosp_2y | False | False |
| sglt2i - bmi - sex - cvd_history - hf_hosp_2y | False | False |
| sglt2i - bmi - sex - smoking - hf_hosp_2y | False | False |
| sglt2i - cvd_history - age - bmi - hf_hosp_2y | False | False |
| sglt2i - cvd_history - age - egfr - hf_hosp_2y | False | False |
| sglt2i - cvd_history - sex - bmi - hf_hosp_2y | False | False |
| sglt2i - cvd_history - sex - smoking - hf_hosp_2y | False | False |
| sglt2i - egfr - age - bmi - hf_hosp_2y | False | False |
| sglt2i - egfr - age - cvd_history - hf_hosp_2y | False | False |
| sglt2i - frailty - cvd_history - age - hf_hosp_2y | False | False |
| sglt2i - frailty - cvd_history - smoking - hf_hosp_2y | False | False |
| sglt2i - hba1c - bmi - age - hf_hosp_2y | False | False |
| sglt2i - hba1c - cataract_surgery_2y - age - hf_hosp_2y | False | False |
| sglt2i - age - bmi - sex - cvd_history - hf_hosp_2y | False | False |
| sglt2i - age - bmi - sex - smoking - hf_hosp_2y | False | False |
| sglt2i - age - cataract_surgery_2y - hba1c - bmi - hf_hosp_2y | False | False |
| sglt2i - age - cvd_history - sex - bmi - hf_hosp_2y | False | False |
| sglt2i - age - cvd_history - sex - smoking - hf_hosp_2y | False | False |
| sglt2i - bmi - age - cvd_history - smoking - hf_hosp_2y | False | False |
| sglt2i - bmi - hba1c - cataract_surgery_2y - age - hf_hosp_2y | False | False |
| sglt2i - bmi - sex - cvd_history - age - hf_hosp_2y | False | False |
| sglt2i - bmi - sex - cvd_history - smoking - hf_hosp_2y | False | False |
| sglt2i - bmi - sex - smoking - cvd_history - hf_hosp_2y | False | False |
| sglt2i - cvd_history - sex - bmi - age - hf_hosp_2y | False | False |
| sglt2i - cvd_history - smoking - sex - bmi - hf_hosp_2y | False | False |
| sglt2i - egfr - age - cvd_history - smoking - hf_hosp_2y | False | False |
| sglt2i - frailty - cvd_history - age - bmi - hf_hosp_2y | False | False |
| sglt2i - frailty - cvd_history - age - egfr - hf_hosp_2y | False | False |
| sglt2i - frailty - cvd_history - sex - bmi - hf_hosp_2y | False | False |
| sglt2i - frailty - cvd_history - sex - smoking - hf_hosp_2y | False | False |
| sglt2i - hba1c - bmi - age - cvd_history - hf_hosp_2y | False | False |
| sglt2i - hba1c - bmi - age - egfr - hf_hosp_2y | False | False |
| sglt2i - hba1c - bmi - sex - cvd_history - hf_hosp_2y | False | False |
| sglt2i - hba1c - bmi - sex - smoking - hf_hosp_2y | False | False |
| sglt2i - hba1c - cataract_surgery_2y - age - bmi - hf_hosp_2y | False | False |
| sglt2i - hba1c - cataract_surgery_2y - age - cvd_history - hf_hosp_2y | False | False |
| sglt2i - hba1c - cataract_surgery_2y - age - egfr - hf_hosp_2y | False | False |
| sglt2i - age - bmi - sex - cvd_history - smoking - hf_hosp_2y | False | False |
| sglt2i - age - bmi - sex - smoking - cvd_history - hf_hosp_2y | False | False |
| sglt2i - age - cvd_history - smoking - sex - bmi - hf_hosp_2y | False | False |
| sglt2i - bmi - age - cvd_history - sex - smoking - hf_hosp_2y | False | False |
| sglt2i - bmi - hba1c - cataract_surgery_2y - age - cvd_history - hf_hosp_2y | False | False |
| sglt2i - bmi - hba1c - cataract_surgery_2y - age - egfr - hf_hosp_2y | False | False |
| sglt2i - bmi - sex - cvd_history - age - egfr - hf_hosp_2y | False | False |
| sglt2i - bmi - sex - smoking - cvd_history - age - hf_hosp_2y | False | False |
| sglt2i - cvd_history - age - bmi - sex - smoking - hf_hosp_2y | False | False |
| sglt2i - cvd_history - age - cataract_surgery_2y - hba1c - bmi - hf_hosp_2y | False | False |
| sglt2i - cvd_history - sex - bmi - age - egfr - hf_hosp_2y | False | False |
| sglt2i - cvd_history - smoking - sex - bmi - age - hf_hosp_2y | False | False |
| sglt2i - egfr - age - bmi - sex - cvd_history - hf_hosp_2y | False | False |
| sglt2i - egfr - age - bmi - sex - smoking - hf_hosp_2y | False | False |
| sglt2i - egfr - age - cataract_surgery_2y - hba1c - bmi - hf_hosp_2y | False | False |
| sglt2i - egfr - age - cvd_history - sex - bmi - hf_hosp_2y | False | False |
| sglt2i - egfr - age - cvd_history - sex - smoking - hf_hosp_2y | False | False |
| sglt2i - frailty - cvd_history - sex - bmi - age - hf_hosp_2y | False | False |
| sglt2i - frailty - cvd_history - smoking - sex - bmi - hf_hosp_2y | False | False |
| sglt2i - hba1c - bmi - age - cvd_history - smoking - hf_hosp_2y | False | False |
| sglt2i - hba1c - bmi - sex - cvd_history - age - hf_hosp_2y | False | False |
| sglt2i - hba1c - bmi - sex - cvd_history - smoking - hf_hosp_2y | False | False |
| sglt2i - hba1c - bmi - sex - smoking - cvd_history - hf_hosp_2y | False | False |
| sglt2i - hba1c - cataract_surgery_2y - age - cvd_history - smoking - hf_hosp_2y | False | False |
| sglt2i - age - cataract_surgery_2y - hba1c - bmi - sex - cvd_history - hf_hosp_2y | False | False |
| sglt2i - age - cataract_surgery_2y - hba1c - bmi - sex - smoking - hf_hosp_2y | False | False |
| sglt2i - bmi - hba1c - cataract_surgery_2y - age - cvd_history - smoking - hf_hosp_2y | False | False |
| sglt2i - bmi - sex - smoking - cvd_history - age - egfr - hf_hosp_2y | False | False |
| sglt2i - cvd_history - sex - bmi - hba1c - cataract_surgery_2y - age - hf_hosp_2y | False | False |
| sglt2i - cvd_history - smoking - sex - bmi - age - egfr - hf_hosp_2y | False | False |
| sglt2i - egfr - age - bmi - sex - cvd_history - smoking - hf_hosp_2y | False | False |
| sglt2i - egfr - age - bmi - sex - smoking - cvd_history - hf_hosp_2y | False | False |
| sglt2i - egfr - age - cvd_history - smoking - sex - bmi - hf_hosp_2y | False | False |
| sglt2i - frailty - cvd_history - age - bmi - sex - smoking - hf_hosp_2y | False | False |
| sglt2i - frailty - cvd_history - age - cataract_surgery_2y - hba1c - bmi - hf_hosp_2y | False | False |
| sglt2i - frailty - cvd_history - sex - bmi - age - egfr - hf_hosp_2y | False | False |
| sglt2i - frailty - cvd_history - smoking - sex - bmi - age - hf_hosp_2y | False | False |
| sglt2i - hba1c - bmi - age - cvd_history - sex - smoking - hf_hosp_2y | False | False |
| sglt2i - hba1c - bmi - sex - cvd_history - age - egfr - hf_hosp_2y | False | False |
| sglt2i - hba1c - bmi - sex - smoking - cvd_history - age - hf_hosp_2y | False | False |
| sglt2i - hba1c - cataract_surgery_2y - age - bmi - sex - cvd_history - hf_hosp_2y | False | False |
| sglt2i - hba1c - cataract_surgery_2y - age - bmi - sex - smoking - hf_hosp_2y | False | False |
| sglt2i - hba1c - cataract_surgery_2y - age - cvd_history - sex - bmi - hf_hosp_2y | False | False |
| sglt2i - hba1c - cataract_surgery_2y - age - cvd_history - sex - smoking - hf_hosp_2y | False | False |
| sglt2i - age - cataract_surgery_2y - hba1c - bmi - sex - cvd_history - smoking - hf_hosp_2y | False | False |
| sglt2i - age - cataract_surgery_2y - hba1c - bmi - sex - smoking - cvd_history - hf_hosp_2y | False | False |
| sglt2i - bmi - hba1c - cataract_surgery_2y - age - cvd_history - sex - smoking - hf_hosp_2y | False | False |
| sglt2i - cvd_history - age - cataract_surgery_2y - hba1c - bmi - sex - smoking - hf_hosp_2y | False | False |
| sglt2i - cvd_history - sex - bmi - hba1c - cataract_surgery_2y - age - egfr - hf_hosp_2y | False | False |
| sglt2i - cvd_history - smoking - sex - bmi - hba1c - cataract_surgery_2y - age - hf_hosp_2y | False | False |
| sglt2i - egfr - age - cataract_surgery_2y - hba1c - bmi - sex - cvd_history - hf_hosp_2y | False | False |
| sglt2i - egfr - age - cataract_surgery_2y - hba1c - bmi - sex - smoking - hf_hosp_2y | False | False |
| sglt2i - frailty - cvd_history - sex - bmi - hba1c - cataract_surgery_2y - age - hf_hosp_2y | False | False |
| sglt2i - frailty - cvd_history - smoking - sex - bmi - age - egfr - hf_hosp_2y | False | False |
| sglt2i - hba1c - bmi - sex - smoking - cvd_history - age - egfr - hf_hosp_2y | False | False |
| sglt2i - hba1c - cataract_surgery_2y - age - bmi - sex - cvd_history - smoking - hf_hosp_2y | False | False |
| sglt2i - hba1c - cataract_surgery_2y - age - bmi - sex - smoking - cvd_history - hf_hosp_2y | False | False |
| sglt2i - hba1c - cataract_surgery_2y - age - cvd_history - smoking - sex - bmi - hf_hosp_2y | False | False |
| sglt2i - cvd_history - smoking - sex - bmi - hba1c - cataract_surgery_2y - age - egfr - hf_hosp_2y | False | False |
| sglt2i - egfr - age - cataract_surgery_2y - hba1c - bmi - sex - cvd_history - smoking - hf_hosp_2y | False | False |
| sglt2i - egfr - age - cataract_surgery_2y - hba1c - bmi - sex - smoking - cvd_history - hf_hosp_2y | False | False |
| sglt2i - frailty - cvd_history - age - cataract_surgery_2y - hba1c - bmi - sex - smoking - hf_hosp_2y | False | False |
| sglt2i - frailty - cvd_history - sex - bmi - hba1c - cataract_surgery_2y - age - egfr - hf_hosp_2y | False | False |
| sglt2i - frailty - cvd_history - smoking - sex - bmi - hba1c - cataract_surgery_2y - age - hf_hosp_2y | False | False |
| sglt2i - frailty - cvd_history - smoking - sex - bmi - hba1c - cataract_surgery_2y - age - egfr - hf_hosp_2y | False | False |

## Positivity (first imputed dataset)

| site | n | ps_min_treated | ps_max_control | ps_p01 | ps_p99 | frac_outside_trim | ess_treated | ess_control | max_weight |
|---|---|---|---|---|---|---|---|---|---|
| site_a | 6848 | 0.1019 | 0.9205 | 0.1546 | 0.8545 | 0.0000 | 2926.2546 | 2918.4699 | 12.5749 |
| site_b | 5752 | 0.1000 | 0.8948 | 0.1425 | 0.8461 | 0.0000 | 2318.0811 | 2641.2565 | 10.0029 |
| site_c | 5000 | 0.1456 | 0.8723 | 0.1757 | 0.8418 | 0.0000 | 2257.4755 | 2183.4485 | 7.8291 |
| site_d | 6000 | 0.0929 | 0.8828 | 0.1438 | 0.8619 | 0.0000 | 2516.1818 | 2585.8336 | 10.7632 |
