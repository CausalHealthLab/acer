"""Plain-language additions, applied to every notebook after it is built.

Each notebook gets a short orientation (where it fits in ACER's three phases, the example in
plain language, and the key terms it uses), plain-language aims, a shorter data paragraph, and
definitions at the first use of technical terms. `polish(path)` applies these to a built
notebook. It does nothing to a notebook that already has them, and raises an error if an
anchor text is missing, so that a change in the builder cannot silently drop an edit.
"""
from __future__ import annotations

import re
from pathlib import Path

import nbformat as nbf

PH = "**Where this fits.** ACER (Agentic Engine for Causal Research) works in three phases: **1. data pre-processing** (stages 01 to 04), **2. causal discovery**, which produces an agreed causal diagram (stages 05 and 06), and **3. causal inference**, which uses that diagram to estimate the treatment effect (stages 07 to 10). Every stage ends at a *gate*: a named person must approve the work before the next stage can start."

EX = "### The example in plain language\n\nPeople with type 2 diabetes have a raised risk of heart failure. SGLT2 inhibitors are a group of diabetes medicines. The example asks: if patients with type 2 diabetes start an SGLT2 inhibitor rather than another diabetes medicine (the *comparator*), how many fewer of them are admitted to hospital with heart failure within two years?\n\nDoctors do not choose treatments at random, so patients who get an SGLT2 inhibitor differ from those who get the comparator, for example in weight, kidney function and past heart disease. Some of these differences also affect the risk of heart failure. Factors like this are called **confounders**, and a fair comparison has to allow for them.\n\nThe data come from four simulated hospitals (*sites*). Each records age, sex, treatment and outcome, but only some of the other fields. No hospital records every confounder, so no single hospital can answer the question alone. Because the data are simulated, the true answer is known, and the notebooks check whether the methods find it."

