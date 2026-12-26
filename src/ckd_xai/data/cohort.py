"""Who is studied, and what counts as a CKD-associated kidney marker."""

import numpy as np
import pandas as pd

from ckd_xai.config import TARGET, WEIGHT

EGFR_CUTOFF = 60.0  # mL/min/1.73 m2
ACR_CUTOFF = 30.0  # mg/g


def egfr_ckd_epi_2021(creatinine: pd.Series, age: pd.Series, female: pd.Series) -> pd.Series:
    """Race-free 2021 CKD-EPI creatinine equation. Creatinine is in mg/dL."""
    if (creatinine <= 0).any():
        raise ValueError("creatinine must be positive")
    is_female = female.astype(bool)
    kappa = np.where(is_female, 0.7, 0.9)
    alpha = np.where(is_female, -0.241, -0.302)
    ratio = creatinine / kappa
    return (
        142
        * np.minimum(ratio, 1.0) ** alpha
        * np.maximum(ratio, 1.0) ** -1.2
        * 0.9938**age
        * np.where(is_female, 1.012, 1.0)
    )


def select_eligible(merged: pd.DataFrame) -> pd.DataFrame:
    """Adults with both kidney markers measured."""
    keep = (
        (merged["RIDAGEYR"] >= 18)
        & merged["RIAGENDR"].isin([1, 2])
        & (merged["URDACT"] >= 0)
        & (merged["LBXSCR"] > 0)
    )
    return merged[keep].reset_index(drop=True).copy()


def in_scope(cohort: pd.DataFrame) -> pd.Series:
    """People the question is about: not already told of kidney disease, and not pregnant.

    Finding someone who already knows is no achievement, and those cases are the easy ones, so
    leaving them in inflates every score. Pregnancy shifts both markers and the eGFR equation
    was not made for it. An unanswered question does not exclude anyone: people under 20 were
    not asked about kidney disease.
    """
    return (cohort["KIQ022"] != 1) & (cohort["RIDEXPRG"] != 1)


def add_target(frame: pd.DataFrame) -> pd.DataFrame:
    """Flag eGFR below 60 or ACR of 30 and above. One visit, so not a diagnosis."""
    flagged = (frame["eGFR"] < EGFR_CUTOFF) | (frame["URDACT"] >= ACR_CUTOFF)
    return frame.assign(**{TARGET: flagged.astype(int)})


def build_cohort(merged: pd.DataFrame) -> pd.DataFrame:
    eligible = select_eligible(merged)
    egfr = egfr_ckd_epi_2021(eligible["LBXSCR"], eligible["RIDAGEYR"], eligible["RIAGENDR"] == 2)
    return add_target(eligible.assign(eGFR=egfr))


def weighted_prevalence(cohort: pd.DataFrame) -> float:
    return float(np.average(cohort[TARGET], weights=cohort[WEIGHT].fillna(0)))
