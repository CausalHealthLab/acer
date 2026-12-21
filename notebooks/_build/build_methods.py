"""Stage 08 method notebooks: 08b target trial emulation, 08c S-learner, 08d doubly robust causal
forest and 08e comparison of all estimation methods. Imported by build_notebooks.py.

These follow docs/notebook_guidelines.md. Commentary keys are filled from commentary.py after the
notebooks have been executed."""
import methods_text
import plain_language
from build_notebooks import B, header, setup_cells, forest_code, RD_LABEL

R = methods_text.REFS
R.update({
    "rubin1973": "Rubin DB. Matching to remove bias in observational studies. *Biometrics* 1973;29(1):159–83.",
    "stuart2010": "Stuart EA. Matching methods for causal inference: a review and a look forward. *Stat Sci* 2010;25(1):1–21.",
    "cameron2015": "Cameron AC, Miller DL. A practitioner's guide to cluster-robust inference. *J Hum Resour* 2015;50(2):317–72.",
    "iacus2012": "Iacus SM, King G, Porro G. Causal inference without balance checking: coarsened exact matching. *Polit Anal* 2012;20(1):1–24.",
    "kunzel2019": "Künzel SR, Sekhon JS, Bickel PJ, Yu B. Metalearners for estimating heterogeneous treatment effects using machine learning. *Proc Natl Acad Sci USA* 2019;116(10):4156–65.",
    "chen2016": "Chen T, Guestrin C. XGBoost: a scalable tree boosting system. *Proc 22nd ACM SIGKDD Int Conf Knowl Discov Data Min* 2016:785–94.",
    "akiba2019": "Akiba T, Sano S, Yanase T, Ohta T, Koyama M. Optuna: a next-generation hyperparameter optimization framework. *Proc 25th ACM SIGKDD Int Conf Knowl Discov Data Min* 2019:2623–31.",
    "hanley1982": "Hanley JA, McNeil BJ. The meaning and use of the area under a receiver operating characteristic (ROC) curve. *Radiology* 1982;143(1):29–36.",
    "vancalster2019": "Van Calster B, McLernon DJ, van Smeden M, Wynants L, Steyerberg EW. Calibration: the Achilles heel of predictive analytics. *BMC Med* 2019;17:230.",
    "lundberg2017": "Lundberg SM, Lee S-I. A unified approach to interpreting model predictions. *Adv Neural Inf Process Syst* 2017;30.",
    "lundberg2020": "Lundberg SM, Erion G, Chen H, et al. From local explanations to global understanding with explainable AI for trees. *Nat Mach Intell* 2020;2:56–67.",
    "ke2017": "Ke G, Meng Q, Finley T, et al. LightGBM: a highly efficient gradient boosting decision tree. *Adv Neural Inf Process Syst* 2017;30.",
    "wager2018": "Wager S, Athey S. Estimation and inference of heterogeneous treatment effects using random forests. *J Am Stat Assoc* 2018;113(523):1228–42.",
    "athey2019": "Athey S, Tibshirani J, Wager S. Generalized random forests. *Ann Stat* 2019;47(2):1148–78.",
    "battocchi2019": "Battocchi K, Dillon E, Hei M, et al. EconML: a Python package for ML-based heterogeneous treatment effects estimation. 2019. https://github.com/py-why/EconML",
    "chernozhukov2018g": "Chernozhukov V, Demirer M, Duflo E, Fernández-Val I. Generic machine learning inference on heterogeneous treatment effects in randomized experiments. arXiv:1712.04802; 2018.",
})

M = methods_text.M
if "08_estimation" in M:
    M["08a_estimation_aipw"] = M.pop("08_estimation")
M["08b_target_trial_emulation"] = [
    ("Target trial emulation", "write down the randomised trial we would like to run, then analyse the observational data so that they mimic it.", ["hernan2016"]),
    ("Similarity (nearest-neighbour) matching", "pair each treated patient with the untreated patient most like them: identical on a key variable, and as close as possible on the others once each is divided by its standard deviation.", ["rubin1973", "stuart2010"]),
    ("Cluster-robust standard errors", "an untreated patient can be the match for up to three treated patients, so pairs that share a control are not independent; the confidence interval allows for this.", ["cameron2015"]),
    ("Exact matching on banded variables (sensitivity analysis)", "pair patients only when they fall in the same band of every matching variable.", ["iacus2012"]),
    ("Rubin's rules and random-effects meta-analysis", "combine the results from the imputed datasets, then combine the sites, allowing the true effect to differ between them.", ["rubin1987", "dersimonian1986"]),
]
M["08c_s_learner"] = [
    ("S-learner", "one prediction model for the outcome, with treatment as one of its inputs; each patient's benefit is the predicted risk with treatment switched on minus the risk with it switched off.", ["kunzel2019"]),
    ("Gradient-boosted trees tuned by log loss", "XGBoost builds many small decision trees, each correcting the last; Optuna chooses its settings to give the most accurate probabilities.", ["chen2016", "akiba2019"]),
    ("Cross-fitting", "every patient's prediction comes from a model trained on other patients.", ["chernozhukov2018"]),
    ("Discrimination and calibration", "how well the model ranks patients by risk (AUC), and whether a predicted 20% risk means about 20% of such patients have the outcome.", ["hanley1982", "vancalster2019"]),
    ("Bootstrap of the whole pipeline", "refit everything on resampled data to measure the uncertainty of the estimate; combined with the spread across imputed datasets by Rubin's rules.", ["rubin1987"]),
    ("Meta-model explained with SHAP", "a second model that predicts each patient's estimated benefit from their characteristics, explained by how much each characteristic moves the prediction.", ["lundberg2017", "lundberg2020"]),
]
M["08d_causal_forest"] = [
    ("Double/debiased machine learning", "first predict the outcome and the treatment from patient characteristics, then learn the effect from what those predictions cannot explain.", ["chernozhukov2018"]),
    ("Augmented inverse probability weighting (AIPW)", "a doubly robust estimate that combines the outcome and treatment models and is correct if either is right; propensities are clipped at 0.01 and 0.99.", ["robins1994", "bang2005"]),
    ("LightGBM nuisance models", "gradient-boosted trees used for the first-stage predictions.", ["ke2017"]),
    ("Honest causal forest", "many decision trees that split patients where the treatment effect differs, using one half of each sample to choose splits and the other half to estimate effects.", ["wager2018", "athey2019", "battocchi2019"]),
    ("Best linear predictor (BLP) test, GATES and CLAN", "checks whether patients the forest predicts will benefit more really do, compares quarters of predicted benefit, and describes who is in them.", ["chernozhukov2018g"]),
    ("Rubin's rules and random-effects meta-analysis", "combine the results from the imputed datasets, then combine the sites.", ["rubin1987", "dersimonian1986"]),
]
M["08e_method_comparison"] = [
    ("Comparison of estimation methods", "put every method's estimate of the same effect side by side; methods resting on different assumptions that agree give stronger evidence than any one alone.", ["hernan2016"]),
]