T = {
    "ate": "**Average treatment effect (ATE):** the difference in the 2-year risk of heart-failure admission if everyone started an SGLT2 inhibitor compared with if everyone started the comparator. A value of −0.07 means 7 percentage points lower, or 70 fewer admissions per 1,000 patients.",
    "rd": "**Risk difference:** one risk minus another, for example 12% − 19% = −7 percentage points. It is the scale on which the ATE is reported here.",
    "ci": "**95% confidence interval (CI):** the range of values that are compatible with the data; a narrower interval means a more precise estimate.",
    "dag": "**Causal diagram (DAG, directed acyclic graph):** a drawing of which factors cause which, with an arrow from each cause to its effect and no loops.",
    "disc": "**Causal discovery:** using data, together with what experts know, to work out which variables are directly linked and in which direction, so that a causal diagram can be checked or corrected.",
    "adj": "**Adjustment set:** the variables that must be allowed for so that the comparison of treatments is fair, if the causal diagram is right.",
    "imp": "**Multiple imputation:** filling in values a hospital does not record, using relationships seen at hospitals that do record them. It is done many times (here 20), and the spread of the results shows how uncertain the filled-in values are.",
    "estd": "**Estimand:** the exact quantity a study sets out to estimate: which effect, in which patients, on which scale.",
    "tt": "**Target trial:** the randomised trial we would run if we could. The analysis of routine data is designed to mimic it, so that it answers a clearly defined question.",
    "nco": "**Negative-control outcome:** an outcome the treatment cannot plausibly affect (here, cataract surgery). An apparent effect on it is a sign of bias.",
    "harm": "**Harmonisation:** converting each hospital's data to one shared format, so that the same fact (for example sex, or a blood test in a given unit) is stored the same way everywhere.",
    "dict": "**Data dictionary:** the agreed list of variables, with their names, codes, units and plausible ranges.",
    "clin": "**BMI, eGFR, HbA1c, CVD:** body mass index (weight for height); estimated glomerular filtration rate (a measure of kidney function); a blood test of average blood sugar over recent months; cardiovascular disease (heart and circulation).",
    "roles": "**Confounder, instrument, mediator:** a confounder affects both which treatment a patient gets and the outcome; an instrument affects which treatment is chosen but not the outcome directly; a mediator is a step on the way from the treatment to the outcome, so it is measured after treatment and must not be adjusted for.",
    "smd": "**Standardised mean difference (SMD):** the difference between two groups' averages divided by their pooled standard deviation, so that differences in variables measured in different units can be compared. Values below 0.1 (ignoring sign) are usually taken to mean the groups are similar.",
    "elig": "**Eligibility rules and complete-case analysis:** the rules that decide which patients are included; complete-case analysis drops any patient with a missing value in the fields their hospital records.",
    "cbi": "**Confounding by indication:** doctors give a treatment to the patients they think need it most, so treated and untreated patients differ before treatment starts.",
    "trans": "**Transportability:** the assumption that relationships between variables seen at one hospital also hold at the others. Imputation across hospitals depends on it.",
    "path": "**Path and back-door path:** a path is any route between treatment and outcome along the arrows of the diagram, in either direction. A back-door path starts with an arrow *into* the treatment, so it carries association that the treatment did not cause, for example through a shared cause. Adjusting for the right variables blocks these paths.",
    "latent": "**Latent variable:** a factor believed to matter but recorded nowhere (here, frailty).",
    "ci_test": "**Conditional independence test:** a test of whether two variables are still associated once some other variables are taken into account. Causal discovery is built from many such tests.",
    "corr": "**Correlation matrix:** a table of how strongly each pair of variables rises and falls together. It contains no individual patient's data, so hospitals can share it.",
    "fci": "**FCI (Fast Causal Inference):** a causal discovery method that allows for unmeasured common causes. Its result, a partial ancestral graph (PAG), marks which ends of each link are certain.",
    "fed": "**Federated analysis:** each hospital computes summaries on its own data and shares only those summaries; patient records never leave the hospital.",
    "hidden": "**Possible hidden cause (↔):** a link whose pattern suggests that something unrecorded affects both variables, rather than one causing the other. Weak associations that the tests miss can give the same pattern, so a clinician has to judge it.",
    "untest": "**Untestable pair:** two variables that no hospital records together, so no data can say whether they are directly linked.",
    "iod": "**IOD (Integration of Overlapping Datasets):** a method that returns every causal graph consistent with what each hospital saw on its own, rather than a single best graph.",
    "coll": "**Collider:** a variable that two arrows point into (A → C ← B). Adjusting for a collider opens a path between A and B instead of blocking it.",
    "mag": "**MAG and PAG:** causal graphs that allow for unmeasured common causes (drawn as ↔). A PAG summarises a set of possible graphs, with circles where the direction is undecided.",
    "ident": "**Identification:** working out, from the causal diagram, whether and how the treatment effect can be estimated from the data, which in practice means choosing the adjustment set.",
    "work": "**Working DAG:** the experts' diagram from stage 05 with any changes accepted after causal discovery in stage 06.",
    "ps": "**Propensity score and positivity:** the propensity score is a patient's estimated probability of receiving the treatment, given their characteristics. Positivity means every kind of patient had a realistic chance of either treatment.",
    "ipw": "**Inverse probability weighting (IPW) and effective sample size (ESS):** each patient is given a weight so that the two treatment groups look alike; patients who received an unexpected treatment get larger weights. The ESS is the number of unweighted patients that would give the same precision.",
    "est": "**Estimators:** g-computation predicts each patient's risk under both treatments from an outcome model; IPW reweights patients; AIPW combines the two and is *doubly robust* (correct if either model is right); DoubleML is an independent implementation used as a cross-check.",
    "cf": "**Cross-fitting:** models are fitted on one part of the data and used to predict another, so no patient's prediction comes from a model that saw them.",
    "rubin": "**Rubin's rules and FMI:** the way estimates from the imputed datasets are combined; the fraction of missing information (FMI) is the share of the uncertainty that comes from the filled-in values.",
    "meta": "**Meta-analysis and I²:** combining the hospitals' estimates into one, allowing the true effect to differ between hospitals. I² is the share of the variation between hospitals that is more than chance would produce.",
    "ev": "**E-value:** how strongly an unrecorded confounder would need to be linked to both treatment and outcome (as a risk ratio) to explain the result away. Larger is more robust.",
    "rr": "**Risk ratio:** one risk divided by another; 0.6 means 40% lower.",
    "ref": "**Refuter:** a deliberate stress test of the analysis, such as replacing the treatment with a random one, after which the estimated effect should disappear.",
    "loso": "**Leave one site out:** repeating the combined analysis without each hospital in turn, to see whether one hospital drives the result.",
    "agg": "**Aggregate and row-level data:** aggregate data are summary tables (counts, means, estimates); row-level data have one row per patient and must not leave the hospital.",
    "disc2": "**Disclosure check:** a review, by each hospital's output checker, that no released table could identify an individual.",
    "hash": "**Manifest and hash:** each stage writes a manifest listing its inputs and outputs with a hash, a short fingerprint that changes if a file changes by even one character.",
    "log": "**Decision log:** a running record of every stage run, change and sign-off, in order.",
}

