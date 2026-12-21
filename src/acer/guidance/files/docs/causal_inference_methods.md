# Causal inference methods for estimating treatment effects

*Last updated 21 December 2026.*

This page describes three complementary ways to estimate the effect of a treatment from routinely collected (observational) data: **target trial emulation with matching**, the **S-learner**, and the **doubly robust causal forest**. All three answer the same question: among patients who received a treatment, how much did it change their chance of the outcome? They rest on different assumptions, so agreement between them is strong evidence, and disagreement shows where the data or assumptions are fragile. The descriptions follow the SAMueL-3 methods guide, and worked examples for stroke thrombolysis (IVT) and thrombectomy (MT) are in the [samuel-3 repository](https://github.com/samuel-book/samuel-3).

## Core concepts

A treatment effect is the difference between what happened to a patient and what *would* have happened to the same patient had their treatment been different. Only one of these is ever observed, so every method builds the missing one (the counterfactual) from similar patients.

**A simple example.** Suppose 50% of treated patients had a good outcome. If our best estimate of what that figure would have been without treatment is 40%, the treatment added 10 percentage points: ten extra good outcomes per 100 patients treated. All three methods estimate that missing 40%; they differ only in how they build it.

### Estimands: what exactly is being estimated

| Estimand | Question it answers | When to prefer it |
| --- | --- | --- |
| ATT: average effect in the treated | How much did treatment help the patients who actually received it? | Evaluating current practice; needs comparable untreated patients for each treated patient only |
| ATE: average effect in everyone | What if everyone eligible were treated? | Policy questions about extending treatment; needs every type of patient to have some chance of treatment |
| CATE: conditional effect | How does the effect vary with patient characteristics? | Targeting treatment; individual estimates are noisy and need validating |

The default is the **ATT**, reported as an absolute difference in the probability of the outcome (percentage points), with a relative effect (risk ratio) alongside.

### Assumptions every method needs

| Assumption | Plain meaning | How it is checked |
| --- | --- | --- |
| No unmeasured confounding (exchangeability) | Once measured variables are accounted for, treated and untreated patients are comparable | Cannot be proven; probed with E-values, sensemakr and leave-one-out |
| Positivity (overlap) | Each type of treated patient has comparable untreated patients | Percentage matched; propensity score distributions; trimming |
| Consistency | "Treatment" means the same thing for everyone in a group | Define strategies precisely (by timing or dose); vary definitions |
| No interference | One patient's treatment does not change another's outcome | Usually assumed in individual-level clinical data |
| Correct timing | Covariates are measured before treatment; time zero is the same in both arms | Design review; landmark analyses |

The first assumption is the weakest in practice. Clinicians often decide on treatment using information that is never recorded, such as how unwell a patient looks or imaging findings. If that information also predicts outcome, every method will be biased.

### Choosing confounders

Adjust for variables that affect both treatment and outcome and are measured before treatment. Do **not** adjust for mediators (variables on the pathway from treatment to outcome), or for variables that only set treatment timing when timing is part of the strategy. A directed acyclic graph (DAG) sets out each variable's role; see [Causal discovery methods](causal_discovery_methods.md) for how DAGs are drawn and learned.

## Method 1: Target trial emulation with matching

Target trial emulation first writes down the randomised trial you would run if you could, then uses observational data to mimic it. Randomisation is replaced by matching: for each treated patient, find the most similar untreated patient who could have been treated at the same moment, and compare outcomes between the matched groups. Its strength is transparency: a clinician can see exactly who is compared with whom.

### The target trial protocol

| Component | What to specify |
| --- | --- |
| Eligibility | Who could have received either treatment at time zero |
| Treatment strategies | The treatment(s), including timing or dose, and the comparator (often "no treatment") |
| Assignment | In a trial, random. In observational data, replaced by adjustment for confounders |
| Time zero | When eligibility is met and follow-up starts; the same for both arms |
| Follow-up and outcome | What is measured, and when |
| Causal contrast | Which estimand (usually the ATT) |
| Analysis | How the contrast is estimated, and how uncertainty is quantified |

Aligning eligibility, treatment assignment and the start of follow-up at time zero prevents immortal-time bias, where controls are drawn from patients who could no longer have been treated.

### How the matching works

```mermaid
flowchart TB
  cohort["<b>Eligible cohort</b><br/>defined by the target trial protocol"]
  treated["<b>Treated patients</b><br/>one emulated trial per strategy"]
  pool["<b>Untreated pool</b><br/>potential controls"]
  match["<b>Similarity (nearest-neighbour) matching</b><br/>Exact on one or two key strata (e.g. a 5-point NIHSS band)<br/>Control must have arrived, still be in hospital and untreated at the treated patient's treatment time<br/>Nearest control on the other variables, each scaled by its SD; each control reused at most k times"]
  unmatched["<b>Unmatched treated</b><br/>dropped; % reported"]
  pairs["<b>Matched pairs</b><br/>treated + control"]
  balance["<b>Closeness and balance</b><br/>% identical pairs; SMDs below 0.1"]
  att["<b>Effect in the treated (ATT)</b><br/>treated minus matched controls, with paired CI"]
  cohort --> treated & pool
  treated --> match
  pool --> match
  match -- no eligible control --> unmatched
  match --> pairs
  pairs --> balance
  pairs --> att
  style pairs stroke:#1f77b4,stroke-width:3px
```

The primary approach is **similarity (nearest-neighbour) matching**. Treated and untreated patients must be identical on one or two key variables (for example a band of stroke severity). Within those strata, each treated patient is paired with the closest untreated patient on the remaining variables, after each is divided by its standard deviation (a simplified, diagonal Mahalanobis distance). Most pairs end up identical on every variable, so the method behaves like exact matching where identical partners exist and finds the nearest partner where they do not.

1. **Define the cohort and strategies.** Each strategy (for example early vs late IVT) gets its own emulated trial with its own controls.
2. **Choose matching variables.** One or two exact-match strata, plus typically 5–8 strong pre-treatment confounders (age, severity score, prior disability, key comorbidities).
3. **Make sure each control could have been treated at time zero.** At the treated patient's treatment time, the control must already have arrived, still be in hospital and be untreated. This is a simple form of risk-set matching.
4. **Match.** Pair each treated patient with the nearest eligible control, breaking ties at random with a fixed seed, and cap how often a control is reused (for example up to 3 times).
5. **Report the matching rate**, and why unmatched patients were dropped.
6. **Check closeness and balance.** Report the percentage of identical pairs and the standardised mean difference (SMD) for every variable; an absolute SMD below 0.1 is usually taken as good balance.
7. **Estimate the effect** with a paired analysis: McNemar's test and the risk difference for binary outcomes, with cluster-robust standard errors because pairs that share a control are not independent.

```math
\mathrm{SMD} = \frac{\bar{x}_T - \bar{x}_C}{\sqrt{(s_T^2 + s_C^2)/2}}
```

### What the result means

The estimate is the ATT. Each strategy is compared with its own controls, so effects for different strategies describe different patients and are not a head-to-head comparison. In the samuel-3 analysis of stroke treatments (34 emulated trials), similarity matching paired over 99.9% of treated patients, 82% of pairs were identical on every matching variable, and every variable had an absolute SMD of 0.09 or less.

**Direct (exact) matching**, where every pair must be identical on every (banded) variable, is used as a sensitivity analysis. It kept 84% of treated patients and changed good-outcome estimates by a median of 0.9 percentage points.

### Strengths and weaknesses

- **Strengths:** transparent and easy to explain; no treatment model to misspecify; pairs can be inspected.
- **Weaknesses:** only a moderate number of confounders can be matched; imperfect pairs need checking; results depend on choices such as distance, reuse and matching order.
- **Main sensitivity analyses:** 20 random seeds; exact matching; alternative distances (full Mahalanobis, propensity score); control reuse limits; extra confounders; landmark analysis; E-values, sensemakr and leave-one-out.
- **Software:** pandas and statsmodels (MatchIt, WeightIt and cobalt in R are established alternatives).

## Method 2: S-learner

The S-learner ("single learner") trains one machine-learning model to predict each patient's outcome from their characteristics *and* the treatment they received. It then asks the model a "what if" question for each treated patient: what would this patient's predicted outcome be if they had not been treated? The difference between the two predictions is that patient's estimated benefit, and averaging over treated patients gives the ATT.

Think of it as a detailed risk calculator with treatment as one of its inputs. Each treated patient's details are entered twice, once with their treatment and once with it switched off, and the difference in predicted risk is read off. Because treatment is just another input, it can be continuous, such as time to treatment or dose, which makes the S-learner the natural tool for questions like "how quickly does benefit fall with delay?".

```mermaid
flowchart LR
  data["<b>All patients</b><br/>confounders X, treatment T, outcome Y"] --> train["<b>Train one model f(X, T)</b><br/>XGBoost, tuned by log loss, cross-fitted (5 folds)"]
  train -- fitted model --> model["<b>Same model f</b><br/>applied twice"]
  in1["<b>X, T as received</b><br/>patient's own treatment"] --> model
  in0["<b>X, T set to none</b><br/>treatment switched off"] --> model
  model --> p1["<b>Predicted p1</b><br/>outcome if treated"]
  model --> p0["<b>Predicted p0</b><br/>outcome if untreated"]
  p1 --> ben["<b>Benefit = p1 − p0</b><br/>one estimate per treated patient"]
  p0 --> ben
  ben --> att["<b>Average over treated patients = ATT</b><br/>bootstrap the whole pipeline for CIs"]
  style ben stroke:#1f77b4,stroke-width:3px
```

Only the treatment input changes between the two predictions, so their difference is the model's estimate of what treatment did for that patient.

### Steps

1. **Features:** all measured pre-treatment confounders, plus treatment. Treatment can be a category (strategy arms) or continuous (time to treatment, with a sentinel value far outside the real range meaning "not given").
2. **Model:** gradient-boosted trees (XGBoost), which capture non-linear effects and interactions.
3. **Tuning:** choose hyperparameters by cross-validated **log loss** (for example with Optuna), not accuracy or AUC, because log loss rewards probabilities that match reality. Do not use class weighting: it pushes predicted probabilities away from the true risks.
4. **Cross-fitting:** split patients into 5 folds; each fold is predicted by a model trained on the others.
5. **Counterfactual prediction:** predict with treatment as received and with treatment set to "none"; report the difference on the probability scale (percentage points) and the log-odds scale.
6. **Summarise:** the mean benefit in each treatment group is the ATT. For a continuous treatment such as time, regress benefit on time to get the slope and the time at which benefit reaches zero (an extrapolation if it lies beyond the observed times).
7. **Uncertainty:** bootstrap the whole pipeline. Confidence intervals from the spread of individual benefits are far too narrow and must not be reported.
8. **Heterogeneity:** fit a meta-model to the individual benefits and explain it with SHAP, to describe who benefits more or less.

### What the result means

The estimate is only as good as the outcome model. Check discrimination (out-of-fold AUC) and, more importantly, calibration: a predicted 30% chance should correspond to about 30% of such patients having the outcome (calibration slope near 1, intercept near 0). A known weakness is that if the model gives little weight to the treatment feature, for example under heavy regularisation, effects shrink towards zero.

### Strengths and weaknesses

- **Strengths:** handles continuous treatment timing and dose; adjusts flexibly for many confounders; individual benefits can be explained with SHAP.
- **Weaknesses:** relies entirely on one model being right; can shrink effects towards zero.
- **Main sensitivity analyses:** propensity overlap and trimming (0.05–0.95); cross-validation seeds; untuned and heavily regularised models; logistic regression S-learner; without site; folds grouped by site; E-values (with RR ≈ √OR for common outcomes), sensemakr and leave-one-out.
- **Related meta-learners:** the T-learner fits separate treated and untreated models; the X-learner and DR-learner avoid the S-learner's shrinkage.
- **Software:** XGBoost, Optuna, SHAP.

## Method 3: Doubly robust causal forest

The causal forest asks: for patients who look alike, did those who were treated do better than we would have expected? It is a form of double/debiased machine learning (DML) and works in two stages.

In the **first stage**, two prediction models are built. One predicts each patient's outcome from their characteristics, ignoring treatment. The other predicts each patient's probability of receiving each treatment (the propensity score). Subtracting these predictions from what actually happened leaves two residuals: how much better or worse the outcome was than expected, and how far the treatment differed from what is typical for similar patients. Removing the predictable part of both is how the method adjusts for confounding, including confounding by indication.

In the **second stage**, a causal forest relates the outcome residuals to the treatment residuals, splitting patients into subgroups where the effect differs. A patient predicted to have a 90% chance of treatment who is treated has a small treatment residual, because their treatment was unsurprising. The method therefore learns mainly from patients who could reasonably have gone either way, which is where treated and untreated patients are most alike.

```mermaid
flowchart TB
  data["<b>All patients</b><br/>effect modifiers X, confounders W, treatment T, outcome Y"]
  subgraph stage1["Stage 1: nuisance models (LightGBM, cross-fitted)"]
    om["<b>Outcome model</b><br/>predicts the outcome from X and W"] --> orr["<b>Outcome residual</b><br/>observed minus predicted outcome"]
    tm["<b>Treatment (propensity) model</b><br/>predicts P(each treatment) from X and W"] --> trr["<b>Treatment residual</b><br/>received minus predicted treatment"]
  end
  subgraph stage2["Stage 2: effects"]
    forest["<b>Honest causal forest</b><br/>relates outcome residuals to treatment residuals<br/>gives a CATE for every patient"] --> aipw["<b>Doubly robust ATT (AIPW)</b><br/>combines both models and the forest<br/>correct if either model is correct"]
  end
  data --> om & tm
  orr --> forest
  trr --> forest
  forest --> blp["<b>BLP heterogeneity test</b><br/>is the variation in CATEs real?"]
  style aipw stroke:#1f77b4,stroke-width:3px
```

The forest gives an effect for every patient (the CATE). The headline estimate combines both first-stage models in a **doubly robust** augmented inverse-probability-weighted (AIPW) average, which is correct if *either* the outcome model or the propensity model is correct. Put simply, a mistake in one model can be compensated by the other.

### Steps

1. **Split variables into two roles.** X are effect modifiers the forest may split on (clinical characteristics); W are additional confounders used only in the first stage (for example stroke team and calendar year).
2. **First stage:** LightGBM for the outcome and for a multiclass treatment model, cross-fitted over 5 folds.
3. **Second stage:** an honest causal forest (for example 2,000 trees, minimum leaf size about 25). "Honest" means each tree uses half its sample to choose splits and the other half to estimate effects, reducing overfitting. samuel-3 uses EconML `CausalForestDML`.
4. **ATT by AIPW:** for each treated patient, the outcome model's prediction without treatment is corrected using similar untreated patients, each weighted by P(treatment) / P(no treatment). Very small probabilities are clipped (for example at 0.01) so that no patient receives an enormous weight. Confidence intervals come from the influence function.
5. **Other estimates:** report the ATE only where overlap is good across the whole cohort; also report the risk ratio in the treated.
6. **Heterogeneity:** the best linear predictor (BLP) test regresses the doubly robust effect on the forest's out-of-bag CATE. A slope above 0 means real variation in benefit is detected; near 1 means the individual estimates are well calibrated. If the slope is weak, report subgroup ATTs rather than individual CATEs.

### What the result means

The AIPW ATT is the most reliable estimate from this method. Individual CATEs are noisy: use them to describe patterns, not to make decisions about individual patients, unless the BLP test supports it. Check first-stage discrimination and calibration, and overlap (the share of treated patients with very low probability of no treatment).

### Strengths and weaknesses

- **Strengths:** doubly robust; adjusts flexibly for many confounders; designed to show who benefits most, with a test of whether that variation is real.
- **Weaknesses:** complex to explain; individual effects are noisy; unclipped built-in estimators can give implausible results when propensities are tiny.
- **Main sensitivity analyses:** distribution of P(no treatment) among the treated and exclusion below 0.05; several seeds; smaller first-stage models; larger leaf size; folds grouped by site; without site; added timing variables; E-values, sensemakr and leave-one-out.
- **Software:** EconML `CausalForestDML`, LightGBM.

## How the methods are used together in samuel-3

samuel-3 runs all three methods on the same questions about intravenous thrombolysis (IVT) and mechanical thrombectomy (MT), using national stroke audit (SSNAP) data for England and Wales. Close agreement is treated as the main sign that a result is robust; where they disagree, the first places to look are which confounders each method adjusts for, and overlap.

| Question | Best suited | Why |
| --- | --- | --- |
| Does the treatment work, explained to clinicians? | Target trial emulation | Transparent pairs and balance tables |
| How does benefit change with time to treatment or dose? | S-learner | Treatment enters as a continuous feature |
| Which patients benefit most? | Causal forest (with BLP test) | Designed for heterogeneity, with a check that it is real |
| Many confounders, some only weakly related to outcome | Causal forest or S-learner | Matching can include a moderate number of variables, not dozens |
| Small treated group | Matching (with seed variation) or causal forest | S-learner may shrink small-arm effects |

### Repository map

| Folder | Method | What it contains |
| --- | --- | --- |
| [4_target_trial_emulation](https://github.com/samuel-book/samuel-3/tree/main/4_target_trial_emulation) | Target trial emulation | Exact and similarity matching for IVT and MT strategies, all severities, with sensitivity analyses |
| [5_ml_s_learner](https://github.com/samuel-book/samuel-3/tree/main/5_ml_s_learner) | S-learner | XGBoost outcome models with treatment switched on and off; mild stroke by NIHSS item; time-to-treatment gradients |
| [6_ml_double_robust_causal_forest](https://github.com/samuel-book/samuel-3/tree/main/6_ml_double_robust_causal_forest) | Causal forest | EconML `CausalForestDML` for non-mild and mild stroke |
| [7_comparisons](https://github.com/samuel-book/samuel-3/tree/main/7_comparisons) | All three | Forest plots comparing the methods side by side |
| [9_DAGs](https://github.com/samuel-book/samuel-3/tree/main/9_DAGs) | Design | DAGs of the assumed confounders of treatment and outcome |

### Example: early against late treatment in non-mild stroke

Increase in good outcome at discharge, percentage points (95% CI), non-mild stroke arriving within 6 hours. Source: output table of [7_comparisons/01_non_mild_method_comparison_forest_plot.ipynb](https://github.com/samuel-book/samuel-3/blob/main/7_comparisons/01_non_mild_method_comparison_forest_plot.ipynb) as published on GitHub.

| Strategy | Patients | Target trial emulation (similarity matching) | Doubly robust causal forest (AIPW ATT) |
| --- | ---: | --- | --- |
| Early IVT only | 28,645 | 10.9 (10.1 to 11.8) | 13.1 (12.3 to 14.0) |
| Late IVT only | 1,241 | 9.0 (5.2 to 12.9) | 8.3 (5.6 to 11.0) |
| Early MT only | 1,107 | 15.5 (11.7 to 19.3) | 17.4 (13.8 to 20.9) |
| Late MT only | 1,882 | 8.4 (5.5 to 11.3) | 8.7 (6.5 to 11.0) |
| Early IVT + early MT | 2,310 | 18.3 (15.5 to 21.0) | 23.5 (21.1 to 26.0) |
| Early IVT + late MT | 2,732 | 8.4 (5.9 to 10.9) | 12.3 (10.2 to 14.4) |
| Late IVT + late MT | 141 | 14.9 (3.7 to 26.1) | 12.1 (1.7 to 22.5) |

Early treatment added more good outcomes than late treatment, in both methods.

Both methods agree on the direction of every effect and on which strategies give the largest benefit. The causal forest gives somewhat larger estimates for strategies with early treatment, by up to about 5 percentage points (early IVT plus early MT). The S-learner reports odds ratios, so it sits on a different scale, but it ranks the strategies the same way: early IVT 1.88 against late 1.48, early MT 2.62 against late 1.57, and early IVT plus early MT 3.03 against early IVT plus late MT 1.79. Late IVT plus late MT has only 141 patients, hence its wide intervals.

### Recommended workflow

1. Write the target trial protocol and draw a DAG; decide the role of each variable, especially timing variables.
2. Define the cohort so that untreated patients could genuinely have been treated (same eligibility window and time zero).
3. Run diagnostics before reading effects: matching rate, closeness and balance; model discrimination and calibration; overlap.
4. Estimate the ATT with at least two methods; report absolute and relative effects with honest CIs (paired, bootstrap or influence-function).
5. Run the sensitivity analyses for each method, changing one choice at a time, and the shared confounding tools.
6. Compare methods in one table and chart, and explain any disagreement.
7. Report using TARGET for the emulation and TRIPOD for model performance.

## Shared tools for unmeasured confounding

No method can adjust for confounders that were not measured, so three tools are applied with every method. E-values and sensemakr ask how strong a hidden confounder would need to be; leave-one-out asks how much the result depends on the confounders we have. Leave-one-out is often the most revealing, because it shows which single variable the result rests on.

**E-value.** The minimum strength of association, on the risk-ratio scale, that an unmeasured confounder would need with *both* treatment and outcome to fully explain away the estimate. An E-value of 2 means a hidden factor would need to make treatment twice as likely *and* a good outcome twice as likely, over and above measured factors. As a working convention (not a published threshold), below about 1.5 means modest hidden confounding could explain the result; above 2.5–3 needs a confounder stronger than most measured ones.

```math
E = RR + \sqrt{RR \times (RR - 1)}
```

| Method | Risk ratio used |
| --- | --- |
| Matching | Proportion with outcome in treated / in matched controls |
| S-learner | RR ≈ √OR for common outcomes (above about 15%) |
| Causal forest | p1 / (p1 − ATT), where p1 is the observed treated proportion |

**Sensemakr.** Describes a hidden confounder by how much of the remaining variance in treatment and in outcome it would explain (partial R²), using a linear probability model as a stand-in. It reports the robustness value (the partial R² needed to bring the estimate to zero), and benchmark bounds: what the estimate would be if a confounder were 1×, 2× or 3× as strong as a named measured covariate such as stroke severity.

**Leave-one-out.** Remove each of the strongest measured confounders in turn and re-estimate. The change shows how much bias a confounder of similar strength could cause, and in which direction.

## Limitations

- **Unmeasured confounding** remains the main threat. Clinicians decide on treatment using information never recorded (how unwell a patient looks, imaging findings, patient wishes).
- **Different estimands across strategies.** Each strategy has its own treated population, so comparisons between strategies are not head-to-head.
- **Individual effects are noisy.** CATEs from the S-learner and causal forest describe patterns, not decisions for individual patients, unless validated (for example by the BLP test).
- **Model dependence.** The S-learner relies on one model; the causal forest needs good overlap; matching depends on distance, reuse and order choices.

## Other methods, briefly

| Method | Idea | Main trade-off |
| --- | --- | --- |
| Inverse probability weighting / marginal structural models | Weight each patient by the inverse probability of the treatment received | Uses all patients and handles time-varying confounding; unstable with extreme weights |
| G-formula | Predict every patient's outcome under each strategy and average | The S-learner is a single-time version; relies on correct outcome models |
| TMLE | Doubly robust; updates an outcome model using the propensity score | Stable with extreme propensities; harder to explain |
| T-, X-, R- and DR-learners | Other ways to combine outcome and propensity models | Can beat the S-learner on individual effects; more tuning |
| BART | Sum of many small Bayesian trees | Little tuning, gives credible intervals; slow on very large data |
| Instrumental variables | Use something that shifts treatment but affects outcome only through it, such as hospital preference | Allows for unmeasured confounding; exclusion restriction cannot be tested |
| Regression discontinuity | Compare patients either side of a treatment threshold | Near-randomised at the threshold; applies only there |
| Difference-in-differences, interrupted time series, synthetic control | Compare changes over time in places with and without a service change | Suited to service evaluation; rely on parallel trends or a good pre-change fit |

## Sources

- SAMueL-3 causal methods description (Overleaf project *samuel_3_causal_methods_description*, chapters 1–9; also exported as a PDF in the repository's `methods/` folder)
- [samuel-book/samuel-3 on GitHub](https://github.com/samuel-book/samuel-3), including [7_comparisons/01_non_mild_method_comparison_forest_plot.ipynb](https://github.com/samuel-book/samuel-3/blob/main/7_comparisons/01_non_mild_method_comparison_forest_plot.ipynb)
- Hernán MA, Robins JM. *Causal Inference: What If*. Chapman & Hall/CRC, 2020.
- Hernán MA, Robins JM. Using big data to emulate a target trial when a randomized trial is not available. *Am J Epidemiol* 2016;183:758–764.
- Künzel SR et al. Metalearners for estimating heterogeneous treatment effects using machine learning. *PNAS* 2019;116:4156–4165.
- Chernozhukov V et al. Double/debiased machine learning for treatment and structural parameters. *Econometrics Journal* 2018;21:C1–C68.
- Wager S, Athey S. Estimation and inference of heterogeneous treatment effects using random forests. *JASA* 2018;113:1228–1242.
- Athey S, Tibshirani J, Wager S. Generalized random forests. *Annals of Statistics* 2019;47:1148–1178.
- VanderWeele TJ, Ding P. Sensitivity analysis in observational research: introducing the E-value. *Ann Intern Med* 2017;167:268–274.
- Cinelli C, Hazlett C. Making sense of sensitivity: extending omitted variable bias. *JRSS B* 2020;82:39–67.
