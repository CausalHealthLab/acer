"""Commentary for the notebooks, written from the executed outputs (data seed 11). Writes commentary.json."""
import json
from pathlib import Path

def fig(short, long):
    return f"\n\n**Suggested captions.** *Short:* {short} *Long:* {long}"

C = {}

# ---------------------------------------------------------------- 00
C["00_end_to_end:status"] = ("All ten stages ran and every gate shows `approve by AUTO-DEMO [DEMO]`. These approvals are "
    "automatic and only valid because the data are synthetic; in a real study each line would carry a named person's sign-off.")
C["00_end_to_end:availability"] = ("The adjustment set chosen at stage 07 is age, BMI, CVD history, eGFR and smoking, and "
    "**no site records all five**. Each site lacks one or two of them, so every site-level analysis depends on values "
    "borrowed from the other sites." + fig(
    "Fields recorded at each of the four sites.",
    "Field availability at four synthetic hospitals. Each column is a site and each row a harmonised field; dark cells are "
    "recorded. Fields marked * form the adjustment set derived from the working causal diagram. No site records the whole "
    "adjustment set."))
C["00_end_to_end:estimates"] = ("At every site the AIPW estimate is negative (fewer hospitalisations with an SGLT2 "
    "inhibitor), and every 95% confidence interval contains the site's true effect. The pooled estimate is −0.0732 "
    "(95% CI −0.0826 to −0.0637) against a true pooled effect of −0.0749. The fraction of missing information (FMI: "
    "the share of an estimate's variance that comes from uncertainty in imputed values) ranges from 0.0414 (site_d) "
    "to 0.1359 (site_b).")
C["00_end_to_end:per1000"] = ("Per 1,000 patients over 2 years, starting an SGLT2 inhibitor rather than the comparator "
    "is estimated to prevent 73.2 heart-failure hospitalisations (95% CI 63.7 to 82.6), against a true value of 74.9. "
    "Site estimates range from 60.5 fewer (site_c) to 84.0 fewer (site_b), each close to its own true value.")
C["00_end_to_end:forest"] = ("Each site's estimate sits close to its true value (open diamond), and the pooled interval "
    "is narrower than any single site's." + fig(
    "Per-site and pooled effect of SGLT2 inhibitors on heart-failure hospitalisation, with true values.",
    "Average treatment effect of starting an SGLT2 inhibitor versus an active comparator on 2-year heart-failure "
    "hospitalisation, as risk difference per 1,000 patients, estimated by cross-fitted AIPW with multiple imputation "
    "(m = 20, Rubin's rules) at four synthetic sites and pooled by DerSimonian–Laird random-effects meta-analysis. "
    "Squares and filled diamond: estimates with 95% confidence intervals. Open diamonds: true effects known from the "
    "simulation. Dotted line: no effect."))
C["00_end_to_end:compare"] = ("Only the primary analysis, which combines the sites to impute missing confounders and uses "
    "the DAG revised by discovery, is close to the truth (−0.0732 vs −0.0749). Using the expert DAG's adjustment set "
    "gives −0.0546, and its interval (−0.0636 to −0.0456) excludes the truth: leaving out BMI biases the effect "
    "towards zero. Analysing each site alone with only its own fields gives −0.0648; its interval (−0.0807 to "
    "−0.0488) still contains the truth, but the point estimate is further from it and the interval is wider than "
    "the primary analysis.")
C["00_end_to_end:conclusion"] = """**Aim 1.** All ten stages ran end to end in demo mode, with every gate recorded as an automatic demo approval.

**Aim 2.** The pooled average treatment effect is −0.0732 (95% CI −0.0826 to −0.0637), or 73.2 fewer heart-failure hospitalisations per 1,000 patients over 2 years. It covers the true effect (−0.0749), and every site's interval covers that site's true effect.

**Aim 3.** Combining the sites matters at two points. Discovery needed all four sites to find the BMI → heart-failure edge the expert diagram omitted. Estimation needed imputation from other sites, because no site records all five confounders. Without the edge, the estimate (−0.0546) excludes the truth. Without pooling, each site alone gives an estimate further from the truth and less precise (−0.0648, 95% CI −0.0807 to −0.0488).

**Limitations.** The data are simulated, with mechanisms identical across sites, so transportability (the assumption that lets imputation borrow across sites) holds by construction; in real data it has to be argued for. The demo rule, not a clinician, accepted the discovery edit. There is no unmeasured confounding in the simulation, so this notebook says nothing about how the method behaves when there is. These results show the workflow recovering a known effect, not evidence about real SGLT2 inhibitors."""

# ---------------------------------------------------------------- 01
P = "01_question_and_data_sources:"
C[P+"template"] = ("The template asks for the PICO elements, the full target-trial specification (eligibility, "
    "strategies, assignment, time zero, follow-up, outcome, contrast), the estimand, known confounders and effect "
    "modifiers, negative controls, threats to answerability and preregistration. Every field is `TBD` or empty until "
    "the team fills it in.")
C[P+"question"] = ("The demo study asks for the average treatment effect (ATE) of `sglt2i` on `hf_hosp_2y` on the "
    "risk-difference scale, with `cataract_surgery_2y` as a negative-control outcome. `file` is `None`: no filled "
    "question template is linked.")
C[P+"gate01"] = ("All three gate-01 criteria pass. The request still notes that no filled question template is linked "
    "(acceptable for the demo, required for a real study), and asks the PI to confirm treatment strategies, time zero, "
    "comparator and estimand. The recommendation is *approve after decisions*.")
C[P+"blocked"] = "Stage 02 refuses to run because gate 01 is still awaiting sign-off, and the error says how to sign off."
C[P+"signoff"] = ("Gate 01 is now approved by `AUTO-DEMO`; the `[DEMO]` tag stops this approval being mistaken for a "
    "real one.")
C[P+"inventory"] = ("All four files are present (7,000, 6,000, 5,000 and 6,000 rows) and each has 9 columns. Each "
    "site's steward has declared four dictionary fields the site does not record; the lists differ between sites. "
    "Pooling mode is `row_level`, which is what later allows imputation across sites.")
C[P+"columns"] = ("Only `patient_id` and `sex` have the same name at every site. Some differences are naming only "
    "(site_b's `age_years`, `exposure`, `outcome_hf`; site_c's `current_smoker`, `prior_cvd`; site_d's "
    "`body_mass_index`) and are mapped in stage 03. Others are genuine gaps: for example, only site_b has "
    "`weight_change_6m`.")
C[P+"gate"] = ("All three gate-02 criteria pass. The open issues are the missing data-source cards and the governance "
    "decision on pooling: stacking harmonised rows across sites must be covered by each site's approvals.")
C[P+"log"] = ("The decision log has three entries so far: the stage 01 run, the demo approval of gate 01, and the stage "
    "02 run. Stage 02 is not yet signed off.")
C[P+"conclusion"] = """**Aim 1.** The causal question (ATE of SGLT2 inhibitors on 2-year heart-failure hospitalisation, risk difference, with a negative-control outcome) passed all gate-01 criteria. It still needs a filled target-trial template before real use.

**Aim 2.** All four site files were inventoried from their headers and row counts alone. Each site lacks four of the twelve dictionary fields, and only two column names are identical across sites.

**Aim 3.** Stage 02 was blocked until gate 01 was signed, and every run and sign-off is recorded in the decision log.

**Limitations.** Sign-offs here are automatic demo approvals. The data-source cards and the governance approval for pooling rows across sites are placeholders."""

# ---------------------------------------------------------------- 03
P = "03_harmonisation_quality:"
C[P+"dictionary"] = ("The dictionary defines 12 analysis variables plus an identifier. Seven are confounders, one an "
    "instrument (`prescriber_pref`), one a mediator (`weight_change_6m`) measured after treatment (tier 3), the "
    "treatment (tier 2), the outcome and a negative-control outcome (tier 4). Continuous variables carry units and "
    "plausible ranges, which the quality check uses.")
C[P+"differences"] = ("Sex is coded four ways (`0/1`, `F/M`, `female/male`, `1/2`). HbA1c is recorded at only two "
    "sites: at site_a in % (mean 8.2) and at site_c in mmol/mol (mean 66.19).")
C[P+"harmonise_c"] = ("For site_c the log records three renames, the sex recode and the HbA1c unit conversion. It also "
    "warns that four dictionary fields are absent: BMI, prescriber preference, weight change and cataract surgery.")
C[P+"conversion"] = ("After conversion, site_c's mean HbA1c is 8.21%, close to site_a's 8.2%, so the conversion is on "
    "the right scale. The fields site_c lacks match exactly what its data steward declared.")
C[P+"availability_table"] = ("Every site records the four core fields (age, sex, treatment, outcome) and four others. "
    "Smoking, eGFR, HbA1c, CVD history, prescriber preference and cataract surgery are each recorded at two sites, BMI "
    "at three, and weight change at one.")