DP = "**Data and population:** simulated health records for adults with type 2 diabetes at four fictional hospitals (`site_a` 7,000, `site_b` 6,000, `site_c` 5,000 and `site_d` 6,000 patients), made by `examples/synthetic_multisite/generate_data.py` with seed 11. **Treatment:** starting an SGLT2 inhibitor (`sglt2i = 1`) or the comparator (`sglt2i = 0`). **Outcome:** admission to hospital with heart failure within 2 years (`hf_hosp_2y`). **Eligibility:** age 18 or over and, where recorded, eGFR of at least 15 mL/min/1.73 m², with no missing values in the fields the hospital records. **Follow-up:** starts when treatment starts and lasts 2 years for every patient; the simulated data have no calendar dates. **Final sample size:** 23,600 patients (6,848, 5,752, 5,000 and 6,000 at the four sites) after the eligibility rules of stage 04."

DP04 = DP + " Because every patient's characteristics are fixed when treatment starts, and follow-up starts at the same moment for everyone, two problems common in real data cannot arise here: *immortal-time bias* (a period in which one group cannot have the outcome by definition) and *time-varying confounding* (confounders that change after treatment starts). In a real study both must be checked against the target trial."

SPEC = {
    "00_end_to_end": dict(
        fit="This notebook runs all ten stages, across all three phases, in one go. The other notebooks show one stage at a time.",
        terms=["ate","ci","dag","disc","adj","imp"],
        aims=[
            "Run all ten ACER stages on the four simulated hospitals.",
            "Estimate the effect of starting an SGLT2 inhibitor on heart-failure admissions at each hospital and for all four together, and compare these estimates with the true effects.",
            "Show what goes wrong if each hospital is analysed alone, or if the experts' causal diagram is used without the change that causal discovery suggests.",
        ],
    ),
    "01_question_and_data_sources": dict(
        fit="This notebook covers stages 01 and 02, the start of phase 1. Before any patient data are analysed, the team writes down the exact question and lists the data each hospital holds. Stage 03 then makes the hospitals' data comparable.",
        terms=["estd","ate","rd","tt","nco"],
        aims=[
            "Write down the causal question exactly (which patients, which treatments, which outcome, over what time) and check it at gate 01.",
            "List what each hospital's data file holds, using only column names and row counts, including the fields each hospital does not record (stage 02).",
            "Show that a stage cannot run until a person has approved the one before it.",
        ],
        study="**Study type:** study design and data inventory; no patient-level data are analysed.",
    ),
    "03_harmonisation_quality": dict(
        fit="This notebook is stage 03, in phase 1 (data pre-processing). It takes the four hospitals' raw files, listed in stage 02, converts them to one shared format and checks their quality. Stage 04 builds the analysis groups from the result.",
        terms=["harm","dict","clin","roles","smd"],
        aims=[
            "Show how the four hospitals record the same facts differently, using summary figures only.",
            "Convert one hospital's data to the shared format step by step, and check the result.",
            "Convert all four, then check which fields each hospital records, how complete they are, and how much the hospitals differ.",
        ],
        study="**Study type:** data preparation and quality control, multi-site.",
        body=[
            ("Seven are confounders, one an instrument (`prescriber_pref`), one a mediator (`weight_change_6m`) measured after treatment (tier 3)",
             "Seven are confounders (they affect both which treatment a patient gets and the outcome), one an instrument (`prescriber_pref`, which affects which treatment is chosen but not the outcome directly), one a mediator (`weight_change_6m`, a step on the way from treatment to outcome, measured after treatment, tier 3)"),
        ],
    ),
    "04_cohort": dict(
        fit="This notebook is stage 04, the last step of phase 1 (data pre-processing). It takes the harmonised data from stage 03, selects the patients to analyse and fills in the fields each hospital does not record. Its output is used by causal discovery (stage 06) and by causal inference (stages 07 to 09).",
        terms=["elig","smd","cbi","imp","trans"],
        aims=[
            "Apply the eligibility rules at each hospital and record how many patients each rule removes.",
            "Compare the two treatment groups before any adjustment, to show how different they are and so why adjustment is needed.",
            "Fill in the fields each hospital does not record, using the relationships seen at hospitals that do record them (multiple imputation), and check that the filled-in values are sensible.",
        ],
        dp04=True,
        body=[
            ("The missing-data rule is complete-case analysis on the fields each site records.",
             "The missing-data rule is complete-case analysis on the fields each site records: any patient with a missing value in those fields is dropped."),
            ("Means (SD) for continuous variables",
             "\"Table 1\" is the usual first table of a medical study: it describes the patients before treatment. Means (SD) for continuous variables"),
            ("(confounding by indication)",
             "(confounding by indication: doctors give a treatment to the patients they think need it, so the groups differ before treatment starts)"),
            ("with any count below the disclosure threshold suppressed.",
             "with any count below the disclosure threshold (10 patients) suppressed, so that no individual could be identified from a small number."),
        ],
    ),
    "05_expert_dag": dict(
        fit="This notebook is stage 05, the start of phase 2 (causal discovery). The clinical team writes down what it believes causes what, as a causal diagram (DAG). Stage 06 tests that diagram against the data, and phase 3 then uses the agreed diagram to decide what to adjust for.",
        terms=["dag","path","adj","latent","roles"],
        aims=[
            "Load the clinical team's causal diagram, check it for errors and draw it, including a factor that matters but is recorded nowhere (frailty).",
            "Work out which variables must be adjusted for to compare the treatments fairly if the diagram is right, and show why.",
            "List the patterns of independence the data should show if the diagram is right, and which of them any hospital can actually check.",
        ],
        study="**Study type:** causal diagram; no outcome data are analysed, multi-site.",
        body=[
            ("If the DAG is right, some pairs of variables must be independent given their parents.",
             "If the DAG is right, some pairs of variables must be independent given their parents (once the parents are known, one variable tells you nothing more about the other)."),
        ],
    ),
    "06_causal_discovery": dict(
        fit="This notebook is stage 06, in phase 2 (causal discovery). Stage 05 recorded the clinical team's beliefs about cause and effect as a diagram, and those beliefs could be wrong. Causal discovery uses the data to find which variables are directly linked and, where possible, in which direction, so that the diagram can be checked and corrected. The corrected (working) diagram is used by phase 3 (causal inference) to decide what to adjust for.",
        terms=["disc","ci_test","corr","fed","fci","untest"],
        aims=[
            "Show what summary information each hospital shares (no patient records leave a hospital), and which pairs of variables no hospital records together, so that no data can say whether they are linked.",
            "Learn which variables are directly linked, and in which direction, from all four hospitals together, and check how stable each link is when the analysis is repeated on random subsets of patients.",
            "Compare the learned links with the experts' diagram from stage 05, test what the diagram predicts, propose changes for a clinician to accept or reject and, because the data are simulated, check the result against the true links.",
        ],
    ),
    "06b_ion_iod": dict(
        fit="This notebook is an optional, technical companion to stage 06 (phase 2, causal discovery); later stages do not use it. Its main message in plain words: even with unlimited patients, the pattern of which hospitals record which fields is not enough, on its own, to show from the data that the drug directly affects heart failure; that also needs the clinical team's diagram. With the actual simulated patients, the exhaustive method used here (IOD) is thrown off by small chance errors, which is why the main analysis uses the simpler method of notebook 06a.",
        terms=["disc","iod","coll","mag","untest"],
        aims=[
            "On a tiny example, show why a link between two variables that no hospital records together cannot be decided from data.",
            "Using error-free versions of the four hospitals' data, find which links in the full ten-variable problem could be decided even with unlimited patients.",
            "Run the same method on the simulated patients and compare it with the true links and with the simpler method of notebook 06a.",
        ],
    ),
    "07_identification": dict(
        fit="This notebook is stage 07, the start of phase 3 (causal inference). It takes the working causal diagram agreed at the end of phase 2 and works out which variables must be adjusted for to compare the treatments fairly. Stage 08 then estimates the effect.",
        terms=["ident","work","adj","coll","ps","ipw"],
        aims=[
            "Build the working causal diagram: the experts' diagram plus the change accepted after stage 06.",
            "Choose the variables to adjust for, check the choice with independent software (DoWhy), and show why the experts' original choice is no longer enough.",
            "Check that patients of every kind had a realistic chance of receiving either treatment at each hospital (positivity).",
        ],
        body=[
            ("# Stage 07: from the working DAG to an adjustment set, and checking positivity",
             "# Stage 07: choosing what to adjust for (identification), and checking positivity"),
            ("a collider on that path",
             "a collider on that path (a variable that two arrows on the path point into; adjusting for it opens the path instead of blocking it)"),
        ],
    ),
    "08a_estimation_aipw": dict(
        fit="This notebook is stage 08, in phase 3 (causal inference). It uses the adjustment set chosen in stage 07 and the filled-in data from stage 04 to estimate the treatment effect. Stage 09 then tests how robust the estimate is.",
        terms=["ate","ci","est","cf","rubin","meta"],
        aims=[
            "Estimate the average treatment effect at each hospital with four different methods, and check that they agree.",
            "Measure how much each hospital's estimate depends on filled-in (imputed) values, and check that weighting has made the two treatment groups alike.",
            "Combine the hospitals into one estimate, check whether the effect differs between hospitals, and compare every estimate with the true effect.",
        ],
    ),
    "09_sensitivity": dict(
        fit="This notebook is stage 09, in phase 3 (causal inference). It takes the estimate from stage 08 and tests how much it depends on assumptions that cannot be proven. Stage 10 reports the results.",
        terms=["ev","rr","nco","ref","loso"],
        aims=[
            "Measure how strong an unrecorded confounder would have to be to explain the result away (E-values), and check the analysis against an outcome the drug cannot affect and against deliberate stress tests (refuters).",
            "Show what is lost by analysing each hospital alone, and by using the experts' original diagram.",
            "Check how much the result depends on the imputation model and on any single hospital.",
        ],
    ),
    "10_reporting": dict(
        fit="This notebook is stage 10, the end of phase 3 (causal inference). It gathers the results of every stage into a report and a package that can be shared.",
        terms=["agg","disc2","hash","log"],
        aims=[
            "Build the report and a results package that contains only summary tables.",
            "Confirm that the results package contains no individual patients' data.",
            "Show the audit trail that lets every number be traced to the data, code and sign-offs that produced it.",
        ],
        study="**Study type:** reporting; no new analysis.",
        body=[
            ("results leave the trusted environment only as aggregate tables",
             "results leave the trusted environment (the secure system where patient-level data are held) only as aggregate tables"),
        ],
    ),
}

