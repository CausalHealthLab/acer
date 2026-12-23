# Glossary

Plain definitions of the terms used in this project.

**Adjusting for**: comparing patients who are alike on something, so that it cannot explain a difference in outcome.

**Adjustment set**: everything we adjust for.

**AIPW** (augmented inverse probability weighting): a way of estimating an effect from two models, one of treatment and one of outcome. It is right if either model is right.

**ATT** (average treatment effect in the treated): how much the treatment changed the outcome, on average, in the people who received it. The **ATE** is the same for everyone, treated or not.

**Back-door path**: a route linking treatment and outcome other than through the treatment's own effect.

**BLP test** (best linear predictor): checks whether predicted differences in benefit between patients are real.

**Calibration**: whether predicted risks match what happens. Of patients given a 30% risk, about 30% should have the outcome.

**Causal diagram** or **DAG** (directed acyclic graph): a picture of what affects what. Arrows run from cause to effect and never go round in a circle.

**Causal discovery**: searching data for clues about what causes what.

**Collider**: something affected by two other things. Adjusting for it can create a false link between them.

**Confidence interval (95% CI)**: a range of values that fit the data. A good method's intervals contain the truth about 95 times in 100.

**Confounder**: something that affects both the treatment and the outcome, and so can distort a comparison.

**Cross-fitting**: predicting each patient with a model that was never shown that patient.

**Discrimination**: how well a model tells apart people who do and do not have the outcome. It is measured by the AUC: 0.5 is guessing, 1 is perfect.

**E-value**: how strongly a hidden factor would need to be linked to both treatment and outcome to explain a result away.

**FCI**: a causal discovery algorithm that allows for hidden causes.

**Hidden** or **unmeasured confounder**: a confounder that nobody recorded.

**Mediator**: a step on the way from treatment to outcome. Adjusting for it hides part of the effect.

**Negative control**: something the treatment cannot affect. If we "find" an effect on it, something may be wrong.

**NIHSS**: a stroke severity score. Higher is more severe.

**PC**: a causal discovery algorithm that assumes there are no hidden causes.

**Positivity** or **overlap**: every kind of patient in the analysis could have received either option.

**S-learner**: one model of the outcome that includes treatment, used to predict each patient with and without it.

**SHAP values**: how much each characteristic moves a model's prediction. They describe the model, not causes.

**SMD** (standardised mean difference): the gap between two groups, in units of the variable's spread. Within ±0.1 is usually good enough.

**Target trial emulation**: describing the trial you would run if you could, then following it as closely as the data allow.

**Working DAG**: the experts' diagram, after agreed changes.