C[P+"availability_fig"] = ("Pairwise overlap is 0.45 or 0.60, with a mean of 0.53: about half the fields any two sites "
    "hold are shared." + fig(
    "Fields recorded at each site after harmonisation.",
    "Availability of the 12 harmonised fields at four synthetic sites after mapping to the shared dictionary (✓ and "
    "dark cell = recorded). Each site records the four core fields plus four others; mean pairwise overlap (shared "
    "fields ÷ fields at either site) is 0.53."))
C[P+"missing"] = ("Among recorded fields the only missing values are in BMI: 2.2% at site_a and 4.1% at site_b. Every "
    "other recorded field is complete. `NaN` marks fields the site does not record, which are not counted as missing.")
C[P+"oor"] = "No recorded value at any site falls outside the dictionary's plausible range."
C[P+"ids"] = "There are no duplicate patient identifiers at any site."
C[P+"smd"] = ("Two values exceed the 0.5 threshold, both for age: site_b is older than the other sites (SMD 0.60) and "
    "site_c younger (−0.59). eGFR differs in the matching directions (−0.34 and 0.34), as expected because kidney "
    "function falls with age. These look like population differences, not coding errors, but a data steward should "
    "confirm that." + fig(
    "Between-site differences in each harmonised field.",
    "Standardised mean difference (SMD) of each harmonised field at each site compared with the other sites that "
    "record it. Dotted lines mark ±0.5, the threshold above which the quality check flags a difference for review. "
    "Fields a site does not record have no point."))
C[P+"gate"] = ("All four gate-03 criteria pass: no recorded field is more than 20% missing, there are no out-of-range "
    "values, absent fields match the declared lists, and every field is recorded at one or more sites. The open items "
    "for a human are the age differences at site_b and site_c and approval of the mappings.")
C[P+"conclusion"] = """**Aim 1.** The sites code sex four ways and HbA1c in two units, and each records a different set of fields.

**Aim 2.** Harmonising site_c renamed three columns, recoded sex and converted HbA1c; its converted mean (8.21%) matches site_a's (8.2%).

**Aim 3.** All four sites passed the stage-03 checks. No site records every field: mean pairwise field overlap is 0.53, and weight change is recorded at one site only. Recorded fields are almost complete, the exception being BMI (2.2% and 4.1% missing at two sites). Ages differ between sites (|SMD| up to 0.60), which is consistent with different populations.

**Limitations.** The quality checks catch values outside a range, not plausible-looking wrong values, so mappings still need human review. With synthetic data, the "population difference or coding error" question cannot really arise."""

# ---------------------------------------------------------------- 04
P = "04_cohort:"
C[P+"rules"] = ("Two inclusion criteria apply (age ≥ 18 and eGFR ≥ 15). Complete-case analysis applies to the "
    "recorded fields. Imputation uses m = 20 datasets with 10 iterations each and no site effects. Cells below 10 "
    "patients are suppressed.")
C[P+"flow"] = ("The eGFR rule cannot be applied at site_a or site_d, which do not record eGFR. Elsewhere it excluded "
    "one patient (site_b). The complete-case step removed 152 patients at site_a and 247 at site_b, and none at "
    "site_c or site_d.")
C[P+"excluded"] = ("Exclusions are 2.2% at site_a, 4.1% at site_b and 0% at site_c and site_d. All are under the 5% "
    "threshold that would need human approval. The analysis cohorts are 6,848, 5,752, 5,000 and 6,000 patients.")
C[P+"site_mix"] = ("The cohorts differ in age and sex mix. Mean age ranges from 57.0 years (site_c) to 66.3 years "
    "(site_b), and the share of men from 38.5% (site_c) to 54.8% (site_d) of each site's analysis cohort.")
C[P+"table1"] = ("At site_d, 2,992 patients started an SGLT2 inhibitor and 3,008 the comparator. Treated patients were "
    "younger (mean 61.62 vs 64.22 years, SMD −0.262). They also had a higher BMI (32.58 vs 30.20 kg/m², SMD 0.548), "
    "more prior CVD (756 of 2,992, 25.3%, vs 465 of 3,008, 15.5%; SMD 0.245) and more often a prescriber who prefers "
    "the drug (61.3% vs 40.4%, SMD 0.427).")
C[P+"smd"] = ("Before adjustment several variables are imbalanced (|SMD| > 0.1) at every site, as expected when "
    "prescribing depends on patient characteristics. Stage 08 checks that weighting removes this." + fig(
    "Baseline imbalance between treatment arms at each site.",
    "Standardised mean difference (SMD) between patients starting an SGLT2 inhibitor and those starting the "
    "comparator, for each baseline field recorded at each site, before any adjustment. Dotted lines mark ±0.1, the "
    "conventional balance threshold."))
C[P+"events"] = ("Every arm at every site has at least 2,473 patients and 225 events, so nothing needs suppressing. "
    "Crude 2-year risk is lower with an SGLT2 inhibitor at every site, for example 11.5% vs 17.9% at site_d. These "
    "crude risks are not adjusted for confounding.")
C[P+"missingness"] = ("The table shows the share of each field that was imputed. A value of 1.0 means the site does not "
    "record the field, so every value there is imputed. Each confounder other than age and sex is wholly imputed at "
    "one or two sites. Every other entry is 0: the sporadic BMI gaps were removed by complete-case analysis "
    "before imputation.")
C[P+"imputed"] = ("There are 20 imputed datasets of 23,600 patients each, and the assertion confirms that no missing "
    "values remain.")
C[P+"imputation_check"] = ("Imputed means differ from other sites' recorded means in the directions the cohort mix "
    "suggests. Smoking is recorded only at site_a and site_c and imputed at site_b and site_d, "
    "which have more men (50.2% and 54.8%, against 45.0% and 38.5%); their imputed smoking prevalences are 0.275 and "
    "0.274, against 0.265 at both recording sites. Imputed CVD history is highest at site_b (0.231), the oldest "
    "cohort (mean 66.3 years). The y-axes span narrow ranges, so these differences are small in absolute "
    "terms." + fig(
    "Recorded and imputed means of five confounders by site.",
    "Mean of each of five confounders at each synthetic site, averaged over 20 imputed datasets. Circles: the site "
    "records the field. Crosses: the site does not record it and every value is imputed from the other sites by "
    "chained equations. Each panel has its own y-axis scale."))
C[P+"gate"] = ("All four gate-04 criteria pass. The request flags that the eGFR eligibility rule could not be applied "
    "at site_a and site_d. It also asks a methodologist to accept the imputation model and its transportability "
    "assumption.")
C[P+"conclusion"] = """**Aim 1.** The analysis cohorts are 6,848 (site_a), 5,752 (site_b), 5,000 (site_c) and 6,000 (site_d) patients. At most 4.1% were excluded at any site: one patient on eGFR and the rest at the complete-case step. The eGFR criterion could not be applied at the two sites that do not record eGFR, so eligibility differs slightly between sites.

**Aim 2.** Treated patients differ from comparator patients at baseline (for example BMI SMD 0.548 at site_d), consistent with confounding by indication. Every arm has enough events for estimation.

**Aim 3.** Fields each site lacks were imputed (m = 20), and the imputed means follow the sites' differences in age and sex mix.

**Limitations.** Imputation assumes that relationships between variables are the same at every site. It holds here by construction; in real data it cannot be fully checked, because the field in question is never observed at the site that lacks it."""

# ---------------------------------------------------------------- 05
P = "05_expert_dag:"
C[P+"load"] = ("The expert DAG has 13 nodes and 25 edges, each with a rationale, and declares one latent node, "
    "`frailty`, with edges into treatment and CVD history. Its description says it deliberately omits "
    "BMI → heart failure and BMI → weight change.")
C[P+"draw"] = ("Validation finds no problems." + fig(
    "Expert causal diagram for the SGLT2 inhibitor question.",
    "Directed acyclic graph proposed by the clinical team before seeing outcome data, laid out by time tier (left: "
    "fixed characteristics; right: outcomes). Arrows denote assumed direct causal effects. `frailty` is assumed but "
    "unmeasured. Treatment `sglt2i`, outcome `hf_hosp_2y`."))
C[P+"bad"] = ("Adding hf_hosp_2y → egfr produces two errors: a cycle through treatment, weight change and outcome, and "
    "an edge from tier 4 back to tier 1.")
C[P+"adjust"] = ("Under the expert DAG the optimal and only minimal adjustment set is age, CVD history, eGFR and "
    "smoking. Adjusting for all pre-treatment variables would add BMI, HbA1c and sex.")
C[P+"adjust_sites"] = ("Only site_c records the whole expert set. The other three each lack two of its four "
    "variables.")
C[P+"paths"] = ("There are 2 causal and 96 non-causal paths between treatment and outcome, all listed. The 2 causal paths are: the direct edge and the path "
    "through weight change, both left open, as they should be. All 96 non-causal paths are blocked by the optimal set.")
C[P+"valid"] = ("Adding the instrument keeps the set valid (though less efficient). Adding the mediator makes it "
    "invalid because it blocks part of the effect, and an empty set is invalid because of confounding.")
