import numpy as np
import pandas as pd
import pytest

from ckd_xai.data.cohort import (
    add_target,
    egfr_ckd_epi_2021,
    in_scope,
    select_eligible,
    weighted_prevalence,
)


@pytest.mark.parametrize(
    ("creatinine", "age", "female", "expected"),
    [
        # Worked by hand from the published 2021 CKD-EPI creatinine equation.
        (0.9, 50, False, 142 * 0.9938**50),
        (0.7, 50, True, 142 * 0.9938**50 * 1.012),
        (1.8, 60, False, 142 * 2**-1.2 * 0.9938**60),
        (0.35, 30, True, 142 * 0.5**-0.241 * 0.9938**30 * 1.012),
    ],
)
def test_egfr_matches_published_equation(creatinine, age, female, expected):
    result = egfr_ckd_epi_2021(pd.Series([creatinine]), pd.Series([age]), pd.Series([female]))
    assert result.iloc[0] == pytest.approx(expected)


def test_egfr_rejects_non_positive_creatinine():
    with pytest.raises(ValueError, match="creatinine"):
        egfr_ckd_epi_2021(pd.Series([0.0]), pd.Series([40]), pd.Series([True]))


def test_eligibility_drops_minors_and_missing_markers(raw):
    raw.loc[0, "RIDAGEYR"] = 17
    raw.loc[1, "URDACT"] = np.nan
    raw.loc[2, "LBXSCR"] = np.nan
    raw.loc[3, "LBXSCR"] = 0.0
    kept = select_eligible(raw)
    assert not set(kept["SEQN"]) & {1.0, 2.0, 3.0, 4.0}
    assert len(kept) == len(raw) - 4


def test_target_boundaries_are_inclusive_for_acr_and_exclusive_for_egfr():
    frame = pd.DataFrame({"eGFR": [59.99, 60.0, 90.0, 90.0], "URDACT": [5, 5, 30, 29.99]})
    assert add_target(frame)["ckd_pattern"].tolist() == [1, 0, 1, 0]


def test_weighted_prevalence_uses_weights():
    frame = pd.DataFrame({"ckd_pattern": [1, 0], "WTPH2YR": [3.0, 1.0]})
    assert weighted_prevalence(frame) == pytest.approx(0.75)


def test_scope_drops_known_disease_and_pregnancy_but_keeps_the_unasked():
    frame = pd.DataFrame(
        {"KIQ022": [1, 2, 9, np.nan, 2], "RIDEXPRG": [np.nan, 2, 3, np.nan, 1]}, dtype=float
    )
    assert in_scope(frame).tolist() == [False, True, True, True, False]
