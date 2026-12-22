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
Written by `acer`:
- `working_dag.json`, `working_dag.dagitty` (expert DAG plus accepted edits)
- `identification.json` (estimand, adjustment sets, validity), `paths.csv`
  (every path, and whether it is open), `identification.md`
- `positivity.csv` (overlap per site; draw propensity plots separately)

## Gate 07 (human: methodologist)
- [ ] Adjustment set is justified from the working DAG.
- [ ] Positivity is adequate at every site, or a trimming/overlap-weighting
      decision is recorded (this changes the estimand; say so).

## Agent notes
- Work only from `working_dag.json`, never from the raw discovery graph.
- Explain the adjustment set in words: what each variable is doing there, which
  back-door paths are closed, and what was left out on purpose (mediators,
  colliders, instruments).
- Say whether discovery changed the set, by comparing `adjustment_set` with
  `adjustment_set_expert_dag` in `identification.json`.
- If `valid_under_working_dag` is `false`, stop and recommend `stop` or `revise`.
  Do not run stage 08, even if someone has signed the gate by mistake.
- The engine finds back-door sets only. Front-door, instrumental-variable and
  proximal designs need separate code, planned in the SAP.

## Pitfalls
- "Adjust for everything" includes colliders, mediators and instruments.
- Trimming silently changes the target population.
