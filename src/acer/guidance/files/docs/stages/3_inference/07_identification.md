# Stage 07: Identification

## Purpose
Decide whether, and how, the causal effect is identified from the observed
data under the working DAG, and check that the data can support it.

## Inputs
- `working_dag.json` (gate 06), SAP v1.

## Steps
1. **Back-door criterion**: find valid adjustment sets (no descendants of
   treatment; blocks all back-door paths). Report the minimal set(s) and the
   SAP-preferred set (often all pre-treatment confounders plus outcome-only
   predictors for precision).
2. **If no back-door set exists** (latent confounding): check front-door,
   instrumental variables, or proximal methods; or declare the effect not
   identified and plan bounds / sensitivity analyses.
3. **Positivity**: fit a propensity model per site with the adjustment set;
   report the propensity distribution by arm, the proportion outside
   [`identification.trim`, 1 − trim], and the effective sample size after
   weighting.
4. **Covariate balance target**: compute baseline SMDs; these are rechecked
   after weighting in stage 08.
5. **Robustness of identification**: compute adjustment sets under the
   expert DAG and under the consensus discovered graph; if they differ,
   plan both as primary and sensitivity analyses.

## Outputs
- `identification.json` (estimand, method, adjustment set(s), paths blocked)
- `positivity.csv`, propensity overlap figures
- `identification.md`

## Gate 07 (human: methodologist)
- [ ] Adjustment set is justified from the working DAG.
- [ ] Positivity is adequate at every site, or a trimming/overlap-weighting
      decision is recorded (this changes the estimand; say so).

## Pitfalls
- "Adjust for everything" includes colliders, mediators and instruments.
- Trimming silently changes the target population.
