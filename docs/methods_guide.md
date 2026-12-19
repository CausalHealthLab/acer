# Methods guide

Short decision aids. Each row names a Python and an R implementation. "ACER"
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
| All confounders measured | Back-door adjustment | ACER `identification`, `DoWhy` | `dagitty::adjustmentSets` |
| Unmeasured confounding, full mediator measured | Front-door | `DoWhy` | `dagitty`, `causaleffect` |
| Valid instrument | IV (2SLS, LATE) | `linearmodels`, `DoubleML` | `ivreg`, `AER` |
| Proxies of the confounder | Proximal causal inference | custom | `pci2s` |
| General latent structure | ID algorithm on ADMG | `y0` | `causaleffect` |

## Estimation

| Need | Estimator | Python | R |
|---|---|---|---|
| Default primary | AIPW, cross-fitted | ACER `estimation.aipw`, `DoubleML`, `EconML` | `AIPW`, `tmle`, `DoubleML` |
| Sites miss some confounders | Multiple imputation across sites (chained equations), Rubin's rules, then AIPW per site and pooled | ACER `data.impute`, `estimation.mi` | `mice`, `micemd` |
| Simple cross-check | g-computation | ACER | `stdReg2`, `marginaleffects` |
| Weighting | IPW, overlap weights, entropy balancing | ACER IPW | `WeightIt`, `cobalt` |
| Targeted | TMLE / LTMLE (time-varying) | `zepid` | `tmle`, `ltmle`, `lmtp` |
| Heterogeneous effects | Causal forest, DR-learner | `EconML` | `grf` |
| Matching | PSM, CEM | `causalml` | `MatchIt` |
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
| How strong must unmeasured confounding be? | E-value | ACER `sensitivity.e_value` | `EValue` |
| Same, linear models | Robustness value | `PySensemakr` | `sensemakr` |
| Does the pipeline find effects that aren't there? | Placebo, negative controls | ACER, `DoWhy` refuters | custom |
| Is one site driving the result? | Leave-one-site-out | ACER | `metafor::leave1out` |