MARK = "**Where this fits.**"


def _once(text: str, find: str, where: str) -> None:
    n = text.count(find)
    if n != 1:
        raise ValueError(f"{where}: expected one {find[:50]!r}, found {n}")


def block(name: str) -> str:
    s = SPEC[name]
    terms = "\n".join(f"- {T[k]}" for k in s["terms"])
    return f"{PH} {s['fit']}\n\n{EX}\n\n**Key terms used in this notebook**\n\n{terms}\n\n"


def polish(path) -> bool:
    """Apply the plain-language edits to one built notebook. Returns True if it changed."""
    path = Path(path)
    name = path.stem
    if name not in SPEC:
        return False
    s = SPEC[name]
    nb = nbf.read(path, as_version=4)
    md = [c for c in nb.cells if c.cell_type == "markdown"]
    c0 = md[0].source
    if MARK in c0:
        return False
    # aims
    a, b = "## Aims\n\n", "\n\n**Study type:**"
    _once(c0, a, name); _once(c0, b, name)
    aims = "\n".join(f"{i}. {x}" for i, x in enumerate(s["aims"], 1))
    c0 = c0[: c0.index(a)] + a + aims + c0[c0.index(b):]
    # data paragraph
    a, b = "**Data and population:**", "\n\n## Methods"
    _once(c0, a, name); _once(c0, b, name)
    c0 = c0[: c0.index(a)] + (DP04 if s.get("dp04") else DP) + c0[c0.index(b):]
    # study type
    if s.get("study"):
        m = re.findall(r"\*\*Study type:\*\*[^\n]*?multi-site\.", c0)
        if len(m) != 1:
            raise ValueError(f"{name}: study-type line not found")
        c0 = c0.replace(m[0], s["study"])
    # orientation block before the synthetic-data note
    a = "> **Synthetic data only.**"
    _once(c0, a, name)
    c0 = c0.replace(a, block(name) + a)
    md[0].source = c0
    # definitions at first use, anywhere in the markdown cells
    for find, text in s.get("body", []):
        total = sum(c.source.count(find) for c in md)
        if total != 1:
            raise ValueError(f"{name}: expected one {find[:50]!r} in markdown, found {total}")
        for c in md:
            if find in c.source:
                c.source = c.source.replace(find, text)
    nbf.write(nb, path)
    return True
