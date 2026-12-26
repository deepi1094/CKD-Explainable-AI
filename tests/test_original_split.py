"""Proof that old and new results are measured on the same people."""

import numpy as np
import pandas as pd
import pytest

from ckd_xai.config import RAW_DIR, ROOT
from ckd_xai.data import nhanes
from ckd_xai.data.cohort import build_cohort, weighted_prevalence
from ckd_xai.data.splits import stratified_split

pytestmark = pytest.mark.skipif(
    not (RAW_DIR / "DEMO_L.xpt").exists(), reason="needs the NHANES files (ckd-xai download)"
)


def test_first_version_cohort_and_split_are_reproduced():
    cohort = build_cohort(nhanes.load_merged())
    assert (len(cohort), int(cohort["ckd_pattern"].sum())) == (5552, 949)
    assert weighted_prevalence(cohort) == pytest.approx(0.1391, abs=5e-5)

    parts = stratified_split(cohort)
    assert {k: len(v) for k, v in parts.items()} == {"train": 3886, "validation": 832, "test": 834}

    # The first version saved SHAP values for its 832 validation people, in order. The sign for
    # high blood pressure gives away each person's answer.
    saved = pd.read_csv(ROOT / "archive/v1/outputs/shap/LR_SHAP_Values.csv")
    np.testing.assert_array_equal(
        (parts["validation"]["BPQ020"] == 1).to_numpy(), (saved["BPQ020"] > 0).to_numpy()
    )