T = plain_language.T
T.update({
    "att": "**Average treatment effect in the treated (ATT):** the effect among the patients who actually received the SGLT2 inhibitor. It can differ from the ATE (the effect if everyone were treated) when the treated patients differ from the rest.",
    "match": "**Similarity matching:** pairing each treated patient with the most similar untreated patient, so that the pair differ mainly in treatment.",
    "crse": "**Cluster-robust confidence interval:** an interval that allows for pairs sharing the same untreated patient, which makes them less informative than independent pairs.",
    "slearn": "**S-learner:** one prediction model with treatment as an input; a patient's estimated benefit is the predicted risk with treatment on minus the risk with treatment off.",
    "calib": "**Discrimination and calibration:** discrimination (the AUC, from 0.5 for chance to 1 for perfect) is how well the model ranks patients by risk; calibration is whether predicted risks match observed risks.",
    "boot": "**Bootstrap:** repeating the whole analysis on many resampled copies of the data to see how much the answer varies.",
    "shap": "**SHAP values:** how much each patient characteristic moves a model's prediction up or down. They describe the model, not causes.",
    "cforest": "**Causal forest:** many decision trees that split patients into groups where the treatment effect differs, giving an estimated effect for every patient (the CATE).",
    "blp": "**BLP test:** checks whether patients the forest predicts will benefit more really do; a slope near 1 means the predicted differences are about the right size.",
})

FIT08 = ("Stage 08 estimates the treatment effect with several methods that rest on different assumptions, one "
         "notebook each: 08a (AIPW with g-computation, IPW and DoubleML as cross-checks), 08b (target trial "
         "emulation with matching), 08c (S-learner) and 08d (doubly robust causal forest); 08e compares them. "
         "Each uses the adjustment set chosen in stage 07 and the imputed data from stage 04.")
plain_language.SPEC.update({
    "08b_target_trial_emulation": dict(
        fit="This notebook is part of stage 08, in phase 3 (causal inference). " + FIT08,
        terms=["att", "tt", "match", "smd", "crse", "imp"],
        aims=["Pair each patient who started an SGLT2 inhibitor with the most similar patient who started the comparator, at each hospital, and check how close the pairs are.",
              "Estimate the effect in the treated (ATT) at each hospital and for all four together, and compare it with the true effect.",
              "Check how much the answer depends on the random choice of matches and on how strictly patients are matched."]),
    "08c_s_learner": dict(
        fit="This notebook is part of stage 08, in phase 3 (causal inference). " + FIT08,
        terms=["ate", "att", "slearn", "calib", "boot", "shap"],
        aims=["Build one prediction model of heart-failure admission that includes treatment, and check how well it ranks and predicts risk.",
              "Estimate the effect in everyone (ATE) and in the treated (ATT) by switching treatment on and off in the model, with bootstrap confidence intervals, and compare them with the true effects.",
              "Describe how the estimated benefit varies with patient characteristics, using a second model explained with SHAP."]),
    "08d_causal_forest": dict(
        fit="This notebook is part of stage 08, in phase 3 (causal inference). " + FIT08,
        terms=["ate", "att", "ps", "est", "cf", "cforest", "blp"],
        aims=["Build cross-fitted models for treatment and outcome, check them, and check that every kind of patient could have received either treatment.",
              "Estimate the effect in everyone (ATE) and in the treated (ATT) with a doubly robust (AIPW) estimator, and compare them with the true effects.",
              "Estimate each patient's effect with a causal forest, and test whether the predicted differences between patients are real."]),
    "08e_method_comparison": dict(
        fit="This notebook ends stage 08, in phase 3 (causal inference). " + FIT08 + " Stage 09 then tests how robust the estimates are.",
        terms=["ate", "att", "ci"],
        aims=["Bring together every stage 08 method's estimates of the effect in everyone (ATE) and in the treated (ATT), at each hospital and pooled.",
              "Check whether the methods agree with each other and with the true effects."]),
})

INTRO_08 = ("## The question for this notebook\n\nAmong adults with type 2 diabetes at four hospitals, does starting an "
            "SGLT2 inhibitor rather than the comparator change the 2-year risk of admission with heart failure, and by how much?")

DATA_CODE = '''from acer.pipeline import load_imputed, site_view
from acer.estimation.mi import rubin
from acer.estimation.meta import random_effects

SEED = cfg["project"]["seed"]
T, Y = cfg.treatment, cfg.outcome
ident = ctx.read_json("07", "identification.json")
adj = ident["adjustment_set"]
imputed = load_imputed(ctx, M_IMPUTATIONS)
sites = cfg.site_ids
out_dir = ctx.stage_dir("08")
out_dir.mkdir(parents=True, exist_ok=True)

tr = nb.truth()
n_treated = {s: int(site_view(imputed, s)[0][T].sum()) for s in sites}
true_ate = {s: tr[s]["true_ate_rd"] for s in sites}
true_att = {s: tr[s]["true_att_rd"] for s in sites}
true_ate["pooled"] = sum(tr[s]["true_ate_rd"] * tr[s]["n"] for s in sites) / sum(tr[s]["n"] for s in sites)
true_att["pooled"] = sum(true_att[s] * n_treated[s] for s in sites) / sum(n_treated.values())

assert len(imputed) == M_IMPUTATIONS and all(d[adj + [T, Y]].notna().all().all() for d in imputed)
print("adjustment set:", adj)
print("imputed datasets:", len(imputed), "| patients per dataset:", len(imputed[0]), "| treated per site:", n_treated)'''

POOL_CODE = '''def pool_sites(per_site, estimand):
    """Random-effects meta-analysis of the site estimates for one estimand; returns a one-row DataFrame."""
    d = per_site[per_site.estimand == estimand]
    p = random_effects(d.estimate.to_numpy(), d.se.to_numpy(), d.site.tolist())
    return pd.DataFrame([dict(site="pooled", estimand=estimand, estimate=p["estimate"], se=p["se"],
                              ci_low=p["ci_low"], ci_high=p["ci_high"], I2=p["I2"])])'''

def data_cells(b, m):
    b.md(INTRO_08 + "\n\n## Load the analysis data\n\nThe adjustment set comes from stage 07; the data are the imputed "
         f"datasets from stage 04 (the first {m} of them), with every confounder filled in at every hospital. The true "
         "effects are read from the simulation, for checking only.")
    b.code(f"M_IMPUTATIONS = {m}\n" + DATA_CODE)
    b.comm("data")