C[P+"implied"] = ("The DAG implies 41 conditional independencies. Fourteen cannot be tested at any site because no site "
    "records all the variables involved. Among them are the four claims that the outcome is independent of BMI, "
    "HbA1c, prescriber preference and sex given its parents, which need eight variables recorded together "
    "(the outcome, the other variable and the outcome's six parents).")
C[P+"gate"] = ("Three of the four gate-05 criteria pass. The fourth, a linked and frozen statistical analysis plan, "
    "fails because the demo has none, so the recommendation is *revise*. The demo signs it off anyway; a real study "
    "could not.")
C[P+"conclusion"] = """**Aim 1.** The expert DAG (13 nodes, 25 edges, one latent variable) is acyclic and respects time ordering, and the validator catches a deliberately added backwards edge.

**Aim 2.** Under the expert DAG the adjustment set is age, CVD history, eGFR and smoking, and it blocks all 96 non-causal paths. Only site_c records the whole set.

**Aim 3.** Of the 41 independencies the DAG implies, 14 cannot be tested at any single site, including the claim that the outcome is independent of BMI given its parents. This is why stage 06 must combine the sites.

**Limitations.** Every conclusion here holds only if the expert DAG is right, and it deliberately is not: stage 06 tests it. The analysis plan required at gate 05 is missing in the demo."""

# ---------------------------------------------------------------- 06
P = "06_causal_discovery:"
C[P+"summaries"] = ("Each site shares its sample size and the correlation matrix of the 7 or 8 discovery variables it "
    "records (site_c records 8; the others 7). No site shares all ten.")
C[P+"coverage"] = ("Two pairs, HbA1c with prescriber preference and prescriber preference with smoking, are recorded "
    "together at no site. Most other pairs are recorded together at one or two sites." + fig(
    "Number of sites recording each pair of discovery variables.",
    "For each pair of the ten causal-discovery variables, the number of the four synthetic sites that record both "
    "(darker = more). Pairs recorded together at no site (orange 0) cannot be tested by any data and are reported as "
    "untestable."))
C[P+"one_test"] = ("The BMI–outcome test, given age, uses three sites (n = 18,600) and strongly rejects independence "
    "(p = 6.8 × 10⁻³⁴). Smoking and CVD history, given age and sex, can be tested only at site_c (n = 5,000; "
    "p = 1.3 × 10⁻⁸). Smoking and prescriber preference cannot be tested at all, so the test returns no p-value.")
C[P+"fci"] = ("Per-site FCI finds 11 to 14 edges. The combined graph over all ten variables has 22. Most are directed "
    "(`-->`), including BMI → outcome, which no single site could separate from its confounders. Four are bidirected "
    "(`<->`, read as a possible hidden common cause). Two of these are the untestable pairs, which FCI keeps because "
    "nothing could remove them.")
C[P+"run"] = ("With the analysis seed 2026 (separate from the data-generation seed) and 20 federated subsamples, all 22 "
    "pairs that were ever adjacent appear in at least 60% of subsamples.")
C[P+"stability"] = ("Only one edge is kept in fewer than 100% of subsamples: smoking → outcome, at 0.7 (a share of the 20 subsamples), above "
    "the 0.6 threshold. Every other edge appears in every subsample, each with a single orientation in the figure." + fig(
    "Stability of each edge across federated subsamples.",
    "Share of 20 federated subsamples (each site sharing the correlation matrix of a random 80% of its patients) in "
    "which combined FCI placed an edge between each pair, split by the orientation found. Dotted line: the 0.6 "
    "threshold for keeping an edge."))
C[P+"verdicts"] = ("Seventeen edges agree with the expert DAG, one is found only in the data, two are possible hidden "
    "causes, and two are untestable.")
C[P+"disagree"] = ("The data-only edge is BMI → outcome, found in 100% of subsamples. Its separating set in the expert "
    "DAG (age, smoking, eGFR, CVD history, treatment) is never recorded together with BMI and the outcome "
    "(`sepset_testable` False). So the federated test cannot judge the expert's claim directly. The two untestable "
    "pairs are recorded together at 0 sites. BMI–HbA1c and CVD history–smoking are marked `<->` in every "
    "subsample, suggesting a hidden common cause, although the expert DAG draws an arrow for each. Each of these pairs is "
    "recorded together at only one site, and missed weak associations can produce the same mark.")
C[P+"ci"] = ("Of the 20 implied independencies among the discovery variables, 17 are testable, and none is rejected "
    "after Holm correction (smallest corrected p = 0.16126). These tests cannot detect the omitted BMI edge: the "
    "independence it would contradict is one of the untestable ones.")
C[P+"edits"] = ("Three edits are proposed. One is to add BMI → outcome, high priority because it touches the outcome. On the imputed "
    "data the expert's separation is rejected (`mi_test_p` = 1.238924 × 10⁻⁵⁶), and the demo rule accepts the edit. The other two "
    "(`add_latent`) ask whether BMI–HbA1c and CVD history–smoking share an unmeasured cause. The demo rule rejects "
    "both. That is right here: the synthetic data contain both arrows and no hidden cause.")
C[P+"evidence"] = ("For BMI → outcome, the evidence text says plainly that no site can test the separation directly, and that the "
    "rejection is model-based: it assumes relationships transport across sites. For the two possible hidden causes it "
    "warns that missed weak associations can also produce the `<->` mark, so a clinician has to judge them. A reviewer "
    "should weigh the evidence accordingly.")
C[P+"crosschecks"] = ("GES and DirectLiNGAM largely agree with FCI (Jaccard 0.826 and 0.792). Neither keeps the two "
    "untestable pairs or prescriber preference → treatment. Both add BMI–CVD history, which may reflect the imputation "
    "model. NOTEARS finds only 3 edges (Jaccard 0.136) and is not informative here. These cross-checks are exploratory "
    "and do not feed into the decision.")
C[P+"score"] = ("Against the true graph, the combined discovery finds all 20 true edges (recall 1.00), and its only 2 "
    "extra edges are the 2 untestable pairs (precision 0.91). All 18 directed edges point the right way. The "
    "other two true edges, BMI–HbA1c and CVD history–smoking, are found but marked `<->` (a possible hidden common "
    "cause), although in the simulation one variable directly causes the other.")
C[P+"working"] = ("The dashed edge, BMI → heart failure, is the one discovery added. It opens a new back-door path "
    "through BMI, so BMI must now be adjusted for." + fig(
    "Working causal diagram after discovery.",
    "Expert causal diagram with the edge accepted at gate 06 shown dashed (BMI → heart-failure hospitalisation). The "
    "edge was found in all 20 federated subsamples. No site records the variables needed to test it directly; it was "
    "accepted on a test using multiply imputed data."))
C[P+"gate"] = ("Both gate-06 criteria pass. The request highlights the high-priority BMI edit, the two possible hidden causes and the two "
    "untestable pairs, and asks a human to fill the decision column before stage 07.")
C[P+"conclusion"] = """**Aim 1.** Each site shared only a correlation matrix over 7 or 8 variables. Two variable pairs are recorded together nowhere, so they are untestable.

**Aim 2.** Combined FCI over the union of variables found 22 edges, 21 of them in every federated subsample. Single sites found 11 to 14.

**Aim 3.** Seventeen edges agree with the expert DAG, and two that the experts drew as arrows are flagged as possible hidden causes. Discovery found the BMI → heart-failure edge the experts omitted, in 100% of subsamples, and it was accepted on model-based evidence from the imputed data (p = 1.2 × 10⁻⁵⁶). Against the truth, all 20 true edges were found, all orientations were correct, and the only false edges were the 2 untestable pairs.

**Limitations.** The decisive evidence for the BMI edge relies on imputation and therefore on transportability. Untestable pairs are kept by FCI and must be judged from background knowledge; here both are false. FCI assumes linear Gaussian relationships for the Fisher-z test. The demo rule stands in for the clinical judgement a real gate needs."""

# ---------------------------------------------------------------- 06b
C["06b_ion_iod:toy"] = ("All three links are in Rem (X–Y, X–Z and Y–Z), because no site records X and Y together "
    "and so no site could try every possible separating set for them. IOD returns 5 PAGs, each reproducing both sites "
    "exactly (0 mismatches), and exactly 1 of them matches the true graph. Z–W is in all 5; X–Y is in 3 of 5 and X–Z "
    "and Y–Z in 4 of 5 each, so all three are **ambiguous**. These data cannot tell whether X and Y are directly "
    "linked, even though neither site shows them linked through anything it records.")
C["06b_ion_iod:toy_pags"] = ("PAG 3 is the true structure: X o-> Z <-o Y with Z → W, a collider at Z that neither site "
    "can see on its own. The other four PAGs explain each site's view equally well in other ways: a direct X–Y link "
    "(PAGs 1, 4 and 5), or X and Y each linked to Z without a collider (PAG 2). Only a site recording X and Y together "
    "could tell these apart.")
