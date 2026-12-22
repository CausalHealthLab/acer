# Design: sites with overlapping variable sets

Status: **approved and implemented**, 2026-12-19. Replaces the synthetic example in which
every site records every variable.

## Why

In real multi-site work no single dataset records everything. One registry has
smoking but no kidney function, a hospital extract has eGFR but no BMI, and so on.
A single site therefore cannot identify the effect on its own: every site misses
at least one confounder. The causal structure, and the information needed to adjust
for confounding, only come together when the sites are combined. This makes
combining sites the central method rather than a pooling step at the end.

## 1. Synthetic data

Four fictional sites. Every site records the **core**: `age`, `sex`, `sglt2i`
(treatment) and `hf_hosp_2y` (outcome). The eight other fields are split so that
each site has four:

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
| **Confounders missing** (true set: age, bmi, cvd_history, egfr, smoking) | cvd, egfr | smoking, cvd | bmi | smoking, egfr |

- Each site has 8 of 12 fields. Pairwise field overlap (shared ÷ union) is 0.45
  or 0.60, mean 0.53.
- Every true edge has both of its ends measured together at one or more sites, so the
  data can in principle find it.
- Seven pairs are never measured together: smoking–weight change,
  smoking–prescriber preference, eGFR–cataract, CVD–weight change,
  HbA1c–weight change, HbA1c–prescriber preference, weight change–cataract.
  None is a true edge, but **no data can show that**: the expert DAG and
  background knowledge must settle them, and the pipeline reports them as
  *untestable*.
- Sites differ in size, age and sex distribution, and coding (column names, sex
  codes, HbA1c units). The causal mechanisms (every non-root variable given its
  parents) are **the same at every site**. This is what makes it valid to borrow
  a relationship measured at one site to fill a gap at another (see 3). The
  generator satisfies it by construction. Real data may not, which is why the
  notebooks treat it as an assumption to defend.
- True site-specific and pooled ATEs are written to `truth.json` as now.

## 2. Discovery (stage 06): federated, causal-learn first

Only aggregates leave a site: each site shares its sample size and the
correlation matrix of the variables it holds.

1. **Per-site FCI** (causal-learn `fci`, Fisher-z, tiered background knowledge)
   on each site's own variables. FCI, not PC, because each site is missing
   variables, so latent confounding is the normal case. Output: one PAG per
   site, with bootstrap edge frequencies from subsamples.