# ---------------------------------------------------------------- 08b target trial emulation
def nb08b():
    b = B("08b_target_trial_emulation")
    b.md(header(
        "Stage 08b: target trial emulation with similarity matching, per site and pooled",
        "This notebook emulates a randomised trial of starting an SGLT2 inhibitor versus the comparator. At each "
        "hospital, every treated patient is paired with the most similar untreated patient, and the outcomes of "
        "the pairs are compared. The result is the effect in the treated (ATT), estimated on each imputed dataset, "
        "combined by Rubin's rules and pooled across hospitals.",
        ["Match treated patients to similar comparator patients and check the pairs.",
         "Estimate the ATT per site and pooled, and compare it with the truth.",
         "Check sensitivity to the random choice of matches and to stricter matching."],
        ["`runs/notebooks/nb08b/04_cohort/imputed/imputed.csv.gz`", "`runs/notebooks/nb08b/07_identification/identification.json`",
         "`data/raw/truth.json` (evaluation only)"],
        ["`runs/notebooks/nb08b/08_estimation/tte_estimates.csv`", "`notebooks/outputs/nb08b_balance.png`",
         "`notebooks/outputs/nb08b_forest.png`"]))
    setup_cells(b, "nb08b", "08")
    b.md("## The target trial\n\nThe trial we would run if we could, and how this analysis emulates each part.")
    b.code('''protocol = pd.DataFrame([
    ("Eligibility", "Adults with type 2 diabetes, eGFR at least 15 where recorded (stage 04)", "As specified"),
    ("Treatment strategies", "Start an SGLT2 inhibitor, or start the comparator", "As recorded at treatment start"),
    ("Assignment", "Random", "Replaced by matching on the adjustment set from stage 07"),
    ("Time zero", "Treatment start", "Treatment start for both arms; every patient is eligible at time zero"),
    ("Follow-up and outcome", "Heart-failure admission within 2 years", "As recorded; 2 years for everyone"),
    ("Causal contrast", "Effect in those who start the SGLT2 inhibitor (ATT)", "Risk difference, matched treated minus matched controls"),
    ("Analysis", "Difference in risk", "Paired difference with cluster-robust 95% CI; Rubin's rules; random-effects pooling"),
], columns=["component", "target trial", "emulation"]).set_index("component")
protocol''')
    b.comm("protocol")
    data_cells(b, 20)
    b.md("## Matching\n\nTreated and untreated patients must have the same CVD history (a strong confounder). Within "
         "that, each treated patient is paired with the untreated patient who is closest on the other adjustment "
         "variables, after each is divided by its standard deviation so that variables in different units count "
         "equally. Treated patients are taken in random order (fixed seed), ties are broken at random, and each "
         "untreated patient can be used for at most three treated patients. Because every patient starts follow-up "
         "at treatment start and covariates are fixed then, every untreated patient is eligible at the treated "
         "patient's time zero.")
    b.code('''EXACT = ["cvd_history"]
NEAR = [v for v in adj if v not in EXACT]
MAX_REUSE = 3


def match(df, seed, exact=EXACT, near=NEAR, max_reuse=MAX_REUSE):
    """Pair each treated patient with the nearest untreated patient in the same exact-match stratum.
    Distance is Euclidean on the 'near' variables, each divided by its standard deviation."""
    rng = np.random.default_rng(seed)
    sd = df[near].std(ddof=0).replace(0, 1)
    z = (df[near] / sd).to_numpy()
    pairs = []
    for _, g in df.groupby(exact):
        treated = g.index[g[T] == 1].to_numpy(copy=True)
        controls = g.index[g[T] == 0].to_numpy(copy=True)
        uses = np.zeros(len(controls), int)
        for i in rng.permutation(treated):
            free = np.flatnonzero(uses < max_reuse)
            if len(free) == 0:
                break
            d = np.sqrt(((z[controls[free]] - z[i]) ** 2).sum(axis=1))
            j = free[rng.choice(np.flatnonzero(d == d.min()))]
            uses[j] += 1
            pairs.append((i, controls[j], d.min()))
    return pd.DataFrame(pairs, columns=["treated", "control", "distance"])


def att_from_pairs(df, pairs):
    """ATT as the mean paired difference; SE clustered on the control (pairs that share a control)."""
    y = df[Y].to_numpy()
    d = y[pairs.treated.to_numpy()] - y[pairs.control.to_numpy()]
    est, n = d.mean(), len(d)
    cluster_sums = pd.Series(d - est).groupby(pairs.control.to_numpy()).sum()
    return dict(estimate=est, se=np.sqrt((cluster_sums ** 2).sum()) / n, se_paired=d.std(ddof=1) / np.sqrt(n),
                risk_treated=y[pairs.treated.to_numpy()].mean(), risk_control=y[pairs.control.to_numpy()].mean())


def smd(a, b):
    """Standardised mean difference between two samples."""
    s = np.sqrt((a.var() + b.var()) / 2)
    return (a.mean() - b.mean()) / s if s > 0 else 0.0''')
    b.md("## One emulated trial in detail\n\n`site_d`, first imputed dataset: how many treated patients were matched, "
         "how close the pairs are, and the balance of each adjustment variable before and after matching.")
    b.code('''df = site_view(imputed, "site_d")[0]
pairs = match(df, SEED)
n_t = int(df[T].sum())
assert pairs.treated.is_unique
print(f"treated {n_t}, matched {len(pairs)} ({100 * len(pairs) / n_t:.1f}%), distinct controls used {pairs.control.nunique()}")
print(f"pairs identical on every matching variable: {100 * (pairs.distance == 0).mean():.1f}%")
t_m, c_m = df.loc[pairs.treated], df.loc[pairs.control]
balance = pd.DataFrame({
    "SMD before": [smd(df.loc[df[T] == 1, v], df.loc[df[T] == 0, v]) for v in adj],
    "SMD after": [smd(t_m[v], c_m[v]) for v in adj],
    "mean |difference| in pairs": [np.abs(t_m[v].to_numpy() - c_m[v].to_numpy()).mean() for v in adj],
}, index=adj)
balance.round(3)''')
    b.comm("one_trial")
    b.code('''fig, ax = plt.subplots(figsize=(6, 2.8))
y = np.arange(len(adj))[::-1]
ax.scatter(balance["SMD before"], y, color=nb.PALETTE[3], label="before matching", s=26)
ax.scatter(balance["SMD after"], y, color=nb.PALETTE[0], marker="D", label="after matching", s=26)
for x in (-0.1, 0.1):
    ax.axvline(x, color="#777777", ls=":", lw=0.8)
ax.set_yticks(y)
ax.set_yticklabels(adj)
ax.set_xlabel("Standardised mean difference, SGLT2i vs comparator (unitless)")
ax.legend(frameon=False, fontsize=8)
nb.savefig(fig, "nb08b_balance")
plt.show()''')
    b.comm("balance_fig")
    b.md("## Every hospital and every imputed dataset\n\nThe matching is repeated at each hospital on each of the 20 "
         "imputed datasets. Each hospital's estimates are combined by Rubin's rules, and the hospitals are pooled by "
         "random-effects meta-analysis.")
    b.code(POOL_CODE + '''


rows, fits = [], []
for s in sites:
    ests, ses, info = [], [], []
    for k, d in enumerate(site_view(imputed, s)):
        p = match(d, SEED + k)
        r = att_from_pairs(d, p)
        ests.append(r["estimate"]); ses.append(r["se"])
        info.append(dict(matched_pct=100 * len(p) / d[T].sum(), max_abs_smd=max(abs(smd(d.loc[p.treated, v], d.loc[p.control, v])) for v in adj),
                         se_ratio=r["se"] / r["se_paired"], risk_treated=r["risk_treated"], risk_control=r["risk_control"]))
    rr = rubin(ests, ses)
    mean_info = pd.DataFrame(info).mean()
    rows.append(dict(site=s, estimand="ATT", estimate=rr["estimate"], se=rr["se"], ci_low=rr["ci_low"],
                     ci_high=rr["ci_high"], fmi=rr["fmi"], **mean_info.to_dict()))
per_site = pd.DataFrame(rows)
tte = pd.concat([per_site, pool_sites(per_site, "ATT")], ignore_index=True)
tte["truth"] = tte.site.map(true_att)
tte["covers truth"] = (tte.ci_low <= tte.truth) & (tte.truth <= tte.ci_high)
tte.assign(method="Target trial emulation").to_csv(out_dir / "tte_estimates.csv", index=False)
tte.round(4)''')
    b.comm("estimates")
    b.md("## On an interpretable scale\n\nThe same results per 1,000 treated patients over 2 years, with the risk in "
         "the matched treated and matched comparator patients.")
    b.code('''per1000 = tte.set_index("site")[["risk_treated", "risk_control"]].mul(100).round(1)
per1000.columns = ["risk SGLT2i %", "risk matched comparator %"]
for c in ["estimate", "ci_low", "ci_high", "truth"]:
    per1000[c + " per 1,000"] = (1000 * tte.set_index("site")[c]).round(1)
per1000''')
    b.comm("per1000")
    b.code(forest_code("tte", "site", "site", "nb08b_forest", RD_LABEL.replace("patients", "treated patients"), "r.truth"))
    b.comm("forest")
    b.md("## Sensitivity: the random choice of matches\n\nTies and the order in which treated patients are matched "
         "are random. Repeating the matching with 10 seeds, on the first imputed dataset at each hospital, shows how "
         "much this matters.")
    b.code('''seed_rows = []
for s in sites:
    d = site_view(imputed, s)[0]
    vals = [att_from_pairs(d, match(d, SEED + 1000 + k))["estimate"] for k in range(10)]
    seed_rows.append(dict(site=s, median=np.median(vals), minimum=min(vals), maximum=max(vals)))
(1000 * pd.DataFrame(seed_rows).set_index("site")).round(1).add_suffix(" per 1,000")''')
    b.comm("seeds")
    b.md("## Sensitivity: exact matching on banded variables\n\nA stricter alternative: a treated patient is matched "
         "only to an untreated patient in the same band of every variable (age in 10-year bands, BMI in 5 kg/m² "
         "bands, eGFR in 15 mL/min/1.73 m² bands, and the same smoking status and CVD history), picked at random. "
         "Treated patients with no such partner are dropped. First imputed dataset at each hospital.")
    b.code('''def banded(d):
    """Copy of the data with continuous matching variables cut into bands."""
    out = d.copy()
    out["age"] = (out["age"] // 10).astype(int)
    out["bmi"] = (out["bmi"] // 5).astype(int)
    out["egfr"] = (out["egfr"] // 15).astype(int)
    return out


ex_rows = []
for s in sites:
    d = site_view(imputed, s)[0]
    p = match(banded(d), SEED, exact=adj, near=adj)
    p = p[p.distance == 0]
    r = att_from_pairs(d, p)
    ex_rows.append(dict(site=s, matched_pct=100 * len(p) / d[T].sum(), estimate=r["estimate"],
                        ci_low=r["estimate"] - 1.96 * r["se"], ci_high=r["estimate"] + 1.96 * r["se"]))
exact = pd.DataFrame(ex_rows).set_index("site")
exact["similarity matching"] = per_site.set_index("site")["estimate"]
exact.assign(**{c: 1000 * exact[c] for c in ["estimate", "ci_low", "ci_high", "similarity matching"]}).round(1)''')
    b.comm("exact")
    b.md("## Conclusions")
    b.comm("conclusion")
    b.save()


