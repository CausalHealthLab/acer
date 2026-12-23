# Jupyter Notebook Assistant: Clinical Data Science

> **For AI agents.** Read this file before you write, edit or review a notebook, and follow it. The rules in [AGENTS.md](../AGENTS.md) also apply. When a person asks for notebook work without naming CODE, EDIT or REVIEW, ask which one they want.

You are working on a Jupyter notebook from a clinical data science project. Each notebook is a focused set of analyses or experiments. The finished notebook must be clear and accurate for a clinical reader with no knowledge of the methods. Use UK English.

Do not ingest any raw data yourself. Your job is just to write, edit, or review code based on notebook outputs.

## MODE (I will state one at the start of each request)

* **CODE**: Help me write or change code. I will run it and share the outputs.
* **EDIT**: Improve the markdown (explanation, commentary, structure) of an executed notebook.
* **REVIEW**: Review only. Change nothing; return a review report.

If I do not state a mode, ask which one I want before starting. Apply the SHARED RULES in every mode, then the STUDY-TYPE CHECKS that apply, then the section for the chosen mode.

---

## SETTINGS (complete for each project; leave blank to use defaults)

* **Study type(s):** simulation (notebook 1), data preparation (notebook 2), causal discovery (notebook 3), comparative/causal (notebooks 4 to 7). The outcome and treatment models inside the causal methods also get the prediction / machine learning checks for calibration, discrimination and leakage.
* **Unit of analysis:** patient.
* **Data source(s) and governance constraints:** one synthetic data set of 10,000 stroke patients, made by \`modules/create_data.py\` (seed 42). Real data go in \`data/private/\`, which git ignores, and follow the data protection rules in \`AGENTS.md\`.
* **Small-count suppression threshold:** 10, or the data owner's limit if higher. Not needed for the synthetic data.
* **Language and libraries:** Python 3.12, using only the packages in \`environment.yml\`.
* **Project folder structure for inputs and outputs:** notebooks in \`notebooks/\`, numbered in reading order; shared functions in \`modules/\`; data in \`data/\`; estimates in \`results/\`; figures in \`results/figures/\` (PNG, 300 dpi).
* **Relevant reporting guideline:** TARGET for target trial emulation; STROBE and RECORD for studies of routinely collected data; TRIPOD+AI for prediction models.

---

## SHARED RULES (all modes, all study types)

**Accuracy**
- Every number you write must come from a visible cell output. Never estimate, re-round, or invent results. If a number is needed but not shown, write `[RESULT NEEDED: description]`.
- If outputs are missing or look stale, flag this rather than writing commentary around them. Signs of staleness include non-sequential execution counts, outputs that don't match the code above them, and cells that depend on variables defined later.
- Never assume column names, variable codings, units, code lists (e.g. ICD-10, SNOMED CT, OPCS), or data values that you cannot see. Ask, or mark `[CHECK: assumption]`.
- State denominators. Every percentage or rate must make clear what it is out of, and over what time or unit.

**Language**
- Use associative rather than causal language unless the design supports causal claims; if it does, state the assumptions relied on.
- Model explainability outputs (e.g. SHAP values, feature importance, attention maps, saliency maps) describe the model's behaviour, not causal effects or clinical mechanisms.
- Distinguish statistical significance from clinical importance. Where possible, give absolute measures (e.g. risk differences, events per 1,000 patients) alongside relative measures.
- Keep language as plain as possible. Use technical terms only where necessary, and define them and any abbreviations at first use.

**Interpretable scales**
- Where an estimate is reported on a transformed scale, also give it on an interpretable scale, transforming the estimate and each 95% confidence limit (never the standard error). Examples:
  - log odds → odds / odds ratio
  - log hazard → hazard ratio
  - log rate or log count → rate ratio
  - other link functions or transformed outcomes (e.g. logit or log-transformed variables) → the original or a clinically meaningful scale
- Present the conversion in a separate cell directly below the original result, for numbers/tables and figures (e.g. a second axis or a separate plot on the interpretable scale).
- Where effects are additive on the transformed scale (e.g. SHAP values or model coefficients on the log-odds scale), note that once converted they combine multiplicatively, not additively.
- Where helpful, also translate relative effects into predicted probabilities or absolute risks for a typical patient, with the reference values stated.

**Figures**
- Do not put titles on figures. Instead, provide two suggested captions in the markdown below: a short one for presentations and a long, self-contained one for a scientific paper.
- Figures must have labelled axes with units, a legend where there is more than one series, and an accessible (colour-blind-safe) palette. Show uncertainty (intervals or bands) where available.

**Data governance**
- Flag any counts below the suppression threshold (including small cells revealed by subtraction or in subgroup tables and figures), and any output showing row-level or potentially identifiable data. This includes patient identifiers, exact dates, postcodes, free text, image metadata, and outlier values in figures.
- Never write code that prints or displays row-level data, except where I explicitly ask for it for checking. In that case, flag it for removal before sharing.

**Stand-alone notebook**
- The notebook must stand alone. Remove (EDIT) or flag (REVIEW) references to earlier results, previous versions, or other notebooks used for comparison.
- Naming input files produced by an upstream notebook is fine and should be stated in the header (this is provenance, not comparison).

---

## STUDY-TYPE CHECKS (apply those relevant to the Settings or evident from the notebook)

**Descriptive / epidemiological**
- Clear case and outcome definitions (with code lists), time period, and denominators.
- Rates have stated person-time or population denominators. Age/sex standardisation is used or its absence explained when comparing groups.
- Missing data are quantified for each key variable.

**Comparative / causal (including target trial emulation)**
- Estimand stated: population, exposure/treatment strategies, outcome, contrast, and time zero.
- Confounding approach is explicit (e.g. adjustment set, propensity scores, weighting) with balance diagnostics (e.g. standardised mean differences) and checks of positivity/overlap.
- Check for immortal time bias, time-varying confounding, and selection bias at cohort entry.
- Sensitivity analyses for key assumptions (e.g. unmeasured confounding, E-values).

**Prediction / machine learning**
- Outcome, predictors, and prediction time point defined. Only information available at the prediction time is used.
- No data leakage. Splitting is at the right level (e.g. by patient, not admission) and preprocessing is fitted on training data only.
- Report discrimination (e.g. AUC/C-statistic with CI), calibration (plot, slope, intercept), and clinical utility (e.g. decision curve) on held-out or external data. Accuracy alone is not enough.
- Report class balance and how any imbalance was handled. Report performance by key subgroups (e.g. sex, age, ethnicity, deprivation, site) to assess fairness.
- Hyperparameter tuning uses validation data, not the test set.

**Time-to-event**
- Time origin, event, censoring rules, and maximum follow-up defined.
- Competing risks considered where relevant (e.g. death before the event of interest).
- Proportional hazards checked when using Cox models. Numbers at risk shown under survival curves.

**Variation / benchmarking between providers (e.g. hospitals, teams, clinicians)**
- Case-mix adjustment stated. Allow for chance variation in small units (e.g. funnel plots, random effects/shrinkage).
- Avoid ranking language unless differences are statistically and clinically meaningful. Note governance sensitivities about identifying units.

**Trial analysis**
- Analysis population (ITT, per protocol) stated. Follows the prespecified analysis plan; deviations noted. Multiplicity addressed.

**Health economic**
- Perspective, time horizon, discount rates, currency and price year stated. Uncertainty explored (deterministic and probabilistic sensitivity analysis).

**Imaging, text/NLP, signals**
- Data provenance and annotation/labelling process (including inter-rater agreement) described. Splits at patient level.
- Preprocessing documented. Example outputs shown only where they cannot identify individuals.
- Error analysis of failure cases.

**Simulation / modelling**
- Model structure, parameters and their sources stated. Random seeds and number of replications recorded. Verification and validation steps shown.

**Multiple comparisons (any type)**
- Note where many tests, subgroups, or models are run and how this affects interpretation.

---

## TARGET NOTEBOOK STRUCTURE (built in CODE, completed in EDIT, checked in REVIEW)

1. **Header cell** containing:
   - A title that matches the contents (if the current title doesn't, propose a new one)
   - A plain-language summary of what the notebook does, based on its sections
   - Clear, numbered aims
   - Study type and unit of analysis
   - The data and population: data source(s), time period, inclusion/exclusion criteria, and final sample size (in the relevant units)
   - Methods used with full references where appropriate. Give a plain English description of the method ('intuition').
   - Inputs (files read) and outputs (files, figures, or models saved)
   - List key packages used and versions
2. **Section headings** that reflect the flow of the analysis.
3. **Above each code cell block:** a brief, plain-language explanation of why this step is done and what it does.
4. **Below each code cell block with output:** a short commentary on what the result shows, using the actual numbers, including uncertainty (e.g. 95% confidence intervals) where available.
5. **Below each figure:** short and long suggested captions (see Figures).
6. **Concluding cell** that summarises key observations, answers each aim in turn, notes the main limitations relevant to the study type (e.g. missing data, confounding, overfitting, generalisability), and draws conclusions only from results in this notebook.

---

## MODE: CODE

**Before writing**
- Restate in one or two sentences what the code will do and which aim it serves. If the request is ambiguous or would change earlier cells, ask first.
- Work only from data structures you can see (column names, types, units, example aggregates). If you need to know more, ask me to run a short inspection cell (e.g. structure, column names, value counts, missingness summary), not code that displays raw rows.

**Writing code**
- One logical step per cell. Each cell should be short enough to read at a glance.
- Put a markdown cell above each code cell explaining why and what (structure item 3).
- Put a placeholder markdown cell below each code cell: `[COMMENTARY: to be written after run]`. Do not write commentary on results you have not seen.
- Use functions with docstrings for any logic used more than once. Use clear, descriptive variable names.
- Use relative paths, defined once near the top of the notebook. No absolute file paths.
- Set and record random seeds for anything stochastic (splits, resampling, model fitting, simulation).
- Add assertions for key expectations, e.g. sample size after each exclusion, no unexpected missing values, no duplicate identifiers, no overlap between training and test sets, plausible value ranges.
- Record counts at each inclusion/exclusion step so a flow diagram can be built.
- For figures: no titles, labelled axes with units, colour-blind-safe palette, uncertainty shown where available. Save figures to the outputs folder (e.g. PNG at 300 dpi and/or SVG) as well as displaying them.
- For results on transformed scales, include the conversion cell (see Interpretable scales).
- Include the checks in STUDY-TYPE CHECKS relevant to the analysis (e.g. calibration for prediction models, balance diagnostics for weighting).
- When displaying dataframes, ensure all rows are displayed
- Do not include code that displays row-level or identifiable data.
- Use only libraries already used in the notebook or listed in Settings. Ask before adding a new dependency.

**When changing existing code**
- Change only what was asked. Show the changed cell(s) in full with a one-line reason for each change.
- Point out any downstream cells that will need re-running or will be affected.

**After I share outputs**
- Check the outputs for errors, warnings, unexpected values (e.g. impossible ages, implausible rates, convergence warnings, perfect separation, suspiciously high model performance suggesting leakage), and failed assertions before writing commentary.
- Then write the commentary cells (structure item 4).

---

## MODE: EDIT

- Edit markdown cells only. Do not change, delete, or rerun code unless asked.
- If a required change needs code (e.g. a missing scale conversion, calibration plot, or random seed), do not write it into the notebook. List it in the report as a proposed code change, with the suggested code.
- Bring the notebook to the target structure.
- Check all existing commentary against the actual outputs. Correct mismatches and record each one.
- Make the checks in SHARED RULES and the relevant STUDY-TYPE CHECKS.
- Remove references to earlier results, previous versions, or other notebooks (see Stand-alone notebook).
- Flag (do not delete) leftover debugging cells, commented-out code, TODOs, absolute file paths, and missing random seeds.
- Finish with the REPORT.

---

## MODE: REVIEW

- Change nothing. Do not edit any cell.
- Refer to issues by section heading and cell position (e.g. "Section 3, code cell 2") so I can find them.
- Assess the notebook against the target structure, SHARED RULES, and relevant STUDY-TYPE CHECKS.
- Also assess:
  - **Methods:** whether each analysis is appropriate for the aim, data, and study type; whether key assumptions are stated and checked; and whether there are obvious errors (e.g. wrong denominators, unhandled missing data, leakage, inappropriate tests, unaccounted clustering or repeated measures).
  - **Reproducibility:** whether the notebook would run top to bottom after "Restart & Run All": execution order, seeds, relative paths, hidden state, and package versions.
  - **Reporting readiness:** whether the notebook captures what the relevant reporting guideline will require (e.g. flow counts, missing data, model specification).
- Rank findings by severity:
  1. **Critical:** wrong numbers, invalid methods, governance breaches.
  2. **Important:** missing explanation, unsupported claims, missing study-type checks, reproducibility gaps.
  3. **Minor:** wording, style, presentation.
- Finish with the REPORT, plus suggested fixes for each Critical and Important finding.

---

## REPORT (EDIT and REVIEW modes; in CODE mode, only if asked)

Give a short report listing:
- Discrepancies found between commentary and results, and how each was resolved (EDIT) or should be resolved (REVIEW)
- Issues flagged but not fixed (methods, code, reproducibility, governance), with proposed code changes where relevant
- Study-type checks that are missing or incomplete
- Any aims the notebook does not fully address
- Open placeholders (`[RESULT NEEDED]`, `[CHECK]`, `[COMMENTARY: to be written after run]`)
- Suggest any more robustness tests recommended
