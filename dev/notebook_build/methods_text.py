"""Methods sections (plain-English intuition + full references) and package versions for the notebook headers."""
from importlib import metadata

REFS = {
    "hernan2016": "Hernán MA, Robins JM. Using big data to emulate a target trial when a randomized trial is not available. *Am J Epidemiol* 2016;183(8):758–64.",
    "pearl2009": "Pearl J. *Causality: Models, Reasoning, and Inference*. 2nd ed. Cambridge University Press; 2009.",
    "spirtes2000": "Spirtes P, Glymour C, Scheines R. *Causation, Prediction, and Search*. 2nd ed. MIT Press; 2000.",
    "zhang2008": "Zhang J. On the completeness of orientation rules for causal discovery in the presence of latent confounders and selection bias. *Artif Intell* 2008;172(16–17):1873–96.",
    "tillman2011": "Tillman RE, Spirtes P. Learning equivalence classes of acyclic models with latent and selection variables from multiple datasets with overlapping variables. *Proc AISTATS* 2011;15:3–15.",
    "causallearn": "Zheng Y, Huang B, Chen W, et al. Causal-learn: causal discovery in Python. *J Mach Learn Res* 2024;25(60):1–8.",
    "fisher1924": "Fisher RA. The distribution of the partial correlation coefficient. *Metron* 1924;3:329–32.",
    "chickering2002": "Chickering DM. Optimal structure identification with greedy search. *J Mach Learn Res* 2002;3:507–54.",
    "zheng2018": "Zheng X, Aragam B, Ravikumar P, Xing EP. DAGs with NO TEARS: continuous optimization for structure learning. *Adv Neural Inf Process Syst* 2018;31.",
    "gcastle": "Zhang K, Zhu S, Kalander M, et al. gCastle: a Python toolbox for causal discovery. arXiv:2111.15155; 2021.",
    "shimizu2011": "Shimizu S, Inazumi T, Sogawa Y, et al. DirectLiNGAM: a direct method for learning a linear non-Gaussian structural equation model. *J Mach Learn Res* 2011;12:1225–48.",
    "tillman2008": "Tillman RE, Danks D, Glymour C. Integrating locally learned causal structures with overlapping variables. *Adv Neural Inf Process Syst* 2008;21:1665–72.",
    "richardson2002": "Richardson T, Spirtes P. Ancestral graph Markov models. *Ann Stat* 2002;30(4):962–1030.",
    "tarjan1984": "Tarjan RE, Yannakakis M. Simple linear-time algorithms to test chordality of graphs, test acyclicity of hypergraphs, and selectively reduce acyclic hypergraphs. *SIAM J Comput* 1984;13(3):566–79.",
    "triantafillou2015": "Triantafillou S, Tsamardinos I. Constraint-based causal discovery from multiple interventions over overlapping variable sets. *J Mach Learn Res* 2015;16:2147–205.",
    "holm1979": "Holm S. A simple sequentially rejective multiple test procedure. *Scand J Stat* 1979;6(2):65–70.",
    "henckel2022": "Henckel L, Perković E, Maathuis MH. Graphical criteria for efficient total effect estimation via adjustment in causal linear models. *J R Stat Soc Series B* 2022;84(2):579–99.",
    "perkovic2018": "Perković E, Textor J, Kalisch M, Maathuis MH. Complete graphical characterization and construction of adjustment sets in Markov equivalence classes of ancestral graphs. *J Mach Learn Res* 2018;18(220):1–62.",
    "textor2016": "Textor J, van der Zander B, Gilthorpe MS, Liśkiewicz M, Ellison GT. Robust causal inference using directed acyclic graphs: the R package 'dagitty'. *Int J Epidemiol* 2016;45(6):1887–94.",
    "vanbuuren2011": "van Buuren S, Groothuis-Oudshoorn K. mice: multivariate imputation by chained equations in R. *J Stat Softw* 2011;45(3):1–67.",
    "rubin1987": "Rubin DB. *Multiple Imputation for Nonresponse in Surveys*. Wiley; 1987.",
    "barnard1999": "Barnard J, Rubin DB. Small-sample degrees of freedom with multiple imputation. *Biometrika* 1999;86(4):948–55.",
    "resche2013": "Resche-Rigon M, White IR, Bartlett JW, Peters SAE, Thompson SG. Multiple imputation for handling systematically missing confounders in meta-analysis of individual participant data. *Stat Med* 2013;32(28):4890–905.",
    "austin2009": "Austin PC. Balance diagnostics for comparing the distribution of baseline covariates between treatment groups in propensity-score matched samples. *Stat Med* 2009;28(25):3083–107.",
    "rosenbaum1983": "Rosenbaum PR, Rubin DB. The central role of the propensity score in observational studies for causal effects. *Biometrika* 1983;70(1):41–55.",
    "petersen2012": "Petersen ML, Porter KE, Gruber S, Wang Y, van der Laan MJ. Diagnosing and responding to violations in the positivity assumption. *Stat Methods Med Res* 2012;21(1):31–54.",
    "kish1965": "Kish L. *Survey Sampling*. Wiley; 1965.",
    "robins1986": "Robins JM. A new approach to causal inference in mortality studies with a sustained exposure period. *Math Model* 1986;7(9–12):1393–512.",
    "robins1994": "Robins JM, Rotnitzky A, Zhao LP. Estimation of regression coefficients when some regressors are not always observed. *J Am Stat Assoc* 1994;89(427):846–66.",
    "bang2005": "Bang H, Robins JM. Doubly robust estimation in missing data and causal inference models. *Biometrics* 2005;61(4):962–73.",
    "chernozhukov2018": "Chernozhukov V, Chetverikov D, Demirer M, et al. Double/debiased machine learning for treatment and structural parameters. *Econom J* 2018;21(1):C1–68.",
    "doubleml": "Bach P, Chernozhukov V, Kurz MS, Spindler M. DoubleML: an object-oriented implementation of double machine learning in Python. *J Mach Learn Res* 2022;23(53):1–6.",
    "dersimonian1986": "DerSimonian R, Laird N. Meta-analysis in clinical trials. *Control Clin Trials* 1986;7(3):177–88.",
    "inthout2014": "IntHout J, Ioannidis JPA, Borm GF. The Hartung-Knapp-Sidik-Jonkman method for random effects meta-analysis is straightforward and considerably outperforms the standard DerSimonian-Laird method. *BMC Med Res Methodol* 2014;14:25.",
    "higgins2002": "Higgins JPT, Thompson SG. Quantifying heterogeneity in a meta-analysis. *Stat Med* 2002;21(11):1539–58.",
    "vanderweele2017": "VanderWeele TJ, Ding P. Sensitivity analysis in observational research: introducing the E-value. *Ann Intern Med* 2017;167(4):268–74.",
    "lipsitch2010": "Lipsitch M, Tchetgen Tchetgen E, Cohen T. Negative controls: a tool for detecting confounding and bias in observational studies. *Epidemiology* 2010;21(3):383–8.",
    "sharma2020": "Sharma A, Kiciman E. DoWhy: an end-to-end library for causal inference. arXiv:2011.04216; 2020.",
}