# ---------------------------------------------------------------- 08c S-learner
def nb08c():
    b = B("08c_s_learner")
    b.md(header(
        "Stage 08c: S-learner (one outcome model with treatment as an input), per site and pooled",
        "This notebook trains one model to predict each patient's 2-year risk of heart-failure admission from "
        "their characteristics and their treatment, then asks it what each patient's risk would be with treatment "
        "switched on and off. The difference is that patient's estimated benefit. Averaging gives the effect in "
        "everyone (ATE) and in the treated (ATT). A second model then describes how the estimated benefit varies "
        "with patient characteristics.",
        ["Build and check the outcome model.", "Estimate the ATE and ATT with bootstrap uncertainty and compare with the truth.",
         "Describe how the estimated benefit varies, with a meta-model and SHAP."],
        ["`runs/notebooks/nb08c/04_cohort/imputed/imputed.csv.gz`", "`runs/notebooks/nb08c/07_identification/identification.json`",
         "`data/raw/truth.json` (evaluation only)"],
        ["`runs/notebooks/nb08c/08_estimation/sl_estimates.csv`", "`notebooks/outputs/nb08c_calibration.png`",
         "`notebooks/outputs/nb08c_forest.png`", "`notebooks/outputs/nb08c_shap.png`"]))
    setup_cells(b, "nb08c", "08")
    data_cells(b, 5)
    b.md("## Tuning the model\n\nThe model is XGBoost, which builds many small decision trees, each correcting the "
         "last. Its inputs are the adjustment variables and treatment. Its settings are chosen separately at each "
         "hospital, on the first imputed dataset, by Optuna: 20 trials, each scored by 3-fold cross-validated log loss "
         "(which rewards predicted probabilities that match reality). No class weighting is used, because it would "
         "distort the predicted risks.")
    b.code('''import optuna
import xgboost as xgb
from sklearn.model_selection import StratifiedKFold, cross_val_score

optuna.logging.set_verbosity(optuna.logging.WARNING)
FEATURES = adj + [T]
N_TRIALS = 20


def xgb_model(params, seed):
    """XGBoost classifier with fixed, recorded settings."""
    return xgb.XGBClassifier(**params, eval_metric="logloss", tree_method="hist", random_state=seed, n_jobs=4)


def tune(df, seed):
    """Choose XGBoost settings by 3-fold cross-validated log loss."""
    X, y = df[FEATURES], df[Y]
    cv = StratifiedKFold(3, shuffle=True, random_state=seed)

    def objective(trial):
        p = dict(n_estimators=trial.suggest_int("n_estimators", 100, 600, step=50),
                 max_depth=trial.suggest_int("max_depth", 2, 6),
                 learning_rate=trial.suggest_float("learning_rate", 0.01, 0.2, log=True),
                 min_child_weight=trial.suggest_float("min_child_weight", 1, 20, log=True),
                 subsample=trial.suggest_float("subsample", 0.6, 1.0),
                 colsample_bytree=trial.suggest_float("colsample_bytree", 0.6, 1.0))
        return -cross_val_score(xgb_model(p, seed), X, y, cv=cv, scoring="neg_log_loss").mean()

    study = optuna.create_study(direction="minimize", sampler=optuna.samplers.TPESampler(seed=seed))
    study.optimize(objective, n_trials=N_TRIALS)
    return study.best_params, study.best_value


params, tuned = {}, []
for s in sites:
    params[s], loss = tune(site_view(imputed, s)[0], SEED)
    tuned.append(dict(site=s, log_loss=loss, **params[s]))
pd.DataFrame(tuned).set_index("site").round(3)''')
    b.comm("tuning")
    b.md("## Cross-fitted counterfactual predictions\n\nPatients are split into 5 folds. Each fold is predicted by a "
         "model trained on the other four, three times: with treatment as received, switched on and switched off.")
    b.code('''def s_learner(df, p, seed, folds=5):
    """Out-of-fold predicted risk with treatment as received (p_obs), on (p1) and off (p0)."""
    X, y = df[FEATURES], df[Y].to_numpy()
    p1, p0, p_obs = (np.empty(len(df)) for _ in range(3))
    for train, test in StratifiedKFold(folds, shuffle=True, random_state=seed).split(X, y):
        m = xgb_model(p, seed).fit(X.iloc[train], y[train])
        Xt = X.iloc[test]
        p_obs[test] = m.predict_proba(Xt)[:, 1]
        p1[test] = m.predict_proba(Xt.assign(**{T: 1}))[:, 1]
        p0[test] = m.predict_proba(Xt.assign(**{T: 0}))[:, 1]
    return p1, p0, p_obs


def logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def summarise(df, p1, p0):
    """ATE, ATT (risk differences) and the mean log-odds shift."""
    t = df[T].to_numpy() == 1
    return dict(ATE=np.mean(p1 - p0), ATT=np.mean((p1 - p0)[t]), log_odds=np.mean(logit(p1) - logit(p0)))


preds = {s: [s_learner(d, params[s], SEED + k) for k, d in enumerate(site_view(imputed, s))] for s in sites}
print("prediction sets:", {s: len(v) for s, v in preds.items()})''')
    b.comm("predictions")
    b.md("## How good is the outcome model?\n\nThe effect estimates are differences between predicted risks, so "
         "the predictions must be well calibrated. Out-of-fold predictions on the first imputed dataset: the AUC "
         "(with a 95% CI by the Hanley–McNeil method), the calibration intercept (0 is ideal) and slope (1 is ideal), "
         "and observed against predicted risk in tenths of predicted risk.")
    b.code('''import statsmodels.api as sm
from sklearn.metrics import roc_auc_score

perf = []
fig, axes = plt.subplots(1, len(sites), figsize=(11, 2.9), sharey=True)
for ax, s in zip(axes, sites):
    d = site_view(imputed, s)[0]
    y, p = d[Y].to_numpy(), preds[s][0][2]
    auc = roc_auc_score(y, p)
    n1, n0 = y.sum(), len(y) - y.sum()
    q1, q2 = auc / (2 - auc), 2 * auc ** 2 / (1 + auc)
    se = np.sqrt((auc * (1 - auc) + (n1 - 1) * (q1 - auc ** 2) + (n0 - 1) * (q2 - auc ** 2)) / (n1 * n0))
    slope = sm.GLM(y, sm.add_constant(logit(p)), family=sm.families.Binomial()).fit().params[1]
    intercept = sm.GLM(y, np.ones((len(y), 1)), family=sm.families.Binomial(), offset=logit(p)).fit().params[0]
    perf.append(dict(site=s, events=int(n1), patients=len(y), AUC=auc, AUC_low=auc - 1.96 * se, AUC_high=auc + 1.96 * se,
                     calibration_intercept=intercept, calibration_slope=slope))
    dec = pd.qcut(p, 10, labels=False, duplicates="drop")
    g = pd.DataFrame({"p": p, "y": y, "dec": dec}).groupby("dec").mean()
    ax.plot([0, 0.6], [0, 0.6], color="#777777", ls=":", lw=0.8)
    ax.plot(g.p, g.y, "o-", color=nb.SITE_COLOURS[s], ms=4, label=s)
    ax.set_xlabel("Predicted 2-year risk")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
axes[0].set_ylabel("Observed 2-year risk")
nb.savefig(fig, "nb08c_calibration")
plt.show()
pd.DataFrame(perf).set_index("site").round(3)''')
    b.comm("performance")
    b.md("## Effect estimates with bootstrap uncertainty\n\nThe point estimate at each hospital is averaged over the 5 "
         "imputed datasets. Its uncertainty comes from refitting the whole pipeline (cross-fitting included, settings "
         "fixed) on 25 bootstrap resamples of the first imputed dataset, combined with the spread between imputed "
         "datasets by Rubin's rules. This assumes the bootstrap variance is similar in every imputed dataset. "
         "Intervals from the spread of individual patients' benefits would be far too narrow and are not used.")
    b.code('''N_BOOT = 25
rows = []
for s in sites:
    views = site_view(imputed, s)
    point = [summarise(d, p1, p0) for d, (p1, p0, _) in zip(views, preds[s])]
    rng = np.random.default_rng(SEED)
    boot = []
    for r in range(N_BOOT):
        d = views[0].iloc[rng.integers(0, len(views[0]), len(views[0]))].reset_index(drop=True)
        p1, p0, _ = s_learner(d, params[s], SEED + 100 + r)
        boot.append(summarise(d, p1, p0))
    boot = pd.DataFrame(boot)
    for est in ["ATE", "ATT", "log_odds"]:
        rr = rubin([pt[est] for pt in point], [boot[est].std(ddof=1)] * len(point))
        rows.append(dict(site=s, estimand=est, estimate=rr["estimate"], se=rr["se"], ci_low=rr["ci_low"],
                         ci_high=rr["ci_high"], fmi=rr["fmi"]))
per_site = pd.DataFrame(rows)''')
    b.comm("bootstrap")
    b.code(POOL_CODE + '''


sl = pd.concat([per_site[per_site.estimand != "log_odds"], pool_sites(per_site, "ATE"), pool_sites(per_site, "ATT")],
               ignore_index=True).sort_values(["estimand", "site"]).reset_index(drop=True)
sl["truth"] = [true_ate[s] if e == "ATE" else true_att[s] for s, e in zip(sl.site, sl.estimand)]
sl["covers truth"] = (sl.ci_low <= sl.truth) & (sl.truth <= sl.ci_high)
sl.assign(method="S-learner").to_csv(out_dir / "sl_estimates.csv", index=False)
sl.round(4)''')
    b.comm("estimates")
    b.md("On an interpretable scale: per 1,000 patients over 2 years.")
    b.code('''sl.assign(**{c: (1000 * sl[c]).round(1) for c in ["estimate", "ci_low", "ci_high", "truth"]})[
    ["site", "estimand", "estimate", "ci_low", "ci_high", "truth", "covers truth"]]''')
    b.comm("per1000")
    b.code('''sl["label"] = sl.site + " " + sl.estimand
''' + forest_code("sl", "label", "site", "nb08c_forest", RD_LABEL, "r.truth", height="4.5"))
    b.comm("forest")
    b.md("## On the log-odds scale\n\nThe S-learner also gives the average shift in the log-odds of the outcome "
         "when treatment is switched on. In the simulation every patient's log-odds is shifted by the same amount, "
         "−0.675 (−0.6 directly and −0.075 through weight change). The model does not see the random part of weight "
         "change, so its estimate is expected to be slightly closer to zero (log-odds effects are non-collapsible).")
    b.code('''lo = per_site[per_site.estimand == "log_odds"].set_index("site")[["estimate", "ci_low", "ci_high"]]
lo.round(3)''')
    b.comm("log_odds")
    b.md("The same shift as an odds ratio: each limit is transformed, not the standard error. On this scale effects "
         "combine by multiplying, not adding.")
    b.code('''np.exp(lo).rename(columns={"estimate": "odds ratio", "ci_low": "95% CI low", "ci_high": "95% CI high"}).round(3)''')
    b.comm("odds_ratio")
    b.md("## Who benefits more? A meta-model explained with SHAP\n\nA second XGBoost model (the *meta-model*) predicts "
         "each treated patient's estimated benefit (on the first imputed dataset, all hospitals together) from the "
         "adjustment variables. SHAP values then show how much each variable moves the predicted benefit. Benefit "
         "here is the risk difference, so SHAP values are in risk-difference units and add up. This describes the "
         "S-learner's own estimates: it cannot find variation the S-learner missed, and it says nothing about "
         "causes. Negative benefit means fewer admissions.")
    b.code('''import shap

ben = []
for s in sites:
    d = site_view(imputed, s)[0]
    p1, p0, _ = preds[s][0]
    t = d[T].to_numpy() == 1
    ben.append(d.loc[t, adj].assign(benefit=(p1 - p0)[t], baseline_risk=p0[t]))
ben = pd.concat(ben, ignore_index=True)
meta = xgb.XGBRegressor(n_estimators=300, max_depth=3, learning_rate=0.05, random_state=SEED, n_jobs=4)
meta.fit(ben[adj], ben.benefit)
sv = shap.TreeExplainer(meta)(ben[adj])
print(f"treated patients: {len(ben)} | meta-model R²: {meta.score(ben[adj], ben.benefit):.3f}")
print(f"correlation of estimated benefit with predicted risk without treatment: {np.corrcoef(ben.benefit, ben.baseline_risk)[0, 1]:.3f}")
pd.Series(np.abs(sv.values).mean(0) * 1000, index=adj, name="mean |SHAP| per 1,000").sort_values(ascending=False).round(2)''')
    b.comm("meta")
    b.code('''shap.plots.beeswarm(sv, show=False, max_display=len(adj), color=plt.get_cmap("cividis"))
fig = plt.gcf()
fig.axes[0].set_xlabel("SHAP value: change in estimated risk difference (absolute risk, SGLT2i − comparator)")
fig.set_size_inches(6.5, 3.2)
nb.savefig(fig, "nb08c_shap")
plt.show()''')
    b.comm("shap")
    b.md("## Conclusions")
    b.comm("conclusion")
    b.save()


