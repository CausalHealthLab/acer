"""Generate four synthetic hospital datasets with overlapping variable sets and a known effect.

Scenario (fictional, for testing only): adults with type 2 diabetes starting
drug A ("sglt2i" = 1) or an active comparator (0). Outcome: heart-failure
hospitalisation within 2 years (binary). The true data-generating DAG is in
``true_dag.json``; the expert DAG supplied to the pipeline
(``expert_dag.json``) deliberately omits two true edges out of BMI, so the
expert adjustment set is biased and stage 06 has something to find.

Overlapping variable sets
-------------------------
Every site records the core (age, sex, treatment, outcome) plus four of the
other eight fields (see ``SITES[...]["fields"]``). Each site misses at least
one confounder in the true adjustment set (age, bmi, cvd_history, egfr,
smoking), so no single site can identify the effect: the structure and the
adjustment only come together when the sites are combined. Mean pairwise
field overlap (shared / union) is 0.53.

Sites differ in size, in their age and sex distributions, and in coding
(column names, sex codes, HbA1c units, sporadic missing BMI). The causal
mechanisms (each non-root variable given its parents) are identical at every
site. That is the assumption that makes it valid to borrow a relationship
measured at one site to fill a gap at another; it holds here by construction
and must be argued for in real data.

The true average treatment effect (risk difference) in each site's population
is computed from the potential outcomes and written to ``truth.json``, together
with the true average effect in the treated (ATT), for methods that estimate it.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

CORE = ["age", "sex", "sglt2i", "hf_hosp_2y"]

SITES = {
    # n, age mean, proportion male, fields recorded beyond the core, coding style
    "site_a": dict(n=7000, age_mu=60, male=0.45, style="a",
                   fields=["smoking", "bmi", "hba1c", "cataract_surgery_2y"]),
    "site_b": dict(n=6000, age_mu=66, male=0.50, style="b",
                   fields=["bmi", "egfr", "weight_change_6m", "prescriber_pref"]),
    "site_c": dict(n=5000, age_mu=57, male=0.40, style="c",
                   fields=["smoking", "egfr", "hba1c", "cvd_history"]),
    "site_d": dict(n=6000, age_mu=63, male=0.55, style="d",
                   fields=["bmi", "cvd_history", "prescriber_pref", "cataract_surgery_2y"]),
}

# Outcome-model coefficients (shared across sites -> one true conditional effect)
BETA = dict(
    intercept=-2.0,
    age=0.035,
    egfr=-0.018,
    cvd=0.9,
    bmi=0.07,
    smoking=0.35,
    treat=-0.6,
    weight_change=0.03,  # mediator path
)


def _expit(x):
    return 1.0 / (1.0 + np.exp(-x))


def simulate_site(rng: np.random.Generator, n: int, age_mu: float, male: float) -> tuple[pd.DataFrame, float, float]:
    """Simulate every variable for one site. Only the root distributions (age, sex) differ by site."""
    age = np.clip(rng.normal(age_mu, 10, n), 25, 95)
    sex = rng.binomial(1, male, n)  # 1 = male
    smoking = rng.binomial(1, _expit(-1.2 + 0.4 * sex), n)
    bmi = np.clip(rng.normal(31 - 0.04 * (age - 60) + 0.8 * sex, 4.5, n), 15, 60)
    egfr = np.clip(rng.normal(78 - 0.6 * (age - 60), 14, n), 10, 130)
    hba1c = rng.normal(8.2 + 0.03 * (bmi - 31), 1.0, n)  # %
    cvd = rng.binomial(1, _expit(-2.0 + 0.05 * (age - 60) + 0.5 * smoking + 0.4 * sex), n)
    pref = rng.binomial(1, 0.5, n)  # instrument: prescriber preference
    lp_t = (-0.3 + 0.8 * cvd + 0.02 * (egfr - 75) + 0.35 * (hba1c - 8) + 0.12 * (bmi - 31)
            - 0.02 * (age - 60) + 1.0 * (pref - 0.5))
    treat = rng.binomial(1, _expit(lp_t), n)

    def wchg(t):
        return -2.5 * t + 0.02 * (bmi - 31)

    noise_w = rng.normal(0, 1.5, n)

    def lp_y(t):
        return (BETA["intercept"] + BETA["age"] * (age - 60) + BETA["egfr"] * (egfr - 75)
                + BETA["cvd"] * cvd + BETA["bmi"] * (bmi - 31) + BETA["smoking"] * smoking
                + BETA["treat"] * t + BETA["weight_change"] * (wchg(t) + noise_w))

    p1, p0 = _expit(lp_y(1)), _expit(lp_y(0))
    true_ate = float(np.mean(p1 - p0))
    true_att = float(np.mean((p1 - p0)[treat == 1]))  # effect in those actually treated
    y = rng.binomial(1, np.where(treat == 1, p1, p0))
    nco = rng.binomial(1, _expit(-3.0 + 0.05 * (age - 60) + 0.3 * (hba1c - 8)), n)  # negative control

    df = pd.DataFrame(dict(
        age=age.round(0), sex=sex, smoking=smoking, bmi=bmi.round(1), egfr=egfr.round(0),
        hba1c=hba1c.round(2), cvd_history=cvd, prescriber_pref=pref, sglt2i=treat,
        weight_change_6m=(wchg(treat) + noise_w).round(2), hf_hosp_2y=y, cataract_surgery_2y=nco,
    ))
    return df, true_ate, true_att


def apply_site_view(df: pd.DataFrame, fields: list[str], style: str, rng: np.random.Generator) -> pd.DataFrame:
    """Keep only the fields this site records, then apply its local coding."""
    df = df[CORE + fields].copy()
    if style == "a":
        miss = rng.random(len(df)) < 0.02
        df.loc[miss, "bmi"] = np.nan
    elif style == "b":
        df["sex"] = np.where(df["sex"] == 1, "M", "F")
        miss = rng.random(len(df)) < 0.04
        df.loc[miss, "bmi"] = np.nan
        df = df.rename(columns={"age": "age_years", "egfr": "egfr_ckdepi", "sglt2i": "exposure",
                                "hf_hosp_2y": "outcome_hf"})
    elif style == "c":
        df["sex"] = np.where(df["sex"] == 1, "male", "female")
        df["hba1c"] = ((df["hba1c"] - 2.15) * 10.929).round(0)  # IFCC mmol/mol
        df = df.rename(columns={"hba1c": "hba1c_mmol_mol", "smoking": "current_smoker",
                                "cvd_history": "prior_cvd"})
    elif style == "d":
        df["sex"] = np.where(df["sex"] == 1, 1, 2)  # 1 = male, 2 = female
        df = df.rename(columns={"bmi": "body_mass_index"})
    df.insert(0, "patient_id", [f"{style.upper()}{i:06d}" for i in range(len(df))])
    return df


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default="data/raw")
    ap.add_argument("--seed", type=int, default=11)
    args = ap.parse_args(argv)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("site_*.csv"):
        old.unlink()
    rng = np.random.default_rng(args.seed)
    truth = {}
    for site, p in SITES.items():
        df, ate, att = simulate_site(rng, p["n"], p["age_mu"], p["male"])
        truth[site] = {"true_ate_rd": round(ate, 5), "true_att_rd": round(att, 5), "n": p["n"], "fields": CORE + p["fields"]}
        apply_site_view(df, p["fields"], p["style"], rng).to_csv(out / f"{site}.csv", index=False)
    (out / "truth.json").write_text(json.dumps(truth, indent=2))
    print(json.dumps({s: {k: v for k, v in t.items() if k != "fields"} for s, t in truth.items()}, indent=2))


if __name__ == "__main__":
    main()