C["06b_ion_iod:recorded"] = ("Every site records age, sex, treatment (`sglt2i`) and outcome (`hf_hosp_2y`), plus three "
    "or four of the other six fields. Of those six, BMI is recorded at three sites and each of the others at two.")
C["06b_ion_iod:ideal_run"] = ("With exact correlations, 12 of the links that remain after pooling the separations are "
    "in Rem. IOD checks 843,590 candidates, of which 420,524 convert to valid MAGs, and returns 1,445 PAGs that "
    "reproduce every site exactly (0 mismatches). The true graph also has 0 site mismatches, which confirms that the "
    "site searches and the consistency check behave correctly when the tests make no errors, and exactly 1 of the "
    "1,445 PAGs matches the true graph.")
C["06b_ion_iod:ideal_table"] = ("Even with unlimited data, **14 links are present in every PAG and 11 are ambiguous; "
    "none is ruled out**. The 14 settled links are all true links. The 11 ambiguous ones are 6 true links (age–hf_hosp_2y, "
    "age–sglt2i, hba1c–sglt2i, hf_hosp_2y–sglt2i, hf_hosp_2y–smoking, prescriber_pref–sglt2i) and 5 pairs with no "
    "true link (hba1c–hf_hosp_2y, hba1c–prescriber_pref, hf_hosp_2y–prescriber_pref, hf_hosp_2y–sex, "
    "prescriber_pref–smoking).\n\nThe treatment–outcome link `hf_hosp_2y – sglt2i` is in only 692 of 1,445 PAGs. Every "
    "site records both, and every site finds them associated whatever it adjusts for, but at each site that "
    "association could instead come from a path through a field the site does not record (for example BMI, which "
    "affects both and is missing at `site_c`). The sites' independence patterns alone therefore cannot settle whether "
    "the treatment directly affects the outcome. Some orientations are settled: `bmi --> hba1c`, `bmi --> sglt2i` and "
    "`cvd_history --> sglt2i` hold in all 1,445 PAGs.")
C["06b_ion_iod:sites"] = ("Each site searched only its own 7 or 8 variables, finding 11 to 14 links and 9 to 15 "
    "colliders. Only these correlation matrices were used; no patient-level data left a site.")
C["06b_ion_iod:sample_run"] = ("On the synthetic patients, 9 links are in Rem; 115,520 candidates give 105,648 valid "
    "MAGs, and the best 21 PAGs each fail to reproduce 5 of the sites' findings. One clash was resolved by leaving "
    "the triples open: at age, the separating sets imply colliders between BMI and CVD history and between BMI and "
    "eGFR, yet also a non-collider between CVD history and eGFR, which no graph can satisfy. Age is a root cause in "
    "the true graph, so these colliders are test errors.\n\n**The true graph fits the sites worse than IOD's answer: "
    "36 mismatches (22 colliders, 14 adjacencies) against 5.** With 5,000 to 6,848 patients per site, weak "
    "associations (for example an effect passing along two modest links in a row) are often not detected. A missed "
    "association makes a site report a spurious separation and, from it, a spurious collider. IOD then looks for "
    "graphs that explain those errors, so the truth is not among the PAGs it returns.")
C["06b_ion_iod:violations"] = ("The 5 findings the best PAGs cannot reproduce are all collider judgements: four "
    "non-colliders (`site_says` False) at `site_a` and `site_b` that the PAGs turn into colliders, and one collider at "
    "age reported by `site_b`.")
C["06b_ion_iod:sample_table"] = ("18 links are in all 21 PAGs and 4 are ambiguous. All 20 true links appear in at "
    "least some PAGs, but most marks are `<->`, meaning an unmeasured common cause and no direct effect. The most "
    "important is `hf_hosp_2y – sglt2i`, which is `<->` in all 21 PAGs, so treatment would be judged *not* to cause the "
    "outcome. The same applies to `bmi – hf_hosp_2y` (`<->` ×21). Both readings contradict the true graph and come "
    "from the spurious colliders described above.")
C["06b_ion_iod:pooled"] = ("Pooling each test across sites reduces the true graph's mismatches from 36 to 29, but the "
    "best 4 PAGs now fail to reproduce 10 findings and **drop the treatment–outcome link altogether** (`never`). More "
    "power for some tests does not fix the errors that remain, and here it changes which wrong answer wins.")
C["06b_ion_iod:comparison"] = ("Federated FCI (one graph, tests combined across sites) finds all 20 true links. Every "
    "link it directs points the true way, including `hf_hosp_2y <-- sglt2i`. It adds two non-true pairs, "
    "`hba1c <-> prescriber_pref` and `prescriber_pref <-> smoking`, which no site records together, and leaves "
    "`bmi <-> hba1c` and `cvd_history <-> smoking` as common-cause links rather than direct effects.\n\nIOD with "
    "unlimited data puts the true links that FCI directs confidently, such as `age – hf_hosp_2y` (share 0.415) and "
    "`hf_hosp_2y – sglt2i` (0.479), in under half its PAGs. FCI keeps an untestable link by default and uses tests "
    "that IOD's site-by-site consistency check cannot use, so its single graph claims more than the overlap pattern "
    "alone can show. On the synthetic patients, IOD contains the treatment–outcome link in every PAG (share 1.0) but "
    "with the wrong mark (`<->`), and three non-true pairs that IOD considers possible with unlimited data "
    "(`hba1c – hf_hosp_2y`, `hf_hosp_2y – prescriber_pref`, `hf_hosp_2y – sex`) are absent (0.0), because a site "
    "separated them.")
C["06b_ion_iod:figure"] = ("The top six rows are the true links that IOD leaves ambiguous even with unlimited data; "
    "the bottom five are the pairs with no true link, none of which unlimited data can rule out." + fig(
    "Share of IOD's returned graphs containing each link, with unlimited data and with the synthetic patients.",
    "Integration of Overlapping Datasets (IOD) over ten variables recorded by four sites with partially overlapping "
    "fields. Each bar is the share of returned partial ancestral graphs (PAGs) containing the link: blue, exact "
    "correlations from a linear-Gaussian version of the true graph (1,445 PAGs, all reproducing every site); orange, "
    "correlation matrices from 23,600 synthetic patients (21 best-matching PAGs). * marks a link in the true graph. A "
    "share of 1 means every PAG contains the link; a share between 0 and 1 means the sites' data cannot decide it."))
C["06b_ion_iod:conclusion"] = """**Aim 1.** When two variables are never recorded together, IOD keeps every graph that agrees with each site's view. In the toy example the X–Y link and the collider at Z stay undecided (5 PAGs, 1 of them true).

**Aim 2.** With unlimited data, the four sites' overlap pattern settles 14 of the 20 true links. It leaves 6 true links ambiguous, including the treatment–outcome link (692 of 1,445 PAGs), and it cannot rule out any of the 5 non-true pairs. Constraint-based integration of these sites therefore cannot, on its own, establish that SGLT2 inhibitors directly affect heart-failure hospitalisation: every site's association between them could be explained through a field that site does not record.

**Aim 3.** On the synthetic patients, sampling error dominates. The sites' missed weak associations create spurious colliders, the true graph fits the sites worse than IOD's answer (36 mismatches against 5), and every returned PAG marks treatment–outcome as `<->`, a common cause without a direct effect, which is wrong. Pooling tests across sites removes the link altogether. Federated FCI on the same correlation matrices recovers all 20 true links and directs each one it orients correctly, but it does so by assumption as well as data: untestable links are kept by default.

**Implications.** IOD is the more honest statement of what the overlap design can show, and it shows that the design alone cannot identify the treatment effect's structure. That has to come from background knowledge (the expert DAG of stage 05) or from methods that borrow strength across sites (federated tests, imputation), whose assumptions should be stated. In samples of this size IOD's exact-consistency search is fragile and should not be used as the sole basis for the working graph.

**Limitations.** This implementation simplifies IOD: no Possible-D-Sep search, a neighbour-based test for which links are settled, and no selection bias. The idealised data are linear-Gaussian with randomly chosen weights rather than the study's data-generating model. Candidates are ranked by counting mismatches, not by weighting them by strength of evidence; weighted, logic-based successors of IOD may be more robust in finite samples."""

# ---------------------------------------------------------------- 07
P = "07_identification:"
C[P+"ident"] = ("With the BMI edge added, the optimal (and only minimal) adjustment set is age, BMI, CVD history, eGFR "
    "and smoking. The expert DAG's set is no longer valid. DoWhy independently finds the same set. No site records "
    "all five: each site records three or four of them.")
C[P+"paths"] = ("Under the working DAG the expert set leaves three non-causal paths open, all through BMI. One goes "
    "through the latent frailty node and opens because CVD history, a collider on that path, is adjusted for. The "
    "working set closes all of them.")
