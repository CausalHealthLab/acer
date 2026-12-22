# Methods guide

Short decision aids for choosing a method at each step. For the order of the steps, see
[Structuring causal discovery and causal inference](../causal_workflow.md). Each row names a Python and an R implementation. "ACER"
means a built-in implementation in `src/acer`.

## Causal discovery

| Situation | Method | Python | R |
|---|---|---|---|
| Mostly continuous/Gaussian, no latent confounders assumed | PC (Fisher-z) + tiers | ACER `discovery.pc`, `causal-learn` | `pcalg::pc` |
| Latent confounders likely (usual in EHR) | FCI / RFCI → PAG | `causal-learn` `fci` | `pcalg::fci`, `rfci` |
| Mixed discrete/continuous | PC/FCI with conditional-Gaussian or kernel CI tests | `causal-learn` (`kci`) | `pcalg` + `micd` |
| Score-based check | GES / fGES | `causal-learn` `ges` | `pcalg::ges` |
| Non-Gaussian linear | LiNGAM | `lingam` | `pcalg::lingam` |
| Continuous optimisation | NOTEARS / DAGMA | `notears`, `dagma` | n/a |
| Many sites / contexts | Per-site + consensus; JCI with site node; invariant causal prediction | ACER `discovery.multisite` | `InvariantCausalPrediction` |
| Sites record different variables (overlapping sets) | Combined FCI with tests run where variables co-occur (approximation to ION/IOD); untestable pairs flagged | ACER `discovery.overlap` (causal-learn FCI) | – |
| Which links can overlapping sites decide at all? | IOD (Tillman & Spirtes 2011): every PAG consistent with each site's own search; links always / never / ambiguous | ACER `discovery.iod` (notebook 06b) | – |
| Time-stamped longitudinal data | Tiered PC, PCMCI | ACER tiers, `tigramite` | `tpc` |

Always: background knowledge from tiers, bootstrap stability, and comparison
against the expert DAG.

## Identification

| Situation | Approach | Python | R |
|---|---|---|---|
| All confounders measured | Back-door adjustment | ACER `graph.CausalDAG`, `DoWhy` | `dagitty::adjustmentSets` |
| Unmeasured confounding, full mediator measured | Front-door | `DoWhy` | `dagitty`, `causaleffect` |
| Valid instrument | IV (2SLS, LATE) | `linearmodels`, `DoubleML` | `ivreg`, `AER` |
| Proxies of the confounder | Proximal causal inference | custom | `pci2s` |
| General latent structure | ID algorithm on ADMG | `y0` | `causaleffect` |

## Preferred estimation methods

The team's standard is to estimate every treatment effect with at least two of
these three methods, and to treat close agreement as the main sign that a result
is robust. They rest on different assumptions, so disagreement points to where
the data or assumptions are fragile. Background, step-by-step procedures and
sensitivity analyses for each are in
[causal_inference_methods.md](causal_inference_methods.md).

| Method | Core idea | Best for | Python | R | Key settings and checks |
|---|---|---|---|---|---|
| **Target trial emulation with similarity matching** | Write the target trial protocol, then pair each treated patient with the most similar untreated patient who could have been treated at the same moment: exact on 1–2 key strata, nearest on 5–8 confounders, each scaled by its SD | Transparent answers for clinicians; strategies defined by timing | `pandas`, `statsmodels` | `MatchIt`, `cobalt` | Controls must be eligible at the treated patient's treatment time (risk-set rule); cap control reuse (e.g. 3); fixed seed. Report the matching rate, % identical pairs and SMD < 0.1; paired analysis with cluster-robust SEs; exact matching and 20 seeds as sensitivity analyses |
| **S-learner** | One outcome model with treatment as an input; predict each treated patient with treatment as received and switched off, and average the difference | Continuous treatment (time to treatment, dose); describing who benefits (SHAP) | `xgboost`, `optuna`, `shap` | `xgboost` | Tune by cross-validated log loss with no class weighting; 5-fold cross-fitting; check AUC and calibration. CIs by bootstrapping the whole pipeline, never from the spread of individual benefits. Can shrink effects towards zero. **Heterogeneity:** fit a meta-model (e.g. a shallow XGBoost regressor) to the individual benefits and explain it with SHAP, to show how benefit varies with patient features. This describes the S-learner's own estimates and cannot find variation it missed; treat it as exploratory and check it against the causal forest's BLP test |
| **Doubly robust causal forest** | Stage 1: cross-fitted outcome and propensity models; stage 2: an honest causal forest on the residuals; headline ATT by AIPW | Many confounders; heterogeneous effects (CATE), with a test that the variation is real | `econml` `CausalForestDML` with `lightgbm` nuisance models | `grf` | X = effect modifiers, W = other confounders (e.g. site, year). Clip propensities (e.g. at 0.01) and avoid unclipped built-in estimators; influence-function CIs; report overlap; run the BLP test before using individual CATEs |