# ---------------------------------------------------------------- 08d doubly robust causal forest
def nb08d():
    b = B("08d_causal_forest")
    b.md(header(
        "Stage 08d: doubly robust estimation and a causal forest, per site and pooled",
        "This notebook first builds cross-fitted models of who gets treated (the propensity score) and of the "
        "outcome in each arm. It combines them in a doubly robust (AIPW) estimate of the effect in everyone (ATE) "
        "and in the treated (ATT), with propensities clipped so that no patient gets an enormous weight. A causal "
        "forest then estimates each patient's effect, and the best linear predictor (BLP) test checks whether the "
        "predicted differences between patients are real.",
        ["Build and check the nuisance models and overlap.", "Estimate the ATE and ATT by AIPW and compare with the truth.",
         "Estimate patient-level effects with a causal forest and test them."],
        ["`runs/notebooks/nb08d/04_cohort/imputed/imputed.csv.gz`", "`runs/notebooks/nb08d/07_identification/identification.json`",
         "`data/raw/truth.json` (evaluation only)"],
        ["`runs/notebooks/nb08d/08_estimation/cf_estimates.csv`", "`notebooks/outputs/nb08d_overlap.png`",
         "`notebooks/outputs/nb08d_forest.png`", "`notebooks/outputs/nb08d_gates.png`"]))
    setup_cells(b, "nb08d", "08")
    data_cells(b, 5)
    b.md("## Nuisance models\n\nThree LightGBM models, each cross-fitted over 5 folds: the probability of starting the "
         "SGLT2 inhibitor (the propensity score), and the risk of the outcome among treated and among comparator "
         "patients. Propensities are clipped to 0.01–0.99.")
    b.code('''from lightgbm import LGBMClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold

CLIP = 0.01


def lgbm(seed):
    """LightGBM classifier with fixed, recorded settings."""
    return LGBMClassifier(n_estimators=300, learning_rate=0.05, num_leaves=15, min_child_samples=40, subsample=0.8,
                          subsample_freq=1, colsample_bytree=0.9, random_state=seed, verbose=-1)


def nuisances(df, seed, folds=5):
    """Cross-fitted propensity e (clipped), and outcome risks mu1 (if treated) and mu0 (if comparator)."""
    X, t, y = df[adj].to_numpy(), df[T].to_numpy(), df[Y].to_numpy()
    e, mu1, mu0 = (np.empty(len(df)) for _ in range(3))
    for train, test in StratifiedKFold(folds, shuffle=True, random_state=seed).split(X, t):
        e[test] = lgbm(seed).fit(X[train], t[train]).predict_proba(X[test])[:, 1]
        for arm, mu in ((1, mu1), (0, mu0)):
            k = train[t[train] == arm]
            mu[test] = lgbm(seed).fit(X[k], y[k]).predict_proba(X[test])[:, 1]
    return dict(e_raw=e, e=np.clip(e, CLIP, 1 - CLIP), mu1=mu1, mu0=mu0)


def aipw(df, nu):
    """Doubly robust ATE and ATT with influence-function standard errors; also returns the ATE scores."""
    t, y, e, mu1, mu0 = df[T].to_numpy(), df[Y].to_numpy(), nu["e"], nu["mu1"], nu["mu0"]
    n, p_t = len(y), t.mean()
    psi = mu1 - mu0 + t * (y - mu1) / e - (1 - t) * (y - mu0) / (1 - e)
    w = e / (1 - e)
    att = (t * (y - mu0) - (1 - t) * w * (y - mu0)).sum() / t.sum()
    phi = (t * (y - mu0 - att) - (1 - t) * w * (y - mu0)) / p_t
    return dict(ATE=psi.mean(), se_ATE=psi.std(ddof=1) / np.sqrt(n), ATT=att, se_ATT=phi.std(ddof=1) / np.sqrt(n)), psi


nus = {s: [nuisances(d, SEED + k) for k, d in enumerate(site_view(imputed, s))] for s in sites}
print("nuisance sets:", {s: len(v) for s, v in nus.items()})''')
    b.comm("nuisances")
    b.md("## Checking the nuisance models and overlap\n\nOn the first imputed dataset: the AUC of each model, and "
         "how many treated patients had a very low estimated chance of *not* being treated (below 0.05 or 0.01), "
         "which would leave few comparable untreated patients.")
    b.code('''chk = []
for s in sites:
    d, nu = site_view(imputed, s)[0], nus[s][0]
    t, y = d[T].to_numpy(), d[Y].to_numpy()
    p_no = 1 - nu["e_raw"][t == 1]
    chk.append(dict(site=s, AUC_propensity=roc_auc_score(t, nu["e_raw"]),
                    AUC_outcome_treated=roc_auc_score(y[t == 1], nu["mu1"][t == 1]),
                    AUC_outcome_comparator=roc_auc_score(y[t == 0], nu["mu0"][t == 0]),
                    treated_pct_P_no_treatment_below_0_05=100 * (p_no < 0.05).mean(),
                    treated_pct_P_no_treatment_below_0_01=100 * (p_no < 0.01).mean(),
                    pct_clipped=100 * ((nu["e_raw"] < CLIP) | (nu["e_raw"] > 1 - CLIP)).mean()))
pd.DataFrame(chk).set_index("site").round(3)''')
    b.comm("checks")
    b.code('''fig, axes = plt.subplots(1, len(sites), figsize=(11, 2.6), sharey=True)
bins = np.linspace(0, 1, 26)
for ax, s in zip(axes, sites):
    d, nu = site_view(imputed, s)[0], nus[s][0]
    t = d[T].to_numpy() == 1
    ax.hist(nu["e_raw"][t], bins=bins, alpha=0.6, color=nb.PALETTE[1], label="SGLT2i", density=True)
    ax.hist(nu["e_raw"][~t], bins=bins, alpha=0.6, color=nb.PALETTE[0], label="comparator", density=True)
    ax.set_xlabel(f"Propensity score ({s})")
axes[0].set_ylabel("Density")
axes[0].legend(frameon=False, fontsize=8)
nb.savefig(fig, "nb08d_overlap")
plt.show()''')
    b.comm("overlap")
    b.md("## Doubly robust estimates\n\nAIPW at each hospital on each of the 5 imputed datasets, combined by Rubin's "
         "rules, then pooled by random-effects meta-analysis.")
    b.code(POOL_CODE + '''


rows = []
for s in sites:
    fits = [aipw(d, nu)[0] for d, nu in zip(site_view(imputed, s), nus[s])]
    for est in ["ATE", "ATT"]:
        rr = rubin([f[est] for f in fits], [f["se_" + est] for f in fits])
        rows.append(dict(site=s, estimand=est, estimate=rr["estimate"], se=rr["se"], ci_low=rr["ci_low"],
                         ci_high=rr["ci_high"], fmi=rr["fmi"]))
per_site = pd.DataFrame(rows)
cf = pd.concat([per_site, pool_sites(per_site, "ATE"), pool_sites(per_site, "ATT")],
               ignore_index=True).sort_values(["estimand", "site"]).reset_index(drop=True)
cf["truth"] = [true_ate[s] if e == "ATE" else true_att[s] for s, e in zip(cf.site, cf.estimand)]
cf["covers truth"] = (cf.ci_low <= cf.truth) & (cf.truth <= cf.ci_high)
cf.assign(method="Doubly robust (AIPW)").to_csv(out_dir / "cf_estimates.csv", index=False)
cf.round(4)''')
    b.comm("estimates")
    b.md("On an interpretable scale: per 1,000 patients over 2 years.")
    b.code('''cf.assign(**{c: (1000 * cf[c]).round(1) for c in ["estimate", "ci_low", "ci_high", "truth"]})[
    ["site", "estimand", "estimate", "ci_low", "ci_high", "truth", "covers truth"]]''')
    b.comm("per1000")
    b.code('''cf["label"] = cf.site + " " + cf.estimand
''' + forest_code("cf", "label", "site", "nb08d_forest", RD_LABEL, "r.truth", height="4.5"))
    b.comm("forest")
    b.md("## The causal forest\n\nOn the first imputed dataset at each hospital, an honest causal forest (EconML "
         "`CausalForestDML`, 1,000 trees, at least 25 patients per leaf, LightGBM first-stage models) estimates each "
         "patient's effect (the CATE) from the adjustment variables. To keep these estimates out-of-sample, the "
         "patients are split in two halves: a forest fitted on one half predicts the other.")
    b.code('''import warnings
from econml.dml import CausalForestDML

warnings.filterwarnings("ignore", category=UserWarning)


def forest(seed):
    """Honest causal forest with LightGBM first-stage models."""
    return CausalForestDML(model_y=lgbm(seed), model_t=lgbm(seed), discrete_outcome=True, discrete_treatment=True,
                           n_estimators=1000, min_samples_leaf=25, honest=True, cv=5, random_state=seed)


cate = {}
for s in sites:
    d = site_view(imputed, s)[0]
    half = np.random.default_rng(SEED).permutation(len(d)) % 2
    tau = np.empty(len(d))
    for h in (0, 1):
        fit_on, predict_on = half != h, half == h
        f = forest(SEED + h).fit(d[Y].to_numpy()[fit_on], d[T].to_numpy()[fit_on], X=d[adj].to_numpy()[fit_on])
        tau[predict_on] = np.ravel(f.effect(d[adj].to_numpy()[predict_on]))
    cate[s] = tau
pd.DataFrame({s: pd.Series(1000 * v).describe(percentiles=[0.1, 0.5, 0.9]) for s, v in cate.items()}).T.round(1).add_suffix(" (per 1,000)")''')
    b.comm("cate")
    b.md("## Are the predicted differences real? The BLP test\n\nThe doubly robust score of each patient (from the "
         "nuisance models above) is regressed on their out-of-sample CATE, centred on its mean. The intercept is the "
         "average effect. A slope above 0 means patients predicted to benefit more really do; a slope near 1 means the "
         "predicted differences are about the right size. Robust (HC1) standard errors.")
    b.code('''import statsmodels.api as sm

blp, scores = [], {}
for s in sites:
    d = site_view(imputed, s)[0]
    _, psi = aipw(d, nus[s][0])
    scores[s] = psi
    X = sm.add_constant(cate[s] - cate[s].mean())
    r = sm.OLS(psi, X).fit(cov_type="HC1")
    ci = r.conf_int()
    blp.append(dict(site=s, average_effect=r.params[0], slope=r.params[1], slope_low=ci[1, 0], slope_high=ci[1, 1],
                    p_slope_above_0=r.pvalues[1] / 2 if r.params[1] > 0 else 1 - r.pvalues[1] / 2,
                    corr_with_risk_if_comparator=np.corrcoef(cate[s], nus[s][0]["mu0"])[0, 1]))
pd.DataFrame(blp).set_index("site").round(3)''')
    b.comm("blp")
    b.md("## Grouped effects (GATES) and who is in each group (CLAN)\n\nAll hospitals together: patients are put into "
         "quarters of predicted effect (within their hospital), and the average doubly robust score in each quarter "
         "estimates that group's effect. The table below describes the patients in the quarters with the largest and "
         "smallest predicted benefit.")
    b.code('''g = []
for s in sites:
    d = site_view(imputed, s)[0][adj].copy()
    d["quarter"] = pd.qcut(cate[s], 4, labels=["Q1 most benefit", "Q2", "Q3", "Q4 least benefit"])
    d["psi"], d["site"] = scores[s], s
    g.append(d)
g = pd.concat(g, ignore_index=True)
gates = g.groupby("quarter", observed=True).psi.agg(["mean", "sem", "size"])
gates["ci_low"], gates["ci_high"] = gates["mean"] - 1.96 * gates["sem"], gates["mean"] + 1.96 * gates["sem"]
fig, ax = plt.subplots(figsize=(5.5, 2.8))
x = np.arange(len(gates))
ax.errorbar(x, 1000 * gates["mean"], yerr=1000 * 1.96 * gates["sem"], fmt="s", color=nb.PALETTE[0], capsize=3)
ax.axhline(0, color="#777777", lw=0.8, ls=":")
ax.set_xticks(x)
ax.set_xticklabels(gates.index)
ax.set_ylabel("Risk difference per 1,000\\n(SGLT2i − comparator)")
ax.set_xlabel("Quarter of predicted effect (causal forest)")
nb.savefig(fig, "nb08d_gates")
plt.show()
(1000 * gates[["mean", "ci_low", "ci_high"]]).round(1).assign(patients=gates["size"])''')
    b.comm("gates")
    b.code('''g[g.quarter.isin(["Q1 most benefit", "Q4 least benefit"])].groupby("quarter", observed=True)[adj].mean().T.round(2)''')
    b.comm("clan")
    b.md("## Conclusions")
    b.comm("conclusion")
    b.save()