C[P+"overlap"] = ("At every site the two arms' propensity scores overlap across almost the whole range, with no "
    "region where only one arm appears." + fig(
    "Propensity-score distributions by treatment arm at each site.",
    "Estimated probability of starting an SGLT2 inhibitor given age, BMI, CVD history, eGFR and smoking (first "
    "imputed dataset), for patients who started an SGLT2 inhibitor and those who started the comparator, at each of "
    "four synthetic sites."))
C[P+"positivity"] = ("No patient falls outside the 0.01–0.99 trimming bounds at any site. Effective sample sizes after "
    "weighting stay large (2,183 to 2,926 per arm) and the largest weight is 12.6 (site_a), so no single patient "
    "dominates.")
C[P+"gate"] = ("All four gate-07 criteria pass. The request notes that the adjustment set changed because of discovery, "
    "and that every estimate depends on imputation because no site records the full set.")
C[P+"conclusion"] = """**Aim 1.** The working DAG is the expert DAG plus the BMI → heart-failure edge accepted at gate 06.

**Aim 2.** The adjustment set is age, BMI, CVD history, eGFR and smoking, and DoWhy agrees. The expert set leaves three back-door paths open under the working DAG. No site records the full set.

**Aim 3.** Positivity is adequate: no patient falls outside the trimming bounds, the effective sample size is at least 2,183 per arm, and the largest weight is 12.6.

**Limitations.** The set is valid only if the working DAG is right, including the assumption that frailty affects treatment only through paths the set blocks. Positivity was checked on one imputed dataset."""

# ---------------------------------------------------------------- 08
P = "08a_estimation_aipw:"
C[P+"one_fit"] = ("site_d records neither eGFR nor smoking. On 5 imputed datasets its AIPW estimate is −0.078407 "
    "(95% CI −0.097796 to −0.059019), with estimated 2-year risks of 0.109319 if everyone were treated and 0.187726 "
    "if no one were. The FMI of 0.080738 is the share of the variance due to uncertainty in the imputed values.")
C[P+"estimates"] = ("At each site the four estimators agree closely; the widest range is at site_d, from −0.0801 (IPW) "
    "to −0.0783 (AIPW). AIPW's FMI ranges from 0.0414 (site_d) to 0.1359 (site_b). This notebook runs four estimators "
    "on purpose, as cross-checks; only AIPW is primary, so the extra estimators do not create a multiple-testing "
    "problem.")
C[P+"balance"] = ("After weighting, the largest |SMD| across all adjustment variables and sites is 0.009, well under "
    "0.1, including for imputed variables." + fig(
    "Covariate balance before and after weighting.",
    "Standardised mean difference between treatment arms for each adjustment variable at each site, before (circles) "
    "and after (diamonds, crosses) inverse probability weighting, averaged over five imputed datasets. Crosses mark "
    "variables the site does not record, balanced on imputed values. Dotted lines: ±0.1."))
C[P+"pooled"] = ("The pooled AIPW estimate is −0.0732 (95% CI −0.0826 to −0.0637; HKSJ −0.0886 to −0.0577). "
    "Heterogeneity is negligible (I² 1%, Q-test p = 0.3888). The other pooled estimators lie between −0.0737 and −0.0744. The "
    "stacked analysis with site indicators gives −0.0739 (−0.0836 to −0.0641; FMI 0.1253).")
C[P+"per1000"] = ("Estimated 2-year risk of heart-failure hospitalisation ranges from 8.5% to 11.9% with an SGLT2 "
    "inhibitor and from 14.5% to 20.3% with the comparator, depending on the site. Pooled, SGLT2 inhibitors prevent "
    "an estimated 73.2 hospitalisations per 1,000 patients over 2 years (95% CI 63.7 to 82.6).")
C[P+"truth"] = ("All 21 intervals cover the true effect. Errors range from −2.1 to +3.3 per 1,000, and the pooled AIPW "
    "error is +1.7 per 1,000.")
C[P+"forest"] = ("Every estimate sits close to its true value, and the pooled and stacked intervals are about half as "
    "wide as any site's." + fig(
    "Effect estimates from four estimators, per site and pooled, with true values.",
    "Risk difference per 1,000 patients in 2-year heart-failure hospitalisation, SGLT2 inhibitor versus comparator, "
    "from AIPW, g-computation, IPW and DoubleML at four synthetic sites (each on 20 imputed datasets combined by "
    "Rubin's rules), pooled by random-effects meta-analysis, and from AIPW on stacked data with site indicators. "
    "Bars: 95% confidence intervals. Open diamonds: true effects."))
C[P+"gate"] = ("All three gate-08 criteria pass: the primary estimator matches the plan, weighting balances every "
    "variable, and the estimators agree within 2 SE at every site.")
C[P+"conclusion"] = """**Aim 1.** At each site AIPW, g-computation, IPW and DoubleML agree closely (at most −0.0801 to −0.0783, at site_d). Site AIPW estimates range from −0.0605 to −0.0840.

**Aim 2.** FMI is 0.0414 to 0.1359, so imputation adds modest uncertainty. Weighting balanced every adjustment variable (largest |SMD| 0.009).

**Aim 3.** The pooled AIPW estimate is −0.0732 (95% CI −0.0826 to −0.0637), about 73 fewer hospitalisations per 1,000 patients over 2 years. Heterogeneity is negligible (I² 1%), and the stacked analysis agrees (−0.0739). All 21 intervals cover the truth.

**Limitations.** The validity of these estimates rests on the working DAG, the imputation model (transportability) and no unmeasured confounding, all of which hold by construction here. With four sites, heterogeneity estimates are imprecise; the HKSJ interval reflects this."""

# ---------------------------------------------------------------- 09
P = "09_sensitivity:"
C[P+"run"] = ("The settings call for 10 placebo, 5 random-cause and 10 subset repetitions, with 5 imputed datasets and "
    "the DoWhy refuters switched on. The true pooled effect is −0.0749.")
C[P+"evalues"] = ("The pooled risk ratio is about 0.59 (95% CI 0.53 to 0.64). To explain it away, an unmeasured "
    "confounder would need a risk ratio of at least 2.80 with both treatment and outcome, and 2.50 to move the "
    "interval to include no effect. The site E-values are similar: 2.80 to 2.84 for the point estimate and 2.14 to 2.30 for the CI bound.")
C[P+"nco"] = ("The estimated effect on cataract surgery is 9.4 per 1,000 at site_a (95% CI −3.4 to 22.1) and 4.5 at "
    "site_d (−8.5 to 17.5). Both intervals include zero, so the negative-control check passes.")
C[P+"refuters"] = ("All 12 refuter checks pass. Placebo-treatment means range from 0.00003 (site_d) to 0.00499 "
    "(site_a), each smaller than its SD. Adding a random covariate moves the estimate most at site_d (−0.07833 to "
    "−0.07436). Re-estimating on 80% subsets also moves it most at site_d (mean −0.07416).")
C[P+"dowhy"] = ("DoWhy's linear estimate on the stacked data is −0.0742. Its placebo refuter gives 0.0000, and the "
    "random-cause and subset refuters give −0.0742 and −0.0732. All pass.")
C[P+"own"] = ("No site's own fields form a valid adjustment set under the working DAG. Site_c lacks only BMI and gives "
    "−0.0450; site_d lacks eGFR and smoking and gives −0.0849. Pooled, the own-fields analysis gives −0.0648.")
C[P+"summary"] = ("Only analyses that adjust for the full working set are within 2 per 1,000 of the truth: the primary "
    "(+1.7) and all pre-treatment variables (+1.3). Each site alone misses by +10.1 per 1,000; its interval still "
    "covers the truth but is wider. The expert DAG's set misses by +20.3 and the unadjusted estimate by +14.3, and "
    "both intervals exclude the truth.")
C[P+"summary_fig"] = ("The figure shows that omitting BMI (the expert set) biases the estimate more than doing no "
    "adjustment at all in this example." + fig(
    "Pooled estimates under alternative analyses, with the true effect.",
    "Pooled risk difference per 1,000 patients over 2 years under the primary analysis (sites combined, working-DAG "
    "adjustment set, multiple imputation), each site alone with only its own fields, the expert DAG's adjustment set, "
    "all pre-treatment variables, and no adjustment. Bars: 95% confidence intervals. Open diamonds: true pooled "
    "effect."))
C[P+"imputation"] = ("Adding site indicators to the imputation model gives a pooled estimate of −0.0746 (−0.0842 to "
    "−0.0650), close to the primary −0.0732. Site_a has the highest FMI under this model (0.1379), reflecting the "
    "extra uncertainty of a less restrictive imputation model.")
C[P+"loso"] = ("Leaving out any one site moves the pooled estimate between −0.0703 and −0.0771. No single site drives "
    "the result.")
C[P+"gate"] = ("All three gate-09 criteria pass: the refuters, the DoWhy refuters and the negative controls. No problems "
    "are noted.")