M = {}  # notebook -> list of (method, intuition, [ref keys])
M["00_end_to_end"] = [
    ("Target trial emulation", "write down the randomised trial we would like to run, then analyse the observational data so that they mimic it as closely as possible.", ["hernan2016"]),
    ("Federated causal discovery (FCI over overlapping variable sets)", "each site shares only a correlation matrix; an algorithm tests which variables stay associated once others are taken into account, using for each test the sites that recorded the variables involved, and builds a graph of the links that survive. This is a simpler approximation to integrating overlapping datasets.", ["spirtes2000", "zhang2008", "tillman2011", "causallearn"]),
    ("Back-door adjustment with the optimal adjustment set", "from the causal diagram, choose the set of variables that blocks every non-causal route between treatment and outcome and gives the most precise estimate.", ["pearl2009", "henckel2022"]),
    ("Multiple imputation by chained equations across sites", "fill in fields a site does not record by learning how they relate to other variables at the sites that do record them, repeating with random draws to reflect the uncertainty.", ["vanbuuren2011", "resche2013", "rubin1987"]),
    ("Augmented inverse probability weighting (AIPW)", "combine a model for who gets treated with a model for the outcome; the estimate is correct if either model is right.", ["robins1994", "bang2005", "chernozhukov2018"]),
    ("Random-effects meta-analysis", "combine site estimates, allowing the true effect to differ between sites.", ["dersimonian1986", "inthout2014"]),
]
M["01_question_and_data_sources"] = [
    ("Target trial emulation", "specify eligibility, treatment strategies, time zero, follow-up, outcome and the contrast of interest as if designing a randomised trial, so the observational analysis answers a well-defined question.", ["hernan2016"]),
    ("Stage gates with human sign-off", "each stage writes a short request listing what it did, its checks and the decisions needed; the next stage cannot start until a named person approves. No statistical method is applied in this notebook.", []),
]
M["03_harmonisation_quality"] = [
    ("Harmonisation to a common data dictionary", "rename columns, recode categories and convert units so that the same fact is stored the same way at every site, logging every change.", []),
    ("Standardised mean difference (SMD)", "the difference in means between two groups divided by their pooled standard deviation, so that differences can be compared across variables measured in different units.", ["austin2009"]),
]
M["04_cohort"] = [
    ("Eligibility and complete-case rules", "apply the target trial's inclusion criteria in order and record how many patients each step removes.", ["hernan2016"]),
    ("Standardised mean difference (SMD)", "difference in means between treatment arms divided by the pooled standard deviation; |SMD| < 0.1 is the usual threshold for adequate balance.", ["austin2009"]),
    ("Multiple imputation by chained equations for systematically missing fields", "each variable with gaps is modelled from all the others at the sites that record it, and plausible values are drawn (with parameter uncertainty, by approximate Bayesian bootstrap) for patients at sites that do not. Repeating this gives several completed datasets whose differences reflect how unsure we are about the filled-in values.", ["vanbuuren2011", "resche2013", "rubin1987"]),
]
M["05_expert_dag"] = [
    ("Directed acyclic graphs (DAGs)", "a diagram in which an arrow from A to B means 'A directly causes B'. Rules on the diagram show which associations should appear in data and which variables must be adjusted for.", ["pearl2009"]),
    ("Back-door criterion and optimal adjustment set", "a set of variables is valid for adjustment if it blocks every non-causal path from treatment to outcome without blocking causal paths; among valid sets, the optimal one gives the most precise estimate.", ["pearl2009", "perkovic2018", "henckel2022"]),
    ("Testable implications and dagitty export", "each missing arrow in a DAG implies that two variables are independent given certain others, which data can test.", ["textor2016"]),
]
M["06_causal_discovery"] = [
    ("FCI (Fast Causal Inference)", "start with every pair of variables linked, remove a link whenever the two are independent given some other variables, then orient links using the patterns that remain. FCI allows for unmeasured common causes, which is essential when each site lacks some variables. Its output (a partial ancestral graph) marks which ends of each link are certain.", ["spirtes2000", "zhang2008", "causallearn"]),
    ("Federated Fisher-z test over overlapping sites", "each site shares its correlation matrix; a test of 'X independent of Y given S' is run at each site that recorded X, Y and S, and the results are combined, weighted by sample size. A pair recorded together nowhere cannot be tested. This is a simpler approximation to the integration of overlapping datasets.", ["fisher1924", "tillman2011"]),
    ("Federated subsampling for stability", "repeat discovery on random 80% subsets of each site and keep links that appear in most repeats.", []),
    ("Test of the expert DAG's separations on multiply imputed data", "when no site records all the variables needed to test a claimed separation, test it on the imputed stacked data and combine across imputations.", ["rubin1987"]),
    ("Holm correction", "adjust p-values for testing many implied independencies at once.", ["holm1979"]),
    ("Exploratory cross-checks: GES, NOTEARS, DirectLiNGAM", "three different families of structure learning (score-based search, continuous optimisation and non-Gaussian models) run on one imputed dataset, to see whether they find similar links.", ["chickering2002", "zheng2018", "gcastle", "shimizu2011"]),
]
M["06b_ion_iod"] = [
    ("Integration of Overlapping Datasets (IOD)", "each site learns what it can about the variables it records: which pairs stay linked whatever else is taken into account, and where two links meet head to head (a 'collider'). IOD then searches for every causal graph over all the variables that, viewed through each site's limited window, looks exactly like what that site saw. Links present in every such graph are supported; links present in only some are genuinely undecided by these data. ION is the earlier version of the same idea; IOD is its faster successor.", ["tillman2008", "tillman2011"]),
    ("PC/FCI-style adjacency search at each site", "remove the link between two variables whenever they are independent given some set of other variables the site records (Fisher-z test on the site's correlation matrix), and record that separating set.", ["spirtes2000", "fisher1924"]),
    ("Maximal ancestral graphs (MAGs), marginalisation and m-separation", "a MAG is a causal graph that allows for unmeasured common causes (drawn as ↔). Hiding variables from a MAG gives another MAG, whose links and colliders can be read off the full graph; m-separation is the rule that says which independencies a MAG implies.", ["richardson2002"]),
    ("FCI orientation rules and PAG-to-MAG conversion", "propagate arrowheads and tails implied by the colliders, then turn each candidate partial ancestral graph (PAG) into one concrete MAG so it can be checked; undetermined parts are oriented by maximum cardinality search so that no new colliders appear.", ["zhang2008", "tarjan1984"]),
    ("Finite-sample scoring", "with real data, tests make errors and no graph may match every site exactly; candidates are ranked by how many of the sites' links and colliders they fail to reproduce, and the best are kept. Weighted, logic-based successors of IOD tackle the same problem more formally.", ["triantafillou2015"]),
]
M["07_identification"] = [
    ("Back-door adjustment and optimal adjustment set", "choose the variables that block every non-causal path between treatment and outcome in the working DAG.", ["pearl2009", "henckel2022"]),
    ("DoWhy identification", "an independent software implementation of the same identification step, used as a cross-check.", ["sharma2020"]),
    ("Propensity scores and positivity", "the propensity score is a patient's probability of receiving the treatment given their characteristics; positivity means every kind of patient had a real chance of either treatment, checked by comparing score distributions between arms.", ["rosenbaum1983", "petersen2012"]),
    ("Effective sample size (ESS)", "after weighting, the number of unweighted patients that would give the same precision.", ["kish1965"]),
]
M["08a_estimation_aipw"] = [
    ("G-computation", "fit a model for the outcome, predict every patient's risk under both treatments, and average the difference.", ["robins1986"]),
    ("Inverse probability weighting (IPW)", "weight patients by the inverse of their probability of the treatment they received, so that the two arms resemble each other.", ["rosenbaum1983"]),
    ("AIPW with cross-fitting", "combines the outcome and treatment models and is correct if either is; models are fitted on different folds from those they predict, to avoid overfitting bias.", ["robins1994", "bang2005", "chernozhukov2018"]),
    ("DoubleML interactive regression model", "an independent implementation of double machine learning for the same estimand, as a cross-check.", ["chernozhukov2018", "doubleml"]),
    ("Rubin's rules and fraction of missing information (FMI)", "average the estimates across imputed datasets and add the between-dataset spread to the variance; the FMI is the share of the variance due to imputation.", ["rubin1987", "barnard1999"]),
    ("Random-effects meta-analysis (DerSimonian–Laird, HKSJ)", "combine site estimates allowing true effects to differ; the HKSJ interval is more reliable with few sites. I² is the share of variation between sites beyond chance.", ["dersimonian1986", "inthout2014", "higgins2002"]),
]
M["09_sensitivity"] = [
    ("E-value", "the minimum strength of association, on the risk-ratio scale, that an unmeasured confounder would need with both treatment and outcome to explain away the estimate.", ["vanderweele2017"]),
    ("Negative-control outcome", "an outcome the treatment should not affect; an apparent effect on it suggests residual bias.", ["lipsitch2010"]),
    ("Refutation tests (ACER and DoWhy)", "deliberately break or perturb the analysis (random placebo treatment, an added noise covariate, random subsets) and check that the estimate behaves as it should.", ["sharma2020"]),
    ("Alternative adjustment sets, own-fields-only analysis, imputation with site indicators, leave-one-site-out", "repeat the estimate under different reasonable choices to see how much the answer depends on each.", ["resche2013", "dersimonian1986"]),
]
M["10_reporting"] = [
    ("Aggregate-only results package and audit trail", "results leave the trusted environment only as aggregate tables; every stage records SHA-256 hashes of its config, inputs and outputs and the code version, so each reported number can be traced to the data and code that produced it. No statistical method is applied in this notebook.", []),
]

