# Cohort definition

Inclusion (applied in order; a rule on a field a site does not record is not applied there):
- `age >= 18`
- `egfr >= 15`

Missing data: complete_case on the fields each site records.

Fields a site does not record: multiply imputed from the other sites (m = 20, 10 chained-equation cycles, site effects: False) on: age, sex, smoking, bmi, egfr, hba1c, cvd_history, sglt2i, hf_hosp_2y.