C[P+"conclusion"] = """**Aim 1.** An unmeasured confounder would need a risk-ratio association of 2.80 with both treatment and outcome to explain away the pooled estimate (2.50 for the CI bound). The negative-control outcome shows no effect, and all ACER and DoWhy refuters pass.

**Aim 2.** Combining sites is what makes the estimate accurate. Each site alone, using its own fields, gives −0.0648 (error 10.1 per 1,000). The expert DAG's set gives −0.0546, whose interval excludes the truth.

**Aim 3.** Estimates barely move when the imputation includes site indicators (−0.0746) or when any one site is left out (−0.0703 to −0.0771).

**Limitations.** E-values describe how strong unmeasured confounding would need to be, not whether it exists. The negative control is recorded at only two sites. The refuters check the estimation code's behaviour, not the causal assumptions. Imputation with site indicators can only relax transportability for fields recorded at more than one site."""

# ---------------------------------------------------------------- 10
P = "10_reporting:"
C[P+"report"] = ("The report opens with a DEMO banner and the main result: −0.0732 (95% CI −0.0826 to −0.0637), I² 1%, "
    "E-value 2.80. It then lays out the question, the field-availability table, cohort flow, discovery, identification, "
    "estimation and sensitivity sections, drawn from the stage artefacts.")
C[P+"package"] = ("The package has 75 files and none of them is row-level. Discovery (18 files) and sensitivity (11) "
    "contribute the most.")
C[P+"manifest"] = ("The stage 08 manifest records the config hash, the code version (the short git "
    "commit shown as `code_version`), the hash of its input (`identification.json`) and the hashes of its four outputs. "
    "The commit identifies committed code only: edits not yet committed when the stage ran are not recorded.")
C[P+"status"] = ("Gates 01 to 09 are demo-approved, and gate 10 is awaiting sign-off: release needs a human.")
C[P+"log"] = ("The log has 21 entries: each stage run and demo approval, the imputation decision at stage 04, and the "
    "DAG edit applied at stage 07 with its reason.")
C[P+"gate"] = ("Both gate-10 criteria pass. The request notes the demo sign-offs, and asks the PI to approve release "
    "and site output checkers to clear disclosure.")
C[P+"conclusion"] = """**Aim 1.** The report and an aggregate-only results package of 75 files were produced.

**Aim 2.** No file in the package comes from the harmonised, cohort or imputed folders, so no row-level data leave the trusted environment.

**Aim 3.** Each stage's manifest hashes its config, inputs and outputs and records the code version, and the decision log lists every run, imputation decision, DAG edit and sign-off in order.

**Limitations.** Excluding row-level folders does not on its own guarantee that disclosure is safe; site output checkers must still review the package. The demo sign-offs make this run unusable for any real conclusion, as the report's banner says."""

# ---------------------------------------------------------------- 06a and 06c (stage 06 split)
C["06a_federated_fci:conclusion"] = """**Aim 1.** Each site shared only its sample size and a correlation matrix over 7 or 8 of the 10 discovery variables. Two pairs, HbA1c with prescriber preference and prescriber preference with smoking, are recorded together at no site, so no data can say whether they are linked.

**Aim 2.** FCI at single sites found 11 to 14 links. Combined over all four sites it found 22, including BMI → heart-failure admission, which no single site could separate from its confounders. Across 20 federated subsamples, 21 of the 22 links appeared every time and the other (smoking → outcome) in 0.7 of them, above the 0.6 threshold.

**Aim 3.** All 20 true links were found (recall 1.00), and all 18 links given a direction point the right way. The other two true links (BMI–HbA1c and CVD history–smoking) are marked `<->`, a possible hidden common cause, although the simulation has none. The only 2 extra links are the 2 untestable pairs (precision 0.91).

**Limitations.** The federated Fisher-z test assumes linear, Gaussian relationships. Untestable pairs are kept by FCI and must be judged from background knowledge; here both are false. These results hold for simulated data in which the causal mechanisms are the same at every site."""
C["06c_expert_comparison:run"] = "Stage 06 kept 22 links: every pair that was linked in any federated subsample appeared in at least 60% of them."
C["06c_expert_comparison:conclusion"] = """**Aim 1.** Seventeen of the learned links agree with the expert DAG, two are flagged as possible hidden causes (BMI with HbA1c, and smoking with CVD history), one (BMI → heart-failure admission) is found only in the data, and two are pairs that no site records together.

**Aim 2.** Of the 20 independencies the expert DAG implies among the discovery variables, 17 can be tested at some site and none is rejected after Holm correction (smallest corrected p 0.16126). These tests cannot detect the omitted BMI link, because the independence it would contradict cannot be tested at any single site. On the multiply imputed data, the experts' claim that BMI and heart-failure admission are separated is rejected (p 1.2 × 10⁻⁵⁶).

**Aim 3.** Three edits were proposed. The demo rule accepted adding BMI → heart-failure admission and rejected the two possible hidden causes, giving the working DAG used in phase 3. GES and DirectLiNGAM largely agree with FCI (Jaccard 0.826 and 0.792); NOTEARS found only 3 links and is not informative here.

**Limitations.** The decisive evidence for the BMI link relies on imputation, and therefore on the assumption that relationships are the same at every site. The demo rule stands in for the clinical judgement a real gate needs. The cross-checks run on one imputed dataset and are exploratory."""

# ---------------------------------------------------------------- 08b target trial emulation
P = "08b_target_trial_emulation:"
C[P+"protocol"] = ("Every part of the target trial is specified. Randomisation is replaced by matching on the adjustment set "
    "chosen in stage 07, and every patient starts follow-up when treatment starts, so the two arms share the same time zero.")
C[P+"data"] = ("The adjustment set is age, BMI, CVD history, eGFR and smoking. All 20 imputed datasets are used, each with "
    "23,600 patients, of whom 3,388 (site_a), 2,725 (site_b), 2,527 (site_c) and 2,992 (site_d) started an SGLT2 inhibitor.")
C[P+"one_trial"] = ("At site_d all 2,992 treated patients were matched, to 1,657 different comparator patients. No pair is "
    "identical on every matching variable, because age, BMI and eGFR are continuous, but on average the two patients in a pair "
    "differ by 1.490 years of age, 0.736 kg/m² of BMI and 2.359 mL/min/1.73 m² of eGFR, and they are identical on CVD history "
    "and smoking. Before matching, BMI (SMD 0.548), eGFR (0.317), age (−0.262) and CVD history (0.245) were imbalanced; after "
    "matching every variable is below 0.1, the largest being BMI (0.072).")
C[P+"balance_fig"] = ("After matching (diamonds) every adjustment variable lies within ±0.1." + fig(
    "Balance of the adjustment variables before and after matching at site_d.",
    "Standardised mean difference between patients starting an SGLT2 inhibitor and comparator patients at one synthetic site "
    "(site_d, first imputed dataset), before matching (circles) and after similarity matching (diamonds): exact on CVD history, "
    "nearest on age, BMI, eGFR and smoking each scaled by its standard deviation, each comparator used at most three times. "
    "Dotted lines: ±0.1."))
C[P+"estimates"] = ("Every treated patient was matched at every hospital, and the largest absolute SMD after matching averaged "
    "0.0502 to 0.0755 across the imputed datasets. The ATT is negative everywhere, from −0.0635 (95% CI −0.0897 to −0.0374, "
    "site_c) to −0.0835 (−0.1126 to −0.0544, site_b), and pooled −0.0748 (−0.0879 to −0.0616) against a true −0.0766. Every "
    "interval covers its true value, and there is no between-site heterogeneity beyond chance (I² 0.0). Cluster-robust "
    "standard errors are 1.3078 to 1.3303 times the paired ones, because a comparator can be matched to up to three treated "
    "patients. The fraction of missing information is 0.1871 to 0.2866.")
C[P+"per1000"] = ("Among treated patients, the 2-year risk of heart-failure admission was 8.9% to 12.6% with an SGLT2 inhibitor, "
    "against 15.3% to 21.0% in their matched comparators. Pooled, starting an SGLT2 inhibitor prevented an estimated 74.8 "
    "admissions per 1,000 treated patients over 2 years (95% CI 61.6 to 87.9), against a true 76.6.")
C[P+"forest"] = ("Every estimate sits close to its true value (open diamond), and the pooled interval is narrower than any "
    "site's." + fig(
    "Effect of SGLT2 inhibitors in the treated, from target trial emulation with matching, with true values.",
    "Risk difference per 1,000 treated patients in 2-year heart-failure admission, SGLT2 inhibitor versus matched comparator, "
    "from target trial emulation with similarity matching at four synthetic sites (each combining 20 imputed datasets by "
    "Rubin's rules, with cluster-robust 95% confidence intervals) and pooled by random-effects meta-analysis. Open diamonds: "
    "true effects in the treated. Dotted line: no effect."))
C[P+"seeds"] = ("Across 10 seeds, the estimates on the first imputed dataset range from −76.4 to −72.3 per 1,000 (site_a), "
    "−77.8 to −74.5 (site_b), −64.9 to −60.2 (site_c) and −79.2 to −73.9 (site_d). These ranges are small compared with each "
    "estimate's 95% confidence interval, so the random choice of matches matters little.")