Choosing among them:

| Question | Best suited |
|---|---|
| Does the treatment work, explained to clinicians? | Target trial emulation |
| How does benefit change with time to treatment or dose? | S-learner |
| Which patients benefit most? | Doubly robust causal forest (with BLP test) |
| Many confounders, some only weakly related to outcome | Causal forest or S-learner |
| Small treated group | Matching (with seed variation) or causal forest |

Apply the shared tools for unmeasured confounding with every method: E-values,
sensemakr (robustness value, with benchmarks against named measured
confounders) and leaving each main confounder out in turn.

**Status in ACER.** The built-in stage 08 currently runs cross-fitted AIPW,
g-computation, IPW and DoubleML. Worked examples of the three preferred methods
on the synthetic data are in notebooks `08b_target_trial_emulation`,
`08c_s_learner` and `08d_causal_forest`, with all methods compared in
`08e_method_comparison`. Until the three preferred methods are added to
the engine, run them with the libraries above, pre-specify them in the SAP,
save their outputs in the stage 08 folder and record each run in the decision
log. Where sites miss confounders, run each method on every imputed dataset and
combine the results by Rubin's rules, as for the built-in estimators.

## Estimation

| Need | Estimator | Python | R |
|---|---|---|---|
| Default primary | AIPW, cross-fitted | ACER `estimation.estimators.aipw`, `DoubleML`, `EconML` | `AIPW`, `tmle`, `DoubleML` |
| Sites miss some confounders | Multiple imputation across sites (chained equations), Rubin's rules, then AIPW per site and pooled | ACER `data.impute`, `estimation.mi` | `mice`, `micemd` |
| Simple cross-check | g-computation | ACER | `stdReg2`, `marginaleffects` |
| Weighting | IPW, overlap weights, entropy balancing | ACER IPW | `WeightIt`, `cobalt` |
| Targeted | TMLE / LTMLE (time-varying) | `zepid` | `tmle`, `ltmle`, `lmtp` |
| Heterogeneous effects | Doubly robust causal forest (preferred), DR-learner | `EconML` `CausalForestDML` | `grf` |
| Treatment as a continuous input (time, dose) | S-learner (preferred) | `xgboost`, `shap` | `xgboost` |
| Matching | Target trial emulation with similarity matching (preferred); PSM, CEM | `pandas`, `causalml` | `MatchIt` |
| Time-to-event | IPW KM, pooled logistic, clone-censor-weight | `lifelines` | `survival`, `adjustedCurves` |

## Pooling across sites

| Governance | Approach | Python | R |
|---|---|---|---|
| Aggregates only | Random-effects meta-analysis | ACER `meta` | `metafor` (REML, HKSJ) |
| Row-level pooled | Single model with site indicator | ACER | any |
| Federated model fitting | Distributed regression, federated DR | `flower` | `DataSHIELD`, `pda` |

## Sensitivity

| Question | Tool | Python | R |
|---|---|---|---|
| How strong must unmeasured confounding be? | E-value | ACER `sensitivity.e_value_rr` | `EValue` |
| Same, linear models | Robustness value | `PySensemakr` | `sensemakr` |
| Does the pipeline find effects that aren't there? | Placebo, negative controls | ACER, `DoWhy` refuters | custom |
| Is one site driving the result? | Leave-one-site-out | ACER | `metafor::leave1out` |
| How much does the result rest on each measured confounder? | Leave each main confounder out in turn and refit | custom | custom |
