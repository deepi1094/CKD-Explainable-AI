"""Train, evaluate and export everything the dashboard and the API need."""

import importlib.util
import json
import logging
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.model_selection import (
    GridSearchCV,
    RepeatedStratifiedKFold,
    StratifiedKFold,
    cross_val_predict,
    cross_val_score,
)
from sklearn.pipeline import Pipeline

from ckd_xai import __version__
from ckd_xai.config import ARTIFACT_DIR, RAW_DIR, SEED, TARGET, TARGET_SENSITIVITY, WEIGHT
from ckd_xai.data import nhanes
from ckd_xai.data.cohort import (
    ACR_CUTOFF,
    EGFR_CUTOFF,
    build_cohort,
    in_scope,
    weighted_prevalence,
)
from ckd_xai.data.features import CLINIC_FEATURES, FEATURES, ORIGINAL_FEATURES, build_features
from ckd_xai.data.splits import stratified_split
from ckd_xai.modeling import evaluate, pipelines
from ckd_xai.modeling.explain import AdditiveExplainer, tree_importance
from ckd_xai.modeling.scorecard import build_scorecard

log = logging.getLogger(__name__)

SERVED = "additive_logistic"
MODEL_LABELS = {
    "additive_logistic": "Additive logistic",
    "random_forest": "Random forest",
    "gradient_boosting": "Gradient boosting",
    "original_logistic": "Original logistic",
}
GRIDS: dict[str, tuple[Pipeline, dict[str, list]]] = {
    "additive_logistic": (
        pipelines.additive_logistic(CLINIC_FEATURES),
        {"model__alpha": [2.0, 7.0, 20.0, 60.0, 180.0]},
    ),
    "random_forest": (
        pipelines.random_forest(),
        {"model__min_samples_leaf": [5, 12, 25], "model__max_features": [0.2, 0.35]},
    ),
    "gradient_boosting": (
        pipelines.gradient_boosting(),
        {"model__max_depth": [2, 3], "model__n_estimators": [100, 200]},
    ),
}
# Test metrics published by the first version (archive/v1/outputs/results, threshold 0.5).
PUBLISHED = [
    {"label": "Logistic regression", "pr_auc": 0.4395, "roc_auc": 0.7733, "sensitivity": 0.1538},
    {"label": "Random forest", "pr_auc": 0.4085, "roc_auc": 0.7572, "sensitivity": 0.2168},
    {"label": "Gradient boosting", "pr_auc": 0.4715, "roc_auc": 0.7736, "sensitivity": 0.1538},
]


def _positive(model: Pipeline, x: pd.DataFrame) -> np.ndarray:
    return model.predict_proba(x)[:, 1]


def _feature_steps(x: pd.DataFrame, y: pd.Series) -> list[dict[str, Any]]:
    """How much each group of inputs adds, by repeated cross-validation on training data."""
    history = [f for f in ORIGINAL_FEATURES if f != "ethnicity"]
    steps = [
        ("Age alone", ["age"]),
        ("The first version's eight inputs", ORIGINAL_FEATURES),
        ("Without race and ethnicity", history),
        ("With age and sex", [*history, "age", "sex"]),
        ("With pressure, pulse, smoking, heart, stroke", CLINIC_FEATURES),
    ]
    folds = RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=SEED)
    result = []
    for label, names in steps:
        scores = cross_val_score(
            pipelines.additive_logistic(names),
            x[names],
            y,
            cv=folds,
            scoring="average_precision",
            n_jobs=-1,
        )
        result.append({"label": label, "pr_auc": float(scores.mean()), "sd": float(scores.std())})
    return result


AGE_BANDS = ["18 to 39", "40 to 59", "60 to 69", "70 and over"]


def _age_band(age: pd.Series) -> pd.Series:
    return pd.cut(age, [17, 39, 59, 69, 120], labels=AGE_BANDS)


def _people(cohort: pd.DataFrame, p: np.ndarray) -> list[list[float]]:
    """[risk, marker, age band] per test person, in random order.

    marker: 0 none, 1 albumin, 2 filtration, 3 both.
    """
    albumin, filtration = cohort["URDACT"] >= ACR_CUTOFF, cohort["eGFR"] < EGFR_CUTOFF
    band = _age_band(cohort["RIDAGEYR"]).cat.codes
    marker = albumin.astype(int) + 2 * filtration.astype(int)
    return [[round(float(a), 5), int(b), int(c)] for a, b, c in zip(p, marker, band, strict=True)]