C[P+"exact"] = ("Exact matching on banded variables keeps 88.3% to 89.6% of treated patients. Its estimate equals the "
    "similarity-matching estimate at site_b (−83.5 per 1,000) and is closer to zero at the other three sites, most at site_c "
    "(−49.2, 95% CI −71.2 to −27.2, against −63.5). Every exact-matching interval contains the similarity-matching estimate. "
    "Banding leaves some imbalance within each band, and the dropped patients differ from those kept, so the two analyses "
    "describe slightly different groups of treated patients.")
C[P+"conclusion"] = """**Aim 1.** At every hospital every treated patient was matched to a comparator patient with the same CVD history and similar age, BMI, eGFR and smoking status. At site_d the largest imbalance fell from an SMD of 0.548 (BMI) to 0.072, and every variable was below 0.1 after matching.

**Aim 2.** Starting an SGLT2 inhibitor reduced the 2-year risk of heart-failure admission in the treated at every hospital. Pooled, the ATT is −0.0748 (95% CI −0.0879 to −0.0616), or 74.8 fewer admissions per 1,000 treated patients, against a true −0.0766. Every site's interval covers its true value.

**Aim 3.** The result changes little with the random choice of matches. Exact matching on banded variables keeps 88.3% to 89.6% of treated patients and gives estimates closer to zero at three of four sites, but every interval contains the similarity-matching estimate.

**Limitations.** Matching handles measured confounders only; the simulation has no unmeasured confounding, which a real study cannot assume. The confidence intervals do not allow for uncertainty in the matching itself. Every patient here is eligible at time zero by construction; with treatment given at different times, comparators must be restricted to those still eligible at the treated patient's treatment time."""

# ---------------------------------------------------------------- 08c S-learner
P = "08c_s_learner:"
C[P+"data"] = ("The adjustment set is age, BMI, CVD history, eGFR and smoking. The first 5 imputed datasets are used, each with "
    "23,600 patients, of whom 3,388 (site_a), 2,725 (site_b), 2,527 (site_c) and 2,992 (site_d) started an SGLT2 inhibitor.")
C[P+"tuning"] = ("At every hospital Optuna chose shallow trees (maximum depth 2), 500 or 550 of them and a low learning rate "
    "(0.010 to 0.019). Cross-validated log loss ranges from 0.332 (site_c) to 0.401 (site_b). Shallow, slowly learning trees "
    "give smooth predictions, but they also limit how strongly the model can respond to the treatment input.")
C[P+"predictions"] = "Each hospital has 5 sets of cross-fitted predictions, one per imputed dataset."
C[P+"performance"] = ("Discrimination is moderate: the AUC ranges from 0.685 (95% CI 0.659 to 0.710, site_c) to 0.721 "
    "(0.702 to 0.741, site_b). Calibration is good: intercepts are between −0.002 and 0.003 and slopes between 0.946 and 1.056, "
    "and observed risks follow predicted risks in every tenth of predicted risk." + fig(
    "Calibration of the S-learner outcome model at each site.",
    "Observed against predicted 2-year risk of heart-failure admission, in tenths of out-of-fold predicted risk, for the "
    "S-learner's XGBoost outcome model (adjustment variables and treatment as inputs) at four synthetic sites, first imputed "
    "dataset. Dotted line: perfect calibration."))
C[P+"bootstrap"] = ("The 25 bootstrap refits at each hospital give the within-dataset uncertainty, which Rubin's rules combine "
    "with the spread across the 5 imputed datasets.")
C[P+"estimates"] = ("The S-learner estimates that starting an SGLT2 inhibitor lowers the 2-year risk at every hospital. Pooled, "
    "the ATE is −0.0604 (95% CI −0.0723 to −0.0484) against a true −0.0749, and the ATT is −0.0616 (−0.0737 to −0.0495) "
    "against −0.0766. Every estimate is closer to zero than the truth, and the intervals for site_a and for the pooled "
    "estimates miss it. Between-site heterogeneity is moderate (I² 0.4852 for the ATE and 0.4461 for the ATT). This is the "
    "S-learner's known weakness: when the model gives the treatment input limited weight, as very shallow, slowly learning "
    "trees do, estimated effects shrink towards zero.")
C[P+"per1000"] = ("Per 1,000 patients over 2 years, the pooled ATE is 60.4 fewer admissions (95% CI 48.4 to 72.3) against a true "
    "74.9; per 1,000 treated patients, the ATT is 61.6 fewer (49.5 to 73.7) against a true 76.6. Site ATEs range from 45.6 "
    "(site_c) to 75.1 (site_b) fewer per 1,000.")
C[P+"forest"] = ("Every estimate lies between no effect and its true value (open diamond): the S-learner underestimates the "
    "benefit at every site." + fig(
    "S-learner estimates of the effect of SGLT2 inhibitors, per site and pooled, with true values.",
    "Risk difference per 1,000 patients in 2-year heart-failure admission, SGLT2 inhibitor versus comparator, estimated by an "
    "S-learner (cross-fitted XGBoost with treatment as an input) for the average effect in everyone (ATE) and in the treated "
    "(ATT) at four synthetic sites, each combining 5 imputed datasets and 25 bootstrap refits by Rubin's rules, and pooled by "
    "random-effects meta-analysis. Bars: 95% confidence intervals. Open diamonds: true effects. Dotted line: no effect."))
C[P+"log_odds"] = ("The mean shift in log-odds ranges from −0.445 (95% CI −0.665 to −0.224, site_c) to −0.625 (−0.802 to "
    "−0.448, site_b), all closer to zero than the −0.675 used in the simulation. The unobserved part of weight change moves "
    "the log-odds very little in this simulation, so non-collapsibility can explain only a small part of the gap; the rest "
    "reflects the same shrinkage seen in the risk differences.")
C[P+"odds_ratio"] = ("As odds ratios, starting an SGLT2 inhibitor is estimated to multiply the odds of admission by 0.535 "
    "(95% CI 0.449 to 0.639, site_b) to 0.641 (0.514 to 0.799, site_c).")
C[P+"meta"] = ("Among the 11,632 treated patients, the meta-model explains most of the variation in the S-learner's estimated "
    "benefit (R² 0.732). Estimated benefit is strongly related to predicted risk without treatment (correlation −0.868): "
    "patients at higher risk are estimated to gain more in absolute terms, as expected when treatment shifts everyone's "
    "log-odds by a similar amount. CVD history (mean |SHAP| 13.78 per 1,000), eGFR (11.54) and age (11.16) move the "
    "estimated benefit most; BMI (5.56) and smoking (5.14) less.")
C[P+"shap"] = ("Patients with a history of CVD, lower eGFR, older age, higher BMI or who smoke have more negative SHAP values, "
    "meaning a larger estimated reduction in risk; these are the patients at higher risk without treatment. The SHAP values "
    "describe the meta-model, not causes." + fig(
    "How patient characteristics move the S-learner's estimated benefit.",
    "SHAP values from a meta-model (XGBoost regressor) fitted to the S-learner's estimated benefit (risk difference, SGLT2 "
    "inhibitor minus comparator) for 11,632 treated patients at four synthetic sites, first imputed dataset. Each dot is a "
    "patient; colour shows the variable's value (dark low, light high). Negative values mean a larger estimated reduction in "
    "2-year risk of heart-failure admission."))
C[P+"conclusion"] = """**Aim 1.** The XGBoost outcome model discriminates moderately (AUC 0.685 to 0.721) and is well calibrated at every hospital (intercepts −0.002 to 0.003, slopes 0.946 to 1.056).

**Aim 2.** The S-learner estimates a benefit at every hospital but underestimates it everywhere. Pooled, the ATE is −0.0604 (95% CI −0.0723 to −0.0484) against a true −0.0749, and the ATT is −0.0616 (−0.0737 to −0.0495) against −0.0766; the intervals for site_a and the pooled estimates miss the truth. This is the S-learner's known shrinkage towards zero: the tuned model uses very shallow, slowly learning trees, which give the treatment input limited weight.

**Aim 3.** The estimated benefit is larger in absolute terms for patients at higher risk without treatment (correlation −0.868), and a meta-model explains most of its variation (R² 0.732), led by CVD history, eGFR and age. This describes the S-learner's estimates, not causes, and it cannot show variation the S-learner missed.

**Limitations.** Bootstrap uncertainty was estimated on one imputed dataset and assumed similar in the others. Settings were tuned on all patients at each site, which may make the model slightly optimistic. Whether the variation in benefit is real needs a method with a formal test of it."""

# ---------------------------------------------------------------- 08d doubly robust estimation and causal forest
P = "08d_causal_forest:"
C[P+"data"] = C["08c_s_learner:data"]
C[P+"nuisances"] = "Each hospital has 5 sets of cross-fitted nuisance predictions, one per imputed dataset."
C[P+"checks"] = ("The nuisance models discriminate modestly: AUC 0.636 to 0.667 for the propensity model and 0.591 to 0.661 for "
    "the outcome models. Overlap is good: at most 0.267% of treated patients (site_d) had an estimated probability of not "
    "being treated below 0.05, none had one below 0.01, and no propensity needed clipping.")
