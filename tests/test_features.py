import numpy as np
import pytest

from ckd_xai.data.features import CLINIC_FEATURES, FEATURES, LEAKY_COLUMNS, build_features


def test_refused_and_unknown_answers_become_missing(raw):
    raw.loc[0, "BPQ020"] = 7  # refused
    raw.loc[1, "BPQ020"] = 9  # don't know
    raw.loc[2, "DIQ010"] = 7
    x = build_features(raw)
    assert np.isnan(x.loc[0, "hypertension"])
    assert np.isnan(x.loc[1, "hypertension"])
    assert np.isnan(x.loc[2, "diabetes"])


def test_smoking_follows_the_questionnaire_skip_pattern(raw):
    raw.loc[0, ["SMQ020", "SMQ040"]] = [2, np.nan]  # never: follow-up is skipped
    raw.loc[1, ["SMQ020", "SMQ040"]] = [1, 3]
    raw.loc[2, ["SMQ020", "SMQ040"]] = [1, 1]
    raw.loc[3, ["SMQ020", "SMQ040"]] = [9, np.nan]
    x = build_features(raw)
    assert x["smoking"].iloc[:3].tolist() == [0, 1, 2]
    assert np.isnan(x["smoking"].iloc[3])


def test_heart_history_needs_one_yes_but_all_answers_for_no(raw):
    cols = ["MCQ160B", "MCQ160C", "MCQ160D", "MCQ160E"]
    raw.loc[0, cols] = [2, 2, 1, 9]
    raw.loc[1, cols] = [2, 2, 2, 2]
    raw.loc[2, cols] = [2, 9, 2, 2]
    x = build_features(raw)
    assert x.loc[0, "heart_disease"] == 1
    assert x.loc[1, "heart_disease"] == 0
    assert np.isnan(x.loc[2, "heart_disease"])


def test_blood_pressure_averages_available_readings(raw):
    raw.loc[0, ["BPXOSY1", "BPXOSY2", "BPXOSY3"]] = [120, np.nan, 130]
    assert build_features(raw).loc[0, "systolic"] == pytest.approx(125)


def test_no_kidney_lab_or_race_reaches_the_clinic_model():
    sources = {c for f in FEATURES.values() if f.name in CLINIC_FEATURES for c in f.sources}
    assert not sources & LEAKY_COLUMNS
    assert "RIDRETH1" not in sources


def test_build_features_names_the_missing_column(raw):
    with pytest.raises(KeyError, match="BMXBMI"):
        build_features(raw.drop(columns="BMXBMI"))