2. **Combined FCI over the union of variables.** This uses a custom causal-learn
   CI test (`OverlapFisherZ`, registered with `register_ci_test`). For a test
   X ⫫ Y | S, it uses every site that measured X, Y and S together. It computes
   the partial correlation from that site's correlation matrix and combines the
   site-level Fisher-z statistics, weighted by sample size. If **no site** measured
   them together, the test is *unavailable*. It then returns p = 0 ("not shown
   independent"), so no edge is ever removed for lack of data, and the pair is
   logged as untestable.
   This is a deliberately simple, auditable approximation to Tillman and Spirtes'
   (2011) ION/IOD algorithms, which enumerate every graph consistent with all
   sites. The notebook explains what the approximation gives up.
3. **Comparison with the expert DAG** as now (agree / data only / expert only /
   orientation conflict / possible hidden cause / **untestable**), and proposed edits for the gate-06
   decision.
4. **Cross-checks** (exploratory, labelled as such), run on the imputed stacked
   data from step 3 below: causal-learn GES, gcastle NOTEARS, and lingam
   DirectLiNGAM. Agreement with FCI raises confidence; disagreement is
   reported, not resolved silently.

ACER's own PC implementation stays as a fallback for environments without
causal-learn.

### 2a. Added during implementation: testing separations no site can test

When discovery finds an edge the expert DAG omits, the question is whether the
expert's implied separation can be checked. In the demo, separating BMI from the
outcome needs age, smoking, eGFR, CVD history and treatment together. No site
records them all, and by design it can't, because each site misses a
confounder. So the federated test can never contradict the expert. In that case
stage 06 also tests the separation on the multiply imputed stacked data, with
Fisher-z per imputation combined by Rubin's rules (`mi_test_p`). This evidence is
model-based: it borrows relationships across sites and is only as good as the
transportability assumption. The demo's gate-06 rule accepts an added edge when
either test rejects the expert's separation; a human reviewer should weigh the two
differently.

### 2b. Full IOD (added after the simpler approach)

`acer.discovery.iod` implements Tillman and Spirtes' IOD, and notebook
`06b_ion_iod` works through it on all ten discovery variables. Each site runs its
own PC-style search. The separations are pooled into a union graph, links that no
site could fully test go into Rem, and every subset of Rem, every unresolved
collider and every orientation is enumerated. A candidate is kept if its marginal
over each site's fields shows that site's links and colliders. In finite samples
the best-matching candidates are kept. Stated simplifications: no Possible-D-Sep,
neighbour-based "settled" links and no selection bias.

What it shows on the demo:

- **With unlimited data** (exact correlations from a linear version of the true
  graph), the overlap pattern settles 14 of 20 true links. It leaves 6 true links,
  including treatment → outcome, and all 5 non-true candidate pairs ambiguous. The
  sites' independence patterns alone cannot establish the treatment–outcome link.
- **On the synthetic patients**, missed weak associations create spurious
  colliders. The truth fits the sites worse than IOD's answer, and every returned
  PAG marks treatment–outcome as `<->`. IOD is not used for the working graph; it
  is a diagnostic of what the design can and cannot decide.

## 3. Estimation (stage 08): pooled multiple imputation, then AIPW

The adjustment set comes from the working DAG as now. No site holds the whole set,
so:

1. **Stack** the harmonised cohorts (row-level pooling: this needs governance
   approval at gate 02 and is recorded there).
2. **Multiply impute** the site-missing variables (systematically missing
   covariates) by chained equations: linear or logistic models with parameter draws,
   *including treatment and outcome as predictors*, fitted on the sites that
   measured each variable. M = 20 imputations, fixed seed.
3. In each imputed dataset, estimate the ATE **per site** (ACER cross-fitted
   AIPW primary; g-computation and IPW secondary; DoubleML IRM as an
   independent cross-check). Combine the M results by **Rubin's rules**.
4. **Pool** the per-site results by random-effects meta-analysis as now, and
   also estimate on the full stacked data.
5. Report the **fraction of missing information** per site. It shows how much
   each estimate leans on borrowed relationships.

## 4. Identification and sensitivity (stages 07, 09)

- Identification: ACER's graph tools stay primary. DoWhy's back-door
  identification is a cross-check on the adjustment set.
- New stage-09 analyses:
  - each site analysed with only its own variables (expected to be biased: this
    shows why combining is necessary);
  - imputation with versus without a site indicator where identifiable;
  - DoWhy refuters (placebo treatment, random common cause, data subset) in
    addition to ACER's own.

## 5. Knock-on changes

- Variable dictionary: a per-site `available` list, derived at stage 02 from the
  file headers and checked against the config.
- Stage 03 QC: a variable absent at a site is *expected*, not a failure. A
  variable unexpectedly absent still fails.
- Stage 04: complete-case on each site's own variables only.
- Tests: rewrite the end-to-end test for four overlapping sites. It checks that
  the pooled estimate covers the truth, and that each own-variables-only site
  analysis is flagged.
- README results: regenerated from the new run.

## 6. Libraries

| Role | Library |
|---|---|
| Discovery (primary) | causal-learn: FCI, PC, GES, Fisher-z, background knowledge |
| Discovery (secondary) | gcastle (NOTEARS, needs PyTorch CPU), lingam (DirectLiNGAM) |
| Identification cross-check, refuters | DoWhy |
| Estimation cross-check | DoubleML (IRM) |
| Environment | `environment.yml` (conda, Python 3.12) |

## Open decisions for the team

1. Accept the "unavailable test means keep the edge and flag it untestable" rule
   for the working graph. Full IOD is now implemented (section 2b) as a
   diagnostic; on the demo it is too fragile in finite samples to replace FCI.
2. Accept the assumption that mechanisms are the same across sites, which
   imputation needs. For real data, decide which site-level differences to model.