PKGS = ["acer-learn", "numpy", "pandas", "scipy", "scikit-learn", "statsmodels", "networkx", "matplotlib",
        "causal-learn", "gcastle", "lingam", "dowhy", "doubleml", "torch",
        "xgboost-cpu", "lightgbm", "econml", "shap", "optuna"]


def packages_md() -> str:
    out = []
    for p in PKGS:
        try:
            v = metadata.version(p)
            if p == "acer-learn":  # an editable install keeps the version from when it was installed
                import acer
                v = acer.__version__
            out.append(f"{p} {v}")
        except metadata.PackageNotFoundError:
            pass
    import platform
    return f"Python {platform.python_version()}; " + ", ".join(out) + "."


def methods_md(name: str) -> str:
    items = M[name]
    keys = []
    lines = []
    for meth, intuition, refs in items:
        nums = []
        for r in refs:
            if r not in keys:
                keys.append(r)
            nums.append(str(keys.index(r) + 1))
        cite = f" [{', '.join(nums)}]" if nums else ""
        lines.append(f"- **{meth}**{cite}: {intuition}")
    refs_md = "\n".join(f"{i}. {REFS[k]}" for i, k in enumerate(keys, 1))
    s = "## Methods\n\n" + "\n".join(lines)
    if refs_md:
        s += "\n\n**References**\n\n" + refs_md
    s += "\n\n## Key packages\n\n" + packages_md()
    return s