def _golden_cases(
    explainer: AdditiveExplainer, x: pd.DataFrame, scorecard: dict[str, Any]
) -> list[dict[str, Any]]:
    """Inputs with the Python answer, used to prove the browser scores people identically."""
    sample = x.sample(40, random_state=SEED).copy()
    for f in scorecard["features"]:
        if f["kind"] == "number":
            snapped = (sample[f["name"]] / f["step"]).round() * f["step"]
            sample[f["name"]] = snapped.clip(f["min"], f["max"])
    sample.iloc[0] = np.nan
    p = _positive(explainer.pipeline, sample)
    return [
        {
            "input": {k: None if pd.isna(v) else round(float(v), 6) for k, v in row.items()},
            "risk": float(risk),
        }
        for (_, row), risk in zip(sample.iterrows(), p, strict=True)
    ]


def train(
    merged: pd.DataFrame, artifact_dir: Path = ARTIFACT_DIR, n_boot: int = 1000
) -> dict[str, Any]:
    cohort = build_cohort(merged)
    everyone = stratified_split(cohort)
    # The first version is refitted on its own people, to show it is reproduced faithfully.
    original = pipelines.original_logistic(ORIGINAL_FEATURES)
    original.fit(build_features(everyone["train"])[ORIGINAL_FEATURES], everyone["train"][TARGET])
    original_all = _positive(original, build_features(everyone["test"])[ORIGINAL_FEATURES])

    parts = {name: part[in_scope(part)] for name, part in everyone.items()}
    x = {name: build_features(part) for name, part in parts.items()}
    y = {name: part[TARGET] for name, part in parts.items()}
    y_test = y["test"].to_numpy()

    folds = StratifiedKFold(5, shuffle=True, random_state=SEED)
    models: dict[str, dict[str, Any]] = {}
    test_risk: dict[str, np.ndarray] = {}
    served: Pipeline | None = None
    oof_served = np.empty(0)
    x_clinic = {name: frame[CLINIC_FEATURES] for name, frame in x.items()}

    for name, (pipeline, grid) in GRIDS.items():
        log.info("Tuning %s", name)
        search = GridSearchCV(pipeline, grid, scoring="average_precision", cv=folds, n_jobs=-1)
        search.fit(x_clinic["train"], y["train"])
        best = search.best_estimator_
        # The threshold comes from out-of-fold predictions, never from validation or test.
        oof = cross_val_predict(
            best, x_clinic["train"], y["train"], cv=folds, method="predict_proba", n_jobs=-1
        )[:, 1]
        exact = evaluate.threshold_for_sensitivity(y["train"].to_numpy(), oof, TARGET_SENSITIVITY)
        # Rounded down to the slider's steps, so the page, the API and the report all agree.
        threshold = float(np.floor(exact * 1000) / 1000)
        risk = _positive(best, x_clinic["test"])
        test_risk[name] = risk
        if name == SERVED:
            served, oof_served = best, oof
            importance = (
                AdditiveExplainer.from_pipeline(best, x_clinic["train"])
                .contributions(x_clinic["test"])
                .abs()
                .mean()
            )
        else:
            importance = tree_importance(best, x_clinic["test"])
        validation = _positive(best, x_clinic["validation"])
        models[name] = {
            "label": MODEL_LABELS[name],
            "parameters": {k.split("__")[-1]: v for k, v in search.best_params_.items()},
            "cv_pr_auc": float(search.best_score_),
            "threshold": threshold,
            "validation": evaluate.confusion_at(y["validation"].to_numpy(), validation, threshold),
            "test": evaluate.scores_with_intervals(y_test, risk, n_boot),
            "test_at_threshold": evaluate.confusion_at(y_test, risk, threshold),
            "test_at_half": evaluate.confusion_at(y_test, risk, 0.5),
            "curves": evaluate.curves(y_test, risk),
            "calibration": evaluate.calibration_bins(y_test, risk),
            "calibration_fit": evaluate.calibration_fit(y_test, risk),
            "us_adults": evaluate.weighted_rates(
                y_test, risk, parts["test"][WEIGHT].to_numpy(), threshold
            ),
            "importance": (importance / importance.sum()).round(5).to_dict(),
        }
    assert served is not None

    original_risk = _positive(original, x["test"][ORIGINAL_FEATURES])

    explainer = AdditiveExplainer.from_pipeline(served, x_clinic["train"])
    scorecard = build_scorecard(explainer, x_clinic["train"])
    threshold = models[SERVED]["threshold"]
    train_x = x["train"]
    level = {n: train_x[n].map(dict(enumerate(FEATURES[n].levels))) for n in ("sex", "ethnicity")}
    age_band = _age_band(train_x["age"]).astype(str)
    scoped = cohort[in_scope(cohort)]
    low, high = scoped["eGFR"] < EGFR_CUTOFF, scoped["URDACT"] >= ACR_CUTOFF

    report = {
        "version": __version__,
        "generated": datetime.now(UTC).date().isoformat(),
        "served": SERVED,
        "target_sensitivity": TARGET_SENSITIVITY,
        "cohort": {
            "merged": len(merged),
            "adults": int((merged["RIDAGEYR"] >= 18).sum()),
            "measured": len(cohort),
            "already_told": int((cohort["KIQ022"] == 1).sum()),
            "eligible": len(scoped),
            "positive": int(scoped[TARGET].sum()),
            "low_filtration": int(low.sum()),
            "high_albumin": int(high.sum()),
            "both": int((low & high).sum()),
            "weighted_prevalence": weighted_prevalence(cohort),
            "split": {name: len(part) for name, part in parts.items()},
        },
        "models": models,
        "original": {
            "published": PUBLISHED,
            "reproduced_on_its_own_test": {
                name: float(score(everyone["test"][TARGET], original_all))
                for name, score in evaluate.SCORES.items()
            },
            "reproduced": evaluate.scores_with_intervals(y_test, original_risk, n_boot),
            "curves": evaluate.curves(y_test, original_risk),
            "at_half": evaluate.confusion_at(y_test, original_risk, 0.5),
            "difference": evaluate.paired_bootstrap(
                y_test, original_risk, test_risk[SERVED], n_boot
            ),
        },
        "feature_steps": _feature_steps(x["train"], y["train"]),
        "subgroups": evaluate.subgroup_report(
            y["train"].to_numpy(),
            oof_served,
            {"Sex": level["sex"], "Age": age_band, "Race and ethnicity": level["ethnicity"]},
            threshold,
        ),
        "age_bands": AGE_BANDS,
        "people": _people(parts["test"], test_risk[SERVED]),
        "scorecard": scorecard,
    }

    artifact_dir.mkdir(parents=True, exist_ok=True)
    model_file = artifact_dir / "model.joblib"
    joblib.dump(
        {
            "explainer": explainer,
            "threshold": threshold,
            "ranges": {
                f["name"]: tuple(f["scored"])
                for f in scorecard["features"]
                if f["kind"] == "number"
            },
            "version": __version__,
            "sklearn": sklearn.__version__,
        },
        model_file.with_suffix(".tmp"),
        compress=3,
    )
    model_file.with_suffix(".tmp").replace(model_file)
    _write_json(artifact_dir / "report.json", report)
    _write_json(artifact_dir / "golden.json", _golden_cases(explainer, x_clinic["test"], scorecard))
    return report


def _write_json(path: Path, content: Any) -> None:
    """Written aside first, so an interrupted run never leaves half a file."""
    partial = path.with_suffix(".tmp")
    partial.write_text(json.dumps(content, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    partial.replace(path)


def run(raw_dir: Path = RAW_DIR) -> dict[str, Any]:
    if importlib.util.find_spec("shap") is None:
        raise ValueError("Training needs one more package: pip install 'ckd-xai[train]'")
    merged = nhanes.load_merged(raw_dir)
    if changed := nhanes.changed_files(raw_dir):
        log.warning("Changed at the CDC since publication: %s. Results may differ.", changed)
    return train(merged)
