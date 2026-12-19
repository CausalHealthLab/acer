# Mapping log

## site_a
- WARNING dictionary variables absent at this site: ['egfr', 'cvd_history', 'prescriber_pref', 'weight_change_6m']

## site_b
- renamed: {'age_years': 'age', 'egfr_ckdepi': 'egfr', 'exposure': 'sglt2i', 'outcome_hf': 'hf_hosp_2y'}
- recoded sex: {'M': 1, 'F': 0}
- WARNING dictionary variables absent at this site: ['smoking', 'hba1c', 'cvd_history', 'cataract_surgery_2y']

## site_c
- renamed: {'hba1c_mmol_mol': 'hba1c', 'current_smoker': 'smoking', 'prior_cvd': 'cvd_history'}
- recoded sex: {'male': 1, 'female': 0}
- converted hba1c: mmol/mol -> %
- WARNING dictionary variables absent at this site: ['bmi', 'prescriber_pref', 'weight_change_6m', 'cataract_surgery_2y']

## site_d
- renamed: {'body_mass_index': 'bmi'}
- recoded sex: {1: 1, 2: 0}
- WARNING dictionary variables absent at this site: ['smoking', 'egfr', 'hba1c', 'weight_change_6m']
