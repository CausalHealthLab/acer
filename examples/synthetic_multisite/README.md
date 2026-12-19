# Synthetic four-site example with overlapping fields

Fictional data for testing ACER; **no real patients**. Four "hospitals" with
adults with type 2 diabetes starting drug A (`sglt2i`) or an active comparator.
Outcome: heart-failure hospitalisation within 2 years.

Each site records the core (age, sex, treatment, outcome) plus four of the other
eight fields. Every site misses at least one confounder in the true adjustment
set, so **no single site can identify the effect**: the causal structure and the
adjustment only come together when the sites are combined.

| File | What it is |
|---|---|
| `generate_data.py` | Simulator. Writes `site_a..d.csv` and `truth.json` (true ATE per site from potential outcomes, and the fields each site records). |
| `true_dag.json` | The data-generating DAG (ground truth for scoring discovery). |
| `expert_dag.json` | The DAG handed to the pipeline at stage 05. It **omits** `bmi → hf_hosp_2y` and `bmi → weight_change_6m`, so the expert adjustment set is biased and stage 06 has something to find. It also declares a latent `frailty` node. |
| `variables.yaml` | Harmonised dictionary with roles and temporal tiers. |
| `project.yaml` | Runnable study config: site mappings, each site's `unavailable` fields, pooling mode. |
| `evaluate.py` | Scores a run: skeleton precision/recall/F1, orientation accuracy, estimate bias and CI coverage. |

## Who records what

| Field | site_a | site_b | site_c | site_d |
|---|:-:|:-:|:-:|:-:|
| age, sex, sglt2i, hf_hosp_2y | ✓ | ✓ | ✓ | ✓ |
| smoking | ✓ | | ✓ | |
| bmi | ✓ | ✓ | | ✓ |
| egfr | | ✓ | ✓ | |
| hba1c | ✓ | | ✓ | |
| cvd_history | | | ✓ | ✓ |
| prescriber_pref | | ✓ | | ✓ |
| weight_change_6m | | ✓ | | |
| cataract_surgery_2y | ✓ | | | ✓ |
| **Confounders missing** | cvd, egfr | smoking, cvd | bmi | smoking, egfr |

Pairwise field overlap (shared ÷ union) is 0.45 or 0.60, mean 0.53. Every
true edge has both ends recorded together at some site. Seven pairs (all
true non-edges) are recorded together nowhere; two of them are among the
discovery variables (smoking–prescriber preference, HbA1c–prescriber
preference) and are reported as untestable.

## How the sites differ

| | site_a | site_b | site_c | site_d |
|---|---|---|---|---|
| n | 7,000 | 6,000 | 5,000 | 6,000 |
| Mean age | 60 | 66 | 57 | 63 |
| % male | 45 | 50 | 40 | 55 |
| Column names | harmonised | `age_years`, `egfr_ckdepi`, `exposure`, `outcome_hf` | `current_smoker`, `prior_cvd`, `hba1c_mmol_mol` | `body_mass_index` |
| Sex coding | 0/1 | M/F | male/female | 1 = male, 2 = female |
| HbA1c units | % | – | mmol/mol | – |
| Sporadic missing BMI | 2% | 4% | – | 0% |

Only the root distributions (age, sex) differ between sites; every other
mechanism is shared. That is the transportability assumption the imputation
relies on. It holds here by construction; in real data it must be argued for.

Built-in checks: an instrument (`prescriber_pref`), a mediator
(`weight_change_6m`, must not be adjusted for), and a negative-control outcome
(`cataract_surgery_2y`, no effect of treatment).

Make harder variants by editing `SITES` (fields, sizes, populations) and `BETA`
in `generate_data.py`, for example by removing the only site that records two
confounders together.

## Which random seed, and why

The default data seed is 11. The earlier default, 2026, happened to draw data in
which even a complete-data AIPW with the correct adjustment set missed the true
pooled effect by about −11 per 1,000: about 3 standard errors, from sampling
alone. A teaching example on that draw makes every correct method look worse than
it is, so the default was changed to a typical draw. Across 40 independent
replicates of one site (n = 6,000), complete-data AIPW with the correct set
had a mean error of +3.7 per 1,000 (SD 8.7), and the unadjusted difference had a
mean error of +15.0 per 1,000. Change the seed with
`python generate_data.py --seed N` to see the spread for yourself.