C[P+"overlap"] = ("At every site the propensity scores of the two arms overlap across almost the whole range, with no region "
    "where only one arm appears." + fig(
    "Propensity-score distributions by treatment arm at each site.",
    "Cross-fitted estimated probability of starting an SGLT2 inhibitor (LightGBM, adjustment variables as inputs) for patients "
    "who started an SGLT2 inhibitor and those who started the comparator, at four synthetic sites, first imputed dataset."))
C[P+"estimates"] = ("The doubly robust estimates are negative at every hospital and close to the truth. Pooled, the ATE is "
    "−0.0731 (95% CI −0.0853 to −0.0610) against a true −0.0749, and the ATT is −0.0767 (−0.0922 to −0.0612) against −0.0766. "
    "All 10 intervals cover the truth, and there is no between-site heterogeneity beyond chance (I² 0.0 for both). The "
    "fraction of missing information is 0.1058 to 0.2564.")
C[P+"per1000"] = ("Per 1,000 patients over 2 years, the pooled ATE is 73.1 fewer admissions (95% CI 61.0 to 85.3) against a true "
    "74.9, and per 1,000 treated patients the ATT is 76.7 fewer (61.2 to 92.2) against a true 76.6.")
C[P+"forest"] = ("Every interval contains its true value (open diamond)." + fig(
    "Doubly robust estimates of the effect of SGLT2 inhibitors, per site and pooled, with true values.",
    "Risk difference per 1,000 patients in 2-year heart-failure admission, SGLT2 inhibitor versus comparator, estimated by "
    "augmented inverse probability weighting with cross-fitted LightGBM models (propensities clipped at 0.01 and 0.99) for the "
    "average effect in everyone (ATE) and in the treated (ATT) at four synthetic sites, each combining 5 imputed datasets by "
    "Rubin's rules, and pooled by random-effects meta-analysis. Bars: 95% confidence intervals. Open diamonds: true effects. "
    "Dotted line: no effect."))
C[P+"cate"] = ("The forest's out-of-sample patient-level estimates (CATEs) spread widely: at site_a, for example, from −103.2 "
    "per 1,000 at the 10th percentile to −33.7 at the 90th, around a mean of −68.3. At three sites a few patients have positive "
    "estimates (maximum 15.8 to 30.6 per 1,000). The next test checks how much of this spread is real.")
C[P+"blp"] = ("The BLP test finds no reliable variation in benefit at any hospital. The slopes are 0.161 (95% CI −0.633 to "
    "0.954, site_a), 0.274 (−0.481 to 1.029, site_b), 0.024 (−0.714 to 0.761, site_c) and −0.001 (−0.633 to 0.631, site_d), "
    "with one-sided p-values for a slope above 0 between 0.238 and 0.501. The intervals are wide, so modest real variation "
    "cannot be ruled out either. The CATEs are correlated with the predicted risk without treatment (−0.345 to −0.457): "
    "patients at higher risk tend to have more negative predicted effects.")
C[P+"gates"] = ("The estimated effect is −77.3 per 1,000 (95% CI −103.1 to −51.5) in the quarter predicted to benefit most and "
    "−69.4 (−89.6 to −49.3) in the quarter predicted to benefit least. The intervals overlap widely, which agrees with the BLP "
    "test." + fig(
    "Grouped effects by quarter of predicted benefit from the causal forest.",
    "Average doubly robust score (risk difference per 1,000 patients over 2 years, SGLT2 inhibitor minus comparator) in each "
    "quarter of out-of-sample predicted effect from an honest causal forest, quarters formed within each of four synthetic "
    "sites (first imputed dataset, 5,900 patients per quarter). Bars: 95% confidence intervals. Dotted line: no effect."))
C[P+"clan"] = ("Patients predicted to benefit most are older (mean age 65.97 against 56.57 years), more often have CVD history "
    "(0.30 against 0.09), have lower eGFR (69.46 against 84.38 mL/min/1.73 m²), slightly higher BMI (32.45 against 30.75 "
    "kg/m²) and more often smoke (0.31 against 0.22): they are the patients at higher risk. Because the BLP test found no "
    "reliable variation, this describes the forest's predictions rather than established differences in benefit.")
C[P+"conclusion"] = """**Aim 1.** The cross-fitted LightGBM models discriminate modestly (propensity AUC 0.636 to 0.667; outcome AUC 0.591 to 0.661), and overlap is good: no propensity needed clipping, and at most 0.267% of treated patients had an estimated probability of not being treated below 0.05.

**Aim 2.** The doubly robust estimates are close to the truth at every hospital. Pooled, the ATE is −0.0731 (95% CI −0.0853 to −0.0610), or 73.1 fewer admissions per 1,000 patients over 2 years, against a true −0.0749, and the ATT is −0.0767 (−0.0922 to −0.0612) against −0.0766. All 10 intervals cover the truth.

**Aim 3.** The causal forest's patient-level estimates vary widely, but the BLP test finds no reliable variation at any hospital (slopes −0.001 to 0.274, every interval including 0), and the quarters predicted to benefit most and least have similar effects (−77.3 and −69.4 per 1,000). The patient-level estimates should not guide decisions about individual patients here.

**Limitations.** The causal forest uses the first imputed dataset only, and the nuisance models' settings were fixed rather than tuned. In the simulation the treatment shifts everyone's log-odds by the same amount, so the true variation on the risk-difference scale is modest, and these sample sizes give little power to detect it."""

# ---------------------------------------------------------------- 08e comparison of methods
P = "08e_method_comparison:"
C[P+"load"] = ("The four method notebooks give 30 estimates: AIPW (08a) of the ATE only, target trial emulation (08b) of the ATT "
    "only, and the S-learner (08c) and doubly robust estimate (08d) of both. 26 of the 30 intervals cover the true value.")
C[P+"table"] = ("AIPW with logistic models (08a) and doubly robust AIPW with LightGBM models (08d) agree closely on the ATE: "
    "pooled −73.2 (95% CI −82.6 to −63.7) and −73.1 (−85.3 to −61.0) per 1,000, against a true −74.9. For the ATT, target "
    "trial emulation (08b) and the doubly robust estimate agree: pooled −74.8 (−87.9 to −61.6) and −76.7 (−92.2 to −61.2) per "
    "1,000 treated patients, against a true −76.6. The S-learner (08c) gives smaller benefits throughout: pooled −60.4 for "
    "the ATE and −61.6 for the ATT.")
C[P+"agreement"] = ("At each site the methods' estimates span 7.5 to 20.4 per 1,000, and the largest difference from the truth is "
    "9.6 to 19.3 per 1,000. In every row the largest difference from the truth is the S-learner's, and the 4 intervals that "
    "miss the truth are all the S-learner's (site_a and pooled, for both estimands).")
C[P+"figure"] = ("Three methods cluster around the true value (black mark) at every site; the S-learner (triangles) sits "
    "closer to no effect." + fig(
    "Estimates of the effect of SGLT2 inhibitors from four methods, with true values.",
    "Risk difference per 1,000 patients in 2-year heart-failure admission, SGLT2 inhibitor versus comparator, for the average "
    "effect in everyone (ATE, left) and in the treated (ATT, right), at four synthetic sites and pooled, estimated by AIPW "
    "with logistic models (08a), target trial emulation with similarity matching (08b, ATT only), an S-learner (08c) and "
    "doubly robust AIPW with LightGBM models (08d). Bars: 95% confidence intervals. Black vertical marks: true values. "
    "Dotted line: no effect."))
C[P+"conclusion"] = """**Aim 1.** Four methods gave 30 estimates of the ATE and ATT at four hospitals and pooled. All agree that starting an SGLT2 inhibitor reduces the 2-year risk of heart-failure admission at every hospital.

**Aim 2.** Three methods that rest on different assumptions (AIPW with logistic models, doubly robust AIPW with LightGBM models, and target trial emulation with matching) agree closely with each other and with the truth: pooled ATE −73.2 and −73.1 per 1,000 against a true −74.9, and pooled ATT −76.7 and −74.8 against a true −76.6. The S-learner underestimates the benefit (pooled ATE −60.4, ATT −61.6) and accounts for all 4 of the 30 intervals that miss the truth, a known property of the method when its model gives treatment little weight.

**Limitations.** The data are simulated, with no unmeasured confounding and the same mechanisms at every site, so this agreement shows that the methods work as intended here, not that they would agree in real data. The methods use different numbers of imputed datasets (20 for AIPW (08a) and matching, 5 for the S-learner and the LightGBM-based estimate). No new analysis is done in this notebook."""

Path(__file__).with_name("commentary.json").write_text(json.dumps(C, indent=1, ensure_ascii=False))
print(len(C), "entries")