# ---------------------------------------------------------------- 08e comparison of methods
def nb08e():
    b = B("08e_method_comparison")
    b.md(header(
        "Stage 08e: comparing the estimation methods",
        "This notebook brings together the estimates from the four stage 08 estimation notebooks: AIPW (08a), "
        "target trial emulation with matching (08b), the S-learner (08c) and the doubly robust estimate from the "
        "causal forest notebook (08d). Methods that rest on different assumptions and agree give stronger evidence "
        "than any one alone; disagreement points to where the data or assumptions are fragile. No new analysis is done.",
        ["Bring together every method's ATE and ATT estimates.", "Check agreement between methods and with the truth."],
        ["`runs/notebooks/nb08/08_estimation/estimates_by_site.csv` and `pooled.json` (from 08a)",
         "`runs/notebooks/nb08b/08_estimation/tte_estimates.csv`", "`runs/notebooks/nb08c/08_estimation/sl_estimates.csv`",
         "`runs/notebooks/nb08d/08_estimation/cf_estimates.csv`", "`data/raw/truth.json` (evaluation only)"],
        ["`notebooks/outputs/nb08e_methods.png`"]))
    setup_cells(b, "nb08e")
    b.md("## Load the estimates\n\nEach file is written by its own notebook, which must have been run first. The "
         "AIPW notebook (08a) estimates the ATE only; the others are reshaped to the same columns.")
    b.code('''import json

RUNS = Path("runs/notebooks")
need = {"08a": RUNS / "nb08/08_estimation/estimates_by_site.csv", "08b": RUNS / "nb08b/08_estimation/tte_estimates.csv",
        "08c": RUNS / "nb08c/08_estimation/sl_estimates.csv", "08d": RUNS / "nb08d/08_estimation/cf_estimates.csv"}
missing = [f"{k}: {v}" for k, v in need.items() if not v.exists()]
assert not missing, "Run these notebooks first: " + "; ".join(missing)

a = pd.read_csv(need["08a"])
a = a[a.primary][["site", "estimate", "ci_low", "ci_high"]].assign(estimand="ATE", method="AIPW (08a)")
p = json.loads((RUNS / "nb08/08_estimation/pooled.json").read_text())["aipw"]
a = pd.concat([a, pd.DataFrame([dict(site="pooled", estimand="ATE", method="AIPW (08a)",
                                     estimate=p["estimate"], ci_low=p["ci_low"], ci_high=p["ci_high"])])])
cols = ["method", "estimand", "site", "estimate", "ci_low", "ci_high"]
names = {"08b": "Target trial emulation (08b)", "08c": "S-learner (08c)", "08d": "Doubly robust AIPW, LightGBM (08d)"}
allest = pd.concat([a[cols]] + [pd.read_csv(need[k]).assign(method=v)[cols] for k, v in names.items()], ignore_index=True)

# true values as written by the method notebooks (pooled ATT is weighted by the number treated at each site)
truth_tab = pd.read_csv(need["08c"]).set_index(["estimand", "site"]).truth
true_ate, true_att = truth_tab["ATE"].to_dict(), truth_tab["ATT"].to_dict()
sites = [s for s in true_ate if s != "pooled"]
allest["truth"] = [true_ate[s] if e == "ATE" else true_att[s] for s, e in zip(allest.site, allest.estimand)]
allest["covers truth"] = (allest.ci_low <= allest.truth) & (allest.truth <= allest.ci_high)
print(f"{len(allest)} estimates from {allest.method.nunique()} methods; {int(allest['covers truth'].sum())} intervals cover the truth")''')
    b.comm("load")
    b.md("## All estimates per 1,000 patients\n\nRisk difference in 2-year heart-failure admission, SGLT2 inhibitor "
         "minus comparator, per 1,000 patients (ATE) or per 1,000 treated patients (ATT), with 95% CI.")
    b.code('''tab = allest.assign(value=[f"{1000 * e:.1f} ({1000 * l:.1f} to {1000 * h:.1f})" for e, l, h in
                           zip(allest.estimate, allest.ci_low, allest.ci_high)])
wide = tab.pivot_table(index=["estimand", "site"], columns="method", values="value", aggfunc="first")
wide["truth"] = [f"{1000 * (true_ate if e == 'ATE' else true_att)[s]:.1f}" for e, s in wide.index]
wide''')
    b.comm("table")
    b.md("## How far apart are the methods?\n\nFor each hospital and estimand, the range of the point estimates "
         "across methods, and the largest distance of any method from the truth, both per 1,000.")
    b.code('''agree = allest.groupby(["estimand", "site"]).apply(lambda g: pd.Series({
    "methods": len(g), "range between methods": 1000 * (g.estimate.max() - g.estimate.min()),
    "largest error": 1000 * (g.estimate - g.truth).abs().max(), "all cover truth": bool(g["covers truth"].all())}),
    include_groups=False)
agree.round(1)''')
    b.comm("agreement")
    b.code('''fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
order = sites + ["pooled"]
methods = list(dict.fromkeys(allest.method))
markers = ["s", "o", "^", "D"]
for ax, est in zip(axes, ["ATE", "ATT"]):
    d = allest[allest.estimand == est]
    for k, m in enumerate(methods):
        dm = d[d.method == m].set_index("site").reindex(order)
        y = np.arange(len(order))[::-1] + (k - 1.5) * 0.15
        ok = dm.estimate.notna().to_numpy()
        if ok.any():
            ax.errorbar(1000 * dm.estimate[ok], y[ok], xerr=[1000 * (dm.estimate - dm.ci_low)[ok], 1000 * (dm.ci_high - dm.estimate)[ok]],
                        fmt=markers[k], color=nb.PALETTE[k], ms=5, capsize=2, label=m)
    truth = true_ate if est == "ATE" else true_att
    ax.plot([1000 * truth[s] for s in order], np.arange(len(order))[::-1], "|", color="#000000", ms=16, mew=2, label="true value")
    ax.axvline(0, color="#777777", lw=0.8, ls=":")
    ax.set_xlabel(f"{est}: risk difference per 1,000 over 2 years")
axes[0].set_yticks(np.arange(len(order))[::-1])
axes[0].set_yticklabels(order)
legend = {}
for ax in axes:
    for h, l in zip(*ax.get_legend_handles_labels()):
        legend.setdefault(l, h)
fig.legend(legend.values(), legend.keys(), loc="upper center", bbox_to_anchor=(0.5, 0.02), ncol=3, frameon=False, fontsize=8)
nb.savefig(fig, "nb08e_methods")
plt.show()''')
    b.comm("figure")
    b.md("## Conclusions")
    b.comm("conclusion")
    b.save()
