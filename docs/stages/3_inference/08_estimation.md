# Stage 08: Estimation of treatment effects

## Purpose
Estimate the effect specified in the SAP at each site and pooled across sites.

## Inputs
- `identification.json` (gate 07), cohort data, SAP v1.

## Steps
0. **Sites that miss confounders**: when no site records the whole adjustment
   set, every estimator runs on each of the `cohort.imputation.m` imputed
   datasets from stage 04, and results are combined by Rubin's rules. Report the
   fraction of missing information (FMI) per site, and also estimate on the
   stacked data with site indicators. See `docs/background/overlapping_sites_design.md`.
1. **Primary estimator** as in the SAP. Default: **AIPW** (augmented inverse
   probability weighting, doubly robust) with K-fold cross-fitting and
   flexible nuisance models (gradient boosting or a super learner), with
   influence-function standard errors.
2. **Cross-check estimators**: outcome regression / g-computation, IPW
   (stabilised, Hájek), and optionally TMLE (R `tmle`), DML (EconML,
   DoubleML). Large disagreement points to model misspecification or
   positivity problems.
2a. **Preferred methods**: run at least two of target trial emulation with
   similarity matching, the S-learner and the doubly robust causal forest, as
   pre-specified in the SAP (see `docs/background/methods_guide.md`, Preferred estimation
   methods). Put their estimates and the built-in estimators' in one comparison
   table and chart, and explain any disagreement.
3. **Balance after weighting**: SMD < 0.1 for every adjustment variable.
4. **Per-site estimates**, then **pooling**:
   - Random-effects meta-analysis (DerSimonian–Laird; REML or HKSJ in R
     `metafor` for few sites). Report I², τ², prediction interval.
   - Optional pooled individual-level analysis with site fixed effects.
5. **Heterogeneous effects** (labelled exploratory unless pre-specified):
   pre-specified subgroups; for the S-learner, a meta-model fitted to the
   individual benefits and explained with SHAP; for the causal forest
   (`grf` in R or EconML `CausalForestDML`), CATEs with the BLP test, and
   GATES/CLAN if planned.
6. **Survival outcomes**: use the pooled-logistic / IPW Kaplan–Meier
   approach or `survival` + `WeightIt` in R; report risk differences at the
   horizon, not only hazard ratios.

## Outputs
Written by `acer`:
- `estimates_by_site.csv` (estimator × site, estimate, SE, CI, FMI, n)
- `pooled.json` (pooled and stacked estimates, I², τ²), `balance.csv`

Prepared by the team, with the agent drafting:
- results of the preferred methods, saved in this folder and labelled as run
  outside the engine
- one table comparing every method

## Gate 08 (human: PI)
- [ ] Primary estimate matches the SAP specification exactly.
- [ ] Balance achieved; positivity issues handled as planned.
- [ ] Heterogeneity across sites reported and discussed.
- [ ] At least two of the preferred methods run and compared, and any disagreement explained.

## Agent notes
- Check gate 07 is approved and `valid_under_working_dag` is `true` first.
- Read balance, overlap and calibration before the effect, and report them first.
- Use the same cohort, outcome and adjustment set for every method, and name each
  method's estimand. An ATE and an ATT can differ without either being wrong.
- "Primary estimator matches SAP/config" always passes in the gate request. Compare
  the config with the SAP yourself.
- If methods disagree, follow B4 in `docs/causal_workflow.md`.

## Pitfalls
- Changing the estimator after seeing results (garden of forking paths).
- Reporting an odds ratio as if it were a risk ratio.
- Standard errors that ignore the propensity being estimated (use
  influence-function or bootstrap SEs).
- Confidence intervals for the S-learner taken from the spread of individual
  benefits (far too narrow): bootstrap the whole pipeline instead.
- Unclipped propensity weights in the causal forest's AIPW step.
