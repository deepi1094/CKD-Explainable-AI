import numpy as np
import pandas as pd
import pytest

from ckd_xai.data.cohort import build_cohort
from ckd_xai.data.features import CLINIC_FEATURES, build_features
from ckd_xai.modeling.evaluate import confusion_at, paired_bootstrap, threshold_for_sensitivity
from ckd_xai.modeling.explain import AdditiveExplainer
from ckd_xai.modeling.pipelines import additive_logistic


@pytest.fixture
def fitted(raw):
    cohort = build_cohort(raw)
    x = build_features(cohort)[CLINIC_FEATURES]
    y = cohort["ckd_pattern"]
    return additive_logistic(CLINIC_FEATURES).fit(x, y), x, y


def test_contributions_sum_to_the_model_log_odds(fitted):
    model, x, _ = fitted
    explainer = AdditiveExplainer.from_pipeline(model, x)
    parts = explainer.contributions(x)
    p = model.predict_proba(x)[:, 1]
    np.testing.assert_allclose(parts.sum(axis=1) + explainer.base, np.log(p / (1 - p)), atol=1e-8)


def test_contributions_average_to_zero_on_the_background(fitted):
    model, x, _ = fitted
    parts = AdditiveExplainer.from_pipeline(model, x).contributions(x)
    np.testing.assert_allclose(parts.mean(), 0, atol=1e-8)


def test_model_accepts_a_row_with_everything_missing(fitted):
    model, x, _ = fitted
    p = model.predict_proba(pd.DataFrame([{c: np.nan for c in x}]))[0, 1]
    assert 0 < p < 1


def test_values_outside_the_training_range_do_not_extrapolate(fitted):
    model, x, _ = fitted
    row = x.iloc[[0]].copy()
    row["systolic"] = x["systolic"].max()
    edge = model.predict_proba(row)[0, 1]
    row["systolic"] = 400.0
    assert model.predict_proba(row)[0, 1] == pytest.approx(edge)


def test_threshold_reaches_requested_sensitivity():
    y = np.array([0, 0, 1, 1, 1, 1, 0, 1])
    p = np.array([0.1, 0.4, 0.2, 0.5, 0.6, 0.9, 0.7, 0.8])
    t = threshold_for_sensitivity(y, p, 0.8)
    assert t == pytest.approx(0.5)
    assert confusion_at(y, p, t)["sensitivity"] >= 0.8


def test_confusion_with_nobody_flagged_reports_undefined_precision():
    result = confusion_at(np.array([0, 1]), np.array([0.1, 0.2]), 0.9)
    assert result["precision"] is None
    assert result["tp"] == 0 and result["fn"] == 1


def test_paired_bootstrap_of_identical_models_is_zero():
    rng = np.random.default_rng(0)
    y = rng.integers(0, 2, 200)
    p = rng.random(200)
    result = paired_bootstrap(y, p, p, n_boot=50)
    assert result["roc_auc"]["delta"] == 0
    assert result["roc_auc"]["low"] == result["roc_auc"]["high"] == 0
