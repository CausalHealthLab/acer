# Stage 09: Sensitivity analysis and refutation

## Purpose
Ask how wrong the assumptions would need to be to change the conclusion, and
try to break the estimate with tests whose answer is known.

## Inputs
- Stage 08 estimates, working DAG, SAP sensitivity plan.

## Steps
1. **Unmeasured confounding**: E-value for the point estimate and CI bound
   (VanderWeele & Ding 2017); for continuous outcomes, partial-R²
   robustness values (Cinelli & Hazlett 2020, R `sensemakr`).
2. **Negative control outcome**: an outcome the treatment cannot affect but
   which shares confounders; its effect should be ≈ 0.
3. **Negative control exposure** where available.
4. **Placebo treatment refuter**: permute treatment; effect should be ≈ 0.
5. **Random common cause refuter**: add a random covariate; estimate should
   not move.
6. **Data subset refuter**: re-estimate on random subsets; estimate should
   be stable.
7. **Alternative DAG**: re-estimate using the adjustment set from the
   discovered graph and from any rejected-but-plausible edits.
8. **Leave-one-site-out** pooled estimates.
9. **Missing data and measurement**: compare complete-case vs imputation;
   misclassification bias analysis for key variables.
10. **Transportability** (optional): reweight site estimates to a target
    population's covariate distribution.

## Outputs
Written by `acer`:
- `e_values.csv`, `negative_controls.csv`, `refuters.csv`
- `alternative_adjustment.csv`, `own_variables_only.csv`,
  `imputation_sensitivity.csv`, `loso.csv`
- `dowhy_refuters.csv` (if `sensitivity.dowhy_refuters` is true)

Prepared by the team, with the agent drafting:
- any other analysis named in the SAP (for example sensemakr or leaving each
  main confounder out), labelled as run outside the engine

## Gate 09 (human: methodologist)
- [ ] All SAP-listed sensitivity analyses ran.
- [ ] Any failed refuter is explained in the report.

## Agent notes
- Tie each check to a weakness found earlier: a disputed edge, an untestable pair,
  poor overlap or heavy imputation. Say what the result means for that weakness.
- Report every failed check. Do not adjust settings until it passes.
- Passing does not prove the DAG is right. Say so.
- List SAP analyses that have not been run. The engine does not check this.

## Pitfalls
- Reporting only the analyses that agree.
- Choosing negative controls after seeing which ones "work".
